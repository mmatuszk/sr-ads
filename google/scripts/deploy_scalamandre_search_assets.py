#!/usr/bin/env python3
"""Deploy approved Scalamandre Search assets and set its paused budget to $50."""

from __future__ import annotations

import argparse
import json
import math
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
DAILY_BUDGET = 50.0


@dataclass(frozen=True)
class Sitelink:
    text: str
    description1: str
    description2: str
    url: str

    def signature(self) -> tuple[str, str, str, str]:
        return self.text, self.description1, self.description2, self.url


@dataclass(frozen=True)
class StructuredSnippet:
    header: str
    values: tuple[str, ...]

    def signature(self) -> tuple[str, tuple[str, ...]]:
        return self.header, self.values


@dataclass(frozen=True)
class CampaignState:
    status: str
    channel: str
    budget_resource_name: str
    budget_id: int
    budget: float
    budget_shared: bool


CALLOUTS = (
    "Hard-to-Find Fabrics",
    "Fair Prices",
    "Fabric Samples Available",
    "Free Shipping Over $499",
    "20+ Years of Expertise",
    "Personal Fabric Guidance",
)

SITELINKS = (
    Sitelink(
        "All Scalamandré",
        "Shop all fabrics and decor",
        "Explore the complete selection",
        "https://silkresource.com/collections/scalamandre",
    ),
    Sitelink(
        "Scalamandré Fabric",
        "Shop fabric by the yard",
        "Silks, velvets and prints",
        "https://silkresource.com/collections/scalamandre-fabric",
    ),
    Sitelink(
        "Scalamandré Wallcovering",
        "Explore designer wallcoverings",
        "Iconic patterns and colorways",
        "https://silkresource.com/collections/scalamandre-wallcovering",
    ),
    Sitelink(
        "Scalamandré Pillows",
        "Shop designer pillows",
        "Luxury accents for every room",
        "https://silkresource.com/collections/scalamandre-pillows",
    ),
    Sitelink(
        "Upholstery Fabric Tool",
        "Uses selected fabric width & stock",
        "Calculate yardage and fabric cost",
        "https://silkresource.com/pages/upholstery-yardage-calculator",
    ),
    Sitelink(
        "Drapery Fabric Calculator",
        "Uses selected fabric width & repeat",
        "See yardage, stock and fabric cost",
        "https://silkresource.com/pages/drapery-yardage-calculator",
    ),
)

SNIPPETS = (
    StructuredSnippet("Types", ("Fabrics", "Wallcoverings", "Pillows")),
    StructuredSnippet("Styles", ("Damask", "Floral", "Toile", "Chinoiserie")),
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


def validate_proposal() -> None:
    if len(CALLOUTS) != 6 or len(set(CALLOUTS)) != 6:
        raise SystemExit("Expected six unique callouts")
    if any(not 1 <= len(value) <= 25 for value in CALLOUTS):
        raise SystemExit("A callout exceeds Google's 25-character limit")
    if len(SITELINKS) != 6 or len({item.signature() for item in SITELINKS}) != 6:
        raise SystemExit("Expected six unique sitelinks")
    for item in SITELINKS:
        if not 1 <= len(item.text) <= 25:
            raise SystemExit(f"Invalid sitelink text: {item.text!r}")
        if any(not 1 <= len(value) <= 35 for value in (item.description1, item.description2)):
            raise SystemExit(f"Invalid sitelink description: {item.text!r}")
        parsed = urlparse(item.url)
        if parsed.scheme != "https" or parsed.hostname != "silkresource.com":
            raise SystemExit(f"Unexpected sitelink destination: {item.url!r}")
    if len(SNIPPETS) != 2 or len({item.signature() for item in SNIPPETS}) != 2:
        raise SystemExit("Expected two unique structured snippets")
    for item in SNIPPETS:
        if len(item.values) < 3 or len(set(item.values)) != len(item.values):
            raise SystemExit(f"Invalid structured snippet values: {item.header!r}")
        if any(not 1 <= len(value) <= 25 for value in item.values):
            raise SystemExit(f"Structured snippet value is too long: {item.header!r}")


def query_state(client: GoogleAdsClient, customer_id: str) -> CampaignState:
    rows = list(
        client.get_service("GoogleAdsService").search(
            customer_id=customer_id,
            query=f"""
                SELECT campaign.id, campaign.name, campaign.status,
                  campaign.advertising_channel_type,
                  campaign_budget.resource_name, campaign_budget.id,
                  campaign_budget.amount_micros,
                  campaign_budget.explicitly_shared
                FROM campaign
                WHERE campaign.id = {CAMPAIGN_ID}
            """,
        )
    )
    if len(rows) != 1:
        raise SystemExit(f"Campaign identity guard failed: found {len(rows)} rows")
    row = rows[0]
    campaign = row.campaign
    if campaign.name != CAMPAIGN_NAME:
        raise SystemExit(f"Campaign name guard failed: {campaign.name!r}")
    state = CampaignState(
        status=campaign.status.name,
        channel=campaign.advertising_channel_type.name,
        budget_resource_name=row.campaign_budget.resource_name,
        budget_id=row.campaign_budget.id,
        budget=row.campaign_budget.amount_micros / 1_000_000,
        budget_shared=row.campaign_budget.explicitly_shared,
    )
    if state.status != "PAUSED" or state.channel != "SEARCH":
        raise SystemExit(f"Campaign guard failed: {state.status}/{state.channel}")
    if state.budget_shared:
        raise SystemExit("Campaign budget is shared; refusing to update it")
    return state


def query_campaign_assets(
    client: GoogleAdsClient, customer_id: str, field_type: str
) -> list[dict]:
    select = {
        "SITELINK": "asset.final_urls, asset.sitelink_asset.link_text, asset.sitelink_asset.description1, asset.sitelink_asset.description2",
        "CALLOUT": "asset.callout_asset.callout_text",
        "STRUCTURED_SNIPPET": "asset.structured_snippet_asset.header, asset.structured_snippet_asset.values",
    }[field_type]
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT campaign.id, campaign_asset.status, asset.id, {select}
            FROM campaign_asset
            WHERE campaign.id = {CAMPAIGN_ID}
              AND campaign_asset.field_type = '{field_type}'
              AND campaign_asset.status != 'REMOVED'
            ORDER BY asset.id
        """,
    )
    result = []
    for row in rows:
        if field_type == "SITELINK":
            signature = (
                row.asset.sitelink_asset.link_text,
                row.asset.sitelink_asset.description1,
                row.asset.sitelink_asset.description2,
                list(row.asset.final_urls)[0] if row.asset.final_urls else "",
            )
        elif field_type == "CALLOUT":
            signature = row.asset.callout_asset.callout_text
        else:
            signature = (
                row.asset.structured_snippet_asset.header,
                tuple(row.asset.structured_snippet_asset.values),
            )
        result.append(
            {
                "asset_id": row.asset.id,
                "status": row.campaign_asset.status.name,
                "signature": signature,
            }
        )
    return result


def query_reusable(client: GoogleAdsClient, customer_id: str) -> dict[tuple[str, object], str]:
    service = client.get_service("GoogleAdsService")
    desired_sitelinks = {item.signature() for item in SITELINKS}
    desired_callouts = set(CALLOUTS)
    desired_snippets = {item.signature() for item in SNIPPETS}
    reusable: dict[tuple[str, object], str] = {}

    for row in service.search(
        customer_id=customer_id,
        query="""
            SELECT asset.resource_name, asset.final_urls,
              asset.sitelink_asset.link_text, asset.sitelink_asset.description1,
              asset.sitelink_asset.description2
            FROM asset WHERE asset.type = 'SITELINK'
        """,
    ):
        signature = (
            row.asset.sitelink_asset.link_text,
            row.asset.sitelink_asset.description1,
            row.asset.sitelink_asset.description2,
            list(row.asset.final_urls)[0] if row.asset.final_urls else "",
        )
        if signature in desired_sitelinks:
            reusable.setdefault(("SITELINK", signature), row.asset.resource_name)

    for row in service.search(
        customer_id=customer_id,
        query="""
            SELECT asset.resource_name, asset.callout_asset.callout_text
            FROM asset WHERE asset.type = 'CALLOUT'
        """,
    ):
        signature = row.asset.callout_asset.callout_text
        if signature in desired_callouts:
            reusable.setdefault(("CALLOUT", signature), row.asset.resource_name)

    for row in service.search(
        customer_id=customer_id,
        query="""
            SELECT asset.resource_name, asset.structured_snippet_asset.header,
              asset.structured_snippet_asset.values
            FROM asset WHERE asset.type = 'STRUCTURED_SNIPPET'
        """,
    ):
        signature = (
            row.asset.structured_snippet_asset.header,
            tuple(row.asset.structured_snippet_asset.values),
        )
        if signature in desired_snippets:
            reusable.setdefault(("STRUCTURED_SNIPPET", signature), row.asset.resource_name)
    return reusable


def wrap(client: GoogleAdsClient, field: str, operation: object):
    item = client.get_type("MutateOperation")
    setattr(item, field, operation)
    return item


def build_operations(
    client: GoogleAdsClient,
    customer_id: str,
    state: CampaignState,
    reusable: dict[tuple[str, object], str],
) -> list:
    asset_service = client.get_service("AssetService")
    campaign_service = client.get_service("CampaignService")
    creates = []
    links = []
    next_temp = -1

    def resource_for(field_type: str, signature: object, configure) -> str:
        nonlocal next_temp
        key = (field_type, signature)
        existing = reusable.get(key)
        if existing:
            return existing
        resource_name = asset_service.asset_path(customer_id, str(next_temp))
        next_temp -= 1
        operation = client.get_type("AssetOperation")
        operation.create.resource_name = resource_name
        configure(operation.create)
        creates.append(wrap(client, "asset_operation", operation))
        return resource_name

    def add_link(resource_name: str, field_type) -> None:
        operation = client.get_type("CampaignAssetOperation")
        operation.create.campaign = campaign_service.campaign_path(
            customer_id, str(CAMPAIGN_ID)
        )
        operation.create.asset = resource_name
        operation.create.field_type = field_type
        operation.create.status = client.enums.AssetLinkStatusEnum.ENABLED
        links.append(wrap(client, "campaign_asset_operation", operation))

    for item in SITELINKS:
        def configure(asset, item=item):
            asset.final_urls.append(item.url)
            asset.sitelink_asset.link_text = item.text
            asset.sitelink_asset.description1 = item.description1
            asset.sitelink_asset.description2 = item.description2

        resource = resource_for("SITELINK", item.signature(), configure)
        add_link(resource, client.enums.AssetFieldTypeEnum.SITELINK)

    for text in CALLOUTS:
        resource = resource_for(
            "CALLOUT",
            text,
            lambda asset, text=text: setattr(asset.callout_asset, "callout_text", text),
        )
        add_link(resource, client.enums.AssetFieldTypeEnum.CALLOUT)

    for item in SNIPPETS:
        def configure(asset, item=item):
            asset.structured_snippet_asset.header = item.header
            asset.structured_snippet_asset.values.extend(item.values)

        resource = resource_for("STRUCTURED_SNIPPET", item.signature(), configure)
        add_link(resource, client.enums.AssetFieldTypeEnum.STRUCTURED_SNIPPET)

    operations = creates + links
    if not math.isclose(state.budget, DAILY_BUDGET, abs_tol=1e-9):
        budget_operation = client.get_type("CampaignBudgetOperation")
        budget_operation.update.resource_name = state.budget_resource_name
        budget_operation.update.amount_micros = round(DAILY_BUDGET * 1_000_000)
        budget_operation.update_mask.paths.append("amount_micros")
        operations.append(wrap(client, "campaign_budget_operation", budget_operation))
    return operations


def desired_signatures(field_type: str) -> set:
    if field_type == "SITELINK":
        return {item.signature() for item in SITELINKS}
    if field_type == "CALLOUT":
        return set(CALLOUTS)
    return {item.signature() for item in SNIPPETS}


def verify_assets(client: GoogleAdsClient, customer_id: str) -> None:
    for field_type in ("SITELINK", "CALLOUT", "STRUCTURED_SNIPPET"):
        rows = query_campaign_assets(client, customer_id, field_type)
        enabled = {row["signature"] for row in rows if row["status"] == "ENABLED"}
        desired = desired_signatures(field_type)
        if enabled != desired or len(rows) != len(desired):
            raise SystemExit(f"{field_type} verification failed: {rows!r}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-campaign-id", type=int)
    parser.add_argument("--confirm-sitelink-count", type=int)
    parser.add_argument("--confirm-callout-count", type=int)
    parser.add_argument("--confirm-snippet-count", type=int)
    parser.add_argument("--confirm-daily-budget", type=float)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    validate_proposal()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(f"Operating account guard failed: {config['customer_id']}")
    client = make_client(config)
    try:
        before = query_state(client, config["customer_id"])
        print("Scalamandre Search deployment plan")
        print(f"- campaign: {CAMPAIGN_ID} {CAMPAIGN_NAME} [{before.status}/{before.channel}]")
        print(f"- daily budget: ${before.budget:.2f} -> ${DAILY_BUDGET:.2f}")
        print(f"- assets: {len(SITELINKS)} sitelinks, {len(CALLOUTS)} callouts, {len(SNIPPETS)} snippets")

        existing = {
            field_type: query_campaign_assets(client, config["customer_id"], field_type)
            for field_type in ("SITELINK", "CALLOUT", "STRUCTURED_SNIPPET")
        }
        if any(existing.values()):
            verify_assets(client, config["customer_id"])
            if not math.isclose(before.budget, DAILY_BUDGET, abs_tol=1e-9):
                raise SystemExit("Assets already exist but budget differs; refusing partial deployment")
            print("Approved assets and budget already verify; no changes required.")
            return

        reusable = query_reusable(client, config["customer_id"])
        operations = build_operations(client, config["customer_id"], before, reusable)
        request = client.get_type("MutateGoogleAdsRequest")
        request.customer_id = config["customer_id"]
        request.mutate_operations.extend(operations)
        request.validate_only = True
        service = client.get_service("GoogleAdsService")
        service.mutate(request=request)
        print(f"Google Ads validate-only succeeded; reusing {len(reusable)} assets.")
        if not args.apply:
            print("Dry run: no live changes made.")
            return

        expected = (
            args.confirm_customer_id == CUSTOMER_ID
            and args.confirm_campaign_id == CAMPAIGN_ID
            and args.confirm_sitelink_count == len(SITELINKS)
            and args.confirm_callout_count == len(CALLOUTS)
            and args.confirm_snippet_count == len(SNIPPETS)
            and args.confirm_daily_budget is not None
            and math.isclose(args.confirm_daily_budget, DAILY_BUDGET, abs_tol=1e-9)
        )
        if not expected:
            raise SystemExit("Apply confirmation failed")

        response = service.mutate(
            customer_id=config["customer_id"], mutate_operations=operations
        )
        print(f"Applied {len(response.mutate_operation_responses)} operations.")
        after = query_state(client, config["customer_id"])
        verify_assets(client, config["customer_id"])
        if not math.isclose(after.budget, DAILY_BUDGET, abs_tol=1e-9):
            raise SystemExit(f"Budget verification failed: ${after.budget:.2f}")
        print(f"Verified campaign remains {after.status}; daily budget is ${after.budget:.2f}.")
        print("Verified 6 sitelinks, 6 callouts, and 2 structured snippets.")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
