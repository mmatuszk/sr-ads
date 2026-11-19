#!/usr/bin/env python3
"""Plan or apply the approved product-image set to Sought After Standard."""

from __future__ import annotations

import argparse
import json
import struct
from dataclasses import dataclass
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
CAMPAIGN_ID = 24112621847
CAMPAIGN_NAME = "Performance Max - Sought After Standard"
ASSET_GROUP_ID = 6738095995
ASSET_GROUP_NAME = "Sought After Standard"
FINAL_URL = "https://silkresource.com/"
ASSET_PREFIX = "SAS 2026-08-08"
OLD_IMAGE_ASSET_IDS = {121751361619, 121751359759}
ROOT = Path(__file__).resolve().parents[2]
IMAGE_ROOT = ROOT / "creative-assets/images/sought-after-standard/google-ready"


@dataclass(frozen=True)
class ImageSpec:
    field_type: str
    slug: str
    path: Path
    ratio: float
    min_width: int
    min_height: int

    @property
    def asset_name(self) -> str:
        kind = {
            "MARKETING_IMAGE": "landscape",
            "SQUARE_MARKETING_IMAGE": "square",
            "PORTRAIT_MARKETING_IMAGE": "portrait",
        }[self.field_type]
        return f"{ASSET_PREFIX} {self.slug} {kind}"


PRODUCTS = (
    "bali-breeze-ocean-blue",
    "clarence-house-les-oiseaux",
    "coraggio-gold-velvet",
    "jewelled-paisley-tourmaline",
    "old-world-weavers-kamala-taupe",
    "scalamandre-tropical-toile",
)
PORTRAIT_PRODUCTS = tuple(p for p in PRODUCTS if p != "jewelled-paisley-tourmaline")
IMAGES = (
    *(
        ImageSpec(
            "MARKETING_IMAGE", p, IMAGE_ROOT / "landscape" / f"{p}.jpg",
            1.91, 600, 314,
        )
        for p in PRODUCTS
    ),
    *(
        ImageSpec(
            "SQUARE_MARKETING_IMAGE", p, IMAGE_ROOT / "square" / f"{p}.jpg",
            1.0, 300, 300,
        )
        for p in PRODUCTS
    ),
    *(
        ImageSpec(
            "PORTRAIT_MARKETING_IMAGE", p, IMAGE_ROOT / "portrait" / f"{p}.jpg",
            0.8, 480, 600,
        )
        for p in PORTRAIT_PRODUCTS
    ),
)


def load_config(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = ("developer_token", "login_customer_id", "customer_id")
    missing = [key for key in required if not str(data.get(key, "")).strip()]
    if missing:
        raise SystemExit(f"Google Ads config is missing: {', '.join(missing)}")
    return {
        "developer_token": str(data["developer_token"]).strip(),
        "login_customer_id": str(data["login_customer_id"]).replace("-", "").strip(),
        "customer_id": str(data["customer_id"]).replace("-", "").strip(),
    }


def make_client(config: dict[str, str]) -> GoogleAdsClient:
    return load_ads_client(
        {
            "developer_token": config["developer_token"],
            "login_customer_id": config["login_customer_id"],
            "use_application_default_credentials": True,
            "use_proto_plus": True,
        },
        version="v25",
    )


def jpeg_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if not data.startswith(b"\xff\xd8"):
        raise SystemExit(f"Not a JPEG file: {path}")
    offset = 2
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            offset += 1
            continue
        marker = data[offset + 1]
        offset += 2
        if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
            continue
        if offset + 2 > len(data):
            break
        length = struct.unpack(">H", data[offset:offset + 2])[0]
        if marker in sof and offset + 7 <= len(data):
            height, width = struct.unpack(">HH", data[offset + 3:offset + 7])
            return width, height
        if length < 2:
            break
        offset += length
    raise SystemExit(f"Could not read JPEG dimensions: {path}")


def validate_images() -> None:
    if len(IMAGES) != 17 or len({i.asset_name for i in IMAGES}) != 17:
        raise SystemExit("Expected 17 uniquely named approved image assets")
    for spec in IMAGES:
        if not spec.path.is_file():
            raise SystemExit(f"Missing approved crop: {spec.path}")
        size = spec.path.stat().st_size
        if not 1 <= size <= 5 * 1024 * 1024:
            raise SystemExit(f"Invalid file size {size}: {spec.path}")
        width, height = jpeg_dimensions(spec.path)
        if width < spec.min_width or height < spec.min_height:
            raise SystemExit(f"Crop is too small ({width}x{height}): {spec.path}")
        if abs(width / height - spec.ratio) > 0.015:
            raise SystemExit(
                f"Wrong aspect ratio ({width}x{height}, {width / height:.3f}): {spec.path}"
            )


def guard_live_target(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, campaign.name, campaign.status,
              campaign.advertising_channel_type, asset_group.id,
              asset_group.name, asset_group.status, asset_group.final_urls
            FROM asset_group
            WHERE asset_group.id = {ASSET_GROUP_ID}
              AND campaign.id = {CAMPAIGN_ID}
        """,
    ))
    if len(rows) != 1:
        raise SystemExit(f"Target identity guard failed: found {len(rows)} rows")
    row = rows[0]
    actual = (
        row.campaign.id, row.campaign.name, row.campaign.status.name,
        row.campaign.advertising_channel_type.name,
        row.asset_group.id, row.asset_group.name, row.asset_group.status.name,
        tuple(row.asset_group.final_urls),
    )
    expected = (
        CAMPAIGN_ID, CAMPAIGN_NAME, "ENABLED", "PERFORMANCE_MAX",
        ASSET_GROUP_ID, ASSET_GROUP_NAME, "ENABLED", (FINAL_URL,),
    )
    if actual != expected:
        raise SystemExit(f"Live target guard failed: found {actual!r}")


def query_named_assets(client: GoogleAdsClient, customer_id: str) -> dict[str, str]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT asset.id, asset.resource_name, asset.name, asset.type
            FROM asset
            WHERE asset.type = 'IMAGE'
              AND asset.name LIKE '{ASSET_PREFIX}%'
        """,
    )
    wanted = {i.asset_name for i in IMAGES}
    found: dict[str, str] = {}
    for row in rows:
        if row.asset.name in wanted:
            if row.asset.name in found:
                raise SystemExit(f"Duplicate named image asset: {row.asset.name}")
            found[row.asset.name] = row.asset.resource_name
    return found


def query_image_links(client: GoogleAdsClient, customer_id: str) -> list[dict[str, object]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT asset_group_asset.resource_name, asset_group_asset.field_type,
              asset_group_asset.status, asset.id, asset.name
            FROM asset_group_asset
            WHERE asset_group.id = {ASSET_GROUP_ID}
              AND asset_group_asset.status != 'REMOVED'
              AND asset_group_asset.field_type IN
                ('MARKETING_IMAGE', 'SQUARE_MARKETING_IMAGE', 'PORTRAIT_MARKETING_IMAGE')
            ORDER BY asset_group_asset.field_type, asset.id
        """,
    )
    return [
        {
            "resource_name": row.asset_group_asset.resource_name,
            "field_type": row.asset_group_asset.field_type.name,
            "status": row.asset_group_asset.status.name,
            "asset_id": row.asset.id,
            "asset_name": row.asset.name,
        }
        for row in rows
    ]


def create_missing_assets(
    client: GoogleAdsClient, customer_id: str, existing: dict[str, str]
) -> None:
    missing = [spec for spec in IMAGES if spec.asset_name not in existing]
    if not missing:
        return
    operations = []
    for spec in missing:
        operation = client.get_type("AssetOperation")
        operation.create.name = spec.asset_name
        operation.create.image_asset.data = spec.path.read_bytes()
        operations.append(operation)
    request = client.get_type("MutateAssetsRequest")
    request.customer_id = customer_id
    request.operations.extend(operations)
    request.validate_only = True
    client.get_service("AssetService").mutate_assets(request=request)
    print(f"API validation passed for {len(operations)} new image assets.")
    response = client.get_service("AssetService").mutate_assets(
        customer_id=customer_id, operations=operations
    )
    if len(response.results) != len(operations):
        raise SystemExit("Image upload returned an unexpected result count")
    print(f"Uploaded {len(response.results)} new image assets.")


def add_missing_links(
    client: GoogleAdsClient,
    customer_id: str,
    assets: dict[str, str],
    current_links: list[dict[str, object]],
) -> None:
    linked = {
        (str(link["field_type"]), str(link["asset_name"]))
        for link in current_links
        if link["status"] == "ENABLED"
    }
    missing = [spec for spec in IMAGES if (spec.field_type, spec.asset_name) not in linked]
    if not missing:
        return
    service = client.get_service("AssetGroupService")
    operations = []
    for spec in missing:
        operation = client.get_type("AssetGroupAssetOperation")
        link = operation.create
        link.asset_group = service.asset_group_path(customer_id, ASSET_GROUP_ID)
        link.asset = assets[spec.asset_name]
        link.field_type = getattr(client.enums.AssetFieldTypeEnum, spec.field_type)
        link.status = client.enums.AssetLinkStatusEnum.ENABLED
        operations.append(operation)
    request = client.get_type("MutateAssetGroupAssetsRequest")
    request.customer_id = customer_id
    request.operations.extend(operations)
    request.validate_only = True
    aga_service = client.get_service("AssetGroupAssetService")
    aga_service.mutate_asset_group_assets(request=request)
    print(f"API validation passed for {len(operations)} new asset-group links.")
    response = aga_service.mutate_asset_group_assets(
        customer_id=customer_id, operations=operations
    )
    if len(response.results) != len(operations):
        raise SystemExit("Image linking returned an unexpected result count")
    print(f"Linked {len(response.results)} approved images to the asset group.")


def verify_new_links(links: list[dict[str, object]]) -> None:
    desired = {(i.field_type, i.asset_name) for i in IMAGES}
    enabled = {
        (str(link["field_type"]), str(link["asset_name"]))
        for link in links
        if link["status"] == "ENABLED"
    }
    missing = desired - enabled
    if missing:
        raise SystemExit(f"New-image link verification failed; missing {sorted(missing)!r}")


def remove_old_links(
    client: GoogleAdsClient, customer_id: str, links: list[dict[str, object]]
) -> int:
    old = [link for link in links if int(link["asset_id"]) in OLD_IMAGE_ASSET_IDS]
    if not old:
        return 0
    found_ids = {int(link["asset_id"]) for link in old}
    if not found_ids <= OLD_IMAGE_ASSET_IDS:
        raise SystemExit(f"Unexpected old-image removal target: {found_ids!r}")
    operations = []
    for link in old:
        operation = client.get_type("AssetGroupAssetOperation")
        operation.remove = str(link["resource_name"])
        operations.append(operation)
    request = client.get_type("MutateAssetGroupAssetsRequest")
    request.customer_id = customer_id
    request.operations.extend(operations)
    request.validate_only = True
    service = client.get_service("AssetGroupAssetService")
    service.mutate_asset_group_assets(request=request)
    print(f"API validation passed for removing {len(operations)} temporary links.")
    response = service.mutate_asset_group_assets(
        customer_id=customer_id, operations=operations
    )
    if len(response.results) != len(operations):
        raise SystemExit("Temporary-link removal returned an unexpected result count")
    return len(response.results)


def require_confirmations(args: argparse.Namespace, customer_id: str) -> None:
    expected = (
        (args.confirm_customer_id == customer_id, "--confirm-customer-id"),
        (args.confirm_campaign_id == CAMPAIGN_ID, "--confirm-campaign-id"),
        (args.confirm_asset_group_id == ASSET_GROUP_ID, "--confirm-asset-group-id"),
        (args.confirm_new_image_count == len(IMAGES), "--confirm-new-image-count"),
        (args.confirm_old_image_count == len(OLD_IMAGE_ASSET_IDS), "--confirm-old-image-count"),
    )
    failed = [name for valid, name in expected if not valid]
    if failed:
        raise SystemExit(f"Apply confirmation failed: {', '.join(failed)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-asset-group-id", type=int)
    parser.add_argument("--confirm-new-image-count", type=int)
    parser.add_argument("--confirm-old-image-count", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    validate_images()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(
            f"Operating account is {config['customer_id']}, not guarded account {CUSTOMER_ID}"
        )
    client = make_client(config)
    try:
        guard_live_target(client, config["customer_id"])
        named_assets = query_named_assets(client, config["customer_id"])
        links = query_image_links(client, config["customer_id"])
        old_links = [link for link in links if int(link["asset_id"]) in OLD_IMAGE_ASSET_IDS]
        print("Sought After Standard product-image plan")
        for field_type in ("MARKETING_IMAGE", "SQUARE_MARKETING_IMAGE", "PORTRAIT_MARKETING_IMAGE"):
            specs = [spec for spec in IMAGES if spec.field_type == field_type]
            print(f"- {field_type}: {len(specs)}")
        print(f"- Existing approved uploads: {len(named_assets)} of {len(IMAGES)}")
        print(f"- Temporary asset-group links to remove after verification: {len(old_links)}")
        if not args.apply:
            print("Dry run: identity, file, dimension, and live-state validation passed; no changes made.")
            return
        require_confirmations(args, config["customer_id"])
        create_missing_assets(client, config["customer_id"], named_assets)
        named_assets = query_named_assets(client, config["customer_id"])
        if len(named_assets) != len(IMAGES):
            raise SystemExit(f"Upload verification failed: found {len(named_assets)} of {len(IMAGES)}")
        links = query_image_links(client, config["customer_id"])
        add_missing_links(client, config["customer_id"], named_assets, links)
        links = query_image_links(client, config["customer_id"])
        verify_new_links(links)
        removed = remove_old_links(client, config["customer_id"], links)
        print(f"Removed {removed} temporary Max-2 image links.")
        final_links = query_image_links(client, config["customer_id"])
        verify_new_links(final_links)
        remaining_old = [link for link in final_links if int(link["asset_id"]) in OLD_IMAGE_ASSET_IDS]
        if remaining_old:
            raise SystemExit(f"Temporary image links remain: {remaining_old!r}")
        guard_live_target(client, config["customer_id"])
        approved = [link for link in final_links if str(link["asset_name"]).startswith(ASSET_PREFIX)]
        if len(approved) != len(IMAGES):
            raise SystemExit(f"Final image count is {len(approved)}, expected {len(IMAGES)}")
        print("Verified live approved image links:")
        for link in approved:
            print(
                f"- {link['asset_id']}: {link['field_type']} "
                f"[{link['status']}] {link['asset_name']}"
            )
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
