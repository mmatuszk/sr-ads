"""Read-only plan, or explicitly apply Pinterest-only tablecloth unpublishing."""
import argparse
import json
import re
import sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.config import load_config
from sr_automation.shopify import ShopifyGraphQLClient

RUNTIME=Path.home()/'sr-ads-runtime/changes/pinterest-tablecloths-2026-12-04'
SEARCH='product_type:Tablecloths OR title:tablecloth* OR title:"table cloth" OR title:"table-cloth"'
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    client=ShopifyGraphQLClient(load_config(ROOT/'sr-automation/config/automation.yaml').shopify)
    publications=client.execute('query{publications(first:50){nodes{id name}pageInfo{hasNextPage}}}')['publications']
    if publications['pageInfo']['hasNextPage']:raise RuntimeError('Publication list truncated')
    pubs=publications['nodes'];pinterest=[p for p in pubs if p['name']=='Pinterest']
    if len(pinterest)!=1:raise RuntimeError('Expected one Pinterest publication')
    pin=pinterest[0];pin_key='p'+str(pubs.index(pin))
    fields=' '.join(f'p{i}:publishedOnPublication(publicationId:{json.dumps(p["id"])})' for i,p in enumerate(pubs))
    data_fields='id title handle status productType srType:metafield(namespace:"custom",key:"product_type"){value} legacy:metafield(namespace:"publishing",key:"pinterest"){value} '+fields
    query='query($q:String!,$cursor:String){products(first:100,after:$cursor,query:$q){nodes{'+data_fields+'}pageInfo{hasNextPage endCursor}}}'
    cursor=None;products=[]
    while True:
        page=client.execute(query,{'q':SEARCH,'cursor':cursor})['products'];products.extend(page['nodes'])
        if not page['pageInfo']['hasNextPage']:break
        cursor=page['pageInfo']['endCursor']
    selected=[p for p in products if re.search(r'\btable[\s-]*cloths?\b',p['title'],re.I) or p['productType'].casefold()=='tablecloths' or (p.get('srType') or {}).get('value')=='tablecloths']
    rejected=[p for p in products if p not in selected]
    if rejected:raise RuntimeError('Search returned ambiguous non-tablecloth products: '+str([p['title'] for p in rejected]))
    if not selected:raise RuntimeError('No tablecloth products found')
    blocked=[p for p in selected if p[pin_key] and (p.get('legacy') or {}).get('value')=='true']
    RUNTIME.mkdir(parents=True,exist_ok=True,mode=0o700)
    plan=dict(created_at=datetime.now(timezone.utc).isoformat(),search=SEARCH,publication=pin,publication_aliases={f'p{i}':p for i,p in enumerate(pubs)},before=selected,legacy_blocks=blocked,results=[])
    path=RUNTIME/('applied.json' if args.apply else 'plan.json')
    def save():path.write_text(json.dumps(plan,indent=2)+'\n');path.chmod(0o600)
    save()
    if not args.apply:
        print(json.dumps(dict(found=len(selected),published=sum(p[pin_key] for p in selected),already_unpublished=sum(not p[pin_key] for p in selected),blocked=blocked,products=[dict(id=p['id'],title=p['title'],published=p[pin_key],productType=p['productType'],srType=p['srType']) for p in selected]),indent=2));return
    if blocked:raise RuntimeError('Legacy publishing.pinterest=true could republish products; requires explicit resolution')
    mutation='mutation($id:ID!,$publication:ID!){publishableUnpublish(id:$id,input:[{publicationId:$publication}]){userErrors{field message}}}'
    for p in selected:
        result=dict(product_id=p['id'],title=p['title'],status='already_unpublished')
        try:
            if p[pin_key]:
                response=client.execute(mutation,{'id':p['id'],'publication':pin['id']})['publishableUnpublish']
                if response['userErrors']:raise RuntimeError(str(response['userErrors']))
                result['status']='unpublished'
        except Exception as exc:result.update(status='failed',error=str(exc))
        plan['results'].append(result);save()
    after={}
    for start in range(0,len(selected),100):
        nodes=client.execute('query($ids:[ID!]!){nodes(ids:$ids){...on Product{'+data_fields+'}}}',{'ids':[p['id'] for p in selected[start:start+100]]})['nodes']
        if any(p is None for p in nodes):raise RuntimeError('Product missing during readback')
        after.update({p['id']:p for p in nodes})
    violations=[]
    for p in selected:
        a=after[p['id']]
        if a[pin_key]:violations.append(p['id']+' remains Pinterest-published')
        for key,value in p.items():
            if key==pin_key:continue
            if a[key]!=value:violations.append(p['id']+' unexpected change: '+key)
    plan.update(after=after,verified_at=datetime.now(timezone.utc).isoformat(),violations=violations);save()
    print(json.dumps(dict(found=len(selected),results=plan['results'],violations=violations),indent=2))
    if violations or any(r['status']=='failed' for r in plan['results']):raise SystemExit(1)

if __name__=='__main__':main()
