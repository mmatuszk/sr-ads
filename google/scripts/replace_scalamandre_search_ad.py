#!/usr/bin/env python3
"""Create the approved Scalamandre RSA and pause the superseded ad."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
CAMPAIGN_ID = 24338924341
CAMPAIGN_NAME = "Scalamandre Search"
AD_GROUP_ID = 202466435242
AD_GROUP_NAME = "Ad group 1"
OLD_AD_ID = 827350792767
FINAL_URL = "https://silkresource.com/collections/scalamandre"

HEADLINES = (
    "Shop Scalamandré Fabrics",
    "Scalamandré Fabrics & Decor",
    "Scalamandré Wallcoverings",
    "Scalamandré Pillows",
    "Hard-to-Find Fabrics",
    "Iconic Patterns & Textures",
    "Designer Prints & Florals",
    "Silks, Velvets & Wovens",
    "Fabric Samples Available",
    "Fair Prices",
    "Free Shipping Over $499",
    "Personal Fabric Guidance",
    "20+ Years of Expertise",
    "Plan Yardage Before Ordering",
    "Explore Scalamandré Designs",
)

DESCRIPTIONS = (
    "Shop Scalamandré fabrics, wallcoverings and pillows with clear pricing and availability.",
    "Order fabric samples and get personal guidance backed by 20+ years of textile expertise.",
    "Explore rare patterns, rich textures and distinctive designs for memorable interiors.",
    "Plan drapery or upholstery projects with tools for yardage, stock and fabric cost.",
)


@dataclass(frozen=True)
class AdState:
    ad_id: int
    status: str
    ad_type: str
    urls: tuple[str, ...]
    headlines: tuple[str, ...]
    descriptions: tuple[str, ...]
    approval_status: str

    def matches_approved_copy(self) -> bool:
        return (
            self.ad_type == "RESPONSIVE_SEARCH_AD"
            and self.urls == (FINAL_URL,)
            and self.headlines == HEADLINES
            and self.descriptions == DESCRIPTIONS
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


def validate_copy() -> None:
    if len(HEADLINES) != 15 or len(set(HEADLINES)) != 15:
        raise SystemExit("Expected 15 unique headlines")
    if any(not 1 <= len(value) <= 30 for value in HEADLINES):
        raise SystemExit("A headline exceeds Google's 30-character limit")
    if len(DESCRIPTIONS) != 4 or len(set(DESCRIPTIONS)) != 4:
        raise SystemExit("Expected four unique descriptions")
    if any(not 1 <= len(value) <= 90 for value in DESCRIPTIONS):
        raise SystemExit("A description exceeds Google's 90-character limit")
    parsed = urlparse(FINAL_URL)
    if parsed.scheme != "https" or parsed.hostname != "silkresource.com":
        raise SystemExit("Unexpected final URL")


def guard_campaign_and_ad_group(client: GoogleAdsClient, customer_id: str) -> None:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type,
                  ad_group.id, ad_group.name, ad_group.status
                FROM ad_group
                WHERE campaign.id = {CAMPAIGN_ID}
                  AND ad_group.id = {AD_GROUP_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign/ad-group identity guard found {len(rows)} rows")
    row = rows[0]
    actual = (
        row.campaign.name,
        row.campaign.status.name,
        row.campaign.advertising_channel_type.name,
        row.ad_group.name,
        row.ad_group.status.name,
    )
    expected = (CAMPAIGN_NAME, "PAUSED", "SEARCH", AD_GROUP_NAME, "ENABLED")
    if actual != expected:
        raise SystemExit(f"Campaign/ad-group guard failed: {actual!r}")


def query_ads(client: GoogleAdsClient, customer_id: str) -> list[AdState]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, ad_group.id, ad_group_ad.status,
              ad_group_ad.ad.id, ad_group_ad.ad.type,
              ad_group_ad.ad.final_urls,
              ad_group_ad.ad.responsive_search_ad.headlines,
              ad_group_ad.ad.responsive_search_ad.descriptions,
              ad_group_ad.policy_summary.approval_status
            FROM ad_group_ad
            WHERE campaign.id = {CAMPAIGN_ID}
              AND ad_group.id = {AD_GROUP_ID}
              AND ad_group_ad.status != 'REMOVED'
            ORDER BY ad_group_ad.ad.id
        """,
    )
    return [
        AdState(
            ad_id=row.ad_group_ad.ad.id,
            status=row.ad_group_ad.status.name,
            ad_type=row.ad_group_ad.ad.type.name,
            urls=tuple(row.ad_group_ad.ad.final_urls),
            headlines=tuple(
                item.text for item in row.ad_group_ad.ad.responsive_search_ad.headlines
            ),
            descriptions=tuple(
                item.text for item in row.ad_group_ad.ad.responsive_search_ad.descriptions
            ),
            approval_status=row.ad_group_ad.policy_summary.approval_status.name,
        )
        for row in rows
    ]


def build_operations(client: GoogleAdsClient, customer_id: str):
    service = client.get_service("AdGroupAdService")
    create = client.get_type("AdGroupAdOperation")
    create.create.ad_group = client.get_service("AdGroupService").ad_group_path(
        customer_id, str(AD_GROUP_ID)
    )
    create.create.status = client.enums.AdGroupAdStatusEnum.ENABLED
    create.create.ad.final_urls.append(FINAL_URL)
    rsa = create.create.ad.responsive_search_ad
    for value in HEADLINES:
        item = client.get_type("AdTextAsset")
        item.text = value
        rsa.headlines.append(item)
    for value in DESCRIPTIONS:
        item = client.get_type("AdTextAsset")
        item.text = value
        rsa.descriptions.append(item)

    pause = client.get_type("AdGroupAdOperation")
    pause.update.resource_name = service.ad_group_ad_path(
        customer_id, str(AD_GROUP_ID), str(OLD_AD_ID)
    )
    pause.update.status = client.enums.AdGroupAdStatusEnum.PAUSED
    pause.update_mask.paths.append("status")
    return [create, pause]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-ad-group-id", type=int)
    parser.add_argument("--confirm-old-ad-id", type=int)
    parser.add_argument("--confirm-headline-count", type=int)
    parser.add_argument("--confirm-description-count", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    validate_copy()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(f"Operating account guard failed: {config['customer_id']}")
    client = make_client(config)
    try:
        guard_campaign_and_ad_group(client, config["customer_id"])
        ads = query_ads(client, config["customer_id"])
        old = [item for item in ads if item.ad_id == OLD_AD_ID]
        replacements = [item for item in ads if item.matches_approved_copy()]
        if len(old) != 1:
            raise SystemExit(f"Expected old ad {OLD_AD_ID}, found {len(old)}")
        if len(replacements) == 1 and old[0].status == "PAUSED":
            if replacements[0].status != "ENABLED":
                raise SystemExit("Replacement ad exists but is not enabled")
            print(
                f"Replacement ad {replacements[0].ad_id} already verifies; "
                "old ad remains paused."
            )
            return
        if replacements or old[0].status != "ENABLED" or len(ads) != 1:
            raise SystemExit(f"Unexpected pre-deployment ad state: {ads!r}")

        print("Scalamandre Search responsive-ad replacement plan")
        print(f"- campaign: {CAMPAIGN_ID} {CAMPAIGN_NAME} [PAUSED]")
        print(f"- ad group: {AD_GROUP_ID} {AD_GROUP_NAME}")
        print(f"- create: 15 headlines and 4 descriptions, unpinned")
        print(f"- pause old ad: {OLD_AD_ID}")
        operations = build_operations(client, config["customer_id"])
        service = client.get_service("AdGroupAdService")
        request = client.get_type("MutateAdGroupAdsRequest")
        request.customer_id = config["customer_id"]
        request.operations.extend(operations)
        request.validate_only = True
        service.mutate_ad_group_ads(request=request)
        print("Google Ads validate-only succeeded.")
        if not args.apply:
            print("Dry run: no live changes made.")
            return

        confirmed = (
            args.confirm_customer_id == CUSTOMER_ID
            and args.confirm_campaign_id == CAMPAIGN_ID
            and args.confirm_ad_group_id == AD_GROUP_ID
            and args.confirm_old_ad_id == OLD_AD_ID
            and args.confirm_headline_count == len(HEADLINES)
            and args.confirm_description_count == len(DESCRIPTIONS)
        )
        if not confirmed:
            raise SystemExit("Apply confirmation failed")
        response = service.mutate_ad_group_ads(
            customer_id=config["customer_id"], operations=operations
        )
        print(f"Applied {len(response.results)} ad operations.")

        guard_campaign_and_ad_group(client, config["customer_id"])
        final = query_ads(client, config["customer_id"])
        final_old = [item for item in final if item.ad_id == OLD_AD_ID]
        final_new = [item for item in final if item.matches_approved_copy()]
        if (
            len(final_old) != 1
            or final_old[0].status != "PAUSED"
            or len(final_new) != 1
            or final_new[0].status != "ENABLED"
        ):
            raise SystemExit(f"Post-apply verification failed: {final!r}")
        print(
            f"Verified replacement ad {final_new[0].ad_id} enabled "
            f"[{final_new[0].approval_status}]; old ad {OLD_AD_ID} paused."
        )
        print("Campaign remains paused.")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
