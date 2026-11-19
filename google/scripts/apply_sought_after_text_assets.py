#!/usr/bin/env python3
"""Plan or apply approved text assets to Sought After Standard."""

from __future__ import annotations

import argparse
import json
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

# Established advertiser-supplied brand assets.
LOGO_ASSET_ID = 121485470878
BUSINESS_NAME_ASSET_ID = 121510180563

HEADLINES = (
    "Silk Resource",
    "Sought After Designs",
    "Hard-to-Find Fabrics",
    "Exceptional Designer Fabrics",
    "Hand-Picked Designer Textiles",
    "20+ Years of Expertise",
    "Premium Fabrics, Fair Prices",
    "Statement Patterns",
    "Ready-to-Ship Fabrics",
    "Expert Fabric Guidance",
    "Responsive, Personal Service",
    "Designer Drapery Fabrics",
    "Designer Upholstery Fabric",
    "Know Yardage, Stock & Cost",
    "Save Project Geometry",
)

LONG_HEADLINES = (
    "Discover hand-picked designer fabrics, rare patterns, and fine textiles at fair prices",
    "Find hard-to-find fabrics with responsive guidance from people who understand your project",
    "Shop ready-to-ship designer fabrics with quick fulfillment and careful packaging",
    "Plan projects with tools that understand fabric width, repeat, available stock, and cost",
    "Save your window or furniture geometry, compare fabrics, and reopen the project later",
)

DESCRIPTIONS = (
    "Exceptional fabrics, fair prices, and responsive help.",
    "Explore hand-picked designer textiles and hard-to-find patterns for memorable interiors.",
    "Get personal, responsive guidance backed by more than 20 years of fabric expertise.",
    "Estimate yardage, inventory, pattern repeat, and cost based on your selected fabric.",
    "Save project geometry, compare fabrics, and reuse the downloaded file at a future date.",
)

ASSETS = (
    *(("HEADLINE", text) for text in HEADLINES),
    *(("LONG_HEADLINE", text) for text in LONG_HEADLINES),
    *(("DESCRIPTION", text) for text in DESCRIPTIONS),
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
        }
    )


def validate_copy() -> None:
    expected_counts = {"HEADLINE": 15, "LONG_HEADLINE": 5, "DESCRIPTION": 5}
    limits = {"HEADLINE": 30, "LONG_HEADLINE": 90, "DESCRIPTION": 90}
    for field_type, values in (
        ("HEADLINE", HEADLINES),
        ("LONG_HEADLINE", LONG_HEADLINES),
        ("DESCRIPTION", DESCRIPTIONS),
    ):
        if len(values) != expected_counts[field_type]:
            raise SystemExit(f"Expected {expected_counts[field_type]} {field_type} assets")
        if len(values) != len(set(values)):
            raise SystemExit(f"Duplicate {field_type} copy")
        for value in values:
            if not 1 <= len(value) <= limits[field_type]:
                raise SystemExit(
                    f"{field_type} length {len(value)} is invalid: {value!r}"
                )
    all_text = [text for _, text in ASSETS]
    if len(all_text) != len(set(all_text)):
        raise SystemExit("Text must be unique across all field types")


def guard_live_target(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type,
                  asset_group.id, asset_group.name, asset_group.status,
                  asset_group.final_urls
                FROM asset_group
                WHERE asset_group.id = {ASSET_GROUP_ID}
                  AND campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Target identity guard failed: found {len(rows)} rows")
    row = rows[0]
    actual = (
        row.campaign.id,
        row.campaign.name,
        row.campaign.status.name,
        row.campaign.advertising_channel_type.name,
        row.asset_group.id,
        row.asset_group.name,
        row.asset_group.status.name,
        tuple(row.asset_group.final_urls),
    )
    expected = (
        CAMPAIGN_ID,
        CAMPAIGN_NAME,
        "ENABLED",
        "PERFORMANCE_MAX",
        ASSET_GROUP_ID,
        ASSET_GROUP_NAME,
        "ENABLED",
        (FINAL_URL,),
    )
    if actual != expected:
        raise SystemExit(f"Live target guard failed: found {actual!r}")


def query_live_links(
    client: GoogleAdsClient, customer_id: str
) -> list[tuple[int, str, str, str, str]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT asset_group_asset.field_type, asset_group_asset.status,
              asset.id, asset.source, asset.text_asset.text
            FROM asset_group_asset
            WHERE asset_group.id = {ASSET_GROUP_ID}
              AND asset_group_asset.status != 'REMOVED'
              AND asset_group_asset.field_type IN
                ('HEADLINE', 'LONG_HEADLINE', 'DESCRIPTION')
            ORDER BY asset_group_asset.field_type, asset.id
        """,
    )
    return [
        (
            row.asset.id,
            row.asset_group_asset.field_type.name,
            row.asset_group_asset.status.name,
            row.asset.source.name,
            row.asset.text_asset.text,
        )
        for row in rows
    ]


def query_support_links(
    client: GoogleAdsClient, customer_id: str
) -> tuple[set[tuple[str, int]], set[tuple[str, int]]]:
    service = client.get_service("GoogleAdsService")
    image_rows = service.search(
        customer_id=customer_id,
        query=f"""
            SELECT asset_group_asset.field_type, asset_group_asset.status, asset.id
            FROM asset_group_asset
            WHERE asset_group.id = {ASSET_GROUP_ID}
              AND asset_group_asset.status != 'REMOVED'
              AND asset_group_asset.field_type IN
                ('MARKETING_IMAGE', 'SQUARE_MARKETING_IMAGE')
        """,
    )
    campaign_rows = service.search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, campaign_asset.field_type,
              campaign_asset.status, asset.id
            FROM campaign_asset
            WHERE campaign.id = {CAMPAIGN_ID}
              AND campaign_asset.status != 'REMOVED'
              AND campaign_asset.field_type IN ('LOGO', 'BUSINESS_NAME')
        """,
    )
    images = {
        (row.asset_group_asset.field_type.name, row.asset.id)
        for row in image_rows
        if row.asset_group_asset.status.name == "ENABLED"
    }
    campaign_assets = {
        (row.campaign_asset.field_type.name, row.asset.id)
        for row in campaign_rows
        if row.campaign_asset.status.name == "ENABLED"
    }
    return images, campaign_assets


def query_reusable_text_assets(
    client: GoogleAdsClient, customer_id: str
) -> dict[str, str]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query="""
            SELECT asset.resource_name, asset.text_asset.text, asset.source
            FROM asset
            WHERE asset.type = 'TEXT'
        """,
    )
    result: dict[str, str] = {}
    for row in rows:
        text = row.asset.text_asset.text
        if text in {value for _, value in ASSETS} and text not in result:
            result[text] = row.asset.resource_name
    return result


def wrap_operation(client: GoogleAdsClient, field: str, operation: object):
    wrapped = client.get_type("MutateOperation")
    setattr(wrapped, field, operation)
    return wrapped


def create_missing_text_assets(
    client: GoogleAdsClient,
    customer_id: str,
    reusable: dict[str, str],
) -> None:
    missing = [text for _, text in ASSETS if text not in reusable]
    if not missing:
        return
    operations = []
    for text in missing:
        operation = client.get_type("AssetOperation")
        operation.create.text_asset.text = text
        operations.append(operation)

    service = client.get_service("AssetService")
    validation = client.get_type("MutateAssetsRequest")
    validation.customer_id = customer_id
    validation.operations.extend(operations)
    validation.validate_only = True
    service.mutate_assets(request=validation)
    print(f"API validation passed for {len(operations)} new text assets.")

    response = service.mutate_assets(customer_id=customer_id, operations=operations)
    if len(response.results) != len(operations):
        raise SystemExit("Text-asset staging returned an unexpected result count")
    print(f"Created {len(response.results)} reusable text assets in the account library.")


def build_operations(
    client: GoogleAdsClient,
    customer_id: str,
    reusable: dict[str, str],
    *,
    include_pause: bool,
) -> list[object]:
    asset_service = client.get_service("AssetService")
    asset_group_service = client.get_service("AssetGroupService")
    campaign_service = client.get_service("CampaignService")
    operations: list[object] = []

    if include_pause:
        pause_operation = client.get_type("AssetGroupOperation")
        pause = pause_operation.update
        pause.resource_name = asset_group_service.asset_group_path(
            customer_id, ASSET_GROUP_ID
        )
        pause.status = client.enums.AssetGroupStatusEnum.PAUSED
        pause_operation.update_mask.paths.append("status")
        operations.append(
            wrap_operation(client, "asset_group_operation", pause_operation)
        )

    for field_type, asset_id in (
        ("LOGO", LOGO_ASSET_ID),
        ("BUSINESS_NAME", BUSINESS_NAME_ASSET_ID),
    ):
        operation = client.get_type("CampaignAssetOperation")
        link = operation.create
        link.campaign = campaign_service.campaign_path(customer_id, CAMPAIGN_ID)
        link.asset = asset_service.asset_path(customer_id, asset_id)
        link.field_type = getattr(client.enums.AssetFieldTypeEnum, field_type)
        link.status = client.enums.AssetLinkStatusEnum.ENABLED
        operations.append(wrap_operation(client, "campaign_asset_operation", operation))

    for field_type, text in ASSETS:
        asset_resource = reusable.get(text)
        if asset_resource is None:
            raise SystemExit(f"Approved text asset was not staged: {text!r}")

        link_operation = client.get_type("AssetGroupAssetOperation")
        link = link_operation.create
        link.asset_group = asset_group_service.asset_group_path(
            customer_id, ASSET_GROUP_ID
        )
        link.asset = asset_resource
        link.field_type = getattr(client.enums.AssetFieldTypeEnum, field_type)
        link.status = client.enums.AssetLinkStatusEnum.ENABLED
        operations.append(
            wrap_operation(client, "asset_group_asset_operation", link_operation)
        )
    return operations


def set_asset_group_status(
    client: GoogleAdsClient, customer_id: str, status: str
) -> None:
    service = client.get_service("AssetGroupService")
    operation = client.get_type("AssetGroupOperation")
    group = operation.update
    group.resource_name = service.asset_group_path(customer_id, ASSET_GROUP_ID)
    group.status = getattr(client.enums.AssetGroupStatusEnum, status)
    operation.update_mask.paths.append("status")
    service.mutate_asset_groups(customer_id=customer_id, operations=[operation])


def require_confirmations(args: argparse.Namespace, customer_id: str) -> None:
    expected = (
        (args.confirm_customer_id == customer_id, "--confirm-customer-id"),
        (args.confirm_campaign_id == CAMPAIGN_ID, "--confirm-campaign-id"),
        (args.confirm_asset_group_id == ASSET_GROUP_ID, "--confirm-asset-group-id"),
        (args.confirm_text_asset_count == len(ASSETS), "--confirm-text-asset-count"),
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
    parser.add_argument("--confirm-text-asset-count", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    validate_copy()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(
            f"Operating account is {config['customer_id']}, not guarded account {CUSTOMER_ID}"
        )
    client = make_client(config)

    try:
        guard_live_target(client, config["customer_id"])
        existing = query_live_links(client, config["customer_id"])
        existing_images, existing_campaign_assets = query_support_links(
            client, config["customer_id"]
        )
        desired = set(ASSETS)
        required_image_types = {"MARKETING_IMAGE", "SQUARE_MARKETING_IMAGE"}
        existing_image_types = {field_type for field_type, _ in existing_images}
        desired_campaign_assets = {
            ("LOGO", LOGO_ASSET_ID),
            ("BUSINESS_NAME", BUSINESS_NAME_ASSET_ID),
        }
        existing_enabled = {
            (field_type, text)
            for _, field_type, status, _, text in existing
            if status == "ENABLED"
        }
        if (
            existing_enabled == desired
            and len(existing) == len(ASSETS)
            and required_image_types <= existing_image_types
            and desired_campaign_assets <= existing_campaign_assets
        ):
            print("Approved text assets already exist and verify correctly:")
            for asset_id, field_type, status, _, text in existing:
                print(f"- {asset_id}: {field_type} [{status}] {text}")
            return
        if existing or existing_images or existing_campaign_assets:
            raise SystemExit(
                "Target already has a partial or non-matching creative set; "
                "refusing to add duplicates"
            )

        print("Sought After Standard text-asset plan")
        for field_type, text in ASSETS:
            print(f"- {field_type}: {text}")
        reusable = query_reusable_text_assets(client, config["customer_id"])
        print(
            f"Reusing {len(reusable)} account text assets; "
            f"creating {len(ASSETS) - len(reusable)} new text assets."
        )
        if not args.apply:
            print(
                "Dry run: identity and copy validation passed; no changes made. "
                "The image rollout must already provide enabled landscape and square "
                "support before text assets can be applied."
            )
            return

        require_confirmations(args, config["customer_id"])
        service = client.get_service("GoogleAdsService")
        create_missing_text_assets(
            client,
            config["customer_id"],
            reusable,
        )
        reusable = query_reusable_text_assets(client, config["customer_id"])
        if len(reusable) != len(ASSETS):
            raise SystemExit(
                f"Text-asset staging verification failed: found {len(reusable)} of "
                f"{len(ASSETS)} approved assets"
            )
        set_asset_group_status(client, config["customer_id"], "PAUSED")
        print("Temporarily paused the asset group for the atomic creative rollout.")
        try:
            live_operations = build_operations(
                client,
                config["customer_id"],
                reusable,
                include_pause=False,
            )
            request = client.get_type("MutateGoogleAdsRequest")
            request.customer_id = config["customer_id"]
            request.mutate_operations.extend(live_operations)
            request.validate_only = True
            service.mutate(request=request)
            print(f"API validation passed for {len(live_operations)} operations.")
            response = service.mutate(
                customer_id=config["customer_id"],
                mutate_operations=live_operations,
            )
            print(f"Applied {len(response.mutate_operation_responses)} operations.")
        finally:
            set_asset_group_status(client, config["customer_id"], "ENABLED")
            print("Restored the asset group to ENABLED.")

        verified = query_live_links(client, config["customer_id"])
        verified_images, verified_campaign_assets = query_support_links(
            client, config["customer_id"]
        )
        verified_enabled = {
            (field_type, text)
            for _, field_type, status, _, text in verified
            if status == "ENABLED"
        }
        if (
            verified_enabled != desired
            or len(verified) != len(ASSETS)
            or not required_image_types
            <= {field_type for field_type, _ in verified_images}
            or not desired_campaign_assets <= verified_campaign_assets
        ):
            raise SystemExit(f"Live verification failed: {verified!r}")
        guard_live_target(client, config["customer_id"])
        print("Verified live text assets:")
        for asset_id, field_type, status, _, text in verified:
            print(f"- {asset_id}: {field_type} [{status}] {text}")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
