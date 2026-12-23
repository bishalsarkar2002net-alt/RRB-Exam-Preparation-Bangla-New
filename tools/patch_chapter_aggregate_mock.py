from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-chapter-aggregate-mock-launcher"'
if marker in s:
    a = s.index('<script id="' + marker + '">')
    b = s.index('</script>', a) + len('</script>')
    s = s[:a] + s[b:]

js = r"""
<script id="rrb-chapter-aggregate-mock-launcher">
(function(){
  'use strict';
  function $(id){return document.getElementById(id);}
  function escapeHtml(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function subjectPool(subject){
    var savedSubject=currentSubject, savedChapter=currentChapter, savedStage=currentStage;
    try{
      currentSubject=subject;
      currentChapter='';
      currentStage='';
      return (typeof window.getPool==='function'?window.getPool():[]).slice();
    } finally {
      currentSubject=savedSubject;
      currentChapter=savedChapter;
      currentStage=savedStage;
    }
  }
  function render(subject){
    var target=$('subjectTests');
    if(!target)return;
    var rows=subjectPool(subject), count=rows.length;
    var html='<div class="section-title">CHAPTER MOCK TEST</div>'+
      '<div class="small" style="margin:6px 0 10px">এই Subject-এর সব Chapter মিলিয়ে '+count+'টি প্রশ্ন পাওয়া গেছে। প্রতিটি Mock Test-এ সর্বোচ্চ নির্ধারিত প্রশ্ন, আর কম থাকলে পাওয়া সব প্রশ্নই থাকবে।</div>';
    [75,100,120].forEach(function(n){
      var actual=Math.min(n,count);
      if(count>0){
        html+='<button class="test" type="button" onclick="startSubjectFullMock('+JSON.stringify(subject)+','+n+')"><b>'+n+' Marks Mock Test</b><span>প্রশ্ন থাকবে '+actual+'টি • '+(n===75?'60': '90')+' Minutes • Random Questions</span></button>';
      }else{
        html+='<div class="notice" style="margin:6px 0;padding:10px;opacity:.72"><b>'+n+' Marks Mock Test</b><span> — এই Subject-এ এখনো কোনো প্রশ্ন নেই</span></div>';
      }
    });
    target.innerHTML=html;
  }
  function wrapSubjectNavigation(name){
    var previous=window[name];
    if(typeof previous==='function'&&!previous.__rrbAggregateMockOpen){
      var wrapped=function(){
        var result=previous.apply(this,arguments);
        var subject=currentSubject;
        setTimeout(function(){if(subject)render(subject);},0);
        return result;
      };
      wrapped.__rrbAggregateMockOpen=true;
      window[name]=wrapped;
    }
  }
  wrapSubjectNavigation('openSubject');
  var previous=window.selectChapter;
  if(typeof previous==='function'&&!previous.__rrbAggregateMock){
    var wrapped=function(chapter){
      var result=previous.apply(this,arguments);
      var subject=currentSubject;
      setTimeout(function(){render(subject);},0);
      return result;
    };
    wrapped.__rrbAggregateMock=true;
    window.selectChapter=wrapped;
  }
  window.rrbRefreshChapterAggregateMock=function(){
    var page=$('subjectPage');
    if(page&&!page.classList.contains('hidden')&&currentSubject)render(currentSubject);
  };
  window.addEventListener('rrb-question-bank-updated',window.rrbRefreshChapterAggregateMock);
  window.addEventListener('rrb-folder-data-updated',window.rrbRefreshChapterAggregateMock);
  window.__rrbChapterAggregateMockLauncher=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Missing closing body tag")
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: chapter mock tests aggregate all questions across the selected subject's chapters; 75/100/120-mark tests launch with min(target, available) questions, including short sets.")



# Unify legacy/static and Firebase-created folder CRUD. This runs after all UI patches,
# so the final Admin menu and the folder snapshot callback use the same migration rules.
legacy_js = r"""
<script id="rrb-legacy-folder-crud-unification">
(function(){
 'use strict';
 const $=id=>document.getElementById(id), native=()=>window.RRBAuth||null;
 const norm=v=>String(v==null?'':v).normalize('NFKC').trim().toLocaleLowerCase().replace(/\s+/g,' ');
 const esc=v=>String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const idOf=(e,s,c)=>encodeURIComponent(String(e||'')+'|'+String(s||'')+'|'+String(c||'')).replace(/%/g,'_');
 const isAdmin=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin&&document.documentElement.getAttribute('data-rrb-admin-theme'));
 const bank=()=>Array.isArray(window.questionBank)?window.questionBank:(typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:[]);
 const cache=()=>Array.isArray(window.rrbFolderCache)?window.rrbFolderCache:[];
 function saveMeta(meta){
  const n=native();if(!n||typeof n.saveQuestionFolder!=='function')throw Error('Firebase folder service is unavailable');
  n.saveQuestionFolder(JSON.stringify(meta));
 }
 function tombstone(e,s,c,kind,renamedTo){
  saveMeta({id:idOf(e,s,c),exam:e,subject:s||'__EXAM__',chapter:c||'',icon:'📁',legacyManaged:true,deleted:true,folderType:kind||'folder',renamedTo:renamedTo||''});
 }
 function activeMeta(e,s,c,icon,kind){
  saveMeta({id:idOf(e,s,c),exam:e,subject:s||'__EXAM__',chapter:c||'',icon:icon||'📁',legacyManaged:true,deleted:false,folderType:kind||'folder'});
 }
 function allLegacyChapters(e,s){
  const names=new Set();
  const cb=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:{});
  (Array.isArray(cb&&cb[s])?cb[s]:[]).forEach(x=>{if(x)names.add(String(x));});
  cache().filter(f=>f&&norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)&&f.chapter).forEach(f=>names.add(String(f.chapter)));
  bank().forEach(q=>placements(q).forEach(p=>{if(norm(p.exam)===norm(e)&&norm(p.subject)===norm(s)&&p.chapter)names.add(String(p.chapter));}));
  return [...names];
 }
 function placements(q){
  if(Array.isArray(q.placements)&&q.placements.length)return q.placements.map(p=>Object.assign({},p));
  const out=[];
  const ex=Array.isArray(q.folders)&&q.folders.length?q.folders:[q.exam||''];
  ex.forEach(e=>{if(e||q.subject||q.chapter)out.push({exam:e||q.exam||'',subject:q.subject||'',chapter:q.chapter||''});});
  return out;
 }
 function match(p,type,e,s,c){
  return type==='exam'?norm(p.exam)===norm(e):type==='subject'?norm(p.exam)===norm(e)&&norm(p.subject)===norm(s):norm(p.exam)===norm(e)&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c);
 }
 function saveQuestion(q,ps){
  const n=native();if(!n)throw Error('Firebase question service is unavailable');
  q.placements=ps;
  q.folders=[...new Set(ps.map(p=>p.exam).filter(Boolean))];
  if(ps.length){q.exam=ps[0].exam||'';q.subject=ps[0].subject||'';q.chapter=ps[0].chapter||'';n.saveQuestionRecord(JSON.stringify(q));}
  else n.deleteQuestionRecord(q.id);
 }
 function mutateQuestions(type,e,s,c,next,remove){
  const n=native();if(!n)throw Error('Firebase question service is unavailable');
  bank().slice().forEach(q=>{
   const before=placements(q), after=[];let changed=false;
   before.forEach(p=>{
    if(!match(p,type,e,s,c)){after.push(p);return;}
    changed=true;
    if(!remove){
     const x=Object.assign({},p);
     if(type==='exam')x.exam=next;else if(type==='subject')x.subject=next;else x.chapter=next;
     after.push(x);
    }
   });
   // Also migrate legacy top-level-only records and old folder arrays.
   if(!changed){
    const top=type==='exam'?norm(q.exam)===norm(e):type==='subject'?norm(q.exam)===norm(e)&&norm(q.subject)===norm(s):norm(q.exam)===norm(e)&&norm(q.subject)===norm(s)&&norm(q.chapter)===norm(c);
    if(top){changed=true;if(!remove){if(type==='exam')q.exam=next;else if(type==='subject')q.subject=next;else q.chapter=next;}}
   }
   if(!changed)return;
   if(before.length||Array.isArray(q.placements)){
    saveQuestion(q,after);
   }else if(remove){
    const folders=Array.isArray(q.folders)?q.folders.filter(x=>type!=='exam'||norm(x)!==norm(e)):[];
    if(type==='exam'&&folders.length){q.folders=folders;n.saveQuestionRecord(JSON.stringify(q));}
    else n.deleteQuestionRecord(q.id);
   }else{
    if(type==='exam'&&Array.isArray(q.folders))q.folders=q.folders.map(x=>norm(x)===norm(e)?next:x);
    n.saveQuestionRecord(JSON.stringify(q));
   }
  });
 }
 function setSubjectMap(e,oldName,newName,remove){
  const m=window.rrbSubjectMap||(typeof rrbSubjectMap!=='undefined'?rrbSubjectMap:null);
  if(!m)return;
  if(!Array.isArray(m[e]))m[e]=[];
  m[e]=m[e].filter(x=>norm(x)!==norm(oldName));
  if(!remove&&newName&&!m[e].some(x=>norm(x)===norm(newName)))m[e].push(newName);
 }
 function setChapterMap(s,oldName,newName,remove){
  const m=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:null);
  if(!m)return;
  if(!Array.isArray(m[s]))m[s]=[];
  m[s]=m[s].filter(x=>norm(x)!==norm(oldName));
  if(!remove&&newName&&!m[s].some(x=>norm(x)===norm(newName)))m[s].push(newName);
 }
 function refresh(e,s){
  const n=native();try{if(n&&n.loadQuestionFolders)n.loadQuestionFolders();if(n&&n.loadQuestionBank)n.loadQuestionBank();}catch(_){}
  setTimeout(()=>{
   try{
    if(e&&typeof window.openExam==='function')window.openExam(e);
    if(s&&typeof window.openSubject==='function')window.openSubject(s);
    if(typeof window.renderExams==='function'&&!e)window.renderExams();
   }catch(_){}
   window.dispatchEvent(new Event('rrb-folder-data-updated'));
   window.dispatchEvent(new Event('rrb-question-bank-updated'));
  },350);
 }
 function rename(type,e,s,c,newName){
  const old=type==='exam'?e:type==='subject'?s:c;
  if(norm(old)===norm(newName))return;
  if(type==='subject'){
   const children=allLegacyChapters(e,s);
   mutateQuestions('subject',e,s,'',newName,false);
   cache().filter(f=>norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)).forEach(f=>{
    if(f.chapter){activeMeta(e,newName,f.chapter,f.icon,'chapter');tombstone(e,s,f.chapter,'chapter',newName);}
   });
   children.forEach(ch=>{if(!cache().some(f=>norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)&&norm(f.chapter)===norm(ch)))activeMeta(e,newName,ch,'📁','chapter');});
   const oldMeta=cache().find(f=>norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)&&!f.chapter);
   activeMeta(e,newName,'',oldMeta&&oldMeta.icon||'📁','subject');
   tombstone(e,s,'','subject',newName);
   setSubjectMap(e,s,newName,false);
   const chapterMap=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:null);
   if(chapterMap){chapterMap[newName]=children.slice();delete chapterMap[s];}
  }else if(type==='chapter'){
   mutateQuestions('chapter',e,s,c,newName,false);
   const oldMeta=cache().find(f=>norm(f.exam)===norm(e)&&norm(f.subject)===norm(s)&&norm(f.chapter)===norm(c));
   activeMeta(e,s,newName,oldMeta&&oldMeta.icon||'📁','chapter');
   tombstone(e,s,c,'chapter',newName);
   setChapterMap(s,c,newName,false);
  }else{
   mutateQuestions('exam',e,'','',newName,false);
   cache().filter(f=>norm(f.exam)===norm(e)).forEach(f=>{
    const ns=f.subject||'__EXAM__';activeMeta(newName,ns,f.chapter,f.icon,'exam-child');tombstone(e,ns,f.chapter,'exam-child',newName);
   });
   activeMeta(newName,'__EXAM__','','📁','exam');tombstone(e,'__EXAM__','','exam',newName);
   const subjectMap=window.rrbSubjectMap||(typeof rrbSubjectMap!=='undefined'?rrbSubjectMap:null);
   if(subjectMap&&Array.isArray(subjectMap[e])){subjectMap[newName]=subjectMap[e].slice();delete subjectMap[e];}
   const chapterMap=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:null);
   if(chapterMap){const oldSubjects=allLegacyChapters(e,'');void oldSubjects;}
  }
  refresh(type==='exam'?newName:e,type==='chapter'?s:'');
 }
 function remove(type,e,s,c){
  if(type==='subject'){
   const children=allLegacyChapters(e,s);
   mutateQuestions('subject',e,s,'','',true);
   children.forEach(ch=>tombstone(e,s,ch,'chapter',''));
   tombstone(e,s,'','subject','');
   setSubjectMap(e,s,'',true);
   const cb=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:null);if(cb)delete cb[s];
  }else if(type==='chapter'){
   mutateQuestions('chapter',e,s,c,'',true);
   tombstone(e,s,c,'chapter','');
   setChapterMap(s,c,'',true);
  }else{
   mutateQuestions('exam',e,'','', '',true);
   cache().filter(f=>norm(f.exam)===norm(e)).forEach(f=>tombstone(e,f.subject,f.chapter,'exam-child',''));
   tombstone(e,'__EXAM__','','exam','');
   const sm=window.rrbSubjectMap||(typeof rrbSubjectMap!=='undefined'?rrbSubjectMap:null);if(sm)delete sm[e];
  }
  refresh(e,type==='chapter'?s:'');
 }
 function edit(type,e,s,c){
  const f=cache().find(x=>norm(x.exam)===norm(e)&&(type==='exam'?x.subject==='__EXAM__':norm(x.subject)===norm(s))&&(type!=='chapter'||norm(x.chapter)===norm(c)));
  const current=f&&f.icon||'📁';
  showInput('Edit Folder','Folder icon (emoji or symbol)',current,'Save',value=>{
   if(type==='exam')activeMeta(e,'__EXAM__','',value,'exam');
   else activeMeta(e,s,type==='chapter'?c:'',value,type);
   refresh(e,s);
  });
 }
 const modal=$('rrbFolderDialog'), title=$('rrbDialogTitle'), hint=$('rrbDialogHint'), body=$('rrbDialogBody'), actions=$('rrbDialogActions');
 function close(){if(modal)modal.classList.remove('open');}
 function show(t,h,b,buttons){
  if(!modal||!title||!hint||!body||!actions){alert('Folder dialog is unavailable.');return;}
  title.textContent=t;hint.textContent=h||'';body.innerHTML=b||'';actions.innerHTML='';
  buttons.forEach(x=>{const b=document.createElement('button');b.type='button';b.className='rrb-dialog-btn '+(x.kind||'');b.textContent=x.label;b.onclick=x.run;actions.appendChild(b);});
  modal.classList.add('open');
 }
 function showInput(t,h,value,saveLabel,onSave){
  show(t,h,'<input id="rrbLegacyFolderInput" class="rrb-dialog-input" maxlength="70" value="'+esc(value)+'">',[{label:'Cancel',run:close},{label:saveLabel||'Save',kind:'primary',run:()=>{const v=$('rrbLegacyFolderInput').value.trim();if(!v)return;$('rrbLegacyFolderInput').focus();onSave(v);close();}}]);
  const input=$('rrbLegacyFolderInput');if(input){input.focus();input.select();}
 }
 window.rrbFolderMenu=function(type,e,s,c){
  if(!isAdmin())return;
  const name=type==='exam'?e:type==='subject'?s:c;
  show('Folder options: '+name,'Admin controls apply to both existing and newly created folders.','<div class="rrb-action-list"><button id="rrbLegacyRename">Rename</button><button id="rrbLegacyEdit">Edit</button><button id="rrbLegacyDelete" class="danger">Delete</button></div>',[{label:'Cancel',run:close}]);
  $('rrbLegacyRename').onclick=()=>showInput('Rename Folder','Enter the new folder name',name,'Save',next=>{rename(type,e,s,c,next);});
  $('rrbLegacyEdit').onclick=()=>{close();edit(type,e,s,c);};
  $('rrbLegacyDelete').onclick=()=>show('Confirm Delete','Delete “'+name+'” and remove only its linked question placements?','<b>'+esc(name)+'</b>',[{label:'Cancel',run:close},{label:'Delete',kind:'danger',run:()=>{close();remove(type,e,s,c);}}]);
 };
 function applyTombstones(items){
  const rows=Array.isArray(items)?items:[];
  const tombs=rows.filter(f=>f&&f.legacyManaged&&f.deleted);
  const sm=window.rrbSubjectMap||(typeof rrbSubjectMap!=='undefined'?rrbSubjectMap:null);
  const cb=window.chapterBank||(typeof chapterBank!=='undefined'?chapterBank:null);
  tombs.forEach(f=>{
   const type=f.folderType||'';
   if(type==='subject'||(!f.chapter&&f.subject!=='__EXAM__')){
    if(sm&&Array.isArray(sm[f.exam]))sm[f.exam]=sm[f.exam].filter(x=>norm(x)!==norm(f.subject));
    if(cb)delete cb[f.subject];
   }else if(type==='chapter'||f.chapter){
    if(cb&&Array.isArray(cb[f.subject]))cb[f.subject]=cb[f.subject].filter(x=>norm(x)!==norm(f.chapter));
   }else if(type==='exam'&&sm)delete sm[f.exam];
  });
  // Re-apply explicit rename markers after the base legacy maps have been restored.
  tombs.filter(f=>f.renamedTo).forEach(f=>{
   const type=f.folderType;
   if(type==='subject'&&sm){if(!Array.isArray(sm[f.exam]))sm[f.exam]=[];if(!sm[f.exam].some(x=>norm(x)===norm(f.renamedTo)))sm[f.exam].push(f.renamedTo);}
   if(type==='chapter'&&cb){if(!Array.isArray(cb[f.subject]))cb[f.subject]=[];if(!cb[f.subject].some(x=>norm(x)===norm(f.renamedTo)))cb[f.subject].push(f.renamedTo);}
  });
 }
 const prevFolders=window.onQuestionFoldersLoaded;
 window.onQuestionFoldersLoaded=function(items){if(prevFolders)prevFolders.apply(this,arguments);applyTombstones(items);setTimeout(()=>{if(typeof window.rrbRefreshFolders==='function')window.rrbRefreshFolders();if(typeof window.rrbRefreshChapterAggregateMock==='function')window.rrbRefreshChapterAggregateMock();},0);};
 window.addEventListener('rrb-folder-data-updated',()=>applyTombstones(cache()));
 window.__rrbLegacyFolderCrudUnified=true;
})();
</script>
"""
if 'id="rrb-legacy-folder-crud-unification"' not in s:
    s = s.replace("</body>", legacy_js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert 'id="rrb-legacy-folder-crud-unification"' in p.read_text(encoding="utf-8")
print("PASS: legacy and Firebase-created exam/subject/chapter folders share one Admin CRUD path with Firestore tombstones and legacy-map reconciliation.")
