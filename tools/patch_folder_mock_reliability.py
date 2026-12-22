from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
tag='id="rrb-folder-mock-reliability-repair"'
if tag in s:
 a=s.index('<script id="'+tag+'">'); b=s.index('</script>',a)+9; s=s[:a]+s[b:]
js=r"""
<script id="rrb-folder-mock-reliability-repair">
(function(){
 const $=id=>document.getElementById(id), clean=v=>String(v||'').trim(), norm=v=>clean(v).toLowerCase().replace(/\s+/g,' ');
 const folder=e=>(e==='RPF Constable'||e==='RPF SI')?'RPF':e==='RRB JE'?'JE':e;
 function admin(){const r=window.rrbQuestionAdminState||{},b=$('rrbAdminThemeSwitch');return !!(r.admin&&r.verified&&b&&b.getAttribute('aria-checked')==='true'&&document.documentElement.getAttribute('data-rrb-admin-theme'));}
 function native(){return window.RRBAuth||window.Android||window.AndroidBridge||window.NativeBridge||window.AndroidInterface||null;}
 function id(e,s,c){return encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');}
 function cache(){if(!Array.isArray(window.rrbFolderCache))window.rrbFolderCache=[];return window.rrbFolderCache;}
 function saveMeta(e,s,c,icon){const x={id:id(e,s,c),exam:e,subject:s,chapter:c||'',icon:icon||'📁'},a=cache(),i=a.findIndex(f=>f.id===x.id);if(i<0)a.push(x);else a[i]=x;const n=native();if(!n||typeof n.saveQuestionFolder!=='function')throw Error('Folder storage bridge unavailable');n.saveQuestionFolder(JSON.stringify(x));}
 function refresh(e,s){const n=native();try{if(n&&n.loadQuestionFolders)n.loadQuestionFolders();if(n&&n.loadQuestionBank)n.loadQuestionBank();}catch(_){}setTimeout(()=>{try{if(e&&window.openExam)window.openExam(e);if(s&&$('subjectPage')&&!$('subjectPage').classList.contains('hidden')&&window.openSubject)window.openSubject(s);}catch(_){}window.dispatchEvent(new Event('rrb-question-bank-updated'));},500);}
 function placements(q){return Array.isArray(q.placements)?q.placements:[];}
 // questionBank is declared as a page-level lexical variable in some app builds, not window.questionBank.
 function bank(){if(typeof questionBank!=='undefined'&&Array.isArray(questionBank))return questionBank;return Array.isArray(window.questionBank)?window.questionBank:null;}
 function saveQ(q,ps){const n=native();if(!n)throw Error('Question storage bridge unavailable');q.placements=ps;q.folders=[...new Set(ps.map(p=>p.exam))];if(ps.length){q.exam=ps[0].exam;q.subject=ps[0].subject;q.chapter=ps[0].chapter;n.saveQuestionRecord(JSON.stringify(q));}else n.deleteQuestionRecord(q.id);}
 function mutate(type,e,s,c,next,del){const n=native(),qs=bank();if(!n||!qs)throw Error('Question bank unavailable');qs.slice().forEach(q=>{let changed=false;const after=[];placements(q).forEach(p=>{const hit=type==='subject'?p.exam===folder(e)&&norm(p.subject)===norm(s):p.exam===folder(e)&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c);if(!hit){after.push(p);return;}changed=true;if(!del)after.push(type==='subject'?Object.assign({},p,{subject:next}):Object.assign({},p,{chapter:next}));});if(changed)saveQ(q,after);});}
 function updateCache(type,e,s,c,n){const a=cache();a.forEach(f=>{if(f.exam===folder(e)&&(type==='subject'?norm(f.subject)===norm(s):norm(f.subject)===norm(s)&&norm(f.chapter)===norm(c))){if(type==='subject')f.subject=n;else f.chapter=n;f.id=id(f.exam,f.subject,f.chapter);}});}
 function rename(type,e,s,c,n){const old=type==='subject'?s:c;if(!n||norm(n)===norm(old))return;mutate(type,e,s,c,n,false);const a=cache().filter(f=>f.exam===folder(e)&&(type==='subject'?norm(f.subject)===norm(s):norm(f.subject)===norm(s)&&norm(f.chapter)===norm(c)));const nb=native();a.forEach(f=>{const oldId=f.id||id(f.exam,f.subject,f.chapter),x=Object.assign({},f,type==='subject'?{subject:n}:{chapter:n});x.id=id(x.exam,x.subject,x.chapter);nb.saveQuestionFolder(JSON.stringify(x));nb.deleteQuestionFolder(oldId);});if(type==='subject'&&window.rrbSubjectMap&&Array.isArray(window.rrbSubjectMap[e]))window.rrbSubjectMap[e]=window.rrbSubjectMap[e].map(x=>norm(x)===norm(s)?n:x);updateCache(type,e,s,c,n);if(!a.length)saveMeta(folder(e),type==='subject'?n:s,type==='chapter'?n:'','📁');refresh(e,type==='chapter'?s:'');}
 function remove(type,e,s,c){mutate(type,e,s,c,'',true);const a=cache().filter(f=>f.exam===folder(e)&&(type==='subject'?norm(f.subject)===norm(s):norm(f.subject)===norm(s)&&norm(f.chapter)===norm(c))),n=native();a.forEach(f=>n.deleteQuestionFolder(f.id||id(f.exam,f.subject,f.chapter)));window.rrbFolderCache=cache().filter(f=>!a.includes(f));if(type==='subject'&&window.rrbSubjectMap&&Array.isArray(window.rrbSubjectMap[e]))window.rrbSubjectMap[e]=window.rrbSubjectMap[e].filter(x=>norm(x)!==norm(s));refresh(e,type==='chapter'?s:'');}
 window.rrbAddSubject=function(){if(!admin())return;const e=clean(currentExam);if(!e)return alert('প্রথমে Exam Folder খুলুন।');const n=clean(prompt('নতুন Subject-এর নাম লিখুন:'));if(!n)return;try{saveMeta(folder(e),n,'','📁');if(!window.rrbSubjectMap)window.rrbSubjectMap={};if(!Array.isArray(window.rrbSubjectMap[e]))window.rrbSubjectMap[e]=[];if(!window.rrbSubjectMap[e].some(x=>norm(x)===norm(n)))window.rrbSubjectMap[e].push(n);refresh(e,'');}catch(x){alert('Subject Save হয়নি: '+x.message);}};
 window.rrbAddChapter=function(){if(!admin())return;const e=clean(currentExam),s=clean(currentSubject);if(!e||!s)return alert('প্রথমে Subject Folder খুলুন।');const n=clean(prompt('নতুন Chapter-এর নাম লিখুন:'));if(!n)return;try{saveMeta(folder(e),s,n,'📁');refresh(e,s);}catch(x){alert('Chapter Save হয়নি: '+x.message);}};
 const oldMenu=window.rrbFolderMenu;
 window.rrbFolderMenu=function(type,e,s,c){if(!admin())return;if(type!=='subject'&&type!=='chapter'){if(oldMenu)return oldMenu.apply(this,arguments);return;}const name=type==='subject'?s:c,a=clean(prompt('Folder: '+name+'\nR = Rename\nE = Edit Icon\nD = Delete')).toLowerCase();if(!a)return;if(a==='e'){if(oldMenu)return oldMenu.apply(this,arguments);return;}if(a==='r'){const n=clean(prompt('নতুন নাম লিখুন:',name));if(!n)return;try{rename(type,e,s,c,n);}catch(x){alert('Rename হয়নি: '+x.message);}return;}if(a==='d'){if(!confirm('“'+name+'” Folder এবং এর প্রশ্নের placement Delete করবেন?'))return;try{remove(type,e,s,c);}catch(x){alert('Delete হয়নি: '+x.message);}return;}alert('R, E অথবা D লিখুন।');};
 function stages(name){const raw=(typeof stageConfig!=='undefined'&&stageConfig[name])?stageConfig[name]:[];return raw.filter(st=>/\bCBT\b/i.test(String(st.id||'')+' '+String(st.label||''))&&!/(PET|PMT|CBAT|Typing|DV|Medical)/i.test(String(st.id||'')+' '+String(st.label||'')));}
 function render(name){const a=stages(name);if(!a.length)return '<div class="notice">এই Exam-এর CBT Full Mock configuration পাওয়া যায়নি।</div>';return a.map(st=>'<button class="test" type="button" onclick="startFullMock('+JSON.stringify(st.id)+')"><b>'+String(st.label||st.id)+'</b><span>'+String(st.detail||'Full Mock Test')+'</span></button>').join('');}
 window.rrbRenderReliableFullMockStages=function(){const f=$('fullTests');if(f)f.innerHTML='<button class="test" onclick="closeFullMockSelection()"><b>← Back to Subject Folders</b></button><h3>Full Mock Test</h3>'+render(currentExam);};
 window.openFullMockSelection=function(){window.rrbFullMockSelectionOpen=true;const g=$('subjectGrid');if(g)g.classList.add('hidden');const f=$('fullTests');if(f){f.classList.remove('hidden');window.rrbRenderReliableFullMockStages();}const t=$('examTitle');if(t)t.textContent=currentExam+' • Full Mock Test';};
 window.__rrbFolderMockReliabilityRepair=true;
})();
</script>
"""
if '</body>' not in s: raise SystemExit('Missing body close')
s=s.replace('</body>',js+'\n</body>',1)
p.write_text(s,encoding='utf-8')
print('PASS: reliable folder CRUD and CBT stage selection installed')
