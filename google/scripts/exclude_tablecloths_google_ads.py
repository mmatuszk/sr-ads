"""Exclude the approved tablecloth cohort through labels, never publication writes."""
import argparse
import json
import sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.config import load_config
from sr_automation.shopify import ShopifyGraphQLClient
from sr_automation.ad_exclusion_backfill import SET_METAFIELDS_MUTATION
from sr_automation.gmc_ad_exclusion_backfill import MerchantApiClient,MerchantApiNotFoundError

SOURCE=Path.home()/'sr-ads-runtime/changes/pinterest-tablecloths-2026-12-04/applied.json'
RUNTIME=Path.home()/'sr-ads-runtime/changes/google-tablecloths-2026-12-04'
def save(path,data):path.write_text(json.dumps(data,indent=2)+'\n');path.chmod(0o600)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');ap.add_argument('--verify',action='store_true');args=ap.parse_args()
    source=json.loads(SOURCE.read_text());ids=[p['id'] for p in source['before']]
    if len(ids)!=46 or len(set(ids))!=46:raise ValueError('Expected the same 46-product tablecloth cohort')
    client=ShopifyGraphQLClient(load_config(ROOT/'sr-automation/config/automation.yaml').shopify)
    pubs=client.execute('query{publications(first:50){nodes{id name}pageInfo{hasNextPage}}}')['publications']
    if pubs['pageInfo']['hasNextPage']:raise ValueError('Publication list truncated')
    google=[p for p in pubs['nodes'] if 'google' in p['name'].lower()]
    if len(google)!=1:raise ValueError('Ambiguous Google publication')
    google_alias='p'+str(pubs['nodes'].index(google[0]))
    publication_fields=' '.join(f'p{i}:publishedOnPublication(publicationId:{json.dumps(p["id"])})' for i,p in enumerate(pubs['nodes']))
    q='''query($ids:[ID!]!){nodes(ids:$ids){...on Product{
    id title handle status
    adStatus:metafield(namespace:"custom",key:"ad_status"){type value compareDigest}
    segment:metafield(namespace:"custom",key:"ad_segment"){value}
    cohorts:metafield(namespace:"custom",key:"ad_cohorts"){value}
    reason:metafield(namespace:"custom",key:"ad_exclusion_reason"){value}
    variants(first:100){nodes{id}pageInfo{hasNextPage}}
    '''+publication_fields+'}}}'
    def read():
        rows=client.execute(q,{'ids':ids})['nodes']
        if any(p is None for p in rows):raise ValueError('Missing approved product')
        if any(p['variants']['pageInfo']['hasNextPage'] for p in rows):raise ValueError('Truncated variants')
        return {p['id']:p for p in rows}
    current=read();RUNTIME.mkdir(parents=True,exist_ok=True,mode=0o700);path=RUNTIME/'apply.json'
    record=json.loads(path.read_text()) if path.exists() else dict(before=current,publication_aliases={f'p{i}':p for i,p in enumerate(pubs['nodes'])},google_alias=google_alias,authorized_field='custom.ad_status',desired_value='exclude',results=[])
    if set(record['before'])!=set(ids):raise ValueError('Cohort changed')
    if record['google_alias']!=google_alias:raise ValueError('Publication mapping changed')
    if args.apply:
        changes=[]
        for gid,p in current.items():
            status=p.get('adStatus') or {}
            if status.get('value')=='exclude':continue
            if status.get('value') not in {None,'','active'}:raise ValueError('Unexpected ad status')
            changes.append(dict(ownerId=gid,namespace='custom',key='ad_status',type='single_line_text_field',value='exclude',compareDigest=status.get('compareDigest')))
        save(path,record)
        for start in range(0,len(changes),25):
            batch=changes[start:start+25]
            response=client.execute(SET_METAFIELDS_MUTATION,{'metafields':batch})['metafieldsSet']
            record['results'].append(dict(at=datetime.now(timezone.utc).isoformat(),ids=[x['ownerId'] for x in batch],response=response));save(path,record)
            if response['userErrors'] or len(response['metafields'])!=len(batch):raise RuntimeError(str(response))
        record['applied_at']=datetime.now(timezone.utc).isoformat();save(path,record)
        current=read()
    if args.apply or args.verify:
        if not record.get('applied_at'):raise ValueError('No applied ledger')
        for gid,p in current.items():
            if (p.get('adStatus') or {}).get('value')!='exclude':raise ValueError('Shopify exclusion missing: '+gid)
            for key,value in record['before'][gid].items():
                if key!='adStatus' and p[key]!=value:raise ValueError('Unexpected change: '+gid+' '+key)
        record['shopify_after']=current
        merchant=MerchantApiClient();checks=[]
        for gid,p in current.items():
            if not p[google_alias]:continue
            for variant in p['variants']['nodes']:
                offer='shopify_ZZ_'+gid.rsplit('/',1)[-1]+'_'+variant['id'].rsplit('/',1)[-1]
                try:
                    product=merchant.get_processed_product(offer_id=offer)
                    a=product.get('productAttributes',product.get('attributes',{}))
                    checks.append(dict(product_id=gid,offer_id=offer,label=a.get('customLabel1'),matched=a.get('customLabel1')=='exclude',last_update=product.get('productStatus',{}).get('lastUpdateDate')))
                except MerchantApiNotFoundError:checks.append(dict(product_id=gid,offer_id=offer,matched=False,error='Processed offer not yet available'))
        check=dict(at=datetime.now(timezone.utc).isoformat(),checks=checks,complete=all(r['matched'] for r in checks))
        record.setdefault('gmc_checks',[]).append(check);save(path,record)
        print(json.dumps(dict(shopify_excluded=len(ids),google_channel_published=sum(p[google_alias] for p in current.values()),google_publication_unchanged=True,all_other_fields_unchanged=True,gmc_offers=len(checks),gmc_excluded=sum(r['matched'] for r in checks),pending=[r for r in checks if not r['matched']],complete=check['complete']),indent=2))
    else:print(json.dumps(dict(products=len(ids),currently_excluded=sum((p.get('adStatus') or {}).get('value')=='exclude' for p in current.values()),google_published=sum(p[google_alias] for p in current.values()),google_publication=google[0],dry_run=True),indent=2))

if __name__=='__main__':main()
