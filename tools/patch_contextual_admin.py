from pathlib import Path

p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")
if 'id="rrb321-contextual-fixes"' in h:
    raise SystemExit("Contextual fixes already applied")

css=r"""
<style id="rrb321-contextual-fixes-css">
#rrbQuestionAdminHomeButton{display:none!important}
#adminPanel.rrb-context-editor{position:fixed!important;inset:0!important;z-index:999999!important;overflow:auto!important;background:var(--bg,#f4f7fb)!important;padding:14px!important}
#adminPanel.rrb-context-editor>.adm-grid,#adminPanel.rrb-context-editor>#admFoldersTab,#adminPanel.rrb-context-editor>#admBankTab,#adminPanel.rrb-context-editor>#admAdminsTab{display:none!important}
#adminPanel.rrb-context-editor #admEditorTab{display:block!important;max-width:760px;margin:18px auto}
#adminPanel.rrb-context-editor>h2,#adminPanel.rrb-context-editor>p{display:none!important}
.rrb-context-question{display:flex;gap:8px;align-items:flex-start;border:1px solid var(--line,#dbe3ee);border-radius:12px;padding:10px;margin:7px 0;background:var(--card,#fff)}
.rrb-context-question-main{flex:1;min-width:0;text-align:left}
.rrb-context-question-menu{border:1px solid #cbd5e1;border-radius:9px;background:transparent;padding:5px 10px;font-size:20px}
.rrb-context-add{width:100%;padding:11px;border:1px dashed #2563eb;border-radius:12px;background:transparent;color:#2563eb;font-weight:800;margin:8px 0}
#rrbContextQuestionList{margin:12px 0}
</style>
"""
h=h.replace("</head>",css+"\n</head>",1)
js=r"""
<script id="rrb321-contextual-fixes">
(function(){
 const $=id=>document.getElementById(id);
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const admin=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin);
 const native=()=>window.RRBAuth||null;
 let profileBase=null, contextPath=null;

 function profileValues(){return ['rrbProfileAddress','rrbProfileExam','rrbProfileAge'].map(id=>$(id)?$(id).value:'');}
 function profileDirty(){
  if(!profileBase)return false;
  return JSON.stringify(profileValues())!==JSON.stringify(profileBase.slice(0,3)) ||
    ((($('rrbProfileAvatar')&&$('rrbProfileAvatar').src)||'').indexOf('female_avatar.svg')>=0?'female':'male')!==(profileBase[3]||'male');
 }
 function syncSaveButton(){
  const b=document.querySelector('#profilePage button[onclick="rrbSaveStudentProfile()"]');
  if(b)b.style.display=profileDirty()?'block':'none';
 }
 const oldProfileLoaded=window.onStudentProfileLoaded;
 window.onStudentProfileLoaded=function(d){
  if(oldProfileLoaded)oldProfileLoaded(d);
  profileBase=profileValues();
  const avatar=$('rrbProfileAvatar');
  profileBase[3]=avatar&&avatar.src.indexOf('female_avatar.svg')>=0?'female':'male';
  syncSaveButton();
 };
 const oldProfileSaved=window.onStudentProfileSaved;
 window.onStudentProfileSaved=function(m){
  if(oldProfileSaved)oldProfileSaved(m);
  profileBase=profileValues();
  const avatar=$('rrbProfileAvatar');
  profileBase[3]=avatar&&avatar.src.indexOf('female_avatar.svg')>=0?'female':'male';
  syncSaveButton();
 };
 ['rrbProfileAddress','rrbProfileExam','rrbProfileAge'].forEach(id=>{
  document.addEventListener('input',e=>{if(e.target&&e.target.id===id)syncSaveButton();});
  document.addEventListener('change',e=>{if(e.target&&e.target.id===id)syncSaveButton();});
 });
 const oldChooseAvatar=window.rrbChooseAvatar;
 if(oldChooseAvatar)window.rrbChooseAvatar=function(g){oldChooseAvatar(g);syncSaveButton();};
 const oldShowProfile=window.showProfile;
 if(oldShowProfile)window.showProfile=function(){oldShowProfile.apply(this,arguments);setTimeout(syncSaveButton,150);};

 function renderQuestionList(){
  const box=$('rrbContextQuestionList');
  if(!box||!contextPath)return;
  const qs=typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:[];
  const found=qs.filter(q=>(q.placements||[]).some(p=>p.exam===contextPath.exam&&p.subject===contextPath.subject&&p.chapter===contextPath.chapter));
  if(!found.length){box.innerHTML='<p class="small">এই Chapter-এ এখনো কোনো প্রশ্ন যোগ করা হয়নি। ＋ বোতামে চাপ দিয়ে প্রশ্ন যোগ করুন।</p>';return;}
  box.innerHTML=found.map(q=>'<div class="rrb-context-question"><div class="rrb-context-question-main"><b>'+esc(q.question||'Question')+'</b><div class="small">'+(q.published===false?'Draft':'Published')+'</div></div>'+(admin()?'<button class="rrb-context-question-menu" type="button" aria-label="Question options" onclick="rrbContextQuestionMenu('+JSON.stringify(String(q.id))+')">⋮</button>':'')+'</div>').join('');
 }
 window.rrbContextQuestionMenu=function(id){
  if(!admin())return;
  const action=prompt('Question options:\nE = Edit\nD = Delete');
  if(!action)return;
  if(action.toLowerCase()==='e'){
   window.rrbOpenContextQuestion(contextPath.exam,contextPath.subject,contextPath.chapter,id);
  }else if(action.toLowerCase()==='d'){
   if(confirm('এই প্রশ্নটি Question Bank থেকে Delete করবেন?'))window.adminDeleteQuestion(id);
  }else alert('E অথবা D লিখুন।');
 };
 window.rrbOpenContextQuestion=function(exam,subject,chapter,editId){
  if(!admin()){alert('Admin permission required.');return;}
  contextPath={exam,subject,chapter};
  if(typeof window.openQuestionAdmin!=='function'){alert('Question editor is unavailable.');return;}
  window.openQuestionAdmin();
  setTimeout(()=>{
   const panel=$('adminPanel');
   if(!panel)return;
   panel.classList.add('rrb-context-editor');
   window.showAdminTab('editor');
   if(editId){
    window.adminEditQuestion(editId);
   }else{
    window.adminResetEditor();
    $('admExam').value=exam;
    window.adminRefreshFolderChoices();
    $('admSubject').value=subject;
    window.adminRefreshChapters();
    $('admChapter').value=chapter;
    const targetBox=$('admTargetExams');if(targetBox){const label=document.createElement('div');label.className='adm-label';label.textContent='Publish this question to selected Exams';const ed=$('admEditorTab');ed.insertBefore(label,$('admPlacements'));ed.insertBefore(targetBox,$('admPlacements'));}
    const examSelect=$('admExam');if(examSelect)examSelect.dispatchEvent(new Event('change'));
    setTimeout(()=>{const checks=document.querySelectorAll('#admTargetExams input[type=checkbox]');checks.forEach(c=>c.checked=c.value===exam);if(typeof window.adminAddPlacement==='function')window.adminAddPlacement();},0);
    $('admExamTag').value=exam;
   }
   const row=document.querySelector('#adminPanel .row');
   if(row&&!$('rrbContextClose'))row.insertAdjacentHTML('beforeend','<button id="rrbContextClose" class="back" type="button" onclick="rrbCloseContextEditor()">✕ Close</button>');
  },180);
 };
 window.rrbCloseContextEditor=function(){
  const p=$('adminPanel');if(p){p.classList.remove('rrb-context-editor');p.classList.add('hidden');}
  if(contextPath)renderQuestionList();
 };
 const oldSaved=window.onQuestionRecordSaved;
 window.onQuestionRecordSaved=function(m){
  if(oldSaved)oldSaved(m);
  if($('adminPanel')&&$('adminPanel').classList.contains('rrb-context-editor')){
   const status=$('admEditorStatus');if(status)status.textContent=m||'Saved';
   setTimeout(()=>{window.rrbCloseContextEditor();try{if(native())native().loadQuestionBank();}catch(e){}},700);
  }
 };

 function addQuestionArea(){
  if(!$('subjectPage'))return;
  let area=$('rrbContextQuestionArea');
  if(!area){
   area=document.createElement('div');area.id='rrbContextQuestionArea';
   const notice=$('chapterNotice');
   if(notice&&notice.parentNode)notice.parentNode.insertBefore(area,notice.nextSibling);
   else $('subjectPage').appendChild(area);
  }
  if(!contextPath)return;
  area.innerHTML=admin()?'<button class="rrb-context-add" type="button" onclick="rrbOpenContextQuestion('+JSON.stringify(contextPath.exam)+','+JSON.stringify(contextPath.subject)+','+JSON.stringify(contextPath.chapter)+')">＋ Add Question to this Chapter</button>':'';
  if(!$('rrbContextQuestionList'))area.insertAdjacentHTML('beforeend','<div id="rrbContextQuestionList"></div>');
  renderQuestionList();
 }
 const oldSelectChapter=window.selectChapter;
 if(oldSelectChapter)window.selectChapter=function(ch){
  const r=oldSelectChapter.apply(this,arguments);
  contextPath={exam:(typeof currentExam!=='undefined'?currentExam:''),subject:(typeof currentSubject!=='undefined'?currentSubject:''),chapter:ch};
  addQuestionArea();
  return r;
 };
 const oldBankLoaded=window.onQuestionBankLoaded;
 if(oldBankLoaded)window.onQuestionBankLoaded=function(items,synced){
  oldBankLoaded.apply(this,arguments);
  setTimeout(renderQuestionList,120);
 };

 // Stage navigation and Firestore folder hierarchy must use the same subject list.
 const oldOpenStage=window.openStage;
 if(oldOpenStage)window.openStage=function(stageId){
  const r=oldOpenStage.apply(this,arguments);
  const exam=typeof currentExam!=='undefined'?currentExam:'';
  const mapped=(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[exam])||[];
  if(mapped.length&&$('subjectGrid')){
   const existing=Array.from($('subjectGrid').querySelectorAll('button')).map(b=>{
    const btag=b.querySelector('b');return (btag?btag.textContent:b.textContent).replace(/^📁\s*/,'').replace(/Chapter-wise.*$/,'').trim();
   }).filter(Boolean);
   const all=[...new Set([...existing,...mapped])];
   $('subjectGrid').innerHTML=all.map(s=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="openSubject('+JSON.stringify(s)+')"><b>📁 '+esc(s)+'</b><small>Chapter-wise →</small></button>'+(admin()?'<button class="rrb-admin-dot" type="button" onclick="rrbFolderMenu(\'subject\','+JSON.stringify(exam)+','+JSON.stringify(s)+',\'\')">⋮</button>':'')+'</div>').join('')+(admin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddSubject()">＋ Add Subject</button>':'');
  }
  return r;
 };
 const oldOpenExam=window.openExam;
 if(oldOpenExam)window.openExam=function(name){
  const r=oldOpenExam.apply(this,arguments);
  const stageGrid=$('stageGrid');
  if(stageGrid&&!stageGrid.children.length){
   if($('stagePage'))$('stagePage').classList.add('hidden');
   if($('examPage'))$('examPage').classList.remove('hidden');
   const mapped=(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[name])||[];
   if($('subjectGrid')){
    const subjects=mapped.length?mapped:((typeof examSubjects!=='undefined'&&examSubjects[name])||[]);
    $('subjectGrid').innerHTML=subjects.map(s=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="openSubject('+JSON.stringify(s)+')"><b>📁 '+esc(s)+'</b><small>Chapter-wise →</small></button>'+(admin()?'<button class="rrb-admin-dot" type="button" onclick="rrbFolderMenu(\'subject\','+JSON.stringify(name)+','+JSON.stringify(s)+',\'\')">⋮</button>':'')+'</div>').join('')+(admin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddSubject()">＋ Add Subject</button>':'');
   }
  }
  return r;
 };
 const oldFoldersLoaded=window.onQuestionFoldersLoaded;
 if(oldFoldersLoaded)window.onQuestionFoldersLoaded=function(items){
  oldFoldersLoaded.apply(this,arguments);
  setTimeout(()=>{try{if(typeof window.renderExams==='function')window.renderExams();}catch(e){}},100);
 };

 // Refresh three-dot menus with an explicit action prompt and guard against accidental propagation.
 document.addEventListener('click',e=>{
  const b=e.target&&e.target.closest?e.target.closest('.rrb-admin-dot'):null;
  if(b&&b.getAttribute('aria-label')==='Folder options')e.stopPropagation();
 },true);
 document.addEventListener('DOMContentLoaded',()=>{
  const b=$('rrbQuestionAdminHomeButton');if(b)b.remove();
  const save=document.querySelector('#profilePage button[onclick="rrbSaveStudentProfile()"]');
  if(save)save.style.display='none';
 });
})();
</script>
"""
h=h.replace("</body>",js+"\n</body>",1)
p.write_text(h,encoding="utf-8")
print("Applied contextual admin, folder navigation and profile-save visibility fixes.")
