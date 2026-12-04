(()=>{
const key='sr-review-undo:'+SCOPE,undo=document.getElementById('undo');
const stack=()=>JSON.parse(sessionStorage.getItem(key)||'[]');
function history(v){sessionStorage.setItem(key,JSON.stringify(v));refreshUndo()}
function refreshUndo(){const n=stack().length;undo.disabled=!n;undo.innerHTML='<kbd>U</kbd> Undo ('+n+')';undo.setAttribute('aria-label','Undo, '+n+' actions available')}
let revision=Date.now()*1000,chain=Promise.resolve();
const nextRevision=old=>revision=Math.max(Date.now()*1000,revision+1,Number(old||0)+1);
async function write(subject,decision,note,old){
 const r=await fetch('api/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scope_key:SCOPE,subject_type:'product',subject_id:subject,decision,note,client_revision:nextRevision(old)})});
 if(!r.ok)throw new Error(await r.text());return r.json();
}
function save(card,withHistory=false){
 clearTimeout(card.timer);const status=card.querySelector('.status'),note=card.querySelector('textarea').value,decision=card.dataset.decision,version=card.version;
 status.textContent='Saving…';
 chain=chain.catch(()=>{}).then(async()=>{
  let pendingHistory=null;
  try{
   if(withHistory){
    const fresh=await(await fetch('api/export')).json();
    const prior=fresh.feedback.find(r=>r.subject_id===card.dataset.id)||{decision:'none',note:'',client_revision:'0'};
    pendingHistory=String(nextRevision());
    history([...stack(),{scope_key:SCOPE,subject_type:'product',subject_id:card.dataset.id,...prior,action_id:pendingHistory}]);
   }
   const result=await write(card.dataset.id,decision,note,card.dataset.revision),row=result.row;
   card.dataset.revision=row.client_revision;
   if(row.decision!==decision||row.note!==note)throw new Error('A newer decision exists. Reload before continuing.');
   if(withHistory)history(stack().map(x=>x.action_id===pendingHistory?{scope_key:SCOPE,subject_type:'product',subject_id:card.dataset.id,...result.previous,action_id:pendingHistory}:x));
   if(version!==card.version){status.textContent='Newer edits pending…';return}
   card.dirty=false;status.textContent='Saved';card.querySelector('.choice').textContent=row.decision;card.classList.toggle('reviewed',row.decision!=='none');
   const removed=(FILTER==='pending'&&row.decision!=='none')||(FILTER==='reviewed'&&row.decision==='none')||(['keep','remove'].includes(FILTER)&&row.decision!==FILTER);
   if(removed)location.reload();else if(withHistory)refreshCounts();
  }catch(error){if(pendingHistory)history(stack().filter(x=>x.action_id!==pendingHistory));card.dirty=true;status.textContent='Save failed: '+error.message;}
 });return chain;
}
async function refreshCounts(){try{const d=await(await fetch('api/export')).json(),f=d.feedback,c=d.products.map(p=>f.find(r=>r.subject_id===p.subject_id)?.decision||'none'),n=x=>c.filter(v=>v===x).length;document.getElementById('counts').textContent=`Pending ${n('none')} · Keep ${n('keep')} · Remove ${n('remove')} · Reviewed ${TOTAL-n('none')} / ${TOTAL}`;}catch(_){}}
for(const card of document.querySelectorAll('.review')){
 card.version=0;card.dirty=false;
 for(const b of card.querySelectorAll('[data-decision]'))b.addEventListener('click',()=>{
  if(b.disabled)return;
  card.dataset.decision=card.dataset.decision===b.dataset.decision?'none':b.dataset.decision;
  card.querySelectorAll('[data-decision]').forEach(x=>{const a=x.dataset.decision===card.dataset.decision;x.classList.toggle('selected',a);x.setAttribute('aria-pressed',a)});
  card.version++;card.dirty=true;save(card,true);
 });
 const note=card.querySelector('textarea');note.addEventListener('input',()=>{card.version++;card.dirty=true;clearTimeout(card.timer);card.querySelector('.status').textContent='Unsaved notes…';card.timer=setTimeout(()=>save(card),700)});
 note.addEventListener('blur',()=>{if(card.dirty)save(card)});card.querySelector('.save').addEventListener('click',()=>save(card));
}
undo.addEventListener('click',async()=>{
 await chain;const entries=stack(),action=entries.at(-1);if(!action)return;undo.disabled=true;
 try{const fresh=await(await fetch('api/export')).json(),current=fresh.feedback.find(r=>r.subject_id===action.subject_id);const result=await write(action.subject_id,action.decision,action.note,current?.client_revision);if(result.row.decision!==action.decision||result.row.note!==action.note)throw new Error('A newer review prevented restoration');history(entries.slice(0,-1));location.reload();}
 catch(error){refreshUndo();document.getElementById('undo-error').textContent='Undo failed; history retained: '+error.message}
});
document.querySelectorAll('select').forEach(s=>s.addEventListener('change',()=>s.form.submit()));
document.addEventListener('keydown',e=>{
 if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey||e.target.closest('input,textarea,select,[contenteditable=true]'))return;
 const k=e.key.toLowerCase(),card=document.querySelector('.review');
 if(k==='u'&&!undo.disabled){e.preventDefault();undo.click()}
 else if(k==='1'||k==='2'){const b=card?.querySelector('[data-decision="'+(k==='1'?'keep':'remove')+'"]');if(b&&!b.disabled){e.preventDefault();b.click()}}
 else if(k==='s'&&card){e.preventDefault();card.querySelector('.save').click()}
 else if(e.key==='['||e.key===']'){const a=document.getElementById(e.key==='['?'prev':'next');if(a){e.preventDefault();a.click()}}
});
addEventListener('pagehide',()=>{for(const c of document.querySelectorAll('.review'))if(c.dirty)fetch('api/review',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json'},body:JSON.stringify({scope_key:SCOPE,subject_type:'product',subject_id:c.dataset.id,decision:c.dataset.decision,note:c.querySelector('textarea').value,client_revision:nextRevision(c.dataset.revision)})})});
refreshUndo();addEventListener('pageshow',refreshUndo);
})();
