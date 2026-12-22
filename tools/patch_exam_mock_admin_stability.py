from pathlib import Path
p=Path("app/src/main/assets/index.html"); s=p.read_text(encoding="utf-8")
marker='id="rrb-exam-mock-admin-stability-repair"'
if marker in s:
 a=s.index('<script id="'+marker+'">'); b=s.index('</script>',a)+9; s=s[:a]+s[b:]
js=r"""
<script id="rrb-exam-mock-admin-stability-repair">
(function(){
 const $=id=>document.getElementById(id), norm=v=>String(v||'').toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]/g,'');
 const folder=e=>(e==='RPF Constable'||e==='RPF SI')?'RPF':e;
 const bank=()=>typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:[];
 const places=q=>Array.isArray(q&&q.placements)?q.placements:[];
 function examOK(q,e){
  if(!q||q.reviewRequired||q.published===false)return false;
  const f=folder(e),ps=places(q),ok=ps.some(p=>p&&(p.exam===f||p.exam===e))||(Array.isArray(q.folders)&&q.folders.includes(f));
  if(!ok)return false;
  if(e==='NTPC G'&&/NTPC\s+UG/i.test(q.exam||''))return false;
  if(e==='NTPC UG'&&/NTPC\s+GRADUATE|NTPC\s+G\b/i.test(q.exam||''))return false;
  return true;
 }
 function hasSubject(q,e,s){return norm(q.subject)===norm(s)||places(q).some(p=>p&&(p.exam===folder(e)||p.exam===e)&&norm(p.subject)===norm(s));}
 function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
 function begin(rows,minutes,title,label){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(!rows.length){alert('এই পরীক্ষার জন্য কোনো উপযুক্ত প্রশ্ন পাওয়া যায়নি।');return;}
  testQuestions=shuffle(rows);answers={};questionIndex=0;currentTestMarks=rows.length;remaining=(Number(minutes)||90)*60;
  if(window.hideAll)window.hideAll();if($('testPage'))$('testPage').classList.remove('hidden');
  if($('testTitle'))$('testTitle').textContent=title;
  if($('testMarks'))$('testMarks').textContent=label||rows.length+' Questions';
  if($('testCount'))$('testCount').textContent=rows.length+' Questions';
  if(window.renderQuestion)window.renderQuestion();if(window.updateTimer)window.updateTimer();if(window.stopTimer)window.stopTimer();
  if(window.submitTest)timerId=setInterval(()=>{remaining--;if(window.updateTimer)window.updateTimer();if(remaining<=0)window.submitTest(true);},1000);
 }
 window.startSubjectFullMock=function(subject,target){
  currentSubject=subject;currentChapter='';currentStage='';
  let rows=[];try{rows=window.getPool?window.getPool():[];}catch(e){}
  const wanted=Math.max(1,Number(target)||rows.length);rows=shuffle(rows).slice(0,Math.min(wanted,rows.length));
  begin(rows,target===75?60:90,(currentExam||'')+' • '+subject+' • Subject Mock Test',rows.length+' Questions • '+wanted+' Marks Target');
 };
 window.startFullMock=function(stage,marks,minutes){
  const e=currentExam||'';currentStage=stage||'';currentSubject='';currentChapter='';
  let rows=bank().filter(q=>examOK(q,e));
  const stageRows=rows.filter(q=>!q.stage||norm(q.stage)===norm(stage)||norm(q.stage).includes(norm(stage)));
  if(stageRows.length)rows=stageRows;
  if(!marks&&typeof stageConfig!=='undefined'&&Array.isArray(stageConfig[e])){const cfg=stageConfig[e].find(x=>String(x.id)===String(stage));if(cfg){const dm=String(cfg.detail||'').match(/(\d+)\s+Questions/i),tm=String(cfg.detail||'').match(/(\d+)\s+Minutes/i);if(dm)marks=Number(dm[1]);if(!minutes&&tm)minutes=Number(tm[1]);}}
  const wanted=Math.max(1,Number(marks)||rows.length);
  begin(shuffle(rows).slice(0,Math.min(wanted,rows.length)),minutes||90,e+' • '+stage+' • Full Mock Test',Math.min(wanted,rows.length)+' Questions • '+wanted+' Marks Pattern');
 };
 function chapterList(e,s){
  let a=[];(window.rrbFolderCache||[]).forEach(f=>{if(f&&f.exam===folder(e)&&f.subject===s&&f.chapter)a.push(f.chapter);});
  bank().forEach(q=>{if(!examOK(q,e)||!hasSubject(q,e,s))return;if(q.chapter)a.push(q.chapter);places(q).forEach(p=>{if(p&&(p.exam===folder(e)||p.exam===e)&&norm(p.subject)===norm(s)&&p.chapter)a.push(p.chapter);});});
  return [...new Map(a.filter(Boolean).map(v=>[norm(v),String(v).trim()])).values()];
 }
 function chapterCount(e,s,c){return bank().filter(q=>examOK(q,e)&&hasSubject(q,e,s)&&((norm(q.chapter)===norm(c)&&(!q.subject||norm(q.subject)===norm(s)))||places(q).some(p=>p&&(p.exam===folder(e)||p.exam===e)&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c)))).length;}
 function adminOn(){let r=window.rrbQuestionAdminState||{},b=$('rrbAdminThemeSwitch');return !!(r.admin&&r.verified&&b&&b.getAttribute('aria-checked')==='true'&&document.documentElement.getAttribute('data-rrb-admin-theme'));}
 const esc=v=>String(v||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function decorate(id,type){
  const g=$(id);if(!g)return;
  if(!adminOn()){g.querySelectorAll('[data-stable-dot],.stable-add').forEach(x=>x.remove());g.querySelectorAll('.stable-row').forEach(w=>{let b=w.querySelector('button.subject');if(b)w.replaceWith(b);});return;}
  [...g.querySelectorAll('button.subject')].forEach(b=>{let w=b.parentElement;if(!(w&&w.parentElement===g&&w.classList.contains('rrb-admin-folder-row'))){w=document.createElement('div');w.className='rrb-admin-folder-row';b.before(w);w.appendChild(b);}w.classList.add('stable-row');if(w.querySelector('[data-stable-dot]'))return;let n=b.querySelector('b'),v=(n?n.textContent:b.textContent).replace(/^[📁📂]\s*/,'').trim(),e=currentExam||'',s=currentSubject||'';let d=document.createElement('button');d.type='button';d.className='rrb-admin-dot';d.textContent='⋮';d.setAttribute('aria-label','Folder options');d.dataset.stableDot='1';d.dataset.type=type;d.dataset.exam=e;d.dataset.subject=type==='subject'?v:s;d.dataset.chapter=type==='chapter'?v:'';w.appendChild(d);});
  if(!g.querySelector('.stable-add')){let b=document.createElement('button');b.type='button';b.className='rrb-admin-add stable-add';b.textContent=type==='subject'?'＋ Add Subject':'＋ Add Chapter';b.onclick=()=>type==='subject'?window.rrbAddSubject&&window.rrbAddSubject():window.rrbAddChapter&&window.rrbAddChapter();g.appendChild(b);}
 }
 function refresh(){
  const e=currentExam||'',s=currentSubject||'';
  let cg=$('chapterGrid');if(cg&&$('subjectPage')&&!$('subjectPage').classList.contains('hidden')){
   let names=chapterList(e,s);
   if(names.length&&cg.querySelectorAll('button.subject').length!==names.length)cg.innerHTML=names.map(n=>'<button class="subject" type="button" onclick="selectChapter('+JSON.stringify(n)+')"><b>📁 '+esc(n)+'</b><small></small></button>').join('');
   cg.querySelectorAll('button.subject').forEach((b,i)=>{let n=b.querySelector('b');if(!n)return;let c=n.textContent.replace(/^[📁📂]\s*/,'').trim(),sm=b.querySelector('small');if(sm)sm.textContent='Chapter '+(i+1)+' • '+chapterCount(e,s,c)+' Questions';});
   decorate('chapterGrid','chapter');
  }
  decorate('subjectGrid','subject');
 }
 document.addEventListener('click',ev=>{let b=ev.target.closest&&ev.target.closest('[data-stable-dot]');if(!b)return;ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();if(adminOn()&&window.rrbFolderMenu)window.rrbFolderMenu(b.dataset.type,b.dataset.exam,b.dataset.subject||'',b.dataset.chapter||'');},true);
 ['openExam','openSubject','selectChapter'].forEach(k=>{let old=window[k];if(typeof old==='function'&&!old.__stableRepair){let f=function(){let r=old.apply(this,arguments);setTimeout(refresh,0);setTimeout(refresh,100);return r;};f.__stableRepair=true;window[k]=f;}});
 const mo=new MutationObserver(()=>{if(!window.__stableRefreshQueued){window.__stableRefreshQueued=true;Promise.resolve().then(()=>{window.__stableRefreshQueued=false;refresh();});}});
 function init(){['subjectGrid','chapterGrid'].forEach(id=>{let g=$(id);if(g&&!g.__stableObserved){g.__stableObserved=true;mo.observe(g,{childList:true,subtree:true});}});refresh();bindSwitch();}
 function bindSwitch(){
  let b=$('rrbAdminThemeSwitch');if(!b||b.__stableToggle)return;b.__stableToggle=true;
  b.onclick=function(ev){if(ev){ev.preventDefault();ev.stopPropagation();}let r=window.rrbQuestionAdminState||{};if(!r.admin||!r.verified)return;let next=b.getAttribute('aria-checked')==='true'?'':(r.owner?'main':'sub');if(next)document.documentElement.setAttribute('data-rrb-admin-theme',next);else document.documentElement.removeAttribute('data-rrb-admin-theme');b.setAttribute('aria-checked',next?'true':'false');let sub=$('rrbMainAdminSubButton');if(sub)sub.style.display=r.owner&&next?'flex':'none';try{if(window.RRBSystemBars&&RRBSystemBars.setAdminTheme)RRBSystemBars.setAdminTheme(next||'blue');}catch(e){}let o=$('rrbAdminThemeTransition');if(o){o.className=next==='main'?'main':next==='sub'?'sub':'blue';o.classList.remove('active');requestAnimationFrame(()=>o.classList.add('active'));setTimeout(()=>o.classList.remove('active'),760);}setTimeout(refresh,0);};
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
 let g=$('rrbStudentGreeting');if(g)new MutationObserver(bindSwitch).observe(g,{childList:true});
 let prev=window.onQuestionAdminState;window.onQuestionAdminState=function(v){if(prev)prev.apply(this,arguments);setTimeout(()=>{bindSwitch();refresh();},0);};
 window.addEventListener('rrb-question-bank-updated',refresh);setInterval(()=>{bindSwitch();refresh();},900);
 window.rrbRefreshStableExamFolders=refresh;
})();
</script>
"""
if "</body>" not in s: raise SystemExit("Missing body close")
s=s.replace("</body>",js+"\n</body>",1);p.write_text(s,encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: placement-aware mock launch, chapter counts, persistent folder menus and Admin Mode switch repair installed.")
