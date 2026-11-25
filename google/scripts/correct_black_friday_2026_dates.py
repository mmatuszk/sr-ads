"""Shorten approved Black Friday assets to the corrected Shopify sale dates."""
import argparse
import json
from pathlib import Path
from deploy_scalamandre_search_assets import load_config, make_client, DEFAULT_CONFIG

CUSTOMER = '5626118344'
IDS = (442898669471, 443073669570)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--apply', action='store_true')
    p.add_argument('--confirm-customer-id')
    args = p.parse_args()
    if args.apply and args.confirm_customer_id != CUSTOMER:
        p.error('Exact account confirmation required')
    config = load_config(DEFAULT_CONFIG)
    assert config['customer_id'] == CUSTOMER
    c = make_client(config)
    service = c.get_service('GoogleAdsService')
    def assets():
        return list(service.search(customer_id=CUSTOMER, query='''
        SELECT asset.id,asset.name,asset.promotion_asset.start_date,
          asset.promotion_asset.end_date,asset.promotion_asset.redemption_end_date,
          asset.sitelink_asset.start_date,asset.sitelink_asset.end_date
        FROM asset WHERE asset.id IN (442898669471,443073669570)'''))
    def budgets():
        return {r.campaign.id:r.campaign_budget.amount_micros for r in
                service.search(customer_id=CUSTOMER,query='''SELECT campaign.id,
                campaign_budget.amount_micros FROM campaign
                WHERE campaign.id IN (20647427212,24338924341)''')}
    before = assets()
    assert len(before) == 2
    before_budgets = budgets()
    ops = []
    for row in before:
        asset = row.asset
        field = 'promotion_asset' if asset.id == IDS[0] else 'sitelink_asset'
        detail = getattr(asset, field)
        assert detail.start_date == '2026-11-27'
        assert detail.end_date == '2026-12-07', 'Unexpected dates; inspect before modifying'
        op = c.get_type('MutateOperation')
        update = op.asset_operation.update
        update.resource_name = asset.resource_name
        getattr(update,field).end_date = '2026-11-30'
        op.asset_operation.update_mask.paths.append(field+'.end_date')
        if field == 'promotion_asset':
            assert detail.redemption_end_date == '2026-12-07'
            update.promotion_asset.redemption_end_date = '2026-11-30'
            op.asset_operation.update_mask.paths.append('promotion_asset.redemption_end_date')
        ops.append(op)
    req = c.get_type('MutateGoogleAdsRequest')
    req.customer_id = CUSTOMER
    req.mutate_operations.extend(ops)
    req.validate_only = True
    service.mutate(request=req)
    print('Date-only correction validated.',flush=True)
    if not args.apply:
        return
    req.validate_only = False
    response = service.mutate(request=req)
    after = assets()
    for row in after:
        field = 'promotion_asset' if row.asset.id == IDS[0] else 'sitelink_asset'
        assert getattr(row.asset,field).end_date == '2026-11-30'
        if field == 'promotion_asset':
            assert row.asset.promotion_asset.redemption_end_date == '2026-11-30'
    assert budgets() == before_budgets
    report = {'before':[type(r).to_dict(r) for r in before],
              'response':type(response).to_dict(response),
              'after':[type(r).to_dict(r) for r in after],
              'budgets_unchanged':before_budgets}
    Path('google/data/black-friday-2026/date-correction.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Verified both assets now end November 30; budgets unchanged.')


if __name__ == '__main__':
    main()
