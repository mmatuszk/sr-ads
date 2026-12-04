"""Guarded Pinterest-only unpublishing of the attended, approved review cohort."""
import argparse
import hashlib
import json
import sys
import time
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.config import load_config
from sr_automation.shopify import ShopifyGraphQLClient
from sr_automation.review_feedback import ReviewFeedbackStore

RUNTIME=Path.home()/'sr-ads-runtime/reviews/pinterest-2026-12-03'
KEEP={'gid://shopify/Product/10412741755185','gid://shopify/Product/10582027764017'}
UNPUBLISH='''mutation UnpublishPinterest($id:ID!,$publicationId:ID!){publishableUnpublish(id:$id,input:[{publicationId:$publicationId}]){userErrors{field message}}}'''

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    evidence=json.loads((RUNTIME/'evidence.json').read_text());scope=evidence['scope_key']
    store=ReviewFeedbackStore(RUNTIME/'feedback.sqlite3');feedback={r['subject_id']:r for r in store.list(scope)}
    products={p['product_id']:p for p in evidence['products']}
    assert len(products)==17 and KEEP<=products.keys()
    remove=set(products)-KEEP
    assert len(remove)==15
    assert all(feedback.get(gid,{}).get('decision')=='remove' for gid in remove),'Remove decisions missing or changed'
    client=ShopifyGraphQLClient(load_config(ROOT/'sr-automation/config/automation.yaml').shopify)
    pubs=client.execute('query{publications(first:50){nodes{id name}pageInfo{hasNextPage}}}')['publications']
    assert not pubs['pageInfo']['hasNextPage']
    pinterest=[p for p in pubs['nodes'] if p['name']=='Pinterest'];assert len(pinterest)==1
    publication=pinterest[0]['id']
    fields=' '.join(f'p{i}:publishedOnPublication(publicationId:{json.dumps(p["id"])})' for i,p in enumerate(pubs['nodes']))
    pin_field='p'+str(pubs['nodes'].index(pinterest[0]))
    query='query($ids:[ID!]!){nodes(ids:$ids){...on Product{id title handle status '+fields+' legacyPinterest:metafield(namespace:"publishing",key:"pinterest"){value}}}}'
    def read():
        nodes=client.execute(query,{'ids':list(products)})['nodes']
        assert all(nodes),'Product missing'
        return {n['id']:n for n in nodes}
    before=read()
    for gid,p in products.items():
        assert before[gid]['handle']==p['url'].rsplit('/',1)[-1],f'Product URL drift: {gid}'
        legacy=(before[gid].get('legacyPinterest') or {}).get('value')
        assert gid not in remove or legacy!='true',f'Legacy publishing.pinterest=true would republish {gid}; resolve explicitly before applying'
    plan=dict(publication=pinterest[0],keep=sorted(KEEP),remove=sorted(remove),currently_published=sum(before[g][pin_field] for g in remove),before=before,
              evidence_hash=hashlib.sha256(json.dumps(evidence,sort_keys=True).encode()).hexdigest(),results=[])
    output=RUNTIME/('channel-unpublish-applied.json' if args.apply else 'channel-unpublish-dry-run.json')
    output.write_text(json.dumps(plan,indent=2))
    if not args.apply:
        print(json.dumps({k:plan[k] for k in ['publication','keep','remove','currently_published']},indent=2));return
    # User explicitly corrected these two review decisions in chat before authorizing apply.
    for gid in KEEP:
        old=feedback[gid]
        store.save(scope_key=scope,subject_type='product',subject_id=gid,decision='keep',note=old['note'],allowed_decisions={'none','keep','remove'},client_revision=max(time.time_ns()//1000,int(old['client_revision'])+1))
    for gid in sorted(remove):
        result={'product_id':gid,'title':before[gid]['title'],'previously_published':before[gid][pin_field]}
        try:
            if before[gid][pin_field]:
                response=client.execute(UNPUBLISH,{'id':gid,'publicationId':publication})['publishableUnpublish']
                if response['userErrors']:raise RuntimeError(str(response['userErrors']))
                result['status']='unpublished'
            else:result['status']='already_unpublished'
        except Exception as exc:result.update(status='failed',error=str(exc))
        plan['results'].append(result);output.write_text(json.dumps(plan,indent=2))
    after=read();plan['after']=after
    violations=[]
    for gid in products:
        if gid in remove and after[gid][pin_field]:violations.append(gid+' still published to Pinterest')
        for key in before[gid]:
            if key==pin_field and gid in remove:continue
            if before[gid][key]!=after[gid][key]:violations.append(gid+' unexpected change: '+key)
    plan.update(verified_at=datetime.now(timezone.utc).isoformat(),violations=violations,feedback=store.list(scope))
    output.write_text(json.dumps(plan,indent=2));output.chmod(0o600)
    print(json.dumps({'results':plan['results'],'violations':violations,'keep_published':{g:after[g][pin_field] for g in KEEP}},indent=2))
    if violations or any(r['status']=='failed' for r in plan['results']):raise SystemExit(1)

if __name__=='__main__':main()
