#!/usr/bin/env python3
"""Replace the bad Scalamandre Search logo image with approved product images."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
CAMPAIGN_ID = 24338924341
CAMPAIGN_NAME = "Scalamandre Search"
EXPECTED_BUDGET = 50.0
BAD_IMAGE_ASSET_ID = 428682719748
BUSINESS_LOGO_ASSET_ID = 277161384261


@dataclass(frozen=True)
class ImageSpec:
    asset_id: int
    name: str
    width: int
    height: int


IMAGES = (
    ImageSpec(406627814684, "Designs That Inspire 2026-08-11 midnight-blue-velvet landscape", 1200, 628),
    ImageSpec(406627814690, "Designs That Inspire 2026-08-11 midnight-blue-velvet square", 1200, 1200),
    ImageSpec(406802498226, "Designs That Inspire 2026-08-11 manon-tropical landscape", 1200, 628),
    ImageSpec(406627814696, "Designs That Inspire 2026-08-11 manon-tropical square", 1200, 1200),
    ImageSpec(406802498223, "Designs That Inspire 2026-08-11 sultanabad-print landscape", 1200, 628),
    ImageSpec(406802520435, "Designs That Inspire 2026-08-11 sultanabad-print square", 1200, 1200),
    ImageSpec(406726208416, "Designs That Inspire 2026-08-11 sikandra-crewel landscape", 1200, 628),
    ImageSpec(406726208428, "Designs That Inspire 2026-08-11 sikandra-crewel square", 1200, 1200),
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


def guard_campaign(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type,
                  campaign_budget.amount_micros,
                  campaign_budget.explicitly_shared
                FROM campaign
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign identity guard found {len(rows)} rows")
    row = rows[0]
    actual = (
        row.campaign.name,
        row.campaign.status.name,
        row.campaign.advertising_channel_type.name,
        row.campaign_budget.amount_micros / 1_000_000,
        row.campaign_budget.explicitly_shared,
    )
    expected = (CAMPAIGN_NAME, "PAUSED", "SEARCH", EXPECTED_BUDGET, False)
    if actual[:3] != expected[:3] or actual[4] != expected[4] or not math.isclose(
        actual[3], expected[3], abs_tol=1e-9
    ):
        raise SystemExit(f"Campaign guard failed: {actual!r}")


def query_campaign_assets(
    client: GoogleAdsClient, customer_id: str, field_type: str
) -> list[dict]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, campaign_asset.resource_name,
              campaign_asset.status, campaign_asset.source,
              asset.id, asset.name, asset.image_asset.full_size.width_pixels,
              asset.image_asset.full_size.height_pixels,
              asset.policy_summary.approval_status
            FROM campaign_asset
            WHERE campaign.id = {CAMPAIGN_ID}
              AND campaign_asset.field_type = '{field_type}'
              AND campaign_asset.status != 'REMOVED'
            ORDER BY asset.id
        """,
    )
    return [
        {
            "resource_name": row.campaign_asset.resource_name,
            "status": row.campaign_asset.status.name,
            "source": row.campaign_asset.source.name,
            "asset_id": row.asset.id,
            "name": row.asset.name,
            "width": row.asset.image_asset.full_size.width_pixels,
            "height": row.asset.image_asset.full_size.height_pixels,
            "approval_status": row.asset.policy_summary.approval_status.name,
        }
        for row in rows
    ]


def verify_source_assets(client: GoogleAdsClient, customer_id: str) -> None:
    ids = ",".join(str(item.asset_id) for item in IMAGES)
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT asset.id, asset.name, asset.type,
                  asset.image_asset.full_size.width_pixels,
                  asset.image_asset.full_size.height_pixels
                FROM asset
                WHERE asset.id IN ({ids})
                ORDER BY asset.id
            """,
        )
    )
    found = {
        row.asset.id: (
            row.asset.name,
            row.asset.type.name,
            row.asset.image_asset.full_size.width_pixels,
            row.asset.image_asset.full_size.height_pixels,
        )
        for row in rows
    }
    expected = {
        item.asset_id: (item.name, "IMAGE", item.width, item.height) for item in IMAGES
    }
    if found != expected:
        raise SystemExit(f"Reusable image guard failed: {found!r}")


def verify_business_logo(client: GoogleAdsClient, customer_id: str) -> None:
    rows = query_campaign_assets(client, customer_id, "BUSINESS_LOGO")
    enabled = [row for row in rows if row["status"] == "ENABLED"]
    if len(enabled) != 1 or enabled[0]["asset_id"] != BUSINESS_LOGO_ASSET_ID:
        raise SystemExit(f"Business-logo guard failed: {rows!r}")


def build_operations(
    client: GoogleAdsClient, customer_id: str, bad_resource_name: str
) -> list:
    operations = []
    remove = client.get_type("CampaignAssetOperation")
    remove.remove = bad_resource_name
    wrapped = client.get_type("MutateOperation")
    wrapped.campaign_asset_operation = remove
    operations.append(wrapped)

    campaign_name = client.get_service("CampaignService").campaign_path(
        customer_id, str(CAMPAIGN_ID)
    )
    asset_service = client.get_service("AssetService")
    for item in IMAGES:
        operation = client.get_type("CampaignAssetOperation")
        operation.create.campaign = campaign_name
        operation.create.asset = asset_service.asset_path(
            customer_id, str(item.asset_id)
        )
        operation.create.field_type = client.enums.AssetFieldTypeEnum.AD_IMAGE
        operation.create.status = client.enums.AssetLinkStatusEnum.ENABLED
        wrapped = client.get_type("MutateOperation")
        wrapped.campaign_asset_operation = operation
        operations.append(wrapped)
    return operations


def verify_final(client: GoogleAdsClient, customer_id: str) -> list[dict]:
    rows = query_campaign_assets(client, customer_id, "AD_IMAGE")
    enabled_ids = {
        row["asset_id"] for row in rows if row["status"] == "ENABLED"
    }
    expected_ids = {item.asset_id for item in IMAGES}
    if enabled_ids != expected_ids or len(rows) != len(expected_ids):
        raise SystemExit(f"AD_IMAGE verification failed: {rows!r}")
    if BAD_IMAGE_ASSET_ID in enabled_ids:
        raise SystemExit("Bad logo image remains associated")
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-remove-asset-id", type=int)
    parser.add_argument("--confirm-add-image-count", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(f"Operating account guard failed: {config['customer_id']}")
    client = make_client(config)
    try:
        guard_campaign(client, config["customer_id"])
        verify_source_assets(client, config["customer_id"])
        verify_business_logo(client, config["customer_id"])
        current = query_campaign_assets(client, config["customer_id"], "AD_IMAGE")
        current_ids = {row["asset_id"] for row in current}
        desired_ids = {item.asset_id for item in IMAGES}
        if current_ids == desired_ids and len(current) == len(desired_ids):
            verify_final(client, config["customer_id"])
            print("Approved image set already verifies; no changes required.")
            return
        if (
            len(current) != 1
            or current[0]["asset_id"] != BAD_IMAGE_ASSET_ID
            or current[0]["status"] != "ENABLED"
        ):
            raise SystemExit(f"Unexpected pre-deployment image state: {current!r}")

        print("Scalamandre Search image replacement plan")
        print(f"- campaign: {CAMPAIGN_ID} {CAMPAIGN_NAME} [PAUSED, $50/day]")
        print(f"- remove bad AD_IMAGE: {BAD_IMAGE_ASSET_ID}")
        print(f"- retain business logo: {BUSINESS_LOGO_ASSET_ID}")
        print(f"- add: {len(IMAGES)} approved product-image assets")
        operations = build_operations(
            client, config["customer_id"], current[0]["resource_name"]
        )
        request = client.get_type("MutateGoogleAdsRequest")
        request.customer_id = config["customer_id"]
        request.mutate_operations.extend(operations)
        request.validate_only = True
        service = client.get_service("GoogleAdsService")
        service.mutate(request=request)
        print("Google Ads validate-only succeeded.")
        if not args.apply:
            print("Dry run: no live changes made.")
            return

        confirmed = (
            args.confirm_customer_id == CUSTOMER_ID
            and args.confirm_campaign_id == CAMPAIGN_ID
            and args.confirm_remove_asset_id == BAD_IMAGE_ASSET_ID
            and args.confirm_add_image_count == len(IMAGES)
        )
        if not confirmed:
            raise SystemExit("Apply confirmation failed")
        response = service.mutate(
            customer_id=config["customer_id"], mutate_operations=operations
        )
        print(f"Applied {len(response.mutate_operation_responses)} operations.")
        guard_campaign(client, config["customer_id"])
        verify_business_logo(client, config["customer_id"])
        final = verify_final(client, config["customer_id"])
        print(
            f"Verified {len(final)} enabled product images; bad image removed; "
            "business logo retained."
        )
        print("Campaign remains paused at $50/day.")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
