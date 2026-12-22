from pathlib import Path

p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
tag='id="rrb-unified-exam-dialog-theme"'
if tag in s:
    raise SystemExit("Unified exam dialog theme already installed")

block=r"""
<style id="rrb-unified-exam-dialog-theme-css">
#rrbUnifiedDialog{position:fixed;inset:0;z-index:2147483646;display:none;align-items:center;justify-content:center;padding:20px;background:rgba(12,22,38,.50);backdrop-filter:blur(5px)}
#rrbUnifiedDialog.open{display:flex}
#rrbUnifiedDialog .rrb-unified-card{width:min(440px,100%);padding:22px;background:var(--card,#fff);color:var(--text,#17243a);border:1px solid var(--line,#dce5f1);border-radius:22px;box-shadow:0 24px 70px rgba(0,0,0,.26)}
#rrbUnifiedDialog .rrb-unified-title{font-size:20px;font-weight:800;letter-spacing:-.3px;margin:0 0 9px}
#rrbUnifiedDialog .rrb-unified-message{font-size:14px;line-height:1.6;color:var(--muted,#64748b);white-space:pre-wrap;overflow-wrap:anywhere;margin:0 0 18px}
#rrbUnifiedDialog .rrb-unified-input{width:100%;min-height:48px;border:1px solid var(--line,#dce5f1);border-radius:12px;background:var(--input-bg,#f8fafc);color:inherit;padding:12px 14px;font:inherit;outline:none}
#rrbUnifiedDialog .rrb-unified-input:focus{border-color:#3978d5;box-shadow:0 0 0 3px rgba(57,120,213,.13)}
#rrbUnifiedDialog .rrb-unified-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:20px}
#rrbUnifiedDialog .rrb-unified-btn{min-width:94px;border:1px solid var(--line,#dce5f1);border-radius:11px;padding:11px 16px;background:var(--card,#fff);color:var(--text,#17243a);font:inherit;font-weight:750}
#rrbUnifiedDialog .rrb-unified-btn.primary{background:#1457c5;border-color:#1457c5;color:#fff}
#rrbUnifiedDialog .rrb-unified-btn.danger{background:#b42332;border-color:#b42332;color:#fff}
html[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-card,html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-card,body[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-card,html.dark #rrbUnifiedDialog .rrb-unified-card,body.dark #rrbUnifiedDialog .rrb-unified-card,body.dark-theme #rrbUnifiedDialog .rrb-unified-card,.dark-mode #rrbUnifiedDialog .rrb-unified-card,html[data-bs-theme="dark"] #rrbUnifiedDialog .rrb-unified-card{background:#182235;color:#edf2fb;border-color:#34445c;box-shadow:0 24px 70px rgba(0,0,0,.55)}
html[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-message,html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-message,body[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-message,html.dark #rrbUnifiedDialog .rrb-unified-message,body.dark #rrbUnifiedDialog .rrb-unified-message,body.dark-theme #rrbUnifiedDialog .rrb-unified-message,.dark-mode #rrbUnifiedDialog .rrb-unified-message,html[data-bs-theme="dark"] #rrbUnifiedDialog .rrb-unified-message{color:#bdc9dc}
html[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn,html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn,body[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn,html.dark #rrbUnifiedDialog .rrb-unified-btn,body.dark #rrbUnifiedDialog .rrb-unified-btn,body.dark-theme #rrbUnifiedDialog .rrb-unified-btn,.dark-mode #rrbUnifiedDialog .rrb-unified-btn,html[data-bs-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn{background:#202d42;color:#edf2fb;border-color:#43536b}
html[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.primary,html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.primary,body[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.primary,html.dark #rrbUnifiedDialog .rrb-unified-btn.primary,body.dark #rrbUnifiedDialog .rrb-unified-btn.primary,body.dark-theme #rrbUnifiedDialog .rrb-unified-btn.primary,.dark-mode #rrbUnifiedDialog .rrb-unified-btn.primary,html[data-bs-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.primary{background:#2468d0;color:#fff;border-color:#2468d0}
html[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.danger,html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.danger,body[data-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.danger,html.dark #rrbUnifiedDialog .rrb-unified-btn.danger,body.dark #rrbUnifiedDialog .rrb-unified-btn.danger,body.dark-theme #rrbUnifiedDialog .rrb-unified-btn.danger,.dark-mode #rrbUnifiedDialog .rrb-unified-btn.danger,html[data-bs-theme="dark"] #rrbUnifiedDialog .rrb-unified-btn.danger{background:#c93645;color:#fff;border-color:#c93645}
@media(max-width:420px){#rrbUnifiedDialog{padding:15px}#rrbUnifiedDialog .rrb-unified-card{padding:19px;border-radius:19px}}

html[data-rrb-theme="dark"] #rrbUnifiedDialog .rrb-unified-input{background:#101a2a;color:#f8fafc;border-color:#465a76;color-scheme:dark}
</style>
<div id="rrbUnifiedDialog" role="dialog" aria-modal="true" aria-labelledby="rrbUnifiedTitle">
 <div class="rrb-unified-card"><h3 class="rrb-unified-title" id="rrbUnifiedTitle"></h3><p class="rrb-unified-message" id="rrbUnifiedMessage"></p><div id="rrbUnifiedBody"></div><div class="rrb-unified-actions" id="rrbUnifiedActions"></div></div>
</div>
<script id="rrb-unified-exam-dialog-theme">
(function(){
 const $=id=>document.getElementById(id), modal=$('rrbUnifiedDialog'), title=$('rrbUnifiedTitle'), message=$('rrbUnifiedMessage'), body=$('rrbUnifiedBody'), actions=$('rrbUnifiedActions');
 if(!modal)return;
 let pending=null, replaying=false;
 function close(){modal.classList.remove('open');pending=null;body.innerHTML='';}
 function show(t,m,fields,buttons){
  title.textContent=t;message.textContent=m||'';body.innerHTML=fields||'';actions.innerHTML='';
  buttons.forEach(x=>{const b=document.createElement('button');b.type='button';b.className='rrb-unified-btn '+(x.kind||'');b.textContent=x.label;b.addEventListener('click',x.run);actions.appendChild(b);});
  modal.classList.add('open');
 }
 function saveSubject(name){
  const exam=String(typeof currentExam!=='undefined'?currentExam:'').trim();
  if(!exam){show('Exam Folder Required','প্রথমে একটি Exam Folder খুলুন।','',[{label:'OK',kind:'primary',run:close}]);return;}
  const native=window.RRBAuth||window.Android||window.AndroidBridge||window.NativeBridge||window.AndroidInterface;
  if(!native||typeof native.saveQuestionFolder!=='function'){show('Save Failed','Folder storage service is unavailable. Please try again.','',[{label:'OK',kind:'primary',run:close}]);return;}
  const id=encodeURIComponent(exam+'|'+name+'|').replace(/%/g,'_');
  try{
   native.saveQuestionFolder(JSON.stringify({id:id,exam:exam,subject:name,chapter:'',icon:'📁'}));
   if(!window.rrbFolderCache)window.rrbFolderCache=[];
   const old=window.rrbFolderCache.findIndex(f=>f&&f.id===id), item={id:id,exam:exam,subject:name,chapter:'',icon:'📁'};
   if(old>=0)window.rrbFolderCache[old]=item;else window.rrbFolderCache.push(item);
   if(!window.rrbSubjectMap)window.rrbSubjectMap={};
   if(!Array.isArray(window.rrbSubjectMap[exam]))window.rrbSubjectMap[exam]=[];
   if(!window.rrbSubjectMap[exam].some(x=>String(x).trim().toLowerCase()===name.toLowerCase()))window.rrbSubjectMap[exam].push(name);
   close();
   setTimeout(()=>{if(typeof window.openExam==='function')window.openExam(exam);if(typeof window.rrbRefreshStableExamFolders==='function')window.rrbRefreshStableExamFolders();},250);
  }catch(err){show('Save Failed',String(err&&err.message||err),'',[{label:'OK',kind:'primary',run:close}]);}
 }
 window.rrbAddSubject=function(){
  const exam=String(typeof currentExam!=='undefined'?currentExam:'').trim();
  if(!exam)return;
  show('New Subject Folder','Create a subject folder inside '+exam+'.','<input id="rrbUnifiedSubjectName" class="rrb-unified-input" type="text" maxlength="70" autocomplete="off" placeholder="New Subject Name">',[
   {label:'Cancel',run:close},
   {label:'Continue',kind:'primary',run:()=>{
    const field=$('rrbUnifiedSubjectName'), name=String(field&&field.value||'').trim();
    if(!name){if(field)field.focus();return;}
    show('Confirm Save','Create the new folder “'+name+'” inside '+exam+'?','',[
     {label:'Cancel',run:close},
     {label:'Confirm Save',kind:'primary',run:()=>saveSubject(name)}
    ]);
   }}
  ]);
  const field=$('rrbUnifiedSubjectName');if(field)field.focus();
 };
 window.rrbAddChapter=function(){
  const exam=String(typeof currentExam!=='undefined'?currentExam:'').trim();
  const subject=String(typeof currentSubject!=='undefined'?currentSubject:'').trim();
  if(!exam||!subject)return;
  show('New Chapter Folder','Create a chapter folder inside '+subject+'.','<input id="rrbUnifiedChapterName" class="rrb-unified-input" type="text" maxlength="70" autocomplete="off" placeholder="New Chapter Name">',[
   {label:'Cancel',run:close},
   {label:'Continue',kind:'primary',run:()=>{
    const field=$('rrbUnifiedChapterName'), name=String(field&&field.value||'').trim();
    if(!name){if(field)field.focus();return;}
    show('Confirm Save','Create the new chapter “'+name+'” inside '+subject+'?','',[
     {label:'Cancel',run:close},
     {label:'Confirm Save',kind:'primary',run:()=>saveChapter(name)}
    ]);
   }}
  ]);
  const field=$('rrbUnifiedChapterName');if(field)field.focus();
 };
 function saveChapter(name){
  const exam=String(typeof currentExam!=='undefined'?currentExam:'').trim();
  const subject=String(typeof currentSubject!=='undefined'?currentSubject:'').trim();
  const n=window.RRBAuth||window.Android||window.AndroidBridge||window.NativeBridge||window.AndroidInterface;
  if(!exam||!subject){show('Folder Required','প্রথমে একটি Exam ও Subject Folder খুলুন।','',[{label:'OK',kind:'primary',run:close}]);return;}
  if(!n||typeof n.saveQuestionFolder!=='function'){show('Save Failed','Folder storage service is unavailable. Please try again.','',[{label:'OK',kind:'primary',run:close}]);return;}
  const list=(typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[subject]))?chapterBank[subject]:[];
  if(list.some(x=>String(x).trim().toLocaleLowerCase()===name.toLocaleLowerCase())){
   show('Chapter Already Exists','এই Subject-এ একই নামে Chapter আগে থেকেই আছে।','',[{label:'OK',kind:'primary',run:close}]);return;
  }
  const id=encodeURIComponent(exam+'|'+subject+'|'+name).replace(/%/g,'_');
  try{
   n.saveQuestionFolder(JSON.stringify({id:id,exam:exam,subject:subject,chapter:name,icon:'📁'}));
   if(!window.rrbFolderCache)window.rrbFolderCache=[];
   const old=window.rrbFolderCache.findIndex(f=>f&&f.id===id), item={id:id,exam:exam,subject:subject,chapter:name,icon:'📁'};
   if(old>=0)window.rrbFolderCache[old]=item;else window.rrbFolderCache.push(item);
   if(typeof chapterBank!=='undefined'){
    if(!Array.isArray(chapterBank[subject]))chapterBank[subject]=[];
    if(!chapterBank[subject].some(x=>String(x).trim().toLocaleLowerCase()===name.toLocaleLowerCase()))chapterBank[subject].push(name);
   }
   close();
   setTimeout(()=>{
    try{if(n.loadQuestionFolders)n.loadQuestionFolders();if(n.loadQuestionBank)n.loadQuestionBank();}catch(_){}
    if(typeof window.openSubject==='function')window.openSubject(subject);
    window.dispatchEvent(new Event('rrb-folder-data-updated'));
    window.dispatchEvent(new Event('rrb-question-bank-updated'));
   },180);
  }catch(err){show('Save Failed',String(err&&err.message||err),'',[{label:'OK',kind:'primary',run:close}]);}
 }
 // Intercept click handlers that call window.confirm (Exit Exam / Submit Exam).
 // The original action is replayed only after the user confirms, so cancellation is safe.
 document.addEventListener('click',function(ev){
  if(replaying||!ev.isTrusted)return;
  const target=ev.target&&ev.target.closest?ev.target.closest('button,[role="button"],input[type="button"],input[type="submit"]'):null;
  if(!target||!target.isConnected||modal.contains(target))return;
  const page=$('testPage');if(!page||page.classList.contains('hidden')||!page.contains(target))return;
  ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();
  let promptText=null, originalConfirm=window.confirm;
  window.confirm=function(text){promptText=String(text||'');return false;};
  replaying=true;
  try{target.click();}catch(err){console.error(err);}finally{replaying=false;window.confirm=originalConfirm;}
  if(promptText!==null){
   const lower=(String(target.innerText||target.value||'')+' '+promptText).toLowerCase();
   const isSubmit=/submit|জমা/.test(lower), isExit=/exit|quit|leave|বের|বন্ধ/.test(lower);
   const heading=isSubmit?'Submit Exam?':isExit?'Exit Exam?':'Confirm Action';
   const confirmLabel=isSubmit?'Submit Exam':isExit?'Exit Exam':'Confirm';
   pending=()=>{let old=window.confirm;window.confirm=()=>true;replaying=true;try{target.click();}finally{replaying=false;window.confirm=old;close();}};
   show(heading,promptText,'',[
    {label:'Cancel',run:close},
    {label:confirmLabel,kind:isExit?'danger':'primary',run:()=>{const fn=pending;pending=null;if(fn)fn();}}
   ]);
  }
 },true);
 modal.addEventListener('click',ev=>{if(ev.target===modal)close();});
 document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&modal.classList.contains('open'))close();});
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("HTML closing body tag missing")
s=s.replace("</body>",block+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert tag in p.read_text(encoding="utf-8")
print("PASS: themed Add Subject, Exit Exam and Submit Exam dialogs installed")
