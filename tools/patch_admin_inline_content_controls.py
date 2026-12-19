from pathlib import Path

ROOT = Path("app/src/main")
hp = ROOT / "assets/index.html"
jp = ROOT / "java/com/rrbexam/bangla/MainActivity.java"
h = hp.read_text(encoding="utf-8")
j = jp.read_text(encoding="utf-8")

if 'id="rrb-admin-inline-content-controls"' in h:
    raise SystemExit("Admin inline content controls already applied")

css = r"""
<style id="rrb-admin-inline-content-controls-css">
/* Put the compact menu inside the existing Exam/Folder card. */
.rrb-admin-folder-row {
  position: relative !important;
  display: block !important;
  width: 100% !important;
  min-width: 0 !important;
  margin: 7px 0 !important;
}
.rrb-admin-folder-row > .exam,
.rrb-admin-folder-row > .subject {
  display: flex !important;
  box-sizing: border-box !important;
  width: 100% !important;
  min-width: 0 !important;
  padding-right: 52px !important;
}
.rrb-admin-folder-row > .rrb-admin-dot {
  position: absolute !important;
  z-index: 4 !important;
  top: 50% !important;
  right: 8px !important;
  transform: translateY(-50%) !important;
  width: 30px !important;
  min-width: 30px !important;
  height: 34px !important;
  min-height: 34px !important;
  padding: 0 !important;
  margin: 0 !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  border: 0 !important;
  border-radius: 7px !important;
  background: transparent !important;
  box-shadow: none !important;
  color: var(--text, #172033) !important;
  font-size: 22px !important;
  line-height: 1 !important;
}
.rrb-admin-folder-row > .rrb-admin-dot:active {
  background: rgba(100,116,139,.14) !important;
}
.rrb-folder-count {
  display: block !important;
  margin-top: 4px !important;
  color: var(--muted, #64748b) !important;
  font-size: 11px !important;
  line-height: 1.35 !important;
  font-weight: 500 !important;
  overflow-wrap: anywhere !important;
}
.rrb-admin-folder-row > .subject > .rrb-folder-count,
.rrb-admin-folder-row > .exam > .rrb-folder-count {
  padding-right: 3px !important;
}
</style>
"""
if "</head>" not in h:
    raise SystemExit("HTML head closing tag missing")
h = h.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="rrb-admin-inline-content-controls">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const native=()=>window.RRBAuth||null;
 const admin=()=>{
  const role=!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin);
  const sw=$('rrbAdminThemeSwitch');
  return role&&!!sw&&sw.getAttribute('aria-checked')==='true'&&!!document.documentElement.getAttribute('data-rrb-admin-theme');
 };
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const folderId=(e,s,c)=>encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');
 const bank=()=>typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:[];
 const placements=q=>{
  if(Array.isArray(q.placements)&&q.placements.length)return q.placements.map(p=>Object.assign({},p));
  const exams=Array.isArray(q.folders)&&q.folders.length?q.folders:[q.exam||''];
  return exams.filter(Boolean).map(e=>({exam:e,subject:q.subject||'',chapter:q.chapter||''}));
 };
 function questionMatches(q,type,e,s,c){
  return placements(q).some(p=>type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c);
 }
 function countFor(type,e,s,c){
  return bank().filter(q=>(admin()||q.published!==false)&&questionMatches(q,type,e,s,c)).length;
 }
 function uniqueChapters(e,s){
  const out=[];
  (window.rrbFolderCache||[]).forEach(f=>{if(f.exam===e&&f.subject===s&&f.chapter)out.push(f.chapter);});
  bank().forEach(q=>placements(q).forEach(p=>{if(p.exam===e&&p.subject===s&&p.chapter)out.push(p.chapter);}));
  if(typeof chapterBank!=='undefined'&&Array.isArray(chapterBank[s]))out.push(...chapterBank[s]);
  return [...new Set(out.filter(Boolean))];
 }
 function uniqueSubjects(e){
  const out=[];
  if(typeof rrbSubjectMap!=='undefined'&&Array.isArray(rrbSubjectMap[e]))out.push(...rrbSubjectMap[e]);
  (window.rrbFolderCache||[]).forEach(f=>{if(f.exam===e&&f.subject&&f.subject!=='__EXAM__')out.push(f.subject);});
  bank().forEach(q=>placements(q).forEach(p=>{if(p.exam===e&&p.subject)out.push(p.subject);}));
  return [...new Set(out.filter(Boolean))];
 }
 function addCount(card,label){
  if(!card)return;
  let node=card.querySelector(':scope > .rrb-folder-count');
  if(!node){node=document.createElement('small');node.className='rrb-folder-count';card.appendChild(node);}
  if(node.textContent!==label)node.textContent=label;
 }
 function refreshCounts(){
  const examGrid=$('examGrid');
  if(examGrid){
   examGrid.querySelectorAll('.rrb-admin-folder-row').forEach(row=>{
    const card=row.querySelector(':scope > .exam');if(!card)return;
    const name=(card.querySelector('strong')||card).textContent.trim();
    const qs=countFor('exam',name,'','');
    const subjects=uniqueSubjects(name).length;
    addCount(card,subjects+' Subjects • '+qs+' Questions');
   });
   examGrid.querySelectorAll(':scope > button.exam').forEach(card=>{
    const name=(card.querySelector('strong')||card).textContent.trim();
    addCount(card,countFor('exam',name,'','')+' Questions');
   });
  }
  const subjectGrid=$('subjectGrid');
  if(subjectGrid){
   subjectGrid.querySelectorAll('.rrb-admin-folder-row, :scope > button.subject').forEach(row=>{
    const card=row.matches('button.subject')?row:row.querySelector(':scope > .subject');
    if(!card)return;
    const name=(card.querySelector('b')||card).textContent.replace(/^📁\s*/,'').trim();
    const chapters=uniqueChapters(currentExam,name);
    addCount(card,chapters.length+' Chapters • '+countFor('subject',currentExam,name,'')+' Questions');
   });
  }
  const chapterGrid=$('chapterGrid');
  if(chapterGrid){
   chapterGrid.querySelectorAll('.rrb-admin-folder-row, :scope > button.subject').forEach(row=>{
    const card=row.matches('button.subject')?row:row.querySelector(':scope > .subject');
    if(!card)return;
    const name=(card.querySelector('b')||card).textContent.replace(/^📁\s*/,'').trim();
    addCount(card,countFor('chapter',currentExam,currentSubject,name)+' Questions');
   });
  }
 }
 const oldFolderMenu=window.rrbFolderMenu;
 function saveQuestion(q,nextPlacements){
  q.placements=nextPlacements;
  q.folders=[...new Set(nextPlacements.map(p=>p.exam).filter(Boolean))];
  if(nextPlacements.length){
   q.exam=nextPlacements[0].exam;q.subject=nextPlacements[0].subject||'';q.chapter=nextPlacements[0].chapter||'';
  }
  if(native())native().saveQuestionRecord(JSON.stringify(q));
 }
 function moveFolder(type,e,s,c){
  if(!admin()||!native())return;
  let toExam=e,toSubject=s||'',toChapter=c||'';
  const ask=(label,def)=>prompt(label,def||'');
  if(type==='exam'){
   alert('Exam folders are top-level. Use Rename to change an Exam name; Move is available for Subjects, Chapters and Questions.');
   return;
  }else if(type==='subject'){
   toExam=ask('Destination Exam:',e);if(!toExam||!toExam.trim())return;toExam=toExam.trim();
   toSubject=ask('Destination Subject name:',s);if(!toSubject||!toSubject.trim())return;toSubject=toSubject.trim();
  }else{
   toExam=ask('Destination Exam:',e);if(!toExam||!toExam.trim())return;toExam=toExam.trim();
   toSubject=ask('Destination Subject:',s);if(!toSubject||!toSubject.trim())return;toSubject=toSubject.trim();
   toChapter=ask('Destination Chapter:',c);if(!toChapter||!toChapter.trim())return;toChapter=toChapter.trim();
  }
  const scope=(window.rrbFolderCache||[]).filter(f=>type==='exam'?f.exam===e:type==='subject'?f.exam===e&&f.subject===s:f.exam===e&&f.subject===s&&f.chapter===c);
  const affected=bank().filter(q=>questionMatches(q,type,e,s,c));
  if(!confirm('Move '+(scope.length||1)+' folder record(s) and '+affected.length+' question(s) to the selected destination?'))return;
  affected.forEach(q=>{
   const next=placements(q).map(p=>{
    const hit=type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c;
    if(!hit)return p;
    return type==='exam'?Object.assign({},p,{exam:toExam}):type==='subject'?Object.assign({},p,{exam:toExam,subject:toSubject}):Object.assign({},p,{exam:toExam,subject:toSubject,chapter:toChapter});
   });
   saveQuestion(q,next);
  });
  scope.forEach(f=>{
   const moved=Object.assign({},f);
   if(type==='exam')moved.exam=toExam;
   else if(type==='subject'){moved.exam=toExam;moved.subject=toSubject;}
   else {moved.exam=toExam;moved.subject=toSubject;moved.chapter=toChapter;}
   moved.id=folderId(moved.exam,moved.subject,moved.chapter);
   native().saveQuestionFolder(JSON.stringify(moved));
   native().deleteQuestionFolder(f.id||folderId(f.exam,f.subject,f.chapter));
  });
  if(!scope.length){
   native().deleteQuestionFolder(folderId(e,s,c));
   native().saveQuestionFolder(JSON.stringify({id:folderId(toExam,toSubject,toChapter),exam:toExam,subject:toSubject,chapter:toChapter}));
  }
  setTimeout(()=>{native().loadQuestionBank();native().loadQuestionFolders();refreshCounts();},350);
 }
 window.rrbFolderMenu=function(type,e,s,c){
  if(!admin())return;
  const action=prompt('Folder options:\nR = Rename\nM = Move\nD = Delete');
  if(!action)return;
  if(action.trim().toLowerCase()==='m'){moveFolder(type,e,s,c);return;}
  if(action.trim().toLowerCase()==='r'||action.trim().toLowerCase()==='d'){
   if(typeof oldFolderMenu==='function')oldFolderMenu(type,e,s,c);
   return;
  }
  alert('R, M অথবা D লিখুন।');
 };
 window.rrbContextQuestionMenu=function(id){
  if(!admin())return;
  const q=bank().find(x=>String(x.id)===String(id));if(!q)return;
  const action=prompt('Question options:\nE = Edit\nM = Move\nD = Delete\nP = Publish / Unpublish\nC = Duplicate');
  if(!action)return;
  const a=action.trim().toLowerCase();
  if(a==='e'){if(window.rrbOpenContextQuestion)window.rrbOpenContextQuestion(currentExam,currentSubject,currentChapter,id);}
  else if(a==='d'){if(confirm('এই প্রশ্নটি স্থায়ীভাবে Delete করবেন?'))window.adminDeleteQuestion(id);}
  else if(a==='m'){
   const exam=prompt('Move Question to Exam:',currentExam);if(!exam||!exam.trim())return;
   const subject=prompt('Move Question to Subject:',currentSubject);if(!subject||!subject.trim())return;
   const chapter=prompt('Move Question to Chapter:',currentChapter);if(!chapter||!chapter.trim())return;
   const next=placements(q);
   const selected=next.filter(p=>p.exam===currentExam&&p.subject===currentSubject&&p.chapter===currentChapter);
   const keep=next.filter(p=>!(p.exam===currentExam&&p.subject===currentSubject&&p.chapter===currentChapter));
   const source=selected.length?selected:[{exam:currentExam,subject:currentSubject,chapter:currentChapter}];
   source.forEach(p=>keep.push(Object.assign({},p,{exam:exam.trim(),subject:subject.trim(),chapter:chapter.trim()})));
   if(confirm('Move this question to '+exam.trim()+' → '+subject.trim()+' → '+chapter.trim()+'?'))saveQuestion(q,keep);
  }else if(a==='p'){
   q.published=q.published===false;
   if(native())native().saveQuestionRecord(JSON.stringify(q));
  }else if(a==='c'){
   if(window.rrbOpenContextQuestion)window.rrbOpenContextQuestion(currentExam,currentSubject,currentChapter,id);
   setTimeout(()=>{if($('admQuestionId'))$('admQuestionId').value='';if($('admEditorTitle'))$('admEditorTitle').textContent='Duplicate Question';},250);
  }else alert('E, M, D, P অথবা C লিখুন।');
 };
 const oldBankLoaded=window.onQuestionBankLoaded;
 window.onQuestionBankLoaded=function(items,synced){
  if(oldBankLoaded)oldBankLoaded.apply(this,arguments);
  setTimeout(refreshCounts,100);
 };
 const oldFoldersLoaded=window.onQuestionFoldersLoaded;
 window.onQuestionFoldersLoaded=function(items){
  if(oldFoldersLoaded)oldFoldersLoaded.apply(this,arguments);
  setTimeout(refreshCounts,100);
 };
 function syncAdminControls(){
  const on=admin();
  document.querySelectorAll('.rrb-admin-dot,.rrb-admin-add,#rrbAddExamBtn,.rrb-context-question-menu,.rrb-context-add,#rrbChapterAddQuestion').forEach(el=>{
   if(el.id==='rrbAddExamBtn'||el.classList.contains('rrb-admin-dot')||el.classList.contains('rrb-context-question-menu'))el.style.display=on?'inline-flex':'none';
   else el.style.display=on?'block':'none';
  });
 }
 const oldAdminState=window.onQuestionAdminState;
 window.onQuestionAdminState=function(v){if(oldAdminState)oldAdminState.apply(this,arguments);setTimeout(syncAdminControls,0);setTimeout(refreshCounts,100);};
 const observer=new MutationObserver(()=>{syncAdminControls();if(window.__rrbCountQueued)return;window.__rrbCountQueued=true;requestAnimationFrame(()=>{window.__rrbCountQueued=false;refreshCounts();});});
 if(document.documentElement)observer.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-checked','data-rrb-admin-theme']});
 document.addEventListener('DOMContentLoaded',()=>{setTimeout(refreshCounts,250);setTimeout(syncAdminControls,250);});
 const oldLogin=window.rrbAccountLoggedIn;
 if(oldLogin)window.rrbAccountLoggedIn=function(){const r=oldLogin.apply(this,arguments);setTimeout(()=>{if(native()){native().loadQuestionFolders();native().startQuestionFolderListener();native().startPublishedQuestionListener();}refreshCounts();},450);return r;};
 try{if(native()){native().loadQuestionFolders();native().startQuestionFolderListener();}}catch(e){}
 setInterval(()=>{refreshCounts();syncAdminControls();},30000);
})();
</script>
"""
if "</body>" not in h:
    raise SystemExit("HTML body closing tag missing")
h = h.replace("</body>", js + "\n</body>", 1)

# Add a Firestore real-time listener for folder metadata so moves/renames are
# reflected in all connected accounts without waiting for a manual refresh.
if "public void startQuestionFolderListener()" not in j:
    marker = "private class FirebaseBridge {"
    a = j.find(marker)
    if a < 0:
        raise SystemExit("FirebaseBridge class not found")
    opening = j.find("{", a)
    depth = 0
    close = -1
    in_string = False
    escaped = False
    for i in range(opening, len(j)):
        ch = j[i]
        if in_string:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == '"': in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                close = i
                break
    if close < 0:
        raise SystemExit("FirebaseBridge closing brace not found")
    methods = r"""
        private com.google.firebase.firestore.ListenerRegistration questionFolderRegistration;

        @JavascriptInterface
        public void startQuestionFolderListener() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) {
                    callJs("window.onQuestionFoldersLoaded([]);");
                    return;
                }
                if (questionFolderRegistration != null) questionFolderRegistration.remove();
                questionFolderRegistration = firestore.collection("questionFolders")
                    .addSnapshotListener((snap, error) -> {
                        if (error != null || snap == null) return;
                        callJs("window.onQuestionFoldersLoaded(" + snapshotArray(snap) + ");");
                    });
            });
        }
"""
    j = j[:close] + methods + "\n" + j[close:]


# Final Admin Mode visibility and action-sheet correction.
fix = r"""
<style id="rrb-admin-mode-menu-visibility-fix">
html:not([data-rrb-admin-theme]) .rrb-admin-dot,
html:not([data-rrb-admin-theme]) .rrb-admin-add,
html:not([data-rrb-admin-theme]) #rrbAddExamBtn,
html:not([data-rrb-admin-theme]) .rrb-context-question-menu,
html:not([data-rrb-admin-theme]) .rrb-context-add,
html:not([data-rrb-admin-theme]) #rrbChapterAddQuestion { display:none !important; }
html[data-rrb-admin-theme] .rrb-admin-folder-row > .rrb-admin-dot { display:inline-flex !important; }
</style>
<script id="rrb-admin-mode-menu-visibility-fix">
(function(){
 const $=id=>document.getElementById(id), root=document.documentElement;
 const allowed=()=>{const r=window.rrbQuestionAdminState||{},b=$('rrbAdminThemeSwitch');return !!r.admin&&!!r.verified&&!!b&&b.getAttribute('aria-checked')==='true'&&!!root.getAttribute('data-rrb-admin-theme');};
 let sheet=null;
 function close(){if(sheet)sheet.remove();sheet=null;}
 function menu(title,items,run){
  close();sheet=document.createElement('div');
  sheet.style.cssText='position:fixed;inset:0;z-index:2147482000;background:#0008;display:flex;align-items:flex-end;justify-content:center;padding:14px;box-sizing:border-box';
  const p=document.createElement('div');p.style.cssText='width:100%;max-width:440px;background:var(--card,#fff);color:var(--text,#172033);border-radius:18px;padding:16px;box-shadow:0 12px 40px #0005';
  const h=document.createElement('b');h.textContent=title;p.appendChild(h);
  items.forEach(a=>{const b=document.createElement('button');b.type='button';b.textContent=a[0];b.style.cssText='display:block;width:100%;text-align:left;padding:13px;margin:7px 0;border:1px solid var(--line,#dbe2ea);border-radius:11px;background:var(--bg,#f8fafc);color:var(--text,#172033);font:inherit;font-weight:650';b.onclick=()=>{close();if(allowed())run(a[1]);};p.appendChild(b);});
  const c=document.createElement('button');c.type='button';c.textContent='Cancel';c.style.cssText='width:100%;padding:11px;border:0;background:transparent;color:var(--muted,#64748b);font:inherit';c.onclick=close;p.appendChild(c);
  sheet.onclick=e=>{if(e.target===sheet)close();};sheet.appendChild(p);document.body.appendChild(sheet);
 }
 function callWithAction(fn,args,code){
  if(typeof fn!=='function')return;
  const original=window.prompt;let first=true;
  window.prompt=function(msg,def){if(first){first=false;return code;}return original.call(window,msg,def);};
  try{fn.apply(window,args);}finally{window.prompt=original;}
 }
 const oldFolder=window.rrbFolderMenu;
 window.rrbFolderMenu=function(type,e,s,c){if(!allowed())return;menu('Folder options: '+(c||s||e),[['Rename','R'],['Move','M'],['Delete','D']],v=>callWithAction(oldFolder,[type,e,s,c],v));};
 const oldQuestion=window.rrbContextQuestionMenu;
 window.rrbContextQuestionMenu=function(id){if(!allowed())return;menu('Question options',[['Edit','E'],['Move','M'],['Delete','D'],['Publish / Unpublish','P'],['Duplicate','C']],v=>callWithAction(oldQuestion,[id],v));};
 function sync(){
  const on=allowed();
  document.querySelectorAll('.rrb-admin-dot,.rrb-admin-add,#rrbAddExamBtn,.rrb-context-question-menu,.rrb-context-add,#rrbChapterAddQuestion').forEach(el=>el.style.display=on?'':'none');
  document.querySelectorAll('body *').forEach(el=>{if(el.children.length)return;const t=String(el.textContent||'').replace(/\\s+/g,' ').trim();if(/^New questions ready\\s*[•·]/i.test(t))el.style.display=on?'':'none';});
  if(!on)close();
 }
 const oldState=window.onQuestionAdminState;
 window.onQuestionAdminState=function(v){if(oldState)oldState.apply(this,arguments);setTimeout(sync,0);};
 const obs=new MutationObserver(sync);
 function init(){obs.observe(root,{attributes:true,attributeFilter:['data-rrb-admin-theme']});obs.observe(document.body,{childList:true,subtree:true});const sw=$('rrbAdminThemeSwitch');if(sw)new MutationObserver(sync).observe(sw,{attributes:true,attributeFilter:['aria-checked']});sync();}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
</script>
"""
if 'id="rrb-admin-mode-menu-visibility-fix"' not in h:
    h = h.replace("</body>", fix + "\\n</body>", 1)

hp.write_text(h, encoding="utf-8")
jp.write_text(j, encoding="utf-8")
print("Added compact in-card menus, Rename/Delete/Move actions, live folder metadata sync, and automatic Exam/Subject/Chapter counts.")
