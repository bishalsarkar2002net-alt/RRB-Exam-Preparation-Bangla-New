from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
tag = 'id="rrb-final-folder-file-crud-repair"'
if tag in s:
    a = s.index('<script ' + tag + '>')
    b = s.index('</script>', a) + len('</script>')
    s = s[:a] + s[b:]

js = r"""
<script id="rrb-final-folder-file-crud-repair">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const native=()=>window.RRBAuth||null;
 const bank=()=>typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:(Array.isArray(window.questionBank)?window.questionBank:[]);
 const norm=v=>String(v==null?'':v).normalize('NFKC').trim().toLocaleLowerCase().replace(/\s+/g,' ');
 const folderId=(e,s,c)=>encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');
 const role=()=>{const r=window.rrbQuestionAdminState||{},sw=$('rrbAdminThemeSwitch');return !!(r.admin&&r.verified&&sw&&sw.getAttribute('aria-checked')==='true'&&document.documentElement.getAttribute('data-rrb-admin-theme'));};
 const placements=q=>Array.isArray(q.placements)&&q.placements.length?q.placements:[{exam:q.exam||'',subject:q.subject||'',chapter:q.chapter||''}];
 const esc=v=>String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function same(p,type,e,s,c){return type==='exam'?p.exam===e:type==='subject'?p.exam===e&&norm(p.subject)===norm(s):p.exam===e&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c);}
 function refresh(e,s){
  const n=native();
  try{if(n&&n.loadQuestionFolders)n.loadQuestionFolders();if(n&&n.loadQuestionBank)n.loadQuestionBank();}catch(_){}
  setTimeout(()=>{try{if(e&&window.openExam)window.openExam(e);if(s&&$('subjectPage')&&!$('subjectPage').classList.contains('hidden')&&window.openSubject)window.openSubject(s);}catch(_){}window.dispatchEvent(new Event('rrb-question-bank-updated'));},180);
 }
 function saveChangedQuestion(q,ps){
  const n=native();if(!n)throw Error('Question storage service is unavailable.');
  q.placements=ps;q.folders=[...new Set(ps.map(p=>p.exam).filter(Boolean))];
  if(ps.length){q.exam=ps[0].exam;q.subject=ps[0].subject||'';q.chapter=ps[0].chapter||'';n.saveQuestionRecord(JSON.stringify(q));}
  else n.deleteQuestionRecord(q.id);
 }
 function mutateQuestions(type,e,s,c,next,remove){
  const qs=bank(),n=native();if(!n)throw Error('Firebase connection is unavailable.');
  qs.slice().forEach(q=>{
   let changed=false;
   const ps=placements(q).reduce((out,p)=>{
    if(!same(p,type,e,s,c)){out.push(p);return out;}
    changed=true;if(!remove)out.push(type==='exam'?Object.assign({},p,{exam:next}):type==='subject'?Object.assign({},p,{subject:next}):Object.assign({},p,{chapter:next}));
    return out;
   },[]);
   if(changed)saveChangedQuestion(q,ps);
  });
 }
 function matchingFolders(type,e,s,c){
  return (window.rrbFolderCache||[]).filter(f=>f&&same(f,type,e,s,c));
 }
 function writeFolder(f){
  const n=native();if(!n||!n.saveQuestionFolder)throw Error('Folder storage service is unavailable.');
  n.saveQuestionFolder(JSON.stringify(f));
 }
 function deleteFolder(id){const n=native();if(!n||!n.deleteQuestionFolder)throw Error('Folder storage service is unavailable.');n.deleteQuestionFolder(id);}
 function renameFolder(type,e,s,c,newName){
  const rows=matchingFolders(type,e,s,c),oldName=type==='exam'?e:type==='subject'?s:c;
  mutateQuestions(type,e,s,c,newName,false);
  rows.forEach(f=>{
   const oldId=f.id||folderId(f.exam,f.subject,f.chapter),next=Object.assign({},f);
   if(type==='exam')next.exam=newName;else if(type==='subject')next.subject=newName;else next.chapter=newName;
   next.id=folderId(next.exam,next.subject,next.chapter);writeFolder(next);deleteFolder(oldId);
  });
  if(!rows.length){
   const next={exam:type==='exam'?newName:e,subject:type==='subject'?newName:(s||'__EXAM__'),chapter:type==='chapter'?newName:'',icon:'📁'};
   next.id=folderId(next.exam,next.subject,next.chapter);writeFolder(next);
  }
  if(type==='subject'&&window.rrbSubjectMap&&Array.isArray(window.rrbSubjectMap[e]))window.rrbSubjectMap[e]=window.rrbSubjectMap[e].map(x=>norm(x)===norm(oldName)?newName:x);
  if(type==='chapter'&&typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[s]))chapterBank[s]=chapterBank[s].map(x=>norm(x)===norm(oldName)?newName:x);
  refresh(type==='exam'?newName:e,type==='chapter'?s:'');
 }
 function deleteFolderTree(type,e,s,c){
  mutateQuestions(type,e,s,c,'',true);
  matchingFolders(type,e,s,c).forEach(f=>deleteFolder(f.id||folderId(f.exam,f.subject,f.chapter)));
  if(type==='subject'&&window.rrbSubjectMap&&Array.isArray(window.rrbSubjectMap[e]))window.rrbSubjectMap[e]=window.rrbSubjectMap[e].filter(x=>norm(x)!==norm(s));
  if(type==='chapter'&&typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[s]))chapterBank[s]=chapterBank[s].filter(x=>norm(x)!==norm(c));
  refresh(e,type==='chapter'?s:'');
 }
 function editFolderIcon(type,e,s,c){
  const current=matchingFolders(type,e,s,c)[0]||{};
  const icon=prompt('Folder icon (emoji or symbol):',current.icon||'📁');
  if(icon===null)return;
  const f=Object.assign({},current,{exam:e,subject:type==='exam'?'__EXAM__':s,chapter:type==='chapter'?c:'',icon:icon.trim()||'📁'});
  f.id=f.id||folderId(f.exam,f.subject,f.chapter);writeFolder(f);refresh(e,s);
 }
 window.rrbFolderMenu=function(type,e,s,c){
  if(!role())return;
  const name=type==='exam'?e:type==='subject'?s:c;
  const choice=prompt('Folder: '+name+'\nR = Rename\nE = Edit icon\nM = Move\nD = Delete');
  if(!choice)return;
  const action=choice.trim().toLowerCase();
  try{
   if(action==='r'){
    const value=prompt('New folder name:',name);if(!value||!value.trim()||norm(value)===norm(name))return;
    renameFolder(type,e,s,c,value.trim());
   }else if(action==='e')editFolderIcon(type,e,s,c);
   else if(action==='d'){
    if(!confirm('Delete "'+name+'" and remove its question placement from this folder?'))return;
    deleteFolderTree(type,e,s,c);
   }else if(action==='m'){
    if(type==='exam'){alert('Exam folder move is not supported.');return;}
    const ne=prompt('Destination Exam:',e);if(!ne||!ne.trim())return;
    const ns=type==='subject'?prompt('Destination Subject:',s):prompt('Destination Subject:',s);
    if(!ns||!ns.trim())return;
    const nc=type==='chapter'?prompt('Destination Chapter:',c):'';
    if(type==='chapter'&&(!nc||!nc.trim()))return;
    const rows=matchingFolders(type,e,s,c);
    bank().slice().forEach(q=>{
     let changed=false;const ps=placements(q).map(p=>{if(!same(p,type,e,s,c))return p;changed=true;return Object.assign({},p,{exam:ne.trim(),subject:ns.trim(),...(type==='chapter'?{chapter:nc.trim()}:{})});});
     if(changed)saveChangedQuestion(q,ps);
    });
    rows.forEach(f=>{const old=f.id||folderId(f.exam,f.subject,f.chapter),x=Object.assign({},f,{exam:ne.trim(),subject:ns.trim()});if(type==='chapter')x.chapter=nc.trim();x.id=folderId(x.exam,x.subject,x.chapter);writeFolder(x);deleteFolder(old);});
    refresh(ne.trim(),ns.trim());
   }else alert('R, E, M অথবা D লিখুন।');
  }catch(err){alert('পরিবর্তন সম্পন্ন হয়নি: '+(err&&err.message?err.message:String(err)));}
 };
 // Question-bank entries are the files shown inside chapter folders. Support rename as well as edit/delete.
 const priorQuestionMenu=window.rrbContextQuestionMenu;
 window.rrbContextQuestionMenu=function(id){
  if(!role())return;
  const q=bank().find(x=>String(x.id)===String(id));if(!q)return;
  const action=prompt('Question file: '+String(q.question||'').slice(0,90)+'\\nR = Rename\\nE = Edit\\nD = Delete\\nM = Move\\nP = Publish / Unpublish');
  if(!action)return;
  const a=action.trim().toLowerCase();
  if(a==='r'){
   const value=prompt('নতুন File / Question নাম লিখুন:',q.question||'');
   if(!value||!value.trim())return;
   q.question=value.trim();
   const n=native();if(!n||!n.saveQuestionRecord){alert('Firebase storage is unavailable.');return;}
   n.saveQuestionRecord(JSON.stringify(q));
   return;
  }
  if(priorQuestionMenu)priorQuestionMenu(id);
 };
 // Every question/file entry receives a compact three-dot menu while Admin Mode is on.
 function decorateQuestionFiles(){
  const on=role();
  document.querySelectorAll('.adm-question').forEach(card=>{
   let id=card.getAttribute('data-question-id');
   if(!id){const b=card.querySelector('[onclick*="adminEditQuestion"],[onclick*="adminDeleteQuestion"]');if(b){const m=(b.getAttribute('onclick')||'').match(/['"]([^'"]+)['"]/);if(m)id=m[1];}}
   if(!id)return;
   let menu=card.querySelector('.rrb-question-file-menu');
   if(!on){if(menu)menu.remove();return;}
   if(menu)return;
   menu=document.createElement('button');menu.type='button';menu.className='rrb-admin-dot rrb-question-file-menu';menu.textContent='⋮';menu.setAttribute('aria-label','Question file options');
   menu.addEventListener('click',ev=>{ev.preventDefault();ev.stopPropagation();window.rrbContextQuestionMenu(id);});
   card.appendChild(menu);
  });
 }
 const css=document.createElement('style');css.textContent='.adm-question{position:relative}.rrb-question-file-menu{position:absolute;right:5px;top:5px;width:34px;min-width:34px;min-height:34px;border:0;background:transparent;color:var(--text,#172033);font-size:22px;border-radius:8px}.rrb-question-file-menu:active{background:var(--line,#e2e8f0)}html[data-rrb-theme="dark"] .rrb-question-file-menu{color:#f8fafc}';document.head.appendChild(css);
 const observer=new MutationObserver(()=>{if(!window.__rrbFileCrudQueued){window.__rrbFileCrudQueued=true;requestAnimationFrame(()=>{window.__rrbFileCrudQueued=false;decorateQuestionFiles();});}});
 if(document.documentElement)observer.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-checked','data-rrb-admin-theme']});
 const prevBank=window.onQuestionBankLoaded;window.onQuestionBankLoaded=function(){if(prevBank)prevBank.apply(this,arguments);setTimeout(decorateQuestionFiles,80);};
 const prevAdmin=window.onQuestionAdminState;window.onQuestionAdminState=function(v){if(prevAdmin)prevAdmin.apply(this,arguments);setTimeout(decorateQuestionFiles,80);};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(decorateQuestionFiles,250));else setTimeout(decorateQuestionFiles,250);
 window.__rrbFinalFolderFileCrudRepair=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("HTML closing body tag missing")
s=s.replace("</body>",js+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert tag in p.read_text(encoding="utf-8")
print("PASS: final unified folder/file CRUD menu and question-file menu installed")
