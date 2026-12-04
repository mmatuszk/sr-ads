"""Group Pinterest feed items into storefront products for spend-first review."""
import json
import re
from collections import defaultdict
from urllib.parse import urlsplit,urlunsplit
from review_product_clicks import OUT
from export_daily_ad_cost import load_config,DEFAULT_CONFIG,api_json

METRICS=['SPEND_IN_MICRO_DOLLAR','IMPRESSION_1','CLICKTHROUGH_1','OUTBOUND_CLICK_1',
 'TOTAL_CHECKOUT','TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR','TOTAL_CLICK_CHECKOUT',
 'TOTAL_VIEW_CHECKOUT','TOTAL_ADD_TO_CART']

def canonical(url):
 p=urlsplit(url)
 return urlunsplit((p.scheme,p.netloc,p.path,'','')) if p.netloc else ''

def run():
 groups={};raw=[];missing=[];duplicates=[]
 for number in [1,2,3]:
  data=json.loads((OUT/f'chunk{number}.json').read_text())
  seen=set()
  for row in data['rows']:
   item=str(row.get('STANDARD_AD_FEED_ITEM_ID') or row.get('PRODUCT_ITEM_ID') or row.get('ITEM_ID') or '')
   url=canonical(str(row.get('PRODUCT_ITEM_PRODUCT_URL') or ''))
   if not item:missing.append(row)
   assert item or url, f'No item key: {list(row)}'
   row_key=(item,str(row.get('PRODUCT_GROUP_ID') or ''))
   if row_key in seen:duplicates.append((number,row_key))
   seen.add(row_key)
   match=re.search(r'shopify_[A-Za-z]+_(\d+)_',item)
   product_id=match.group(1) if match else ''
   key=f'shopify:{product_id}' if product_id else url or item
   g=groups.setdefault(key,dict(key=key,shopify_product_id=product_id,name='',url=url,feed_ids=set(),
    full=defaultdict(float),mature=defaultdict(float)))
   if row.get('PRODUCT_ITEM_NAME'):g['name']=row['PRODUCT_ITEM_NAME']
   if url:g['url']=url
   g['feed_ids'].add(item)
   for k in METRICS:
    value=float(row.get(k) or 0);g['full'][k]+=value
    if number<3:g['mature'][k]+=value
   raw.append(dict(window=number,feed_id=item,product_key=key,**row))
 assert not duplicates, f'Duplicate feed IDs per chunk: {duplicates[:5]}'
 assert not missing, f'Missing item IDs: {len(missing)}'
 def metrics(d):
  spend=d['SPEND_IN_MICRO_DOLLAR']/1e6;value=d['TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR']/1e6
  return dict(spend=spend,value=value,checkouts=d['TOTAL_CHECKOUT'],
   impressions=d['IMPRESSION_1'],pin_clicks=d['CLICKTHROUGH_1'],outbound_clicks=d['OUTBOUND_CLICK_1'],
   add_to_cart=d['TOTAL_ADD_TO_CART'],roas=value/spend if spend else None)
 products=[]
 for g in groups.values():
  g['feed_ids']=sorted(g['feed_ids']);g['full']=metrics(g['full']);g['mature']=metrics(g['mature'])
  if not g['name']:g['name']='Name unavailable: '+g['feed_ids'][0]
  f=g['full'];g['flag']='No spend' if not f['spend'] else 'No attributed purchases' if not f['checkouts'] else 'Value below ad cost' if f['value']<f['spend'] else 'Value covers ad cost'
  products.append(g)
 products.sort(key=lambda x:(-x['full']['spend'],x['key']))
 for rank,g in enumerate(products,1):g['rank']=rank
 summary=dict(products=len(products),feed_item_windows=len(raw),
  spend=sum(g['full']['spend'] for g in products),value=sum(g['full']['value'] for g in products),
  checkouts=sum(g['full']['checkouts'] for g in products),
  impressions=sum(g['full']['impressions'] for g in products),
  outbound_clicks=sum(g['full']['outbound_clicks'] for g in products))
 summary['review_100']={label:dict(products=len(gs),spend=sum(g['full']['spend'] for g in gs),value=sum(g['full']['value'] for g in gs)) for label,gs in [(flag,[g for g in products if g['full']['spend']>=100 and g['flag']==flag]) for flag in ['No attributed purchases','Value below ad cost']]}
 c=load_config(DEFAULT_CONFIG)
 params=[('start_date','2026-09-04'),('end_date','2026-12-02'),('granularity','TOTAL'),('columns','SPEND_IN_MICRO_DOLLAR,OUTBOUND_CLICK_1,IMPRESSION_1,TOTAL_CHECKOUT,TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR'),('reporting_timezone','PINTEREST_TIME_ZONE'),('click_window_days','30'),('view_window_days','30'),('engagement_window_days','30'),('conversion_report_time','TIME_OF_AD_ACTION')]
 control=api_json(c['access_token'],f"/ad_accounts/{c['ad_account_id']}/analytics",params)
 summary['account_control']=control
 summary['spend_coverage']=summary['spend']/(sum(float(r.get('SPEND_IN_MICRO_DOLLAR') or 0) for r in control)/1e6)
 for k,field,scale in [('SPEND_IN_MICRO_DOLLAR','spend',1e6),('OUTBOUND_CLICK_1','outbound_clicks',1),('TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR','value',1e6)]:
  assert abs(sum(float(r.get(k) or 0) for r in raw)/scale-summary[field])<.001
 (OUT/'review-data.json').write_text(json.dumps(dict(summary=summary,products=products,raw=raw),indent=2))
 print(json.dumps(summary,indent=2))
 for g in products[:15]:print(g['rank'],g['name'],g['full'],g['mature'],g['url'])

def prepare_verified_ui():
 data=json.loads((OUT/'verified-ui-cohort.json').read_text())
 lookup={str(r.get('PRODUCT_ITEM_ID')):r for file in OUT.glob('chunk[23].json') for r in json.loads(file.read_text())['rows']}
 products=[];raw=[]
 for p in data['products']:
  assert p['ret'] is not None, 'Both ad groups must be observed for the high-spend cohort'
  combined=[p['main'][i]+p['ret'][i] for i in range(6)]
  f=dict(spend=round(combined[0],2),impressions=combined[1],outbound_clicks=combined[2],pin_clicks=combined[3],checkouts=combined[4],value=round(combined[5],2))
  f['roas']=f['value']/f['spend']
  e=p['earlier'];earlier=dict(spend=e[0],checkouts=e[1],value=e[2],roas=e[2]/e[0]) if e else dict(spend=None,checkouts=None,value=None,roas=None)
  item=lookup.get(p['id'],{});url=canonical(item.get('PRODUCT_ITEM_PRODUCT_URL',''))
  assert url, f'Missing verified URL for {p["id"]}'
  flag='No attributed purchases' if f['checkouts']==0 else 'Value below ad cost' if f['value']<f['spend'] else 'Value covers ad cost'
  products.append(dict(key=url,name=p['name'],url=url,feed_ids=[p['id']],full=f,mature=earlier,flag=flag))
  for side,group_id in [('main','4260609542466'),('ret','4260609542467')]:
   m=p[side]
   raw.append(dict(window='90-day '+side,feed_id=p['id'],product_key=url,
    PRODUCT_ITEM_NAME=p['name'],PRODUCT_ITEM_PRODUCT_URL=item['PRODUCT_ITEM_PRODUCT_URL'],
    PRODUCT_GROUP_ID=group_id,SPEND_IN_MICRO_DOLLAR=round(m[0]*1e6),IMPRESSION_1=m[1],
    OUTBOUND_CLICK_1=m[2],CLICKTHROUGH_1=m[3],TOTAL_CHECKOUT=m[4],TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR=round(m[5]*1e6)))
 products.sort(key=lambda g:-g['full']['spend'])
 for rank,g in enumerate(products,1):g['rank']=rank
 assert len({g['url'] for g in products})==len(products), 'Multiple variants of a product need grouping'
 summary=dict(products=len(products),spend=round(sum(g['full']['spend'] for g in products),2),value=round(sum(g['full']['value'] for g in products),2),
  checkouts=sum(g['full']['checkouts'] for g in products),source='Verified UI high-spend cohort; API item metrics quarantined')
 for flag in ['No attributed purchases','Value below ad cost','Value covers ad cost']:
  selected=[g for g in products if g['flag']==flag]
  summary[flag]=dict(products=len(selected),spend=round(sum(g['full']['spend'] for g in selected),2),value=round(sum(g['full']['value'] for g in selected),2))
 (OUT/'review-data.json').write_text(json.dumps(dict(summary=summary,products=products,raw=raw,scope=data['coverage']),indent=2))
 print(json.dumps(summary,indent=2))

if __name__=='__main__':
 if (OUT/'verified-ui-cohort.json').exists():prepare_verified_ui()
 else:run()
