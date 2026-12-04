(()=>{
const key='sr-review-undo:'+SCOPE,undo=document.getElementById('undo');
const stack=()=>JSON.parse(sessionStorage.getItem(key)||'[]');
function history(value){sessionStorage.setItem(key,JSON.stringify(value));refreshUndo()}
function refreshUndo(){const n=stack().length;undo.disabled=!n;undo.innerHTML='<kbd>U</kbd> Undo ('+n+')'}
let revision=Date.now()*1000,chain=Promise.resolve();
const nextRevision=old=>revision=Math.max(Date.now()*1000,revision+1,Number(old||0)+1);
async function write(subject,decision,note,old){
 const response=await fetch('api/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scope_key:SCOPE,subject_type:'product',subject_id:subject,decision,note,client_revision:nextRevision(old)})});
 if(!response.ok)throw new Error(await response.text());return response.json();
}
function save(card,withHistory=false){
 clearTimeout(card.timer);const status=card.querySelector('.status'),note=card.querySelector('textarea').value,decision=card.dataset.decision,version=card.version;
 status.textContent='Saving…';
 chain=chain.catch(()=>{}).then(async()=>{
  try{
   const result=await write(card.dataset.id,decision,note,card.dataset.revision),row=result.row;
   card.dataset.revision=row.client_revision;
   if(row.decision!==decision||row.note!==note)throw new Error('A newer decision exists. Reload before continuing.');
   if(withHistory)history([...stack(),{subject_id:card.dataset.id,...result.previous}]);
   if(version!==card.version){status.textContent='Newer edits pending…';return}
   card.dirty=false;card.persisted=row;status.textContent='Saved';
   card.querySelector('.choice').textContent=row.decision;
   const removed=(FILTER==='pending'&&row.decision!=='none')||(FILTER==='reviewed'&&row.decision==='none')||(['keep','remove'].includes(FILTER)&&row.decision!==FILTER);
   if(removed)location.reload();else if(withHistory)refreshCounts();
  }catch(error){card.dirty=true;status.textContent='Save failed: '+error.message;}
 });return chain;
}
async function refreshCounts(){try{const d=await(await fetch('api/export')).json();const f=d.feedback,c=d.products.map(p=>f.find(r=>r.subject_id===p.product_id)?.decision||'none');const n=x=>c.filter(v=>v===x).length;document.getElementById('counts').textContent=`Pending ${n('none')} · Keep ${n('keep')} · Remove ${n('remove')} · Reviewed ${17-n('none')} / 17`;}catch(_){}}
for(const card of document.querySelectorAll('.review')){
 card.version=0;card.dirty=false;
 for(const b of card.querySelectorAll('[data-decision]'))b.addEventListener('click',()=>{
  card.dataset.decision=card.dataset.decision===b.dataset.decision?'none':b.dataset.decision;
  card.querySelectorAll('[data-decision]').forEach(x=>{const active=x.dataset.decision===card.dataset.decision;x.classList.toggle('selected',active);x.setAttribute('aria-pressed',active)});
  card.version++;card.dirty=true;save(card,true);
 });
 const note=card.querySelector('textarea');note.addEventListener('input',()=>{card.version++;card.dirty=true;clearTimeout(card.timer);card.querySelector('.status').textContent='Unsaved notes…';card.timer=setTimeout(()=>save(card),700)});
 note.addEventListener('blur',()=>{if(card.dirty)save(card)});
 card.querySelector('.save').addEventListener('click',()=>save(card));
}
undo.addEventListener('click',async()=>{
 await chain;const entries=stack(),action=entries.at(-1);if(!action)return;undo.disabled=true;
 try{const fresh=await(await fetch('api/export')).json(),current=fresh.feedback.find(r=>r.subject_id===action.subject_id);const result=await write(action.subject_id,action.decision,action.note,current?.client_revision);if(result.row.decision!==action.decision||result.row.note!==action.note)throw new Error('A newer review prevented restoration');history(entries.slice(0,-1));location.reload();}
 catch(error){refreshUndo();undo.title='Undo failed; history retained: '+error.message;alert(undo.title)}
});
document.querySelectorAll('select').forEach(s=>s.addEventListener('change',()=>s.form.submit()));
document.addEventListener('keydown',event=>{
 if(event.repeat||event.ctrlKey||event.metaKey||event.altKey||event.shiftKey||event.target.closest('input,textarea,select,[contenteditable=true]'))return;
 const k=event.key.toLowerCase(),card=document.querySelector('.review');
 if(k==='u'&&!undo.disabled){event.preventDefault();undo.click()}
 else if(k==='1'||k==='2'){const b=card?.querySelector('[data-decision="'+(k==='1'?'keep':'remove')+'"]');if(b&&!b.disabled){event.preventDefault();b.click()}}
 else if(k==='s'&&card){event.preventDefault();card.querySelector('.save').click()}
 else if(event.key==='['||event.key===']'){const a=document.getElementById(event.key==='['?'prev':'next');if(a){event.preventDefault();a.click()}}
});
addEventListener('pagehide',()=>{for(const c of document.querySelectorAll('.review'))if(c.dirty)fetch('api/review',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json'},body:JSON.stringify({scope_key:SCOPE,subject_type:'product',subject_id:c.dataset.id,decision:c.dataset.decision,note:c.querySelector('textarea').value,client_revision:nextRevision(c.dataset.revision)})})});
refreshUndo();
})();
