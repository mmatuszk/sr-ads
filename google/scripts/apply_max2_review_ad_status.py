"""Apply only custom.ad_status for the nine approved Max-2 Remove products.

Read-only by default; --apply writes Shopify once with compare-digest guards.
--verify checks processed native GMC labels without forcing a sync or touching
Pine, campaigns, other metafields, or the 21 Keep products.
"""
import argparse
import dataclasses
import hashlib
import json
import sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.config import load_config as load_automation_config
from sr_automation.shopify import ShopifyGraphQLClient
from sr_automation.ad_exclusion_backfill import fetch_ad_control_states,SET_METAFIELDS_MUTATION
from sr_automation.gmc_ad_exclusion_backfill import MerchantApiClient,_merchant_offer_id

RUNTIME=Path.home()/'sr-ads-runtime/reviews/max2-2026-12-03'
SHOPIFY_CONFIG=ROOT/'sr-automation/config/automation.yaml'
APPROVED_REMOVE={'10618259210545','10412988465457','10413134479665','10413059506481','10412829344049','10413174948145','10413143130417','10413051773233','10412808077617'}
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def write(path,data):path.write_text(json.dumps(data,indent=2)+'\n');path.chmod(0o600)
def approved_cohort(evidence,feedback):
    if evidence.get('scope_key')!='max2-product-spend-20260904-20261202-v1':
        raise ValueError('Wrong review scope')
    products=evidence['products'];by_id={r['subject_id']:r for r in feedback}
    if len(products)!=30 or len({p['subject_id'] for p in products})!=30:
        raise ValueError('Expected 30 unique reviewed products')
    if any(p['subject_id']!='gid://shopify/Product/'+p['product_id'] for p in products):
        raise ValueError('Inconsistent product identity')
    if any(by_id.get(p['subject_id'],{}).get('decision') not in {'keep','remove'} for p in products):
        raise ValueError('All products must have an explicit Keep or Remove decision')
    removed=[p for p in products if by_id[p['subject_id']]['decision']=='remove']
    kept=[p for p in products if by_id[p['subject_id']]['decision']=='keep']
    if {p['product_id'] for p in removed}!=APPROVED_REMOVE or len(kept)!=21:
        raise ValueError('Selection differs from the approved nine Remove and 21 Keep products')
    return by_id,removed,kept
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    evidence=json.loads((RUNTIME/'evidence.json').read_text())
    from sr_automation.review_feedback import ReviewFeedbackStore
    feedback=ReviewFeedbackStore(RUNTIME/'feedback.sqlite3').list(evidence['scope_key'])
    by_id,removed,kept=approved_cohort(evidence,feedback)
    c=ShopifyGraphQLClient(load_automation_config(SHOPIFY_CONFIG).shopify)
    states=fetch_ad_control_states(c,[p['subject_id'] for p in evidence['products']])
    serialized=json.loads(json.dumps({gid:dataclasses.asdict(s) for gid,s in states.items()}))
    path=RUNTIME/'ad-status-apply.json'
    record=json.loads(path.read_text()) if path.exists() else dict(scope_key=evidence['scope_key'],evidence_sha256=digest(evidence),feedback_sha256=digest(feedback),feedback=feedback,before=serialized,remove_ids=[p['subject_id'] for p in removed],keep_ids=[p['subject_id'] for p in kept],authorized_field='custom.ad_status',desired_value='exclude')
    assert record['feedback_sha256']==digest(feedback),'Review changed since apply started'
    assert record['evidence_sha256']==digest(evidence),'Evidence changed since apply started'
    if args.apply:
        if record.get('mutation_completed_at'):
            print('Already applied; no repeated write')
        else:
            changes=[]
            for p in removed:
                s=states[p['subject_id']]
                if s.ad_status=='exclude':continue
                assert s.ad_status in {None,'','active'},'Unexpected current status'
                changes.append(dict(ownerId=p['subject_id'],namespace='custom',key='ad_status',type='single_line_text_field',value='exclude',compareDigest=s.ad_status_compare_digest))
            write(path,record)
            if changes:
                result=c.execute(SET_METAFIELDS_MUTATION,{'metafields':changes})['metafieldsSet']
                record['mutation_response']=result;write(path,record)
                assert not result['userErrors'],result['userErrors']
                assert len(result['metafields'])==len(changes)
                assert all(m['namespace']=='custom' and m['key']=='ad_status' and m['value']=='exclude' for m in result['metafields'])
            record['mutation_completed_at']=datetime.now(timezone.utc).isoformat();record['written_product_count']=len(changes);write(path,record)
            states=fetch_ad_control_states(c,[p['subject_id'] for p in evidence['products']])
            serialized=json.loads(json.dumps({gid:dataclasses.asdict(s) for gid,s in states.items()}))
    if args.apply or args.verify:
        assert record.get('mutation_completed_at'),'No recorded authorized apply'
        assert all(states[p['subject_id']].ad_status=='exclude' for p in removed)
        assert all(serialized[p['subject_id']]==record['before'][p['subject_id']] for p in kept),'Keep product ad-control state changed'
        assert all(states[p['subject_id']].ad_exclusion_reason==record['before'][p['subject_id']]['ad_exclusion_reason'] for p in removed),'Reason unexpectedly changed'
        record['shopify_after']=serialized
        merchant=MerchantApiClient();checks=[]
        for p in evidence['products']:
            assert len(p['stock']['variants'])==1
            variant=p['stock']['variants'][0]['id'].rsplit('/',1)[-1]
            offer=_merchant_offer_id('shopify_zz_'+p['product_id']+'_'+variant)
            m=merchant.get_processed_product(offer_id=offer);a=m.get('productAttributes',m.get('attributes',{}))
            desired='exclude' if p in removed else (record['before'][p['subject_id']]['ad_status'] or 'active')
            checks.append(dict(product_id=p['subject_id'],offer_id=offer,decision=by_id[p['subject_id']]['decision'],expected=desired,actual=a.get('customLabel1'),matched=a.get('customLabel1')==desired,last_update=m.get('productStatus',{}).get('lastUpdateDate')))
        sources=merchant.list_data_sources();primary=next(s for s in sources if s['name'].endswith('/10580915723'))
        native=primary['primaryProductDataSource']['defaultRule']=={'takeFromDataSources':[{'self':True}]}
        check=dict(checked_at=datetime.now(timezone.utc).isoformat(),native_primary_only=native,products=checks,matched=sum(r['matched'] for r in checks),complete=native and all(r['matched'] for r in checks))
        record.setdefault('gmc_checks',[]).append(check);write(path,record)
        print(json.dumps(dict(shopify_excluded=9,keep_unchanged=21,written=record['written_product_count'],gmc_matched=check['matched'],native_primary_only=native,pending=[r['product_id'] for r in checks if not r['matched']],complete=check['complete']),indent=2))
    else:
        print(json.dumps(dict(remove=[p['subject_id'] for p in removed],keep_count=len(kept),dry_run=True),indent=2))

if __name__=='__main__':main()
