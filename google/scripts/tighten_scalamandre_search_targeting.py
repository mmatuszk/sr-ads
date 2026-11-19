#!/usr/bin/env python3
"""Restrict paused Scalamandre Search to Google Search and US presence."""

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
US_GEO_TARGET_ID = 2840


@dataclass(frozen=True)
class CampaignState:
    status: str
    channel: str
    budget: float
    target_google_search: bool
    target_search_network: bool
    target_content_network: bool
    target_partner_search_network: bool
    positive_geo_target_type: str
    negative_geo_target_type: str

    def is_desired(self) -> bool:
        return (
            self.target_google_search
            and not self.target_search_network
            and not self.target_content_network
            and not self.target_partner_search_network
            and self.positive_geo_target_type == "PRESENCE"
            and self.negative_geo_target_type == "PRESENCE"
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


def query_state(client: GoogleAdsClient, customer_id: str) -> CampaignState:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type,
                  campaign.network_settings.target_google_search,
                  campaign.network_settings.target_search_network,
                  campaign.network_settings.target_content_network,
                  campaign.network_settings.target_partner_search_network,
                  campaign.geo_target_type_setting.positive_geo_target_type,
                  campaign.geo_target_type_setting.negative_geo_target_type,
                  campaign_budget.amount_micros
                FROM campaign
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign identity guard found {len(rows)} rows")
    row = rows[0]
    if row.campaign.name != CAMPAIGN_NAME:
        raise SystemExit(f"Campaign name guard failed: {row.campaign.name!r}")
    state = CampaignState(
        status=row.campaign.status.name,
        channel=row.campaign.advertising_channel_type.name,
        budget=row.campaign_budget.amount_micros / 1_000_000,
        target_google_search=row.campaign.network_settings.target_google_search,
        target_search_network=row.campaign.network_settings.target_search_network,
        target_content_network=row.campaign.network_settings.target_content_network,
        target_partner_search_network=(
            row.campaign.network_settings.target_partner_search_network
        ),
        positive_geo_target_type=(
            row.campaign.geo_target_type_setting.positive_geo_target_type.name
        ),
        negative_geo_target_type=(
            row.campaign.geo_target_type_setting.negative_geo_target_type.name
        ),
    )
    if state.status != "PAUSED" or state.channel != "SEARCH":
        raise SystemExit(f"Campaign state guard failed: {state!r}")
    if not math.isclose(state.budget, EXPECTED_BUDGET, abs_tol=1e-9):
        raise SystemExit(f"Campaign budget guard failed: ${state.budget:.2f}")
    return state


def guard_us_location(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign_criterion.criterion_id,
                  campaign_criterion.negative,
                  campaign_criterion.location.geo_target_constant
                FROM campaign_criterion
                WHERE campaign.id = {CAMPAIGN_ID}
                  AND campaign_criterion.type = 'LOCATION'
            """,
        )
    )
    actual = [
        (
            row.campaign_criterion.criterion_id,
            row.campaign_criterion.negative,
            row.campaign_criterion.location.geo_target_constant,
        )
        for row in rows
    ]
    expected = [(US_GEO_TARGET_ID, False, f"geoTargetConstants/{US_GEO_TARGET_ID}")]
    if actual != expected:
        raise SystemExit(f"US location guard failed: {actual!r}")


def build_operation(client: GoogleAdsClient, customer_id: str):
    operation = client.get_type("CampaignOperation")
    campaign = operation.update
    campaign.resource_name = client.get_service("CampaignService").campaign_path(
        customer_id, str(CAMPAIGN_ID)
    )
    campaign.network_settings.target_google_search = True
    campaign.network_settings.target_search_network = False
    campaign.network_settings.target_content_network = False
    campaign.network_settings.target_partner_search_network = False
    campaign.geo_target_type_setting.positive_geo_target_type = (
        client.enums.PositiveGeoTargetTypeEnum.PRESENCE
    )
    operation.update_mask.paths.extend(
        [
            "network_settings.target_google_search",
            "network_settings.target_search_network",
            "network_settings.target_content_network",
            "network_settings.target_partner_search_network",
            "geo_target_type_setting.positive_geo_target_type",
        ]
    )
    return operation


def print_state(label: str, state: CampaignState) -> None:
    print(label)
    print(f"- Google Search: {state.target_google_search}")
    print(f"- Search Partners: {state.target_search_network}")
    print(f"- Display Network: {state.target_content_network}")
    print(f"- Partner Search Network: {state.target_partner_search_network}")
    print(f"- Positive location behavior: {state.positive_geo_target_type}")
    print(f"- Negative location behavior: {state.negative_geo_target_type}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-daily-budget", type=float)
    parser.add_argument("--confirm-location-id", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(f"Operating account guard failed: {config['customer_id']}")
    client = make_client(config)
    try:
        before = query_state(client, config["customer_id"])
        guard_us_location(client, config["customer_id"])
        print(f"Scalamandre Search network/location plan [{before.status}, ${before.budget:.0f}/day]")
        print_state("Current", before)
        if before.is_desired():
            print("Desired targeting already verifies; no changes required.")
            return

        operation = build_operation(client, config["customer_id"])
        service = client.get_service("CampaignService")
        request = client.get_type("MutateCampaignsRequest")
        request.customer_id = config["customer_id"]
        request.operations.append(operation)
        request.validate_only = True
        service.mutate_campaigns(request=request)
        print("Google Ads validate-only succeeded.")
        if not args.apply:
            print("Dry run: no live changes made.")
            return

        confirmed = (
            args.confirm_customer_id == CUSTOMER_ID
            and args.confirm_campaign_id == CAMPAIGN_ID
            and args.confirm_daily_budget is not None
            and math.isclose(args.confirm_daily_budget, EXPECTED_BUDGET, abs_tol=1e-9)
            and args.confirm_location_id == US_GEO_TARGET_ID
        )
        if not confirmed:
            raise SystemExit("Apply confirmation failed")
        response = service.mutate_campaigns(
            customer_id=config["customer_id"], operations=[operation]
        )
        print(f"Applied {len(response.results)} campaign update.")

        after = query_state(client, config["customer_id"])
        guard_us_location(client, config["customer_id"])
        if not after.is_desired():
            raise SystemExit(f"Post-apply verification failed: {after!r}")
        print_state("Verified", after)
        print("Campaign remains paused at $50/day; keyword structure is unchanged.")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
