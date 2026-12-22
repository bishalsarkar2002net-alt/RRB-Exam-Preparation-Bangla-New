# Build validation note: keep the three-dot handler as a simple inline call.
from pathlib import Path
import re

hp=Path("app/src/main/assets/index.html")
jp=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
h=hp.read_text(encoding="utf-8")
j=jp.read_text(encoding="utf-8")

# Mark admin-created folders as published; students only receive published folders.
j=j.replace('data.put("id", id); data.put("updatedBy", adminEmail());',
            'data.put("id", id); data.put("published", true); data.put("updatedBy", adminEmail());')
# Keep a live Firestore snapshot listener for folder metadata on every signed-in profile.
old_load = """        public void loadQuestionFolders() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) { callJs("window.onQuestionFoldersLoaded([]);"); return; }
                firestore.collection("questionFolders").get()
                    .addOnSuccessListener(snap -> callJs("window.onQuestionFoldersLoaded(" + snapshotArray(snap) + ");"))
                    .addOnFailureListener(e -> callJs("window.onQuestionFoldersLoaded([]);"));
            });
        }"""
new_load = """        public void loadQuestionFolders() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) {
                    if (questionFolderRegistration != null) { questionFolderRegistration.remove(); questionFolderRegistration = null; }
                    callJs("window.onQuestionFoldersLoaded([]);");
                    return;
                }
                if (questionFolderRegistration != null) questionFolderRegistration.remove();
                questionFolderRegistration = firestore.collection("questionFolders")
                    .addSnapshotListener((snap, error) -> {
                        if (error != null || snap == null) {
                            callJs("window.onQuestionFoldersLoaded([]);");
                            return;
                        }
                        callJs("window.onQuestionFoldersLoaded(" + snapshotArray(snap) + ");");
                    });
            });
        }"""
if old_load in j:
    j=j.replace(old_load,new_load,1)
elif re.search(r"public\\s+void\\s+loadQuestionFolders\\s*\\(\\s*\\)\\s*\\{", j):
    # patch_realtime_folder_question_sync.py runs earlier and already installs
    # the canonical rrbQuestionFoldersListener snapshot implementation.
    method_start = re.search(r"public\\s+void\\s+loadQuestionFolders\\s*\\(\\s*\\)\\s*\\{", j).start()
    method_open = j.find("{", method_start)
    depth = 0
    method_end = -1
    for pos in range(method_open, len(j)):
        if j[pos] == "{": depth += 1
        elif j[pos] == "}":
            depth -= 1
            if depth == 0:
                method_end = pos + 1
                break
    method_text = j[method_start:method_end] if method_end > 0 else ""
    if "addSnapshotListener" not in method_text:
        raise SystemExit("loadQuestionFolders exists but is not a live snapshot listener")
    print("PASS: loadQuestionFolders live snapshot listener was already installed by realtime sync patch.")
else:
    raise SystemExit("loadQuestionFolders method is missing; realtime sync patch must install it first.")
jp.write_text(j,encoding="utf-8")

# Admin multi-select: choose any subset of destination exams for the same question.
# Keep the Admin Panel selector and destination checkboxes synchronized with custom exams.
registration = """window.rrbRegisterExam=function(n){if(n&&!EXAMS.includes(n))EXAMS.push(n);const sel=$('admExam');if(sel&&!Array.from(sel.options).some(o=>o.value===n)){const o=document.createElement('option');o.textContent=n;sel.appendChild(o);}renderTargetExamChecks();};window.rrbUnregisterExam=function(n){const i=EXAMS.indexOf(n);if(i>=0)EXAMS.splice(i,1);if(typeof exams!=='undefined')for(let k=exams.length-1;k>=0;k--)if(exams[k][0]===n)exams.splice(k,1);if(typeof rrbSubjectMap!=='undefined')delete rrbSubjectMap[n];const sel=$('admExam');if(sel)Array.from(sel.options).forEach(o=>{if(o.value===n)o.remove();});renderTargetExamChecks();};function renderTargetExamChecks(){"""
h=h.replace("function renderTargetExamChecks(){",registration,1)
h=h.replace('<label class="adm-label"><input type="checkbox" id="admAllExams"> Apply this folder path to all Exams</label>',
            '<div class="adm-label">Apply this question to selected Exams</div><div id="admTargetExams" class="adm-target-exams"></div>')
h=h.replace("const targets=$('admAllExams').checked?EXAMS:[exam];",
"""const targets=[...document.querySelectorAll('#admTargetExams input:checked')].map(x=>x.value);
  if(!targets.length){$('admFolderStatus').textContent='Select at least one destination Exam.';return;}""")
h=h.replace("function initFolders(){\n  $('admExam').innerHTML=EXAMS.map(e=>'<option>'+e+'</option>').join('');\n  adminRefreshFolderChoices();\n }",
"""function renderTargetExamChecks(){
  const box=$('admTargetExams');if(!box)return;
  box.innerHTML=EXAMS.map((e,i)=>'<label class="adm-target-choice"><input type="checkbox" value="'+esc(e)+'" '+(e===$('admExam').value?'checked':'')+'> '+esc(e)+'</label>').join('');
 }
 function initFolders(){
  $('admExam').innerHTML=EXAMS.map(e=>'<option>'+e+'</option>').join('');
  adminRefreshFolderChoices();renderTargetExamChecks();
  $('admExam').addEventListener('change',renderTargetExamChecks);
 }""")
# Keep all destinations selected by default only if user explicitly checks them; selected source exam is prechecked.
if 'id="rrb-admin-folder-explorer"' not in h:
    addon=r"""
<style id="rrb-admin-folder-explorer-css">
.adm-target-exams{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin:8px 0 12px}
.adm-target-choice{font-size:12px;padding:7px;border:1px solid #d6dfeb;border-radius:9px;background:#fff}
.rrb-admin-folder-row{display:flex;align-items:stretch;gap:5px;min-width:0}
.rrb-admin-folder-row>.subject,.rrb-admin-folder-row>.exam{flex:1;min-width:0}
.rrb-admin-dot{width:38px;min-width:38px;min-height:42px;display:grid;place-items:center;border:0!important;border-radius:12px;background:transparent!important;color:var(--text,#172033)!important;font-size:24px;font-weight:800;line-height:1;box-shadow:none!important}.rrb-admin-dot:active,.rrb-admin-dot:focus-visible{background:var(--line,#e2e8f0)!important;outline:2px solid var(--blue,#2563eb);outline-offset:1px}html[data-rrb-theme="dark"] .rrb-admin-dot{color:#f8fafc!important}html[data-rrb-theme="dark"] .rrb-admin-dot:active,html[data-rrb-theme="dark"] .rrb-admin-dot:focus-visible{background:#26364d!important}
.rrb-admin-add{width:100%;margin:8px 0;border:1px dashed #2563eb;border-radius:12px;background:transparent;color:#2563eb;padding:11px;font-weight:800}
html:not(.rrb-question-admin) .rrb-add-file-tile,html:not(.rrb-question-admin) .rrb-admin-dot,html:not(.rrb-question-admin) .rrb-admin-add{display:none!important}
.rrb-add-file-tile{display:flex!important;flex-direction:column;align-items:flex-start;justify-content:center;gap:9px;min-height:190px;border:1.5px dashed #8ea5c3!important;border-radius:22px!important;background:transparent!important;color:var(--text,#1f2937)!important;text-align:left;padding:22px!important;box-shadow:none!important}
.rrb-add-file-tile .rrb-add-file-plus{display:grid;place-items:center;width:44px;height:44px;border:1.5px solid #8ea5c3;border-radius:50%;font-size:30px;line-height:1;color:#456b9c}
.rrb-add-file-tile strong{font-size:18px}.rrb-add-file-tile small{font-size:13px;color:#718096;font-weight:500}
html[data-rrb-theme="dark"] .rrb-add-file-tile{color:#f8fafc!important;border-color:#62748d!important}
html[data-rrb-theme="dark"] .rrb-add-file-tile .rrb-add-file-plus{color:#b9d2ff;border-color:#62748d}
html[data-rrb-theme="dark"] .adm-target-choice{background:#111d2d;color:#f8fafc;border-color:#52647e}
</style>
"""
    h=h.replace("</head>",addon+"\n</head>",1)

js=r"""
<script id="rrb-admin-folder-explorer">
(function(){
 const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const native=()=>window.RRBAuth||null;
 const baseExamList=typeof exams!=='undefined'&&Array.isArray(exams)?exams.map(x=>x.slice()):[];
 const baseSubjectMap=typeof rrbSubjectMap!=='undefined'?Object.fromEntries(Object.entries(rrbSubjectMap).map(([k,v])=>[k,Array.isArray(v)?v.slice():[]])):{};
 const baseChapterMap=typeof chapterBank!=='undefined'?Object.fromEntries(Object.entries(chapterBank).map(([k,v])=>[k,Array.isArray(v)?v.slice():[]])):{};
 window.rrbQuestionAdminState={owner:false,admin:false};
 const oldState=window.onQuestionAdminState;
 window.onQuestionAdminState=function(v){if(oldState)oldState(v);window.rrbQuestionAdminState=v||{owner:false,admin:false};document.documentElement.classList.toggle('rrb-question-admin',isAdmin());setTimeout(refreshVisibleFolders,80);};
 new MutationObserver(()=>{document.documentElement.classList.toggle('rrb-question-admin',isAdmin());refreshVisibleFolders();}).observe(document.documentElement,{attributes:true,attributeFilter:['data-rrb-admin-theme']});
 function isAdmin(){return !!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin&&document.documentElement.getAttribute('data-rrb-admin-theme'));}
 function folderId(e,s,c){return encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');}
 function saveFolder(e,s,c,icon){if(native())native().saveQuestionFolder(JSON.stringify({id:folderId(e,s,c),exam:e,subject:s,chapter:c||'',icon:icon||''}));}
 function cacheFolders(items){
  const nextItems=Array.isArray(items)?items:[];
  const previous=window.rrbFolderCache||[];
  const changed=JSON.stringify(previous)!==JSON.stringify(nextItems);
  window.rrbFolderCache=nextItems;
  if(!changed)return;
  if(typeof exams!=='undefined'&&Array.isArray(exams)){exams.splice(0,exams.length,...baseExamList.map(x=>x.slice()));}
  if(typeof rrbSubjectMap!=='undefined'){Object.keys(rrbSubjectMap).forEach(k=>delete rrbSubjectMap[k]);Object.entries(baseSubjectMap).forEach(([k,v])=>rrbSubjectMap[k]=v.slice());}
  if(typeof chapterBank!=='undefined'){Object.keys(chapterBank).forEach(k=>delete chapterBank[k]);Object.entries(baseChapterMap).forEach(([k,v])=>chapterBank[k]=v.slice());}
  mergeFolders(window.rrbFolderCache);
  if(typeof questionBank!=='undefined'&&Array.isArray(questionBank))questionBank.forEach(q=>(q.placements||[]).forEach(p=>{
   if(typeof rrbSubjectMap!=='undefined'&&p.exam&&p.subject){if(!rrbSubjectMap[p.exam])rrbSubjectMap[p.exam]=[];if(!rrbSubjectMap[p.exam].includes(p.subject))rrbSubjectMap[p.exam].push(p.subject);}
   if(typeof chapterBank!=='undefined'&&p.subject&&p.chapter){if(!chapterBank[p.subject])chapterBank[p.subject]=[];if(!chapterBank[p.subject].includes(p.chapter))chapterBank[p.subject].push(p.chapter);}
  }));
  if(!window.rrbHomeRefreshing&&!window.rrbFolderMutationInProgress)setTimeout(()=>{if(typeof window.renderExams==='function')window.renderExams();refreshVisibleFolders();},0);
 }
 function mergeFolders(items){
  items.forEach(f=>{
   if(!f||!f.exam)return;
   if(f.subject==='__EXAM__'){
    if(typeof window.rrbRegisterExam==='function')window.rrbRegisterExam(f.exam);
    if(typeof exams!=='undefined'){const found=exams.find(x=>x[0]===f.exam);if(!found)exams.push([f.exam,f.icon||'📁']);else if(f.icon)found[1]=f.icon;}
    if(typeof rrbSubjectMap!=='undefined'&&!rrbSubjectMap[f.exam])rrbSubjectMap[f.exam]=[];
   }else if(f.subject){
    if(typeof rrbSubjectMap!=='undefined'){if(!rrbSubjectMap[f.exam])rrbSubjectMap[f.exam]=[];if(!rrbSubjectMap[f.exam].includes(f.subject))rrbSubjectMap[f.exam].push(f.subject);}
    if(f.chapter&&typeof chapterBank!=='undefined'){if(!chapterBank[f.subject])chapterBank[f.subject]=[];if(!chapterBank[f.subject].includes(f.chapter))chapterBank[f.subject].push(f.chapter);}
   }
  });
 }
 const oldFolders=window.onQuestionFoldersLoaded;
 window.onQuestionFoldersLoaded=function(items){if(oldFolders)oldFolders(items);cacheFolders(items);setTimeout(refreshVisibleFolders,80);};
 const oldBank=window.onQuestionBankLoaded;
 window.onQuestionBankLoaded=function(items,synced){
  if(oldBank)oldBank(items,synced);
  if(Array.isArray(items))items.forEach(q=>(q.placements||[]).forEach(p=>{
   if(typeof rrbSubjectMap!=='undefined'){if(!rrbSubjectMap[p.exam])rrbSubjectMap[p.exam]=[];if(p.subject&&!rrbSubjectMap[p.exam].includes(p.subject))rrbSubjectMap[p.exam].push(p.subject);}
   if(typeof chapterBank!=='undefined'&&p.subject&&p.chapter){if(!chapterBank[p.subject])chapterBank[p.subject]=[];if(!chapterBank[p.subject].includes(p.chapter))chapterBank[p.subject].push(p.chapter);}
  }));
  setTimeout(refreshVisibleFolders,80);
  setTimeout(()=>{if(typeof window.renderNotifications==='function')window.renderNotifications();},100);
 };
 function menuButton(type,e,s,c){return '<button type="button" class="rrb-admin-dot" aria-label="Folder options" data-rrb-folder-menu="1" data-rrb-type="'+esc(type)+'" data-rrb-exam="'+esc(e)+'" data-rrb-subject="'+esc(s||'')+'" data-rrb-chapter="'+esc(c||'')+'">⋮</button>';}
 document.addEventListener('click',function(ev){const b=ev.target.closest&&ev.target.closest('button[data-rrb-folder-menu="1"]');if(!b)return;ev.preventDefault();ev.stopPropagation();if(typeof window.rrbFolderMenu==='function')window.rrbFolderMenu(b.getAttribute('data-rrb-type'),b.getAttribute('data-rrb-exam'),b.getAttribute('data-rrb-subject')||'',b.getAttribute('data-rrb-chapter')||'');},true);
 function addButton(label,fn){return '<button type="button" class="rrb-admin-add" onclick="'+fn+'">＋ '+label+'</button>';}
 function decorateHome(){
  const grid=$('examGrid');if(!grid)return;
  if(!isAdmin()){const add=$('rrbAddExamTile');if(add)add.remove();grid.querySelectorAll('.rrb-admin-dot').forEach(b=>b.remove());return;}
  Array.from(grid.querySelectorAll('button.exam')).forEach(btn=>{
   if(btn.parentElement.classList.contains('rrb-admin-folder-row')||btn.id==='rrbAddExamTile')return;
   const name=btn.querySelector('strong')?btn.querySelector('strong').textContent.trim():btn.textContent.trim();
   const wrap=document.createElement('div');wrap.className='rrb-admin-folder-row';
   wrap.innerHTML=btn.outerHTML+menuButton('exam',name);
   btn.replaceWith(wrap);
  });
  let add=$('rrbAddExamTile');if(!add){add=document.createElement('button');add.id='rrbAddExamTile';add.type='button';add.className='exam rrb-add-file-tile';add.setAttribute('aria-label','Create new file');add.innerHTML='<span class="rrb-add-file-plus">＋</span><strong>New File</strong><small>Create a new exam folder</small>';add.addEventListener('click',window.rrbAddExam);grid.appendChild(add);}
 }
 function decorateSubjects(exam){
  if(!isAdmin())return;
  const grid=$('subjectGrid');if(!grid)return;
  const list=(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[exam])?rrbSubjectMap[exam]:[];
  grid.innerHTML=list.map(s=>'<div class="rrb-admin-folder-row"><button class="subject" onclick="openSubject('+JSON.stringify(s)+')"><b>📁 '+esc(s)+'</b><small>Subject → Chapters</small></button>'+menuButton('subject',exam,s)+'</div>').join('')+addButton('Add Subject','rrbAddSubject()');
 }
 function decorateChapters(exam,subject){
  if(!isAdmin())return;
  const grid=$('chapterGrid');if(!grid)return;
  const list=Array.from(grid.querySelectorAll('button')).map(b=>{
   const t=b.querySelector('b')?b.querySelector('b').textContent.replace(/^📁\\s*/,'').trim():b.textContent.trim();
   return t.replace(/^Chapter\\s+\\d+\\s*•?.*$/,'').trim();
  }).filter(Boolean);
  const chapters=[...new Set(list)];
  grid.innerHTML=chapters.map(c=>'<div class="rrb-admin-folder-row"><button class="subject" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+esc(c)+'</b><small>Chapter → Mock Tests</small></button>'+menuButton('chapter',exam,subject,c)+'</div>').join('')+addButton('Add Chapter','rrbAddChapter()');
 }
 const oldRender=window.renderExams;
 if(oldRender)window.renderExams=function(list){oldRender.apply(this,arguments);decorateHome();};
 const oldOpenExam=window.openExam;
 if(oldOpenExam)window.openExam=function(name){oldOpenExam.apply(this,arguments);decorateSubjects(name);};
 const oldOpenSubject=window.openSubject;
 if(oldOpenSubject)window.openSubject=function(subject){oldOpenSubject.apply(this,arguments);decorateChapters(currentExam,subject);};
 function refreshVisibleFolders(){
  if(!$('home'))return;
  if(!$('home').classList.contains('hidden'))decorateHome();
  if($('examPage')&&!$('examPage').classList.contains('hidden'))decorateSubjects(currentExam);
  if($('subjectPage')&&!$('subjectPage').classList.contains('hidden'))decorateChapters(currentExam,currentSubject);
 }
 window.rrbAddExam=function(){
  if(!isAdmin())return;
  const name=prompt('New Exam folder name:');if(!name||!name.trim())return;
  const n=name.trim();const iconInput=prompt('Choose any file icon (emoji or symbol):','📁');if(iconInput===null)return;const icon=iconInput.trim()||'📁';saveFolder(n,'__EXAM__','',icon);
 };
 window.rrbAddSubject=function(){
  if(!isAdmin())return;
  const name=prompt('New Subject folder name:');if(!name||!name.trim())return;
  saveFolder(currentExam,name.trim(),'');
 };
 window.rrbAddChapter=function(){
  if(!isAdmin())return;
  const name=prompt('New Chapter folder name:');if(!name||!name.trim())return;
  saveFolder(currentExam,currentSubject,name.trim());
 };
 function updateQuestions(type,e,s,c,next){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank)||!native())return;
  questionBank.slice().forEach(q=>{
   const placements=Array.isArray(q.placements)?q.placements:[];
   const changed=placements.map(p=>{
    const hit=type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c;
    if(!hit)return p;
    return type==='exam'?Object.assign({},p,{exam:next}):type==='subject'?Object.assign({},p,{subject:next}):Object.assign({},p,{chapter:next});
   });
   if(JSON.stringify(changed)!==JSON.stringify(placements)){
    q.placements=changed;q.folders=[...new Set(changed.map(p=>p.exam))];
    if(changed.length){q.exam=changed[0].exam;q.subject=changed[0].subject;q.chapter=changed[0].chapter;native().saveQuestionRecord(JSON.stringify(q));}
   }
  });
 }
 function deleteQuestions(type,e,s,c){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank)||!native())return;
  questionBank.slice().forEach(q=>{
   const before=Array.isArray(q.placements)?q.placements:[];
   const after=before.filter(p=>!(type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c));
   if(after.length!==before.length){
    if(after.length){q.placements=after;q.folders=[...new Set(after.map(p=>p.exam))];q.exam=after[0].exam;q.subject=after[0].subject;q.chapter=after[0].chapter;native().saveQuestionRecord(JSON.stringify(q));}
    else native().deleteQuestionRecord(q.id);
   }
  });
 }
 window.rrbFolderMenu=function(type,e,s,c){
  if(!isAdmin())return;
  const action=prompt('Folder: '+(c||s||e)+'\\nType R to Rename or D to Delete:');
  if(!action)return;
  if(action.toLowerCase()==='r'){
   const next=prompt('New folder name:',c||s||e);if(!next||!next.trim())return;
   const n=next.trim();
   if(type==='exam'){
    updateQuestions('exam',e,'','',n);
    if(typeof window.rrbUnregisterExam==='function')window.rrbUnregisterExam(e);
    (window.rrbFolderCache||[]).filter(f=>f.exam===e).forEach(f=>{const old=folderId(f.exam,f.subject,f.chapter);const x=Object.assign({},f,{exam:n,id:folderId(n,f.subject,f.chapter)});native().saveQuestionFolder(JSON.stringify(x));native().deleteQuestionFolder(old);});
    native().saveQuestionFolder(JSON.stringify({id:folderId(n,'__EXAM__',''),exam:n,subject:'__EXAM__',chapter:'',icon:(window.rrbFolderCache||[]).find(f=>f.exam===e&&f.subject==='__EXAM__')?.icon||'📁'}));
   }else{
    updateQuestions(type,e,s,c,n);
    if(type==='subject'&&typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[e])rrbSubjectMap[e]=rrbSubjectMap[e].map(x=>x===s?n:x);
    if(type==='chapter'&&typeof chapterBank!=='undefined'&&chapterBank[s])chapterBank[s]=chapterBank[s].map(x=>x===c?n:x);
    if(type==='subject'){
     (window.rrbFolderCache||[]).filter(f=>f.exam===e&&f.subject===s).forEach(f=>{const old=folderId(f.exam,f.subject,f.chapter);const x=Object.assign({},f,{subject:n,id:folderId(e,n,f.chapter)});native().saveQuestionFolder(JSON.stringify(x));native().deleteQuestionFolder(old);});
    }else{
     const old=folderId(e,s,c);saveFolder(e,s,n);native().deleteQuestionFolder(old);
    }
   }
  }else if(action.toLowerCase()==='d'){
   if(!confirm('Delete this folder and remove its question placements?'))return;
   deleteQuestions(type,e,s,c);
   if(type==='exam'){
    if(typeof window.rrbUnregisterExam==='function')window.rrbUnregisterExam(e);
    (window.rrbFolderCache||[]).filter(f=>f.exam===e).forEach(f=>native().deleteQuestionFolder(f.id));
   }else if(type==='subject'){
    if(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[e])rrbSubjectMap[e]=rrbSubjectMap[e].filter(x=>x!==s);
    (window.rrbFolderCache||[]).filter(f=>f.exam===e&&f.subject===s).forEach(f=>native().deleteQuestionFolder(f.id));
   }else{
    if(typeof chapterBank!=='undefined'&&chapterBank[s])chapterBank[s]=chapterBank[s].filter(x=>x!==c);
    native().deleteQuestionFolder(folderId(e,s,c));
   }
  }else{alert('Type R for Rename or D for Delete.');}
 };
 document.addEventListener('DOMContentLoaded',()=>setTimeout(refreshVisibleFolders,250));
})();
</script>
"""
if 'id="rrb-admin-folder-explorer"' not in h:h=h.replace("</body>",js+"\n</body>",1)
hp.write_text(h,encoding="utf-8")
print("Added exam/subject/chapter folder controls, rename/delete actions, and selected-exam question placements.")
