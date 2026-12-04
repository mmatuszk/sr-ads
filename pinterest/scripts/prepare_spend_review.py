"""Prepare immutable product-led Pinterest review evidence, without account writes."""
import dataclasses
import json
import subprocess
import concurrent.futures
import requests
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
RUNTIME=Path.home()/'sr-ads-runtime/reviews/pinterest-2026-12-03'
CATALOG='/home/marcin/shopify-bulk/snapshots/catalog-20261203T083349Z-4bd7ec52'

def cache_photos(report):
    folder=RUNTIME/'photos';folder.mkdir(exist_ok=True,mode=0o700)
    def fetch(p):
        target=folder/(p['product_id'].rsplit('/',1)[-1]+'.jpg')
        if target.exists():return
        image=p['catalog']['images'][0]['url']
        assert image.startswith('https://cdn.shopify.com/')
        response=requests.get(image+('&' if '?' in image else '?')+'width=440&format=jpg',timeout=30)
        response.raise_for_status();assert response.headers.get('Content-Type','').startswith('image/')
        target.write_bytes(response.content);target.chmod(0o600)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(fetch,report['products']))

def main():
    RUNTIME.mkdir(parents=True,exist_ok=True,mode=0o700)
    existing=RUNTIME/'evidence.json'
    if existing.exists():
        cache_photos(json.loads(existing.read_text()))
        print(existing);return
    report=json.loads((ROOT/'sr-ads/outputs/pinterest-product-review-2026-12-03/shopify-reconciliation.json').read_text())
    payload={'adapter':(ROOT/'sr-automation/src/sr_automation/shopify_bulk_backup.py').read_text(),
             'ids':[p['product_id'] for p in report['products']],'path':CATALOG}
    code='''import sys,json,types,dataclasses
p=json.load(sys.stdin)
m=types.ModuleType('review_catalog_adapter');sys.modules[m.__name__]=m
exec(p['adapter'].replace('from .models import AppConfig','AppConfig = object'),m.__dict__)
s=m.validate_catalog_snapshot(m.Path(p['path']),expected_shop_domain='5zudxd-i1.myshopify.com')
ids=set(p['ids']); rows=[dataclasses.asdict(r) for r in m.load_catalog_products(s.products_path) if r.id in ids]
provenance=dataclasses.asdict(s);provenance={k:str(v) for k,v in provenance.items()}
print(json.dumps({'products':rows,'provenance':provenance}))
'''
    result=subprocess.run(['ssh','pine','python3 -c '+__import__('shlex').quote(code)],input=json.dumps(payload),capture_output=True,text=True)
    if result.returncode: raise RuntimeError(result.stderr)
    catalog=json.loads(result.stdout)
    by_id={p['id']:p for p in catalog['products']}
    assert len(by_id)==17
    for p in report['products']:
        current=by_id[p['product_id']]
        p['catalog']={k:current[k] for k in ['title','status','total_inventory','images']}
        p['recommendation']='Keep' if p['rank'] in [16,18] else 'Review for removal'
        p['at_analysis']={'title':p['name'],'product_id':p['product_id']}
    report.update(scope_key='pinterest-catalog-spend-20260904-20261202-v1',catalog_provenance=catalog['provenance'],source_host='pine.silkresource.com',source_path=CATALOG)
    existing.write_text(json.dumps(report,indent=2));existing.chmod(0o600)
    cache_photos(report)
    print(existing)

if __name__=='__main__':main()
