"""Add the approved-exclusion historical ROAS calculation to the local report."""
import json
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
RUNTIME=Path.home()/'sr-ads-runtime/reviews/pinterest-2026-12-03'
OUT=ROOT/'outputs/pinterest-product-review-2026-12-03'

def main():
    source=ROOT/'pinterest/investigations/2026-12-03-lifetime-roas'
    applied=json.loads((RUNTIME/'channel-unpublish-applied.json').read_text())
    evidence=json.loads((RUNTIME/'evidence.json').read_text())
    ids={p['product_id'] for p in applied['results'] if p['status'] in ['unpublished','already_unpublished']}
    removed=[p for p in evidence['products'] if p['product_id'] in ids]
    assert len(ids)==len(removed)==15 and not applied['violations']
    selected=[r for r in json.loads((source/'TIME_OF_CONVERSION.json').read_text()) if '2026-09-04'<=r['DATE']<='2026-12-02']
    assert len({r['DATE'] for r in selected})==90
    assert len({(r['CAMPAIGN_ID'],r['DATE']) for r in selected})==len(selected)
    money=lambda field:sum((Decimal(str(r.get(field) or 0)) for r in selected),Decimal(0))/1000000
    spend=money('SPEND_IN_MICRO_DOLLAR');value=money('TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR')
    removed_spend=sum((Decimal(str(p['spend'])) for p in removed),Decimal(0))
    removed_value=sum((Decimal(str(p['pinterest_value'])) for p in removed),Decimal(0))
    assert removed_spend==Decimal('3403.55') and removed_value==Decimal('667.87')
    rows=[]
    for name,s,v in [('Actual account totals',spend,value),('15 removed products',removed_spend,removed_value),('Historical totals without those 15',spend-removed_spend,value-removed_value)]:
        rows.append(dict(scenario=name,spend=float(s),value=float(v),roas=float(v/s),spendShare=float(s/spend),revenueShare=float(v/value)))
    result=dict(period='September 4–December 2, 2026 (90 UTC days)',rows=rows,
                relative_roas_increase=float((Decimal(str(rows[2]['roas']))/Decimal(str(rows[0]['roas']))-1)*100),
                definition='Pinterest-attributed checkout value / ad spend; TIME_OF_CONVERSION, 30-day click / 30-day view / 30-day engagement; account totals include all campaigns, product subtraction is catalog cohort only.',
                caveat='Historical subtraction only. Not measured post-removal performance, causal lift, profit or a forecast of reinvested budget. Shopify all-channel revenue is not used in this ROAS calculation.')
    (OUT/'exclusion-roas-comparison.json').write_text(json.dumps(result,indent=2))
    path=OUT/'html-report/src/data.json';snapshot=json.loads(path.read_text())
    snapshot['queries']['exclusionRoas']={'rows':rows,'source':{'name':'Historical Pinterest account ROAS excluding approved 15-product cohort','description':result['period'],'metricDefinitions':{
        'definition':result['definition'],'counterfactual':result['caveat'],
        'provenance':'Original 2026-12-03 lifetime campaign-day export filtered inclusively to 2026-09-04–2026-12-02; unique campaign-day keys and all 90 days checked. Fifteen product amounts from the verified Campaign Manager cohort, matched to successful publication audit subjects.',
        'formula':'Remaining spend = account spend − 3403.55; remaining attributed value = account value − 667.87; remaining ROAS = remaining value / remaining spend. Ratios use unrounded micro-dollar account amounts.',
        'precision':'Product inputs have displayed-cent precision. Account USD source totals: spend 15820.353596, value 51639.6. No incomplete PRODUCT_ITEM API metrics used.',
    }}}
    snapshot['buildStatus']='complete';path.write_text(json.dumps(snapshot,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
