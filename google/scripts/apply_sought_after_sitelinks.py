#!/usr/bin/env python3
"""Plan or apply campaign sitelinks for Sought After Standard."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
CAMPAIGN_ID = 24112621847
CAMPAIGN_NAME = "Performance Max - Sought After Standard"


@dataclass(frozen=True)
class Sitelink:
    text: str
    description1: str
    description2: str
    url: str

    def signature(self) -> tuple[str, str, str, str]:
        return (self.text, self.description1, self.description2, self.url)


SITELINKS = (
    Sitelink(
        "Sought After Designs",
        "Hand-picked designer fabrics",
        "Rare patterns at fair prices",
        "https://silkresource.com/pages/sought-after-designs",
    ),
    Sitelink(
        "Large Floral Fabrics",
        "Explore bold botanical patterns",
        "Premium fabrics at fair prices",
        "https://silkresource.com/collections/large-floral",
    ),
    Sitelink(
        "Ready-to-Ship Fabrics",
        "In-stock fabrics ship quickly",
        "Carefully packed for safe arrival",
        "https://silkresource.com/collections/ready-to-ship-fabrics",
    ),
    Sitelink(
        "Get Expert Fabric Help",
        "Helpful, responsive guidance",
        "Find the right fabric for projects",
        "https://silkresource.com/pages/contact",
    ),
    Sitelink(
        "Drapery Fabric Calculator",
        "Uses selected fabric width & repeat",
        "See yardage, stock and fabric cost",
        "https://silkresource.com/pages/drapery-yardage-calculator",
    ),
    Sitelink(
        "Upholstery Fabric Tool",
        "Uses selected fabric width & stock",
        "Calculate yardage and fabric cost",
        "https://silkresource.com/pages/upholstery-yardage-calculator",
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
        }
    )


def validate_copy() -> None:
    texts = [item.text for item in SITELINKS]
    if len(texts) != len(set(texts)):
        raise SystemExit("Sitelink text must be unique")
    for item in SITELINKS:
        if not 1 <= len(item.text) <= 25:
            raise SystemExit(f"Sitelink text length is invalid: {item.text!r}")
        for value in (item.description1, item.description2):
            if not 1 <= len(value) <= 35:
                raise SystemExit(f"Sitelink description length is invalid: {value!r}")
        if not item.url.startswith("https://silkresource.com/"):
            raise SystemExit(f"Unexpected sitelink domain: {item.url!r}")


def query_campaign(client: GoogleAdsClient, customer_id: str):
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type
                FROM campaign
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign identity guard failed: found {len(rows)} rows")
    campaign = rows[0].campaign
    actual = (
        campaign.id,
        campaign.name,
        campaign.status.name,
        campaign.advertising_channel_type.name,
    )
    expected = (CAMPAIGN_ID, CAMPAIGN_NAME, "ENABLED", "PERFORMANCE_MAX")
    if actual != expected:
        raise SystemExit(f"Campaign guard failed: found {actual!r}")


def query_sitelinks(
    client: GoogleAdsClient, customer_id: str
) -> list[tuple[int, str, str, str, str, str]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, campaign_asset.status, asset.id, asset.final_urls,
              asset.sitelink_asset.link_text,
              asset.sitelink_asset.description1,
              asset.sitelink_asset.description2
            FROM campaign_asset
            WHERE campaign.id = {CAMPAIGN_ID}
              AND campaign_asset.field_type = 'SITELINK'
              AND campaign_asset.status != 'REMOVED'
            ORDER BY asset.id
        """,
    )
    return [
        (
            row.asset.id,
            row.campaign_asset.status.name,
            row.asset.sitelink_asset.link_text,
            row.asset.sitelink_asset.description1,
            row.asset.sitelink_asset.description2,
            list(row.asset.final_urls)[0] if row.asset.final_urls else "",
        )
        for row in rows
    ]


def wrap_operation(client: GoogleAdsClient, field: str, operation: object):
    wrapped = client.get_type("MutateOperation")
    setattr(wrapped, field, operation)
    return wrapped


def build_operations(client: GoogleAdsClient, customer_id: str) -> list[object]:
    asset_service = client.get_service("AssetService")
    campaign_service = client.get_service("CampaignService")
    operations: list[object] = []
    for index, item in enumerate(SITELINKS, start=1):
        temp_id = -index
        asset_operation = client.get_type("AssetOperation")
        asset = asset_operation.create
        asset.resource_name = asset_service.asset_path(customer_id, str(temp_id))
        asset.final_urls.append(item.url)
        asset.sitelink_asset.link_text = item.text
        asset.sitelink_asset.description1 = item.description1
        asset.sitelink_asset.description2 = item.description2
        operations.append(wrap_operation(client, "asset_operation", asset_operation))

        link_operation = client.get_type("CampaignAssetOperation")
        link = link_operation.create
        link.campaign = campaign_service.campaign_path(customer_id, CAMPAIGN_ID)
        link.asset = asset.resource_name
        link.field_type = client.enums.AssetFieldTypeEnum.SITELINK
        link.status = client.enums.AssetLinkStatusEnum.ENABLED
        operations.append(
            wrap_operation(client, "campaign_asset_operation", link_operation)
        )
    return operations


def require_confirmations(args: argparse.Namespace, customer_id: str) -> None:
    if args.confirm_customer_id != customer_id:
        raise SystemExit("Apply confirmation failed: --confirm-customer-id")
    if args.confirm_campaign_id != CAMPAIGN_ID:
        raise SystemExit("Apply confirmation failed: --confirm-campaign-id")
    if args.confirm_sitelink_count != len(SITELINKS):
        raise SystemExit("Apply confirmation failed: --confirm-sitelink-count")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-sitelink-count", type=int)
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
        query_campaign(client, config["customer_id"])
        existing = query_sitelinks(client, config["customer_id"])
        desired = {item.signature() for item in SITELINKS}
        existing_signatures = {
            (text, description1, description2, url)
            for _, status, text, description1, description2, url in existing
            if status == "ENABLED"
        }
        if existing_signatures == desired and len(existing) == len(SITELINKS):
            print("Requested sitelinks already exist and verify correctly:")
            for asset_id, status, text, _, _, url in existing:
                print(f"- {asset_id}: {text} [{status}] -> {url}")
            return
        if existing:
            raise SystemExit(
                "Campaign already has non-matching sitelinks; refusing to create duplicates"
            )

        print(f"Sought After Standard sitelink plan ({len(SITELINKS)} links)")
        for item in SITELINKS:
            print(f"- {item.text}: {item.url}")

        operations = build_operations(client, config["customer_id"])
        service = client.get_service("GoogleAdsService")
        request = client.get_type("MutateGoogleAdsRequest")
        request.customer_id = config["customer_id"]
        request.mutate_operations.extend(operations)
        request.validate_only = True
        service.mutate(request=request)
        print(f"API validation passed for {len(operations)} operations.")
        if not args.apply:
            print("Dry run: no changes made.")
            return

        require_confirmations(args, config["customer_id"])
        response = service.mutate(
            customer_id=config["customer_id"], mutate_operations=operations
        )
        print(f"Applied {len(response.mutate_operation_responses)} operations.")

        verified = query_sitelinks(client, config["customer_id"])
        verified_signatures = {
            (text, description1, description2, url)
            for _, status, text, description1, description2, url in verified
            if status == "ENABLED"
        }
        if verified_signatures != desired or len(verified) != len(SITELINKS):
            raise SystemExit(f"Live verification failed: {verified!r}")
        print("Verified live sitelinks:")
        for asset_id, status, text, _, _, url in verified:
            print(f"- {asset_id}: {text} [{status}] -> {url}")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
