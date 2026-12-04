"""Read-only Shopify backup reconciliation for the reviewed Pinterest cohort."""
import collections
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] if '--extract' not in sys.argv else Path('.')
OUT = ROOT / 'outputs/pinterest-product-review-2026-12-03'
PRIVATE = ROOT / '.local-sensitive-backup/pinterest-review-2026-12-03'
COMMERCE = '/home/marcin/shopify-bulk/snapshots/commerce-20261203T164636Z-8e8cb487'
CATALOG = '/home/marcin/shopify-bulk/snapshots/catalog-20261203T083349Z-4bd7ec52'

def records(path):
    with open(path) as stream:
        for line in stream:
            yield json.loads(line)

def extract():
    products, variants, metas = {}, {}, []
    for row in records(CATALOG+'/raw/catalog/products.jsonl'):
        kind = row.get('__typename')
        if kind == 'Product':
            products[row['id']] = {k:row.get(k) for k in ['id','title','handle','tags','status','totalInventory']}
        elif kind == 'ProductVariant':
            variants[row['id']] = {k:row.get(k) for k in ['id','sku','__parentId']}
        elif kind == 'Metafield' and row.get('namespace') == 'sample':
            metas.append(row)
    for row in metas:
        if row.get('key') == 'source_product' and row.get('__parentId') in products:
            products[row['__parentId']]['sample_source'] = row.get('value')
    orders, lines = {}, []
    for row in records(COMMERCE+'/raw/commerce/orders_core.jsonl'):
        if row.get('__typename') == 'Order':
            if str(row.get('processedAt') or '') < '2026-01-01': continue
            clean = {k:row.get(k) for k in ['id','name','processedAt','tags','test','cancelledAt','displayFinancialStatus','currentSubtotalPriceSet','currencyCode']}
            customer = (row.get('customer') or {}).get('id') or str(row.get('email') or '').strip().casefold()
            clean['customer_key'] = hashlib.sha256(customer.encode()).hexdigest() if customer else None
            orders[row['id']] = clean
        elif row.get('__typename') == 'LineItem' and row.get('__parentId') in orders:
            lines.append({k:row.get(k) for k in ['id','__parentId','title','sku','quantity','currentQuantity','product','variant','customAttributes','discountedTotalSet']})
    refunds = []
    # Supplements preserve nested refund line-item money and exact line references.
    for row in records(COMMERCE+'/raw/commerce/refunds_supplements.jsonl'):
        refunds.append(row)
    return dict(products=products,variants=variants,orders=orders,lines=lines,refunds=refunds,
                commerce_snapshot=json.load(open(COMMERCE+'/snapshot.json')),
                catalog_snapshot=json.load(open(CATALOG+'/snapshot.json')))

def norm(value):
    return ' '.join(str(value or '').strip().casefold().split())

def money(line):
    return Decimal(str(((line.get('discountedTotalSet') or {}).get('shopMoney') or {}).get('amount') or 0))

def run():
    PRIVATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    private=PRIVATE/'shopify-source-sanitized.json'
    old=OUT/'shopify-source-sanitized.json'
    if old.exists() and not private.exists(): old.rename(private)
    if not private.exists():
        result=subprocess.run(['ssh','pine','python3 - --extract'],input=Path(__file__).read_text(),text=True,capture_output=True)
        if result.returncode: raise RuntimeError(result.stderr)
        private.write_text(result.stdout)
    data=json.loads(private.read_text())
    private.chmod(0o600)
    # Retain only refund evidence, never payment or transaction details.
    data['refunds']=[{'id':r['id'],'refundLineItems':r['refundLineItems']} for r in data['refunds']]
    private.write_text(json.dumps(data))
    analyze(data)

def analyze(data):
    import re
    products, variants = data['products'], data['variants']
    cohort=json.loads((ROOT/'pinterest/investigations/2026-12-03-product-clicks/review-data.json').read_text())
    selected=[p for p in cohort['products'] if p['flag']!='Value covers ad cost']
    lookup=collections.defaultdict(set)
    for gid,p in products.items():
        for value in [gid,gid.rsplit('/',1)[-1],p['handle'],p['title']]: lookup[norm(value)].add(gid)
    for v in variants.values():
        if v.get('sku'): lookup[norm(v['sku'])].add(v['__parentId'])
    def unique(value):
        matches=lookup.get(norm(value),set())
        return next(iter(matches)) if len(matches)==1 else None
    selected_by_gid={}
    for p in selected:
        variant=variants['gid://shopify/ProductVariant/'+p['feed_ids'][0]]
        gid=variant['__parentId']
        assert products[gid]['handle']==p['url'].rsplit('/',1)[-1], p['name']
        selected_by_gid[gid]=p
    refund=collections.defaultdict(Decimal)
    refund_qty=collections.Counter()
    for r in data['refunds']:
        connection=r['refundLineItems']
        assert not connection.get('pageInfo',{}).get('hasNextPage'), 'Truncated refund'
        for line in connection['nodes']:
            lid=line['lineItem']['id']
            refund[lid]+=Decimal(line['subtotalSet']['shopMoney']['amount'])
            refund_qty[lid]+=line['quantity']
    order_lines=collections.defaultdict(list)
    for l in data['lines']: order_lines[l['__parentId']].append(l)
    events=[];quality=collections.Counter();unmapped=[]
    for oid,order in data['orders'].items():
        tags={norm(t) for t in order['tags']}
        if order.get('test') or 'test-order' in tags:
            quality['test_orders_excluded']+=1;continue
        if order.get('cancelledAt'):
            quality['cancelled_orders_excluded']+=1;continue
        if order['displayFinancialStatus'] not in {'PAID','PARTIALLY_PAID','PARTIALLY_REFUNDED','REFUNDED'}:
            quality['unpaid_orders_excluded']+=1;continue
        lines=order_lines[oid]
        total=sum((max(Decimal(0),money(l)-refund[l['id']]) for l in lines),Decimal(0))
        subtotal=Decimal(order['currentSubtotalPriceSet']['shopMoney']['amount'])
        assert order['currencyCode']=='USD'
        for l in lines:
            gid=(l.get('product') or {}).get('id')
            p=products.get(gid,{})
            sample=bool(p.get('sample_source') or 'sr_sample_product' in (p.get('tags') or []) or 'sample' in norm(l['sku']) or 'sample' in norm(l['title']) or 'sr_sample_only' in tags or 'product-samples-app' in tags)
            source=p.get('sample_source') or gid
            match='native_source_reference' if p.get('sample_source') else 'direct_product'
            if not source or norm(p.get('handle'))=='product-sample' or norm(p.get('title')) in {'sample','product sample'}:
                source=None
                for attr in l.get('customAttributes') or []:
                    value=str(attr.get('value') or '')
                    m=re.search(r'/products/([^/?#]+)',value)
                    candidate=unique(m[1] if m else value)
                    if candidate:
                        source=candidate;match='exact_sample_attribute';break
                if not source:
                    candidate=unique(l['sku']) or unique(l['title'])
                    if candidate: source=candidate;match='unique_exact_fallback'
            if sample and not source:
                unmapped.append({'order':order['name'],'title':l['title'],'sku':l['sku'],'attributes':l.get('customAttributes')});quality['unmapped_sample_lines']+=1
            if source not in selected_by_gid: continue
            net=max(Decimal(0),money(l)-refund[l['id']])
            allocated=net*subtotal/total if total else Decimal(0)
            qty=max(0,int(l['quantity'])-refund_qty[l['id']])
            if qty==0 and allocated==0: quality['cohort_fully_refunded_lines']+=1;continue
            events.append(dict(product_id=source,order_id=oid,order_name=order['name'],date=order['processedAt'],customer=order['customer_key'],sample=sample,quantity=qty,revenue=float(allocated),line_id=l['id'],match=match))
    assert len({e['line_id'] for e in events})==len(events)
    output=[]
    def stats(es):
        return dict(revenue=round(sum(e['revenue'] for e in es),2),orders=len({e['order_id'] for e in es}),customers=len({e['customer'] for e in es if e['customer']}),units=sum(e['quantity'] for e in es))
    for gid,p in selected_by_gid.items():
        es=[e for e in events if e['product_id']==gid]
        row=dict(rank=p['rank'],name=p['name'],url=p['url'],product_id=gid,spend=p['full']['spend'],pinterest_value=p['full']['value'])
        for period,start,end in [('ytd','2026-01-01','9999'),('review','2026-09-04','2026-12-03'),('later','2026-12-03','9999')]:
            pe=[e for e in es if start<=e['date']<end]
            row[period]={kind:stats([e for e in pe if e['sample']==is_sample]) for kind,is_sample in [('sample',True),('regular',False)]}
        sequences=[]
        for e in es:
            if e['sample'] or not e['customer'] or e['revenue']<=0:continue
            prior=[s for s in es if s['sample'] and s['customer']==e['customer'] and s['date']<e['date'] and s['order_id']!=e['order_id']]
            if prior:
                earliest=min(prior,key=lambda s:s['date'])
                days=(datetime.fromisoformat(e['date'].replace('Z','+00:00'))-datetime.fromisoformat(earliest['date'].replace('Z','+00:00'))).days
                sequences.append(dict(purchase=e['order_name'],sample=earliest['order_name'],days=days,revenue=e['revenue']))
        row['sample_to_same_product']=dict(purchase_orders=len({s['purchase'] for s in sequences}),revenue=round(sum(s['revenue'] for s in sequences),2),lags_days=sorted({s['days'] for s in sequences}))
        row['review_plus_later_revenue']=round(sum(row[period][kind]['revenue'] for period in ['review','later'] for kind in ['sample','regular']),2)
        row['all_shopify_revenue_to_ad_cost']=row['review_plus_later_revenue']/row['spend']
        row['latest_regular_purchase']=max((e['date'][:10] for e in es if not e['sample'] and e['revenue']>0),default=None)
        row['signal']='Full-product purchases in review window' if row['review']['regular']['revenue']>0 else 'Sample purchases only in review window' if row['review']['sample']['orders'] else 'No purchases in review window'
        output.append(row)
    result=dict(products=output,quality=dict(quality),commerce_cutoff=data['commerce_snapshot']['started_at'],catalog_cutoff=data['catalog_snapshot']['started_at'],matching_methods=dict(collections.Counter(e['match'] for e in events)),events=events,unmapped_samples=unmapped)
    result['summary']=dict(products=len(output),spend=round(sum(p['spend'] for p in output),2),
        review_regular_revenue=round(sum(p['review']['regular']['revenue'] for p in output),2),
        review_sample_revenue=round(sum(p['review']['sample']['revenue'] for p in output),2),
        later_revenue=round(sum(p['later'][k]['revenue'] for p in output for k in ['sample','regular']),2),
        products_with_review_regular_sales=sum(p['review']['regular']['revenue']>0 for p in output),
        products_with_ytd_regular_sales=sum(p['ytd']['regular']['revenue']>0 for p in output),
        same_product_sequences=sum(p['sample_to_same_product']['purchase_orders'] for p in output))
    evidence=PRIVATE/'shopify-events.json'
    evidence.write_text(json.dumps({'events':events,'unmapped_samples':unmapped},indent=2))
    evidence.chmod(0o600)
    (OUT/'shopify-reconciliation.json').write_text(json.dumps({k:v for k,v in result.items() if k not in ['events','unmapped_samples']},indent=2))
    flat=[]
    for p in output:
        flat.append(dict(rank=p['rank'],product=p['name'],url=p['url'],spend=p['spend'],
            fullOrders=p['review']['regular']['orders'],fullRevenue=p['review']['regular']['revenue'],
            sampleOrders=p['review']['sample']['orders'],sampleRevenue=p['review']['sample']['revenue'],
            totalRevenue=p['review_plus_later_revenue'],revenueToCost=p['all_shopify_revenue_to_ad_cost'],
            laterRevenue=sum(p['later'][k]['revenue'] for k in ['sample','regular']),
            ytdFullRevenue=p['ytd']['regular']['revenue'],ytdSampleRevenue=p['ytd']['sample']['revenue'],
            latestFull=p['latest_regular_purchase'] or 'None in 2026',
            sequences=p['sample_to_same_product']['purchase_orders'],
            lag=', '.join(map(str,p['sample_to_same_product']['lags_days'])) or '—',signal=p['signal']))
    snapshot_path=OUT/'html-report/src/data.json'
    snapshot=json.loads(snapshot_path.read_text())
    snapshot['queries']['shopify']={'rows':flat,'source':{
        'name':'Shopify product sales reconciliation',
        'description':'17 below-cost Pinterest products matched by exact variant ID and product handle; all Shopify channels, not Pinterest-attributed sales.',
        'metricDefinitions':{
            'review':'2026-09-04 00:00 UTC through 2026-12-03 00:00 UTC; all channels.',
            'later':'2026-12-03 00:00 UTC through backup started 2026-12-03 16:46 UTC. Only 16h46m follow-up after the report end.',
            'revenue':'USD merchandise after discounts and line refunds, reconciled proportionally to current order subtotal; excludes shipping and tax. Test/test-order tagged, cancelled, and unpaid orders excluded.',
            'matching':'Exact Pinterest variant ID to Shopify parent; native sample.source_product and exact legacy sample attributes. No fuzzy matching. Seven custom sample lines storewide lack a resolvable source.',
            'sequences':'Same hashed customer ID (email fallback), same source product, sample precedes separate full-product order. YTD observed history only; not causal attribution.',
            'ratio':'All-channel Shopify product revenue / Pinterest product spend. Generous demand screen, NOT Pinterest ROAS or profit.',
            'provenance':f'Pine commerce {COMMERCE.rsplit("/",1)[-1]}; catalog {CATALOG.rsplit("/",1)[-1]}. Read-only backup analysis.',
        }}}
    snapshot['buildStatus']='complete'
    snapshot_path.write_text(json.dumps(snapshot,indent=2))
    print(json.dumps({'summary':result['summary'],'quality':result['quality'],'matching_methods':result['matching_methods']},indent=2))

if __name__ == '__main__':
    if '--extract' in sys.argv: print(json.dumps(extract()))
    else: run()
