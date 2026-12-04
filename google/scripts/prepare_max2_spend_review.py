"""Prepare immutable, local-only Max-2 Keep/Remove evidence and product photos."""
import concurrent.futures
import hashlib
import json
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.config import load_config as load_automation_config
from sr_automation.shopify import ShopifyGraphQLClient
SHOPIFY_CONFIG=ROOT/'sr-automation/config/automation.yaml'
RUNTIME=Path.home()/'sr-ads-runtime/reviews/max2-2026-12-03'
SOURCE=ROOT/'sr-ads/outputs/max-2-product-review-2026-12-03/shopify-reconciliation-with-stock.json'
CATALOG='/home/marcin/shopify-bulk/snapshots/catalog-20261203T083349Z-4bd7ec52'

def main():
    RUNTIME.mkdir(parents=True,exist_ok=True,mode=0o700)
    evidence=RUNTIME/'evidence.json'
    if evidence.exists():
        report=json.loads(evidence.read_text())
    else:
        report=json.loads(SOURCE.read_text())
        ids=['gid://shopify/Product/'+p['product_id'] for p in report['products']]
        payload=dict(adapter=(ROOT/'sr-automation/src/sr_automation/shopify_bulk_backup.py').read_text(),ids=ids,path=CATALOG)
        code='''import sys,json,types,dataclasses
p=json.load(sys.stdin)
m=types.ModuleType('review_catalog_adapter');sys.modules[m.__name__]=m
exec(p['adapter'].replace('from .models import AppConfig','AppConfig = object'),m.__dict__)
s=m.validate_catalog_snapshot(m.Path(p['path']),expected_shop_domain='5zudxd-i1.myshopify.com')
ids=set(p['ids'])
rows=[dataclasses.asdict(r) for r in m.load_catalog_products(s.products_path) if r.id in ids]
print(json.dumps({'products':rows,'provenance':{k:str(v) for k,v in dataclasses.asdict(s).items()}}))
'''
        response=subprocess.run(['ssh','pine','python3 -c '+shlex.quote(code)],input=json.dumps(payload),text=True,capture_output=True,check=True)
        catalog=json.loads(response.stdout);by_id={p['id']:p for p in catalog['products']}
        assert len(by_id)==30
        client=ShopifyGraphQLClient(load_automation_config(SHOPIFY_CONFIG).shopify)
        live=client.execute('''query ReviewCurrent($ids:[ID!]!){nodes(ids:$ids){... on Product{
        id title handle status totalInventory variants(first:100){pageInfo{hasNextPage}nodes{id price inventoryQuantity inventoryPolicy inventoryItem{tracked}}}
        }}}''',{'ids':ids})['nodes']
        current={p['id']:p for p in live if p};observed=datetime.now(timezone.utc).isoformat()
        for rank,p in enumerate(report['products'],1):
            gid='gid://shopify/Product/'+p['product_id'];p['rank']=rank
            p['subject_id']=gid;p['catalog']=by_id[gid]
            p['at_analysis']={'title':p['title'],'stock':p['stock'],'observed_at':report['inventory_checked_at']}
            p['current']=current.get(gid);p['current_observed_at']=observed
            if p['current']:assert not p['current']['variants']['pageInfo']['hasNextPage']
            p['recommendation']='Review: confirmed recent purchase, but limited remaining stock' if p['review_plus_later_full'] else 'Review: earlier full-product demand' if p['earlier']['regular']['revenue'] else 'Review: samples only; no full-product purchase found' if p['ytd']['sample']['revenue'] else 'Priority review: no matched 2026 purchases'
        report.update(scope_key='max2-product-spend-20260904-20261202-v1',
            source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            catalog_provenance=catalog['provenance'],source_host='pine.silkresource.com',source_path=CATALOG,
            prepared_at=observed,campaign_id='20647427212',allowed_decisions=['none','keep','remove'])
        evidence.write_text(json.dumps(report,indent=2)+'\n');evidence.chmod(0o600)
    folder=RUNTIME/'photos';folder.mkdir(exist_ok=True,mode=0o700)
    def photo(p):
        target=folder/(p['product_id']+'.jpg')
        if target.exists():return
        images=p['catalog']['images']
        if not images:return
        url=images[0]['url'];assert url.startswith('https://cdn.shopify.com/')
        r=requests.get(url+('&' if '?' in url else '?')+'width=560&format=jpg',timeout=30);r.raise_for_status()
        assert r.headers.get('Content-Type','').startswith('image/')
        target.write_bytes(r.content);target.chmod(0o600)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(photo,report['products']))
    print(json.dumps(dict(evidence=str(evidence),products=len(report['products']),photos=len(list(folder.glob('*.jpg'))))))

if __name__=='__main__':main()
