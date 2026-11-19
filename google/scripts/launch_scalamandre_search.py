#!/usr/bin/env python3
"""Launch the fully guarded Scalamandre Search campaign."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
CAMPAIGN_ID = 24338924341
CAMPAIGN_NAME = "Scalamandre Search"
AD_GROUP_ID = 202466435242
OLD_AD_ID = 827350792767
NEW_AD_ID = 830597632266
EXPECTED_BUDGET = 50.0
US_GEO_TARGET_ID = 2840
EXPECTED_ASSETS = Counter(
    {
        "AD_IMAGE": 8,
        "SITELINK": 6,
        "CALLOUT": 6,
        "STRUCTURED_SNIPPET": 2,
        "BUSINESS_NAME": 1,
        "BUSINESS_LOGO": 1,
    }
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


def query_campaign(client: GoogleAdsClient, customer_id: str):
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.primary_status, campaign.primary_status_reasons,
                  campaign.advertising_channel_type,
                  campaign.bidding_strategy_type,
                  campaign.maximize_conversions.target_cpa_micros,
                  campaign.network_settings.target_google_search,
                  campaign.network_settings.target_search_network,
                  campaign.network_settings.target_content_network,
                  campaign.network_settings.target_partner_search_network,
                  campaign.geo_target_type_setting.positive_geo_target_type,
                  campaign.geo_target_type_setting.negative_geo_target_type,
                  campaign_budget.amount_micros,
                  campaign_budget.explicitly_shared
                FROM campaign
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign identity guard found {len(rows)} rows")
    return rows[0]


def guard_campaign(row, *, allowed_statuses: set[str]) -> None:
    campaign = row.campaign
    if campaign.name != CAMPAIGN_NAME:
        raise SystemExit(f"Campaign name guard failed: {campaign.name!r}")
    if campaign.status.name not in allowed_statuses:
        raise SystemExit(f"Unexpected campaign status: {campaign.status.name}")
    if campaign.advertising_channel_type.name != "SEARCH":
        raise SystemExit("Campaign is not Search")
    if campaign.bidding_strategy_type.name != "MAXIMIZE_CONVERSIONS":
        raise SystemExit("Campaign is not using Maximize Conversions")
    if campaign.maximize_conversions.target_cpa_micros:
        raise SystemExit("Campaign unexpectedly has a target CPA")
    if not math.isclose(
        row.campaign_budget.amount_micros / 1_000_000,
        EXPECTED_BUDGET,
        abs_tol=1e-9,
    ) or row.campaign_budget.explicitly_shared:
        raise SystemExit("Campaign budget guard failed")
    networks = (
        campaign.network_settings.target_google_search,
        campaign.network_settings.target_search_network,
        campaign.network_settings.target_content_network,
        campaign.network_settings.target_partner_search_network,
    )
    if networks != (True, False, False, False):
        raise SystemExit(f"Network guard failed: {networks!r}")
    geo = (
        campaign.geo_target_type_setting.positive_geo_target_type.name,
        campaign.geo_target_type_setting.negative_geo_target_type.name,
    )
    if geo != ("PRESENCE", "PRESENCE"):
        raise SystemExit(f"Location behavior guard failed: {geo!r}")


def guard_location(client: GoogleAdsClient, customer_id: str) -> None:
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


def guard_ad_group_and_ads(client: GoogleAdsClient, customer_id: str) -> str:
    service = client.get_service("GoogleAdsService")
    groups = list(
        service.search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, ad_group.id, ad_group.name,
                  ad_group.status, ad_group.type
                FROM ad_group
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(groups) != 1:
        raise SystemExit(f"Expected one ad group, found {len(groups)}")
    group = groups[0].ad_group
    if (
        group.id != AD_GROUP_ID
        or group.status.name != "ENABLED"
        or group.type.name != "SEARCH_STANDARD"
    ):
        raise SystemExit(f"Ad-group guard failed: {group!r}")

    ads = list(
        service.search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, ad_group.id, ad_group_ad.status,
                  ad_group_ad.ad.id, ad_group_ad.ad.type,
                  ad_group_ad.policy_summary.approval_status,
                  ad_group_ad.policy_summary.review_status
                FROM ad_group_ad
                WHERE campaign.id = {CAMPAIGN_ID}
                  AND ad_group_ad.status != 'REMOVED'
                ORDER BY ad_group_ad.ad.id
            """,
        )
    )
    if len(ads) != 2:
        raise SystemExit(f"Expected two retained ads, found {len(ads)}")
    by_id = {row.ad_group_ad.ad.id: row.ad_group_ad for row in ads}
    if set(by_id) != {OLD_AD_ID, NEW_AD_ID}:
        raise SystemExit(f"Unexpected ad IDs: {set(by_id)!r}")
    if by_id[OLD_AD_ID].status.name != "PAUSED":
        raise SystemExit("Superseded ad is not paused")
    new = by_id[NEW_AD_ID]
    if new.status.name != "ENABLED" or new.ad.type.name != "RESPONSIVE_SEARCH_AD":
        raise SystemExit("Replacement RSA is not enabled")
    approval = new.policy_summary.approval_status.name
    if approval in {"DISAPPROVED", "APPROVED_LIMITED"}:
        raise SystemExit(f"Replacement RSA has blocking policy status: {approval}")
    return f"{approval}/{new.policy_summary.review_status.name}"


def guard_assets(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign_asset.field_type,
                  campaign_asset.status, asset.id,
                  asset.policy_summary.approval_status
                FROM campaign_asset
                WHERE campaign.id = {CAMPAIGN_ID}
                  AND campaign_asset.status != 'REMOVED'
            """,
        )
    )
    counts = Counter(
        row.campaign_asset.field_type.name
        for row in rows
        if row.campaign_asset.status.name == "ENABLED"
    )
    if counts != EXPECTED_ASSETS or len(rows) != sum(EXPECTED_ASSETS.values()):
        raise SystemExit(f"Campaign-asset guard failed: {counts!r}")
    blocked = [
        (row.campaign_asset.field_type.name, row.asset.id, row.asset.policy_summary.approval_status.name)
        for row in rows
        if row.asset.policy_summary.approval_status.name
        in {"DISAPPROVED", "APPROVED_LIMITED"}
    ]
    if blocked:
        raise SystemExit(f"Campaign assets have blocking policy status: {blocked!r}")


def guard_keywords(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, ad_group.id, ad_group_criterion.status,
                  ad_group_criterion.negative,
                  ad_group_criterion.keyword.text,
                  ad_group_criterion.keyword.match_type
                FROM keyword_view
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    enabled = [
        row.ad_group_criterion
        for row in rows
        if row.ad_group_criterion.status.name == "ENABLED"
        and not row.ad_group_criterion.negative
    ]
    if len(enabled) != 25 or any(
        item.keyword.match_type.name != "BROAD" for item in enabled
    ):
        raise SystemExit("Keyword guard failed; expected the approved unchanged 25 broad keywords")


def guard_conversion_goals(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign_conversion_goal.category,
                  campaign_conversion_goal.origin,
                  campaign_conversion_goal.biddable
                FROM campaign_conversion_goal
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    biddable = {
        (
            row.campaign_conversion_goal.category.name,
            row.campaign_conversion_goal.origin.name,
        )
        for row in rows
        if row.campaign_conversion_goal.biddable
    }
    if biddable != {("PURCHASE", "WEBSITE")}:
        raise SystemExit(f"Conversion-goal guard failed: {biddable!r}")


def audit(client: GoogleAdsClient, customer_id: str, *, statuses: set[str]) -> str:
    campaign = query_campaign(client, customer_id)
    guard_campaign(campaign, allowed_statuses=statuses)
    guard_location(client, customer_id)
    policy = guard_ad_group_and_ads(client, customer_id)
    guard_assets(client, customer_id)
    guard_keywords(client, customer_id)
    guard_conversion_goals(client, customer_id)
    return policy


def build_operation(client: GoogleAdsClient, customer_id: str):
    operation = client.get_type("CampaignOperation")
    operation.update.resource_name = client.get_service("CampaignService").campaign_path(
        customer_id, str(CAMPAIGN_ID)
    )
    operation.update.status = client.enums.CampaignStatusEnum.ENABLED
    operation.update_mask.paths.append("status")
    return operation


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-daily-budget", type=float)
    parser.add_argument("--confirm-new-ad-id", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(f"Operating account guard failed: {config['customer_id']}")
    client = make_client(config)
    try:
        campaign = query_campaign(client, config["customer_id"])
        if campaign.campaign.status.name == "ENABLED":
            policy = audit(client, config["customer_id"], statuses={"ENABLED"})
            print(
                f"Campaign already verifies as enabled at $50/day; "
                f"replacement-ad policy is {policy}."
            )
            return
        policy = audit(client, config["customer_id"], statuses={"PAUSED"})
        print("Scalamandre Search launch plan")
        print(f"- campaign: {CAMPAIGN_ID} {CAMPAIGN_NAME}")
        print(f"- daily budget: ${EXPECTED_BUDGET:.2f}")
        print("- network: Google Search only")
        print("- location: United States presence only")
        print("- biddable goal: Purchase / Website")
        print(f"- replacement-ad policy: {policy}")
        operation = build_operation(client, config["customer_id"])
        service = client.get_service("CampaignService")
        request = client.get_type("MutateCampaignsRequest")
        request.customer_id = config["customer_id"]
        request.operations.append(operation)
        request.validate_only = True
        service.mutate_campaigns(request=request)
        print("Google Ads validate-only succeeded.")
        if not args.apply:
            print("Dry run: campaign remains paused.")
            return

        confirmed = (
            args.confirm_customer_id == CUSTOMER_ID
            and args.confirm_campaign_id == CAMPAIGN_ID
            and args.confirm_daily_budget is not None
            and math.isclose(args.confirm_daily_budget, EXPECTED_BUDGET, abs_tol=1e-9)
            and args.confirm_new_ad_id == NEW_AD_ID
        )
        if not confirmed:
            raise SystemExit("Apply confirmation failed")
        response = service.mutate_campaigns(
            customer_id=config["customer_id"], operations=[operation]
        )
        print(f"Applied {len(response.results)} campaign launch update.")
        final_policy = audit(client, config["customer_id"], statuses={"ENABLED"})
        final = query_campaign(client, config["customer_id"])
        print(
            f"Verified campaign ENABLED at ${EXPECTED_BUDGET:.2f}/day; "
            f"primary status {final.campaign.primary_status.name}; "
            f"replacement-ad policy {final_policy}."
        )
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
