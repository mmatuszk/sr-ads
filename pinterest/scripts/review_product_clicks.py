"""Read-only product-item ad reports for the 90-day click / purchase review."""
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from export_daily_ad_cost import load_config,DEFAULT_CONFIG,api_json,decode_report

OUT=Path(__file__).resolve().parents[1]/'investigations/2026-12-03-product-clicks'
COLUMNS=['STANDARD_AD_FEED_ITEM_ID','PRODUCT_ITEM_NAME','PRODUCT_ITEM_PRODUCT_URL',
 'PRODUCT_ITEM_PRICE','SPEND_IN_MICRO_DOLLAR','IMPRESSION_1','CLICKTHROUGH_1',
 'OUTBOUND_CLICK_1','TOTAL_CHECKOUT','TOTAL_CHECKOUT_VALUE_IN_MICRO_DOLLAR',
 'TOTAL_CLICK_CHECKOUT','TOTAL_VIEW_CHECKOUT','TOTAL_ADD_TO_CART']

def fetch(window):
 name,start,end=window
 dest=OUT/f'{name}.json'
 if dest.exists():return
 c=load_config(DEFAULT_CONFIG); path=f"/ad_accounts/{c['ad_account_id']}/reports"
 request=dict(start_date=start,end_date=end,granularity='TOTAL',level='PRODUCT_ITEM',
  columns=COLUMNS,report_format='JSON',reporting_timezone='PINTEREST_TIME_ZONE',
  click_window_days=30,view_window_days=30,engagement_window_days=30,
  conversion_report_time='TIME_OF_AD_ACTION')
 if name.endswith('-day'):request['granularity']='DAY'
 created=api_json(c['access_token'],path,payload=request)
 for attempt in range(120):
  status=api_json(c['access_token'],path,[('token',created['token'])])
  state=status.get('report_status')
  if state=='FINISHED':
   with urllib.request.urlopen(status['url'],timeout=60) as response:rows=decode_report(response.read())
   dest.write_text(json.dumps(dict(request=request,retrieved_at=datetime.now(timezone.utc).isoformat(),rows=rows),indent=2))
   print(name,'FINISHED',len(rows),'rows',flush=True);return
  if state in ['FAILED','EXPIRED','CANCELLED','DOES_NOT_EXIST']:raise RuntimeError(f'{name}: {state}')
  if attempt%6==0:print(name,state,flush=True)
  time.sleep(5)
 raise RuntimeError(f'{name}: report timed out')

if __name__=='__main__':
 OUT.mkdir(parents=True,exist_ok=True)
 with ThreadPoolExecutor(max_workers=3) as pool:
  list(pool.map(fetch,[('chunk1','2026-09-04','2026-10-03'),
   ('chunk2','2026-10-04','2026-11-02'),('chunk3','2026-11-03','2026-12-02')]))
