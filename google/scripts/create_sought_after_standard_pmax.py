#!/usr/bin/env python3
"""Plan or create the paused Sought After Standard Performance Max campaign."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

from google.ads.googleads.client import GoogleAdsClient
from google_ads_auth import load_ads_client
from google.ads.googleads.errors import GoogleAdsException
from google.api_core import protobuf_helpers


DEFAULT_CONFIG = Path("~/.config/sr-ads/google_ads.json").expanduser()
CUSTOMER_ID = "5626118344"
MAX_2_CAMPAIGN_ID = 20647427212
MAX_2_CAMPAIGN_NAME = "Performance Max-2"
MAX_2_EXPECTED_BUDGET_ID = 13023160697
MAX_2_EXPECTED_BUDGET = 265.0
MAX_2_DESIRED_BUDGET = 225.0
NEW_CAMPAIGN_NAME = "Performance Max - Sought After Standard"
NEW_BUDGET_NAME = "Performance Max - Sought After Standard"
NEW_ASSET_GROUP_NAME = "Sought After Standard"
NEW_BUDGET = 40.0
TARGET_ROAS = 0.8
MERCHANT_ID = 524184721
FINAL_URL = "https://silkresource.com/"
LABEL_0_VALUE = "sought_after_standard"
LABEL_1_EXCLUDE_VALUE = "exclude"
ENGLISH_LANGUAGE_CONSTANT = "languageConstants/1000"
UNITED_STATES_GEO_CONSTANT = "geoTargetConstants/2840"

BUDGET_TEMP_ID = -1
CAMPAIGN_TEMP_ID = -2
ASSET_GROUP_TEMP_ID = -3


@dataclass(frozen=True)
class ExistingState:
    campaign_id: int
    name: str
    status: str
    channel: str
    strategy: str
    target_roas: float
    budget_id: int
    budget: float
    budget_shared: bool
    merchant_id: int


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


def query_state(
    client: GoogleAdsClient, customer_id: str, *, campaign_name: str
) -> tuple[ExistingState, list[ExistingState]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query="""
            SELECT campaign.id, campaign.name, campaign.status,
              campaign.advertising_channel_type,
              campaign.bidding_strategy_type,
              campaign.maximize_conversion_value.target_roas,
              campaign.shopping_setting.merchant_id,
              campaign_budget.id, campaign_budget.amount_micros,
              campaign_budget.explicitly_shared
            FROM campaign
            WHERE campaign.status != 'REMOVED'
            ORDER BY campaign.id
        """,
    )
    states = [
        ExistingState(
            campaign_id=row.campaign.id,
            name=row.campaign.name,
            status=row.campaign.status.name,
            channel=row.campaign.advertising_channel_type.name,
            strategy=row.campaign.bidding_strategy_type.name,
            target_roas=row.campaign.maximize_conversion_value.target_roas,
            budget_id=row.campaign_budget.id,
            budget=row.campaign_budget.amount_micros / 1_000_000,
            budget_shared=row.campaign_budget.explicitly_shared,
            merchant_id=row.campaign.shopping_setting.merchant_id,
        )
        for row in rows
    ]
    max_2 = [state for state in states if state.campaign_id == MAX_2_CAMPAIGN_ID]
    if len(max_2) != 1:
        raise SystemExit("Max-2 campaign identity guard failed")
    new_campaigns = [state for state in states if state.name == campaign_name]
    return max_2[0], new_campaigns


def validate_max_2(state: ExistingState, *, expected_budget: float) -> None:
    if state.name != MAX_2_CAMPAIGN_NAME:
        raise SystemExit(
            f"Max-2 name changed: found {state.name!r}, expected {MAX_2_CAMPAIGN_NAME!r}"
        )
    if state.status != "ENABLED" or state.channel != "PERFORMANCE_MAX":
        raise SystemExit(
            f"Max-2 guard failed: status={state.status}, channel={state.channel}"
        )
    if state.budget_id != MAX_2_EXPECTED_BUDGET_ID or state.budget_shared:
        raise SystemExit(
            "Max-2 budget identity changed or the budget is now shared; refusing to proceed"
        )
    if not math.isclose(state.budget, expected_budget, abs_tol=1e-9):
        raise SystemExit(
            f"Max-2 budget is ${state.budget:.2f}, not the guarded "
            f"${expected_budget:.2f}"
        )


def validate_created_campaign(state: ExistingState) -> None:
    if (
        state.status != "PAUSED"
        or state.channel != "PERFORMANCE_MAX"
        or state.strategy != "MAXIMIZE_CONVERSION_VALUE"
        or not math.isclose(state.target_roas, TARGET_ROAS, abs_tol=1e-9)
        or not math.isclose(state.budget, NEW_BUDGET, abs_tol=1e-9)
        or state.budget_shared
        or state.merchant_id != MERCHANT_ID
    ):
        raise SystemExit(f"New campaign verification failed: {state}")


def wrap_operation(client: GoogleAdsClient, field: str, operation: object):
    wrapped = client.get_type("MutateOperation")
    setattr(wrapped, field, operation)
    return wrapped


def listing_filter_operation(
    client: GoogleAdsClient,
    customer_id: str,
    *,
    filter_id: int,
    node_type: str,
    parent_id: int | None = None,
    label_index: int | None = None,
    label_value: str | None = None,
):
    service = client.get_service("AssetGroupListingGroupFilterService")
    asset_group_service = client.get_service("AssetGroupService")
    operation = client.get_type("AssetGroupListingGroupFilterOperation")
    node = operation.create
    node.resource_name = service.asset_group_listing_group_filter_path(
        customer_id, str(ASSET_GROUP_TEMP_ID), str(filter_id)
    )
    node.asset_group = asset_group_service.asset_group_path(
        customer_id, str(ASSET_GROUP_TEMP_ID)
    )
    node.type_ = getattr(client.enums.ListingGroupFilterTypeEnum, node_type)
    node.listing_source = client.enums.ListingGroupFilterListingSourceEnum.SHOPPING
    if parent_id is not None:
        node.parent_listing_group_filter = (
            service.asset_group_listing_group_filter_path(
                customer_id, str(ASSET_GROUP_TEMP_ID), str(parent_id)
            )
        )
    if label_index is not None:
        node.case_value.product_custom_attribute.index = getattr(
            client.enums.ListingGroupFilterCustomAttributeIndexEnum,
            f"INDEX{label_index}",
        )
        if label_value is not None:
            node.case_value.product_custom_attribute.value = label_value
    return wrap_operation(
        client, "asset_group_listing_group_filter_operation", operation
    )


def build_create_operations(
    client: GoogleAdsClient, customer_id: str, max_2: ExistingState
) -> list[object]:
    operations: list[object] = []
    budget_service = client.get_service("CampaignBudgetService")
    campaign_service = client.get_service("CampaignService")
    asset_group_service = client.get_service("AssetGroupService")

    budget_operation = client.get_type("CampaignBudgetOperation")
    budget = budget_operation.create
    budget.resource_name = budget_service.campaign_budget_path(
        customer_id, str(BUDGET_TEMP_ID)
    )
    budget.name = NEW_BUDGET_NAME
    budget.amount_micros = int(NEW_BUDGET * 1_000_000)
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.explicitly_shared = False
    operations.append(
        wrap_operation(client, "campaign_budget_operation", budget_operation)
    )

    campaign_operation = client.get_type("CampaignOperation")
    campaign = campaign_operation.create
    campaign.resource_name = campaign_service.campaign_path(
        customer_id, str(CAMPAIGN_TEMP_ID)
    )
    campaign.name = NEW_CAMPAIGN_NAME
    campaign.status = client.enums.CampaignStatusEnum.PAUSED
    campaign.advertising_channel_type = (
        client.enums.AdvertisingChannelTypeEnum.PERFORMANCE_MAX
    )
    campaign.campaign_budget = budget.resource_name
    campaign.maximize_conversion_value.target_roas = TARGET_ROAS
    campaign.shopping_setting.merchant_id = MERCHANT_ID
    campaign.shopping_setting.enable_local = True
    campaign.contains_eu_political_advertising = (
        client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    )
    operations.append(wrap_operation(client, "campaign_operation", campaign_operation))

    asset_group_operation = client.get_type("AssetGroupOperation")
    asset_group = asset_group_operation.create
    asset_group.resource_name = asset_group_service.asset_group_path(
        customer_id, str(ASSET_GROUP_TEMP_ID)
    )
    asset_group.name = NEW_ASSET_GROUP_NAME
    asset_group.campaign = campaign.resource_name
    asset_group.final_urls.append(FINAL_URL)
    asset_group.status = client.enums.AssetGroupStatusEnum.PAUSED
    operations.append(
        wrap_operation(client, "asset_group_operation", asset_group_operation)
    )

    # Root -> custom_label_0. Only sought_after_standard continues to label 1.
    operations.extend(
        [
            listing_filter_operation(
                client,
                customer_id,
                filter_id=-10,
                node_type="SUBDIVISION",
            ),
            listing_filter_operation(
                client,
                customer_id,
                filter_id=-11,
                node_type="SUBDIVISION",
                parent_id=-10,
                label_index=0,
                label_value=LABEL_0_VALUE,
            ),
            listing_filter_operation(
                client,
                customer_id,
                filter_id=-12,
                node_type="UNIT_EXCLUDED",
                parent_id=-10,
                label_index=0,
            ),
            # Within the desired label-0 branch, preserve the global ad exclusion.
            listing_filter_operation(
                client,
                customer_id,
                filter_id=-13,
                node_type="UNIT_EXCLUDED",
                parent_id=-11,
                label_index=1,
                label_value=LABEL_1_EXCLUDE_VALUE,
            ),
            listing_filter_operation(
                client,
                customer_id,
                filter_id=-14,
                node_type="UNIT_INCLUDED",
                parent_id=-11,
                label_index=1,
            ),
        ]
    )

    for criterion_type, field_name, resource_name in (
        ("language", "language_constant", ENGLISH_LANGUAGE_CONSTANT),
        ("location", "geo_target_constant", UNITED_STATES_GEO_CONSTANT),
    ):
        criterion_operation = client.get_type("CampaignCriterionOperation")
        criterion = criterion_operation.create
        criterion.campaign = campaign.resource_name
        setattr(getattr(criterion, criterion_type), field_name, resource_name)
        operations.append(
            wrap_operation(client, "campaign_criterion_operation", criterion_operation)
        )

    max_2_budget_operation = client.get_type("CampaignBudgetOperation")
    max_2_budget = max_2_budget_operation.update
    max_2_budget.resource_name = budget_service.campaign_budget_path(
        customer_id, str(max_2.budget_id)
    )
    max_2_budget.amount_micros = int(MAX_2_DESIRED_BUDGET * 1_000_000)
    max_2_budget_operation.update_mask.CopyFrom(
        protobuf_helpers.field_mask(None, max_2_budget._pb)
    )
    operations.append(
        wrap_operation(client, "campaign_budget_operation", max_2_budget_operation)
    )
    return operations


def verify_listing_tree(
    client: GoogleAdsClient, customer_id: str, campaign_id: int
) -> list[tuple[str, str, str, str]]:
    rows = client.get_service("GoogleAdsService").search(
        customer_id=customer_id,
        query=f"""
            SELECT asset_group_listing_group_filter.type,
              asset_group_listing_group_filter.parent_listing_group_filter,
              asset_group_listing_group_filter.case_value.product_custom_attribute.index,
              asset_group_listing_group_filter.case_value.product_custom_attribute.value
            FROM asset_group_listing_group_filter
            WHERE campaign.id = {campaign_id}
        """,
    )
    return [
        (
            row.asset_group_listing_group_filter.type_.name,
            row.asset_group_listing_group_filter.parent_listing_group_filter,
            row.asset_group_listing_group_filter.case_value.product_custom_attribute.index.name,
            row.asset_group_listing_group_filter.case_value.product_custom_attribute.value,
        )
        for row in rows
    ]


def print_plan(max_2: ExistingState, new_campaigns: list[ExistingState]) -> None:
    print("Sought After Standard Performance Max plan")
    print(
        f"- Max-2 budget: ${max_2.budget:.2f}/day -> "
        f"${MAX_2_DESIRED_BUDGET:.2f}/day"
    )
    print(f"- New campaign: {NEW_CAMPAIGN_NAME}")
    print(f"- New status: PAUSED")
    print(f"- New budget: ${NEW_BUDGET:.2f}/day")
    print(f"- Target ROAS: {TARGET_ROAS * 100:.0f}%")
    print(
        f"- Products: custom_label_0={LABEL_0_VALUE}; "
        f"custom_label_1={LABEL_1_EXCLUDE_VALUE} excluded"
    )
    print("- Geography/language: United States / English")
    print("- Asset group: PAUSED, feed-backed; creative assets and signals deferred")
    if new_campaigns:
        print(f"- Existing campaign(s) with this name: {len(new_campaigns)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-customer-id")
    parser.add_argument("--confirm-max-2-campaign-id", type=int)
    parser.add_argument("--confirm-max-2-new-budget", type=float)
    parser.add_argument("--confirm-new-campaign-name")
    parser.add_argument("--confirm-new-campaign-budget", type=float)
    parser.add_argument("--confirm-target-roas-percent", type=float)
    return parser.parse_args()


def require_confirmations(args: argparse.Namespace, customer_id: str) -> None:
    expected = (
        (args.confirm_customer_id == customer_id, "--confirm-customer-id"),
        (
            args.confirm_max_2_campaign_id == MAX_2_CAMPAIGN_ID,
            "--confirm-max-2-campaign-id",
        ),
        (
            args.confirm_max_2_new_budget is not None
            and math.isclose(
                args.confirm_max_2_new_budget, MAX_2_DESIRED_BUDGET, abs_tol=1e-9
            ),
            "--confirm-max-2-new-budget",
        ),
        (
            args.confirm_new_campaign_name == NEW_CAMPAIGN_NAME,
            "--confirm-new-campaign-name",
        ),
        (
            args.confirm_new_campaign_budget is not None
            and math.isclose(args.confirm_new_campaign_budget, NEW_BUDGET, abs_tol=1e-9),
            "--confirm-new-campaign-budget",
        ),
        (
            args.confirm_target_roas_percent is not None
            and math.isclose(
                args.confirm_target_roas_percent, TARGET_ROAS * 100, abs_tol=1e-9
            ),
            "--confirm-target-roas-percent",
        ),
    )
    failed = [name for valid, name in expected if not valid]
    if failed:
        raise SystemExit(f"Apply confirmation failed: {', '.join(failed)}")


def main() -> None:
    args = parse_args()
    config = load_config(args.config.expanduser())
    if config["customer_id"] != CUSTOMER_ID:
        raise SystemExit(
            f"Operating account is {config['customer_id']}, not guarded account {CUSTOMER_ID}"
        )
    client = make_client(config)

    try:
        max_2, new_campaigns = query_state(
            client, config["customer_id"], campaign_name=NEW_CAMPAIGN_NAME
        )
        if new_campaigns:
            validate_max_2(max_2, expected_budget=MAX_2_DESIRED_BUDGET)
            if len(new_campaigns) != 1:
                raise SystemExit(
                    f"Expected one campaign named {NEW_CAMPAIGN_NAME!r}; "
                    f"found {len(new_campaigns)}"
                )
            created = new_campaigns[0]
            validate_created_campaign(created)
            tree = verify_listing_tree(
                client, config["customer_id"], created.campaign_id
            )
            if len(tree) != 5:
                raise SystemExit(
                    f"Listing tree verification failed: expected 5 nodes, "
                    f"found {len(tree)}"
                )
            print("Requested setup already exists and verifies correctly:")
            print(f"- Max-2 budget: ${max_2.budget:.2f}/day")
            print(
                f"- New campaign: {created.name} ({created.campaign_id}), "
                f"{created.status}, ${created.budget:.2f}/day, "
                f"target ROAS {created.target_roas * 100:.0f}%"
            )
            print(f"- Listing group nodes: {len(tree)}")
            return
        validate_max_2(max_2, expected_budget=MAX_2_EXPECTED_BUDGET)
        print_plan(max_2, new_campaigns)
        operations = build_create_operations(client, config["customer_id"], max_2)

        service = client.get_service("GoogleAdsService")
        validation_request = client.get_type("MutateGoogleAdsRequest")
        validation_request.customer_id = config["customer_id"]
        validation_request.mutate_operations.extend(operations)
        validation_request.validate_only = True
        service.mutate(request=validation_request)
        print(f"API validation passed for {len(operations)} operations.")
        if not args.apply:
            print("Dry run: no changes made.")
            return

        require_confirmations(args, config["customer_id"])
        response = service.mutate(
            customer_id=config["customer_id"], mutate_operations=operations
        )
        print(f"Applied {len(response.mutate_operation_responses)} operations.")

        verified_max_2, verified_new = query_state(
            client, config["customer_id"], campaign_name=NEW_CAMPAIGN_NAME
        )
        if not math.isclose(
            verified_max_2.budget, MAX_2_DESIRED_BUDGET, abs_tol=1e-9
        ):
            raise SystemExit(
                f"Verification failed: Max-2 budget is ${verified_max_2.budget:.2f}"
            )
        if len(verified_new) != 1:
            raise SystemExit("Verification failed: expected exactly one new campaign")
        created = verified_new[0]
        validate_created_campaign(created)
        tree = verify_listing_tree(client, config["customer_id"], created.campaign_id)
        if len(tree) != 5:
            raise SystemExit(
                f"Listing tree verification failed: expected 5 nodes, found {len(tree)}"
            )
        print("Verified live state:")
        print(f"- Max-2 budget: ${verified_max_2.budget:.2f}/day")
        print(
            f"- New campaign: {created.name} ({created.campaign_id}), "
            f"{created.status}, ${created.budget:.2f}/day, "
            f"target ROAS {created.target_roas * 100:.0f}%"
        )
        print(f"- Listing group nodes: {len(tree)}")
    except GoogleAdsException as exc:
        print(f"Google Ads API request failed: {exc.error.code().name}")
        for error in exc.failure.errors:
            print(f"- {error.message}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
