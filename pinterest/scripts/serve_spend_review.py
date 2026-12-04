"""Local-only Pinterest Keep/Remove review. No external mutation endpoints."""
import argparse
import hashlib
import html
import json
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs,urlsplit,urlencode

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sr-automation/src'))
from sr_automation.review_feedback import ReviewFeedbackStore

RUNTIME=Path.home()/'sr-ads-runtime/reviews/pinterest-2026-12-03'
ESC=html.escape

def make_handler(snapshot,store):
    scope=snapshot['scope_key'];subjects={p['product_id']:p for p in snapshot['products']}
    def render(params):
        feedback={r['subject_id']:r for r in store.list(scope)}
        state=params.get('state',['pending'])[0];query=params.get('q',[''])[0].strip().casefold()
        size=int(params.get('size',['10'])[0]);size=size if size in [10,25,50] else 10
        rows=[]
        for p in subjects.values():
            decision=feedback.get(p['product_id'],{}).get('decision','none')
            if state=='pending' and decision!='none':continue
            if state=='reviewed' and decision=='none':continue
            if state in ['keep','remove'] and decision!=state:continue
            if query and query not in (p['name']+' '+p['product_id']).casefold():continue
            rows.append(p)
        pages=max(1,(len(rows)+size-1)//size);page=max(1,min(pages,int(params.get('page',['1'])[0])))
        visible=rows[(page-1)*size:page*size]
        counts={choice:sum(feedback.get(gid,{}).get('decision','none')==choice for gid in subjects) for choice in ['none','keep','remove']}
        cards=[]
        money=lambda n:f'${n:,.2f}'
        for p in visible:
            saved=feedback.get(p['product_id'],{});decision=saved.get('decision','none')
            images=p['catalog']['images'];image=images[0] if images else None
            picture=f'<a href="{ESC(image["url"],quote=True)}" target="_blank" rel="noopener"><img src="photos/{p["product_id"].rsplit("/",1)[-1]}.jpg" alt="{ESC(p["name"],quote=True)}" loading="lazy"></a>' if image else '<p>Photo unavailable</p>'
            facts=[('Pinterest spend',money(p['spend'])),('Pinterest attributed value',money(p['pinterest_value'])),('Shopify full-product sales',money(p['review']['regular']['revenue'])),('Full-product orders',str(p['review']['regular']['orders'])),('Shopify sample sales',money(p['review']['sample']['revenue'])),('Sample orders',str(p['review']['sample']['orders'])),('YTD full-product sales',money(p['ytd']['regular']['revenue'])),('Latest full purchase',p['latest_regular_purchase'] or 'None in 2026'),('Later revenue after Dec 2',money(sum(p['later'][k]['revenue'] for k in ['sample','regular']))),('Same-product sample → purchase',', '.join(str(n)+' days' for n in p['sample_to_same_product']['lags_days']) or 'None observed')]
            buttons=''.join(f'<button data-decision="{d}" class="decision {"selected" if decision==d else ""}" aria-pressed="{str(decision==d).lower()}" aria-keyshortcuts="{i}"><kbd>{i}</kbd> {label}</button>' for i,d,label in [(1,'keep','Keep in Pinterest ads'),(2,'remove','Remove from Pinterest ads')])
            cards.append(f'''<section class="review" data-id="{ESC(p['product_id'],quote=True)}" data-revision="{saved.get('client_revision','0')}" data-decision="{decision}">
            <h2>#{p['rank']} · {ESC(p['name'])}</h2><div class="body"><div class="photo">{picture}</div><div><p><strong>Analysis recommendation:</strong> {p['recommendation']} · Your decision: <b class="choice">{decision}</b></p>
            <div class="facts">{''.join(f'<div><small>{ESC(k)}</small><strong>{ESC(v)}</strong></div>' for k,v in facts)}</div>
            <p><a target="_blank" rel="noopener" href="{ESC(p['url'],quote=True)}">Product page</a> · <a target="_blank" rel="noopener" href="https://admin.shopify.com/store/5zudxd-i1/products/{p['product_id'].rsplit('/',1)[-1]}">Shopify admin</a></p>
            <details><summary>At-analysis and current product evidence</summary><p>At analysis: {ESC(p['at_analysis']['title'])}</p><p>Current in pinned backup (Dec 3, 00:35 PST): {ESC(p['catalog']['title'])}; status {ESC(p['catalog']['status'])}; inventory {p['catalog']['total_inventory']}. Not live Shopify.</p></details>
            <div class="decisions">{buttons}</div><label>Notes<textarea rows="2">{ESC(saved.get('note',''))}</textarea></label><button class="save" aria-keyshortcuts="s"><kbd>S</kbd> Save now</button> <span class="status" role="status">{'Saved' if saved else 'Pending'}</span></div></div></section>''')
        def nav(n):return '?'+urlencode({'q':query,'state':state,'size':size,'page':n})
        options=''.join(f'<option value="{v}" {"selected" if state==v else ""}>{label}</option>' for v,label in [('all','All'),('pending','Pending'),('reviewed','Reviewed'),('keep','Keep'),('remove','Remove')])
        sizes=''.join(f'<option {"selected" if size==s else ""}>{s}</option>' for s in [10,25,50])
        content=f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pinterest product exclusion review</title><style>
        *{{box-sizing:border-box}}body{{margin:0;background:#f2f5f7;color:#203347;font:16px system-ui}}main{{max-width:1280px;margin:auto;padding:24px}}h1{{font-size:30px}}h2{{font-size:21px}}a{{color:#125c8c}}button,input,select,textarea{{font:inherit;padding:10px;border:1px solid #9cabb7;border-radius:7px;background:white;color:inherit}}button{{cursor:pointer}}button:disabled{{opacity:.45;cursor:default}}button.selected{{background:#1e664c;color:white}}button[data-decision=remove].selected{{background:#9d3434}}.toolbar,.decisions,.nav{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0}}.toolbar{{position:sticky;top:0;background:#f2f5f7;padding:10px 0;z-index:2}}.review{{padding:20px;border:1px solid #c9d4dc;border-radius:12px;margin:20px 0;background:white}}.review:nth-of-type(even){{background:#eaf1f6}}.body{{display:grid;grid-template-columns:280px 1fr;gap:24px}}img{{width:100%;height:290px;object-fit:contain;background:white;border-radius:8px}}.facts{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.facts small,.facts strong{{display:block}}.facts small{{color:#536678;font-size:13px}}.facts strong{{font-size:19px;margin-top:3px}}textarea{{width:100%;display:block;margin:6px 0 10px}}kbd{{font-size:12px;border:1px solid currentColor;padding:1px 4px;border-radius:3px}}.notice{{background:#fff7de;padding:14px;border-radius:8px}}.status{{font-size:14px}}details{{font-size:14px;margin:10px 0}}@media(max-width:700px){{main{{padding:12px}}.body{{grid-template-columns:1fr}}.photo{{max-width:320px}}.facts{{grid-template-columns:repeat(2,1fr)}}.toolbar{{position:static}}}}
        </style></head><body><main><h1>Pinterest product exclusion review</h1><p>17 products · September 4–December 2, 2026 · Shopify follow-up through Dec 3 morning.</p>
        <p class="notice"><strong>Review only.</strong> Keep means retain in Pinterest ads; Remove means propose excluding from Pinterest ads—not deleting a product or changing Google. Nothing is applied by this queue. Recommendations are not saved decisions. All-channel Shopify revenue is not Pinterest-attributed ROAS. Less than one day of later follow-up is available; seven custom sample lines could not be reliably matched.</p>
        <p id="counts">Pending {counts['none']} · Keep {counts['keep']} · Remove {counts['remove']} · Reviewed {counts['keep']+counts['remove']} / 17</p>
        <form class="toolbar" method="get"><input name="q" value="{ESC(query,quote=True)}" placeholder="Search all 17 products"><button>Search</button><select aria-label="Review status" name="state">{options}</select><select aria-label="Page size" name="size">{sizes}</select><button type="button" id="undo" disabled aria-keyshortcuts="u"><kbd>U</kbd> Undo</button><a href="api/export" download="pinterest-review-feedback.json">Export decisions</a></form>
        <p>Keys act on the first displayed product: <kbd>1</kbd> Keep · <kbd>2</kbd> Remove · <kbd>S</kbd> Save · <kbd>U</kbd> Undo · <kbd>[</kbd>/<kbd>]</kbd> pages. Click an active choice again to clear it. Notes autosave.</p>
        <p>{(page-1)*size+1 if rows else 0}–{min(page*size,len(rows))} of {len(rows)} matching products</p>{''.join(cards) or '<p>No matching products.</p>'}
        <nav class="nav">{'<a id="prev" aria-keyshortcuts="[" href="'+nav(page-1)+'">[ Previous</a>' if page>1 else ''}<span>Page {page} / {pages}</span>{'<a id="next" aria-keyshortcuts="]" href="'+nav(page+1)+'">Next ]</a>' if page<pages else ''}</nav>
        <details><summary>Evidence provenance</summary><pre>{ESC(json.dumps(snapshot['catalog_provenance'],indent=2))}</pre><p>Source host: {ESC(snapshot['source_host'])}; original path: {ESC(snapshot['source_path'])}. Financial evidence is fixed to the original report cutoff. Human feedback is stored separately in local SQLite.</p></details>
        </main><script>const SCOPE={json.dumps(scope)};const FILTER={json.dumps(state)};</script><script src="review.js"></script></body></html>'''
        return content.encode()
    class Handler(BaseHTTPRequestHandler):
        def respond(self,code,body,kind='application/json'):
            self.send_response(code)
            for k,v in {'Content-Type':kind,'Content-Length':str(len(body)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'none'; img-src 'self' https://cdn.shopify.com; style-src 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"}.items():self.send_header(k,v)
            self.end_headers();self.wfile.write(body)
        def do_GET(self):
            parsed=urlsplit(self.path)
            if parsed.path=='/':self.respond(200,render(parse_qs(parsed.query)),'text/html; charset=utf-8')
            elif parsed.path=='/review.js':self.respond(200,Path(__file__).with_name('spend_review.js').read_bytes(),'text/javascript')
            elif parsed.path.startswith('/photos/'):
                name=parsed.path.rsplit('/',1)[-1]
                valid={p['product_id'].rsplit('/',1)[-1]+'.jpg' for p in subjects.values()}
                file=store.path.parent/'photos'/name
                if name in valid and file.is_file():self.respond(200,file.read_bytes(),'image/jpeg')
                else:self.respond(404,b'{}')
            elif parsed.path=='/api/export':self.respond(200,json.dumps({'scope_key':scope,'evidence_sha256':hashlib.sha256(json.dumps(snapshot,sort_keys=True).encode()).hexdigest(),'provenance':snapshot['catalog_provenance'],'products':snapshot['products'],'feedback':store.list(scope)},indent=2).encode())
            else:self.respond(404,b'{}')
        def do_POST(self):
            if self.path!='/api/review':return self.respond(404,b'{}')
            try:
                origin=self.headers.get('Origin')
                if origin and origin!=f'http://{self.headers.get("Host")}':raise ValueError('Cross-origin write rejected')
                if self.headers.get('Content-Type')!='application/json':raise ValueError('JSON required')
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=16000:raise ValueError('Invalid request size')
                p=json.loads(self.rfile.read(size))
                if p.get('scope_key')!=scope or p.get('subject_type')!='product' or p.get('subject_id') not in subjects:raise ValueError('Unknown subject')
                previous=next((r for r in store.list(scope) if r['subject_id']==p['subject_id']),{'decision':'none','note':'','client_revision':'0'})
                row=store.save(scope_key=scope,subject_type='product',subject_id=p['subject_id'],decision=p['decision'],note=p.get('note',''),allowed_decisions={'none','keep','remove'},client_revision=int(p['client_revision']))
                self.respond(200,json.dumps({'row':row,'previous':previous}).encode())
            except (ValueError,KeyError,TypeError) as exc:self.respond(400,json.dumps({'error':str(exc)}).encode())
    return Handler

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--runtime',type=Path,default=RUNTIME);parser.add_argument('--port',type=int,default=8848);args=parser.parse_args()
    snapshot=json.loads((args.runtime/'evidence.json').read_text());store=ReviewFeedbackStore(args.runtime/'feedback.sqlite3')
    with sqlite3.connect(store.path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS evidence(scope_key TEXT PRIMARY KEY,snapshot_json TEXT NOT NULL)')
        db.execute('INSERT OR IGNORE INTO evidence VALUES(?,?)',(snapshot['scope_key'],json.dumps(snapshot)))
        original=json.loads(db.execute('SELECT snapshot_json FROM evidence WHERE scope_key=?',(snapshot['scope_key'],)).fetchone()[0])
    print(f'Review http://127.0.0.1:{args.port}/ · {len(original["products"])} products · local decisions only',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),make_handler(original,store)).serve_forever()

if __name__=='__main__':main()
