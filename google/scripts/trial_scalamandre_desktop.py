#!/usr/bin/env python3
"""Guarded $30/day desktop-only Scalamandre Search trial; dry run by default."""

import argparse
import json

import launch_scalamandre_search as base

NEGATIVES = ("sample", "samples", "swatch", "swatches", "schumacher", "jf fabrics", "casamance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    config = base.load_config(base.DEFAULT_CONFIG)
    if config["customer_id"] != base.CUSTOMER_ID:
        raise SystemExit("Wrong operating account")
    client = base.make_client(config)
    service = client.get_service("GoogleAdsService")

    def query(sql):
        return list(service.search(customer_id=base.CUSTOMER_ID, query=sql))

    def campaign():
        row = base.query_campaign(client, base.CUSTOMER_ID)
        c = row.campaign
        if c.name != base.CAMPAIGN_NAME or c.advertising_channel_type.name != "SEARCH":
            raise RuntimeError("Campaign identity mismatch")
        if c.bidding_strategy_type.name != "MAXIMIZE_CONVERSIONS":
            raise RuntimeError("Unexpected bidding strategy")
        if row.campaign_budget.explicitly_shared:
            raise RuntimeError("Budget is shared")
        return row

    def criteria():
        return query(f"""SELECT campaign_criterion.resource_name,
            campaign_criterion.type, campaign_criterion.device.type,
            campaign_criterion.bid_modifier, campaign_criterion.negative,
            campaign_criterion.keyword.text, campaign_criterion.keyword.match_type
            FROM campaign_criterion WHERE campaign.id = {base.CAMPAIGN_ID}""")

    def keywords():
        return query(f"""SELECT ad_group_criterion.resource_name,
            ad_group_criterion.status, ad_group_criterion.negative,
            ad_group_criterion.keyword.text FROM ad_group_criterion
            WHERE campaign.id = {base.CAMPAIGN_ID}
              AND ad_group_criterion.type = 'KEYWORD'
              AND ad_group_criterion.status != 'REMOVED'""")

    before = campaign()
    if before.campaign.status.name != "PAUSED":
        raise RuntimeError("Trial configuration requires a paused campaign")
    if before.campaign_budget.amount_micros not in (50_000_000, 30_000_000):
        raise RuntimeError("Unexpected budget; refusing overwrite")
    base.guard_location(client, base.CUSTOMER_ID)
    base.guard_conversion_goals(client, base.CUSTOMER_ID)
    policy = base.guard_ad_group_and_ads(client, base.CUSTOMER_ID)
    networks = before.campaign.network_settings
    if not networks.target_google_search or any((
        networks.target_search_network, networks.target_content_network,
        networks.target_partner_search_network,
    )):
        raise RuntimeError("Expected Google Search-only targeting")

    rows = criteria()
    devices = {r.campaign_criterion.device.type_.name: r.campaign_criterion
               for r in rows if r.campaign_criterion.type_.name == "DEVICE"}
    if not {"DESKTOP", "MOBILE", "TABLET"} <= devices.keys():
        raise RuntimeError("Missing expected device criteria")
    if devices["DESKTOP"].bid_modifier == 0:
        # Unset optional bid modifiers read as zero too: only reject explicit zero.
        if "bid_modifier" in devices["DESKTOP"]:
            raise RuntimeError("Desktop is excluded")
    budget_users = query(f"""SELECT campaign.id FROM campaign
        WHERE campaign.campaign_budget = '{before.campaign_budget.resource_name}'
          AND campaign.status != 'REMOVED'""")
    if [r.campaign.id for r in budget_users] != [base.CAMPAIGN_ID]:
        raise RuntimeError("Budget is used by another campaign")
    existing = {r.campaign_criterion.keyword.text.lower()
                for r in rows if r.campaign_criterion.negative
                and r.campaign_criterion.type_.name == "KEYWORD"}
    sample_keywords = [r.ad_group_criterion for r in keywords()
        if not r.ad_group_criterion.negative
        and r.ad_group_criterion.keyword.text.lower() == "scalamandre fabric samples"]
    if len(sample_keywords) != 1:
        raise RuntimeError("Expected one fabric-samples keyword")

    operations = []
    op = client.get_type("MutateOperation")
    op.campaign_budget_operation.update.resource_name = before.campaign_budget.resource_name
    op.campaign_budget_operation.update.amount_micros = 30_000_000
    op.campaign_budget_operation.update_mask.paths.append("amount_micros")
    operations.append(op)
    for device in ("MOBILE", "TABLET"):
        op = client.get_type("MutateOperation")
        update = op.campaign_criterion_operation.update
        update.resource_name = devices[device].resource_name
        update.bid_modifier = 0.0
        op.campaign_criterion_operation.update_mask.paths.append("bid_modifier")
        operations.append(op)
    op = client.get_type("MutateOperation")
    op.ad_group_criterion_operation.update.resource_name = sample_keywords[0].resource_name
    op.ad_group_criterion_operation.update.status = client.enums.AdGroupCriterionStatusEnum.PAUSED
    op.ad_group_criterion_operation.update_mask.paths.append("status")
    operations.append(op)
    for text in NEGATIVES:
        if text in existing:
            continue
        op = client.get_type("MutateOperation")
        criterion = op.campaign_criterion_operation.create
        criterion.campaign = before.campaign.resource_name
        criterion.negative = True
        criterion.keyword.text = text
        criterion.keyword.match_type = (
            client.enums.KeywordMatchTypeEnum.PHRASE if " " in text
            else client.enums.KeywordMatchTypeEnum.BROAD
        )
        operations.append(op)

    print(f"Campaign {base.CAMPAIGN_ID}: $30/day, mobile/tablet -100%, sample keyword paused")
    print("Campaign negatives:", ", ".join(NEGATIVES))
    print("Ad policy:", policy)
    request = client.get_type("MutateGoogleAdsRequest")
    request.customer_id = base.CUSTOMER_ID
    request.mutate_operations.extend(operations)
    request.partial_failure = False
    request.validate_only = True
    service.mutate(request=request)
    print("Configuration validate-only passed")
    if not args.apply:
        print("Dry run; no changes made")
        return
    request.validate_only = False
    service.mutate(request=request)

    after = campaign()
    if after.campaign.status.name != "PAUSED" or after.campaign_budget.amount_micros != 30_000_000:
        raise RuntimeError("Configuration verification failed; not launching")
    fresh = criteria()
    for device in ("MOBILE", "TABLET"):
        matches = [r.campaign_criterion for r in fresh
            if r.campaign_criterion.type_.name == "DEVICE"
            and r.campaign_criterion.device.type_.name == device]
        if len(matches) != 1 or matches[0].bid_modifier != 0:
            raise RuntimeError("Device exclusion verification failed; not launching")
    negatives = {r.campaign_criterion.keyword.text.lower() for r in fresh
                 if r.campaign_criterion.negative and r.campaign_criterion.type_.name == "KEYWORD"}
    if not set(NEGATIVES) <= negatives:
        raise RuntimeError("Negative verification failed; not launching")
    if any(r.ad_group_criterion.status.name != "PAUSED" for r in keywords()
           if r.ad_group_criterion.resource_name == sample_keywords[0].resource_name):
        raise RuntimeError("Sample keyword pause verification failed")
    launch = base.build_operation(client, base.CUSTOMER_ID)
    campaigns = client.get_service("CampaignService")
    launch_request = client.get_type("MutateCampaignsRequest")
    launch_request.customer_id = base.CUSTOMER_ID
    launch_request.operations.append(launch)
    launch_request.validate_only = True
    campaigns.mutate_campaigns(request=launch_request)
    campaigns.mutate_campaigns(customer_id=base.CUSTOMER_ID, operations=[launch])
    final = campaign()
    if final.campaign.status.name != "ENABLED":
        raise RuntimeError("Launch verification failed")
    print(json.dumps({"campaign_id": base.CAMPAIGN_ID, "status": "ENABLED",
                      "daily_budget": final.campaign_budget.amount_micros / 1e6,
                      "mobile": "excluded", "tablet": "excluded",
                      "sample_keyword": "PAUSED", "negatives": list(NEGATIVES)}))


if __name__ == "__main__":
    main()
