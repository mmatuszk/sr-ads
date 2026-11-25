#!/usr/bin/env python3
"""Validate, then optionally attach dated Black Friday assets; never edit budgets."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from deploy_scalamandre_search_assets import load_config, make_client, DEFAULT_CONFIG

CUSTOMER = '5626118344'
EXPECTED = {20647427212: ('Performance Max-2', 'PERFORMANCE_MAX'),
            24338924341: ('Scalamandre Search', 'SEARCH')}
URL = 'https://silkresource.com/collections/sale'
START, END = '2026-11-27', '2026-12-07'
NAMES = ['SR Black Friday 2026 Promotion', 'SR Black Friday 2026 Sitelink']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--confirm-customer-id')
    args = parser.parse_args()
    config = load_config(DEFAULT_CONFIG)
    assert config['customer_id'] == CUSTOMER
    if args.apply and args.confirm_customer_id != CUSTOMER:
        parser.error('Apply requires exact --confirm-customer-id')
    client = make_client(config)
    service = client.get_service('GoogleAdsService')

    def campaigns():
        return {r.campaign.id: {'name': r.campaign.name,
                 'channel': r.campaign.advertising_channel_type.name,
                 'budget_resource': r.campaign_budget.resource_name,
                 'budget_micros': r.campaign_budget.amount_micros}
                for r in service.search(customer_id=CUSTOMER, query='''
                SELECT campaign.id,campaign.name,campaign.status,
                  campaign.advertising_channel_type,campaign_budget.resource_name,
                  campaign_budget.amount_micros FROM campaign
                WHERE campaign.status='ENABLED' ''')}

    before = campaigns()
    assert set(before) == set(EXPECTED), 'Active campaign set changed; review scope'
    assert all((before[i]['name'], before[i]['channel']) == EXPECTED[i] for i in EXPECTED)
    customer = list(service.search(customer_id=CUSTOMER,
        query='SELECT customer.time_zone FROM customer'))[0]
    assert customer.customer.time_zone == 'America/Los_Angeles'
    existing = list(service.search(customer_id=CUSTOMER, query='''
        SELECT asset.id,asset.name FROM asset
        WHERE asset.name IN ('SR Black Friday 2026 Promotion','SR Black Friday 2026 Sitelink')'''))
    assert not existing, 'Assets already exist; inspect rather than duplicate'
    ops = []
    for index, field in enumerate(['PROMOTION', 'SITELINK'], start=1):
        op = client.get_type('MutateOperation')
        asset = op.asset_operation.create
        asset.resource_name = f'customers/{CUSTOMER}/assets/-{index}'
        asset.name = NAMES[index - 1]
        asset.final_urls.append(URL)
        if field == 'PROMOTION':
            detail = asset.promotion_asset
            detail.promotion_target = 'Selected items'
            detail.percent_off = 100000
            detail.occasion = client.enums.PromotionExtensionOccasionEnum.BLACK_FRIDAY
            detail.language_code = 'en'
            detail.redemption_start_date, detail.redemption_end_date = START, END
            detail.terms_and_conditions_text = '10% off selected items. Sale prices displayed. No code required.'
        else:
            detail = asset.sitelink_asset
            detail.link_text = 'Black Friday Sale'
            detail.description1 = '10% off selected items'
            detail.description2 = 'Sale prices shown. No code needed.'
            assert len(detail.link_text) <= 25
            assert max(len(detail.description1), len(detail.description2)) <= 35
        detail.start_date, detail.end_date = START, END
        ops.append(op)
    for campaign_id in EXPECTED:
        for index, field in enumerate(['PROMOTION', 'SITELINK'], start=1):
            op = client.get_type('MutateOperation')
            link = op.campaign_asset_operation.create
            link.campaign = f'customers/{CUSTOMER}/campaigns/{campaign_id}'
            link.asset = f'customers/{CUSTOMER}/assets/-{index}'
            link.field_type = getattr(client.enums.AssetFieldTypeEnum, field)
            link.status = client.enums.AssetLinkStatusEnum.ENABLED
            ops.append(op)
    report = {'timestamp': datetime.now(timezone.utc).isoformat(),
              'customer_id': CUSTOMER, 'before': before, 'start': START, 'end': END,
              'url': URL, 'operations': [type(o).to_dict(o) for o in ops]}
    root = Path('google/data/black-friday-2026')
    root.mkdir(parents=True, exist_ok=True)
    (root / 'plan.json').write_text(json.dumps(report, indent=2) + '\n')
    request = client.get_type('MutateGoogleAdsRequest')
    request.customer_id = CUSTOMER
    request.mutate_operations.extend(ops)
    request.validate_only = True
    service.mutate(request=request)
    print('Validated two assets and four campaign associations; no budget operations.', flush=True)
    if not args.apply:
        return
    request.validate_only = False
    response = service.mutate(request=request)
    report['response'] = type(response).to_dict(response)
    report['after'] = campaigns()
    report['budgets_and_campaigns_unchanged'] = before == report['after']
    (root / 'applied.json').write_text(json.dumps(report, indent=2) + '\n')
    assert report['budgets_and_campaigns_unchanged']
    print(json.dumps(report['response'], indent=2))
    print('Verified campaign statuses, names, channels and budgets unchanged.')


if __name__ == '__main__':
    main()
