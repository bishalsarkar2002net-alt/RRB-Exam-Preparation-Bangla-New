from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
tag = 'id="rrb-legacy-folder-crud-v2"'
if tag in s:
    a = s.index('<script ' + tag + '>')
    b = s.index('</script>', a) + len('</script>')
    s = s[:a] + s[b:]

js = r"""
<script id="rrb-legacy-folder-crud-v2">
(function(){
 'use strict';
 const $=id=>document.getElementById(id), native=()=>window.RRBAuth||null;
 const norm=v=>String(v==null?'':v).normalize('NFKC').trim().toLocaleLowerCase().replace(/\s+/g,' ');
 const idOf=(e,s,c)=>encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');
 const esc=v=>String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const isAdmin=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin&&window.rrbQuestionAdminState.verified&&$('rrbAdminThemeSwitch')&&$('rrbAdminThemeSwitch').getAttribute('aria-checked')==='true'&&document.documentElement.getAttribute('data-rrb-admin-theme'));
 const bank=()=>typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:(Array.isArray(window.questionBank)?window.questionBank:[]);
 const placements=q=>Array.isArray(q.placements)&&q.placements.length?q.placements:[{exam:q.exam||'',subject:q.subject||'',chapter:q.chapter||''}];
 const same=(p,t,e,s,c)=>t==='exam'?norm(p.exam)===norm(e):t==='subject'?norm(p.exam)===norm(e)&&norm(p.subject)===norm(s):norm(p.exam)===norm(e)&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c);
 const cache=()=>Array.isArray(window.rrbFolderCache)?window.rrbFolderCache:[];
 function callBridge(method,arg){const n=native();if(!n||typeof n[method]!=='function')throw Error('Firebase storage is not available.');n[method](arg);}
 function folderDoc(e,s,c,extra){return Object.assign({id:idOf(e,s,c),exam:e,subject:s||'__EXAM__',chapter:c||'',icon:'📁'},extra||{});}
 function putFolder(f){callBridge('saveQuestionFolder',JSON.stringify(f));}
 function tombstone(e,s,c){putFolder(folderDoc(e,s,c,{deleted:true,deletedAtClient:Date.now()}));}
 function setMapsAfterChange(t,e,s,c,n){
  if(t==='exam'){
   if(typeof window.rrbUnregisterExam==='function')window.rrbUnregisterExam(e);
   if(n&&typeof window.rrbRegisterExam==='function')window.rrbRegisterExam(n);
   if(typeof exams!=='undefined'&&Array.isArray(exams)){for(let i=exams.length-1;i>=0;i--)if(norm(exams[i][0])===norm(e))exams.splice(i,1);if(n&&!exams.some(x=>norm(x[0])===norm(n)))exams.push([n,'📁']);}
   if(typeof rrbSubjectMap!=='undefined'){const v=rrbSubjectMap[e]||[];delete rrbSubjectMap[e];if(n)rrbSubjectMap[n]=v.map(x=>x);}
  }else if(t==='subject'&&typeof rrbSubjectMap!=='undefined'&&Array.isArray(rrbSubjectMap[e])){
   rrbSubjectMap[e]=n?rrbSubjectMap[e].map(x=>norm(x)===norm(s)?n:x).filter((x,i,a)=>a.findIndex(y=>norm(y)===norm(x))===i):rrbSubjectMap[e].filter(x=>norm(x)!==norm(s));
  }
  if(t==='chapter'&&typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[s])){
   chapterBank[s]=n?chapterBank[s].map(x=>norm(x)===norm(c)?n:x):chapterBank[s].filter(x=>norm(x)!==norm(c));
  }
 }
 function mutateQuestionPlacements(t,e,s,c,next,remove){
  const n=native();if(!n)throw Error('Firebase storage is not available.');
  const qs=bank();let touched=0;
  qs.slice().forEach(q=>{
   const before=placements(q);
   const after=[];
   let changed=false;
   before.forEach(p=>{
    if(!same(p,t,e,s,c)){after.push(p);return;}
    changed=true;
    if(!remove)after.push(t==='exam'?Object.assign({},p,{exam:next}):t==='subject'?Object.assign({},p,{subject:next}):Object.assign({},p,{chapter:next}));
   });
   if(!changed)return;
   touched++;
   if(!after.length){callBridge('deleteQuestionRecord',String(q.id||''));return;}
   q.placements=after;
   q.folders=[...new Set(after.map(p=>p.exam).filter(Boolean))];
   q.exam=after[0].exam||q.exam||'';
   q.subject=after[0].subject||q.subject||'';
   q.chapter=after[0].chapter||'';
   callBridge('saveQuestionRecord',JSON.stringify(q));
  });
  return touched;
 }
 function affectedFolders(t,e,s,c){
  return cache().filter(f=>f&&same(f,t,e,s,c));
 }
 function writeRenamedFolders(t,e,s,c,n){
  const rows=affectedFolders(t,e,s,c);
  rows.forEach(f=>{
   const old=Object.assign({},f), x=Object.assign({},f);
   if(t==='exam')x.exam=n;else if(t==='subject')x.subject=n;else x.chapter=n;
   x.id=idOf(x.exam,x.subject,x.chapter);delete x.deleted;
   putFolder(x);
   tombstone(old.exam,old.subject,old.chapter);
  });
  if(t==='exam')putFolder(folderDoc(n,'__EXAM__',''));
  else if(t==='subject')putFolder(folderDoc(e,n,''));
  else putFolder(folderDoc(e,s,n));
  if(!rows.length)tombstone(e,t==='exam'?'__EXAM__':s,t==='chapter'?c:'');
 }
 function deleteFolderDocs(t,e,s,c){
  const rows=affectedFolders(t,e,s,c);
  rows.forEach(f=>tombstone(f.exam,f.subject,f.chapter));
  if(t==='exam'){
   const all=cache().filter(f=>f&&norm(f.exam)===norm(e));
   all.forEach(f=>tombstone(f.exam,f.subject,f.chapter));
   tombstone(e,'__EXAM__','');
  }else if(t==='subject'){
   cache().filter(f=>f&&norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)).forEach(f=>tombstone(f.exam,f.subject,f.chapter));
   tombstone(e,s,'');
  }else tombstone(e,s,c);
 }
 function refresh(t,e,s){
  window.rrbFolderMutationInProgress=false;
  const n=native();
  try{if(n&&n.loadQuestionFolders)n.loadQuestionFolders();if(n&&n.loadQuestionBank)n.loadQuestionBank();}catch(_){}
  setTimeout(()=>{
   try{
    if(t==='exam'&&window.renderExams)window.renderExams();
    else if(t==='subject'&&window.openExam)window.openExam(e);
    else if(t==='chapter'&&window.openSubject)window.openSubject(s);
   }catch(_){}
   window.dispatchEvent(new Event('rrb-folder-data-updated'));
   window.dispatchEvent(new Event('rrb-question-bank-updated'));
  },650);
 }
 function showDialog(title,html,buttons){
  let root=$('rrbLegacyCrudDialog');
  if(!root){root=document.createElement('div');root.id='rrbLegacyCrudDialog';root.innerHTML='<div class="rrb-lc-panel"><h3 id="rrbLegacyCrudTitle"></h3><div id="rrbLegacyCrudBody"></div><div id="rrbLegacyCrudActions"></div></div>';document.body.appendChild(root);}
  $('rrbLegacyCrudTitle').textContent=title;$('rrbLegacyCrudBody').innerHTML=html;$('rrbLegacyCrudActions').innerHTML='';
  buttons.forEach(b=>{const x=document.createElement('button');x.textContent=b.label;x.className=b.kind||'';x.onclick=b.run;$('rrbLegacyCrudActions').appendChild(x);});
  root.classList.add('open');
 }
 function closeDialog(){const x=$('rrbLegacyCrudDialog');if(x)x.classList.remove('open');}
 function inputDialog(title,initial,save){
  showDialog(title,'<input id="rrbLegacyCrudInput" maxlength="70" value="'+esc(initial)+'">',[{label:'Cancel',run:closeDialog},{label:'Save',kind:'primary',run:()=>{const v=$('rrbLegacyCrudInput').value.trim();if(!v)return;$('rrbLegacyCrudInput').disabled=true;save(v);}}]);
  $('rrbLegacyCrudInput').focus();$('rrbLegacyCrudInput').select();
 }
 function performRename(t,e,s,c,n){
  if(norm(n)===norm(t==='exam'?e:t==='subject'?s:c)){closeDialog();return;}
  window.rrbFolderMutationInProgress=true;
  try{
   mutateQuestionPlacements(t,e,s,c,n,false);
   writeRenamedFolders(t,e,s,c,n);
   setMapsAfterChange(t,e,s,c,n);
   closeDialog();refresh(t,t==='exam'?n:e,t==='chapter'?s:'');
  }catch(err){window.rrbFolderMutationInProgress=false;alert('Rename failed: '+(err.message||err));}
 }
 function performDelete(t,e,s,c){
  window.rrbFolderMutationInProgress=true;
  try{
   mutateQuestionPlacements(t,e,s,c,'',true);
   deleteFolderDocs(t,e,s,c);
   setMapsAfterChange(t,e,s,c,null);
   closeDialog();refresh(t,e,s);
  }catch(err){window.rrbFolderMutationInProgress=false;alert('Delete failed: '+(err.message||err));}
 }
 window.rrbFolderMenu=function(t,e,s,c){
  if(!isAdmin())return;
  const name=c||s||e;
  showDialog('Folder options: '+name,'<div class="rrb-lc-actions"><button id="rrbLcRename">Rename</button><button id="rrbLcEdit">Edit Icon</button><button id="rrbLcDelete" class="danger">Delete</button></div>',[{label:'Cancel',run:closeDialog}]);
  $('rrbLcRename').onclick=()=>inputDialog('Rename Folder',name,n=>showDialog('Confirm Rename','Rename <b>'+esc(name)+'</b> to <b>'+esc(n)+'</b>?',[{label:'Cancel',run:closeDialog},{label:'Confirm',kind:'primary',run:()=>performRename(t,e,s,c,n)}]));
  $('rrbLcDelete').onclick=()=>showDialog('Confirm Delete','Delete <b>'+esc(name)+'</b> and remove only its question placements?',[{label:'Cancel',run:closeDialog},{label:'Delete',kind:'danger',run:()=>performDelete(t,e,s,c)}]);
  $('rrbLcEdit').onclick=()=>{
   const old=cache().find(f=>f&&same({exam:f.exam,subject:f.subject,chapter:f.chapter},t,e,s,c));
   const current=old&&old.icon||'📁';
   showDialog('Edit Folder','<label>Folder icon / symbol</label><input id="rrbLegacyCrudIcon" maxlength="16" value="'+esc(current)+'">',[{label:'Cancel',run:closeDialog},{label:'Save',kind:'primary',run:()=>{
    const icon=$('rrbLegacyCrudIcon').value.trim()||'📁';
    try{window.rrbFolderMutationInProgress=true;putFolder(folderDoc(e,t==='exam'?'__EXAM__':s,t==='chapter'?c:'',{icon}));closeDialog();refresh(t,e,s);}catch(err){window.rrbFolderMutationInProgress=false;alert('Edit failed: '+(err.message||err));}
   }}]);
  };
 };
 const oldFolders=window.onQuestionFoldersLoaded;
 window.onQuestionFoldersLoaded=function(items){
  if(oldFolders)oldFolders.apply(this,arguments);
  const tombs=(Array.isArray(items)?items:[]).filter(f=>f&&f.deleted);
  if(!tombs.length)return;
  tombs.forEach(f=>{
   if(f.subject==='__EXAM__'){
    if(typeof exams!=='undefined'&&Array.isArray(exams))for(let i=exams.length-1;i>=0;i--)if(norm(exams[i][0])===norm(f.exam))exams.splice(i,1);
    if(typeof rrbSubjectMap!=='undefined')delete rrbSubjectMap[f.exam];
   }else if(f.chapter){
    if(typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[f.subject]))chapterBank[f.subject]=chapterBank[f.subject].filter(x=>norm(x)!==norm(f.chapter));
   }else if(f.subject&&typeof rrbSubjectMap!=='undefined'&&Array.isArray(rrbSubjectMap[f.exam])){
    rrbSubjectMap[f.exam]=rrbSubjectMap[f.exam].filter(x=>norm(x)!==norm(f.subject));
   }
  });
 };
 const css=document.createElement('style');css.textContent='#rrbLegacyCrudDialog{display:none;position:fixed;inset:0;z-index:1000000;background:rgba(8,18,35,.55);align-items:center;justify-content:center;padding:18px}#rrbLegacyCrudDialog.open{display:flex}#rrbLegacyCrudDialog .rrb-lc-panel{width:min(420px,100%);background:var(--card,#fff);color:var(--text,#172033);border:1px solid var(--line,#dce5f1);border-radius:18px;padding:20px;box-shadow:0 20px 60px #0003}#rrbLegacyCrudDialog h3{margin:0 0 14px;font-size:19px}#rrbLegacyCrudBody input{box-sizing:border-box;width:100%;padding:12px;border:1px solid var(--line,#ccd6e3);border-radius:10px;background:var(--input-bg,#f8fafc);color:inherit;font:inherit}#rrbLegacyCrudActions{display:flex;justify-content:flex-end;gap:9px;margin-top:18px}#rrbLegacyCrudActions button,#rrbLegacyCrudBody button{border:1px solid var(--line,#dce5f1);border-radius:10px;padding:10px 14px;background:var(--card,#fff);color:inherit;font-weight:700}#rrbLegacyCrudActions button.primary{background:#1457c5;color:white;border-color:#1457c5}#rrbLegacyCrudActions button.danger,#rrbLegacyCrudBody button.danger{background:#b42332;color:white;border-color:#b42332}#rrbLegacyCrudBody .rrb-lc-actions{display:grid;gap:8px}#rrbLegacyCrudBody .rrb-lc-actions button{width:100%;text-align:left;padding:13px}#rrbLegacyCrudBody .rrb-lc-actions button.danger{color:#b42332;background:transparent}html[data-rrb-theme=dark] #rrbLegacyCrudDialog .rrb-lc-panel{background:#111d2d;color:#f8fafc;border-color:#42536b}';
 document.head.appendChild(css);
 window.__rrbLegacyFolderCrudV2=true;
})();
</script>
"""
if "</body>" not in s: raise SystemExit("HTML closing body missing")
s=s.replace("</body>",js+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("PASS: legacy and Firebase folder CRUD v2 installed; legacy question fields normalize into placements and folder tombstones suppress deleted legacy folders.")
