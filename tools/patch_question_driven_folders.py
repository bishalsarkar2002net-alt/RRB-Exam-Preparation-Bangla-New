from pathlib import Path
HTML=Path("app/src/main/assets/index.html")
h=HTML.read_text(encoding="utf-8")
if 'id="rrb-question-driven-folder-v3"' in h:
 print("Question-driven folder model already installed")
 raise SystemExit(0)
js=r"""
<script id="rrb-question-driven-folder-v3">
(function(){
'use strict';
const $=id=>document.getElementById(id), n=()=>window.RRBAuth||null;
const norm=x=>String(x==null?'':x).normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ');
const esc=x=>String(x==null?'':x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const bank=()=>typeof questionBank!=='undefined'&&Array.isArray(questionBank)?questionBank:(Array.isArray(window.questionBank)?window.questionBank:[]);
const cache=()=>Array.isArray(window.rrbFolderCache)?window.rrbFolderCache:[];
function places(q){if(Array.isArray(q.placements)&&q.placements.length)return q.placements;const ex=Array.isArray(q.folders)&&q.folders.length?q.folders:[q.exam||''];return ex.filter(Boolean).map(e=>({exam:e,subject:q.subject||'',chapter:q.chapter||''}));}
function ident(t,e,s,c){return {exam:e,subject:t==='exam'?'__EXAM__':s||'',chapter:t==='chapter'?c||'':''};}
function same(a,b){return norm(a.exam)===norm(b.exam)&&norm(a.subject)===norm(b.subject)&&norm(a.chapter||'')===norm(b.chapter||'');}
function meta(t,e,s,c){const x=ident(t,e,s,c);return cache().find(f=>f&&f.rrbFolderV3&&f.folderType===t&&same(f,x));}
function shown(t,e,s,c,raw){const m=meta(t,e,s,c);return m&&m.displayName||raw;}
function ico(t,e,s,c){const m=meta(t,e,s,c);return m&&m.icon||'📁';}
function unique(a){const seen=new Set();return a.filter(x=>{x=String(x||'').trim();const k=norm(x);if(!k||seen.has(k))return false;seen.add(k);return true;});}
function subjects(e){return unique(bank().flatMap(q=>places(q).filter(p=>norm(p.exam)===norm(e)&&p.subject&&p.subject!=='__EXAM__').map(p=>p.subject))).filter(s=>{const m=meta('subject',e,s,'');return !(m&&m.deleted);});}
function chapters(e,s){return unique(bank().flatMap(q=>places(q).filter(p=>norm(p.exam)===norm(e)&&norm(p.subject)===norm(s)&&p.chapter).map(p=>p.chapter))).filter(c=>{const m=meta('chapter',e,s,c);return !(m&&m.deleted);});}
function admin(){return !!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin&&window.rrbQuestionAdminState.verified&&$('rrbAdminThemeSwitch')&&$('rrbAdminThemeSwitch').getAttribute('aria-checked')==='true'&&document.documentElement.getAttribute('data-rrb-admin-theme'));}
function save(t,e,s,c,extra){const x=ident(t,e,s,c),f=Object.assign({id:encodeURIComponent([x.exam,x.subject,x.chapter].join('|')).replace(/%/g,'_'),exam:x.exam,subject:x.subject,chapter:x.chapter,folderType:t,rrbFolderV3:true},extra||{}),b=n();if(!b||!b.saveQuestionFolder)throw Error('Firebase folder storage unavailable');b.saveQuestionFolder(JSON.stringify(f));const a=cache(),i=a.findIndex(z=>z&&z.id===f.id);if(i<0)a.push(f);else a[i]=f;window.rrbFolderCache=a;}
function cleanup(rows){const key='rrb-question-driven-folders-v3-cleanup';if(localStorage.getItem(key)==='1')return;const b=n();if(!b||!b.deleteQuestionFolder)return;(Array.isArray(rows)?rows:cache()).forEach(f=>{if(f&&!f.rrbFolderV3&&f.type!=='adminAccess'&&f.role!=='question_admin'&&f.id)b.deleteQuestionFolder(String(f.id));});localStorage.setItem(key,'1');window.rrbFolderCache=cache().filter(f=>f&&f.rrbFolderV3);}
function render(e){const g=$('subjectGrid');if(!g)return;g.innerHTML=subjects(e).map(s=>button('subject',e,s,'',s)).join('');g.classList.remove('hidden');}
function renderCh(e,s){const g=$('chapterGrid');if(!g)return;g.innerHTML=chapters(e,s).map(c=>button('chapter',e,s,c,c)).join('');g.classList.remove('hidden');}
function button(t,e,s,c,raw){const label=shown(t,e,s,c,raw),icon=ico(t,e,s,c),attrs=' data-stable-dot="1" data-type="'+t+'" data-folder-type="'+t+'" data-exam="'+esc(e)+'" data-subject="'+esc(s)+'" data-chapter="'+esc(c)+'"';return '<button type="button" class="subject" data-folder-open="1" data-folder-type="'+t+'" data-exam="'+esc(e)+'" data-subject="'+esc(s)+'" data-chapter="'+esc(c)+'"><b>'+esc(icon)+' '+esc(label)+'</b><small>'+(t==='subject'?'Subject Folder':'Chapter Folder')+'</small></button>'+(admin()?'<button type="button" class="rrb-f3-dot"'+attrs+'>⋮</button>':'');}
const oldExam=window.openExam;if(oldExam)window.openExam=function(e){const r=oldExam.apply(this,arguments);setTimeout(()=>render(e),0);return r;};
const oldSubject=window.openSubject;if(oldSubject)window.openSubject=function(s){const e=typeof currentExam!=='undefined'?currentExam:'',raw=subjects(e).find(x=>norm(shown('subject',e,x,'',x))===norm(s))||s,r=oldSubject.apply(this,[raw].concat([].slice.call(arguments,1)));setTimeout(()=>{renderCh(e,raw);const t=$('subjectTitle');if(t)t.textContent=shown('subject',e,raw,'',raw);},0);return r;};
function dialog(title,body,buttons){let r=$('rrbF3Dialog');if(!r){r=document.createElement('div');r.id='rrbF3Dialog';r.innerHTML='<section><h3 id="rrbF3Title"></h3><div id="rrbF3Body"></div><footer id="rrbF3Btns"></footer></section>';document.body.appendChild(r);} $('rrbF3Title').textContent=title;$('rrbF3Body').innerHTML=body;$('rrbF3Btns').innerHTML='';buttons.forEach(x=>{const b=document.createElement('button');b.textContent=x.label;b.className=x.kind||'';b.onclick=x.run;$('rrbF3Btns').appendChild(b);});r.classList.add('open');}
function close(){if($('rrbF3Dialog'))$('rrbF3Dialog').classList.remove('open');}
function refresh(e,s){try{if(n()&&n().loadQuestionFolders)n().loadQuestionFolders();}catch(_){}setTimeout(()=>{if(s&&window.openSubject)window.openSubject(shown('subject',e,s,'',s));else if(e&&window.openExam)window.openExam(e);},300);}
function menu(t,e,s,c){if(!admin())return;const raw=t==='subject'?s:c,label=shown(t,e,s,c,raw);dialog('Folder: '+label,'<button id="f3r">Rename</button><button id="f3e">Edit Logo</button><button id="f3d" class="danger">Delete</button>',[{label:'Close',run:close}]);$('f3r').onclick=()=>dialog('Rename Folder','<input id="f3name" maxlength="70" value="'+esc(label)+'">',[{label:'Cancel',run:close},{label:'Save',kind:'primary',run:()=>{const v=$('f3name').value.trim();if(!v)return;try{save(t,e,s,c,{displayName:v,icon:ico(t,e,s,c),deleted:false});close();refresh(e,t==='chapter'?s:'');}catch(x){alert(x.message);}}}]);$('f3e').onclick=()=>dialog('Edit Folder Logo','<input id="f3icon" maxlength="16" value="'+esc(ico(t,e,s,c))+'">',[{label:'Cancel',run:close},{label:'Save',kind:'primary',run:()=>{try{save(t,e,s,c,{displayName:label,icon:$('f3icon').value.trim()||'📁',deleted:false});close();refresh(e,t==='chapter'?s:'');}catch(x){alert(x.message);}}}]);$('f3d').onclick=()=>dialog('Confirm Delete','শুধু এই ফোল্ডারটি সরানো হবে। প্রশ্ন বা অন্য ফোল্ডার মুছবে না।',[{label:'Cancel',run:close},{label:'Delete',kind:'danger',run:()=>{try{save(t,e,s,c,{displayName:label,icon:ico(t,e,s,c),deleted:true,deletedAtClient:Date.now()});close();refresh(e,t==='chapter'?s:'');}catch(x){alert(x.message);}}}]);}
window.rrbFolderMenu=menu;
document.addEventListener('click',ev=>{const d=ev.target.closest&&ev.target.closest('[data-stable-dot][data-folder-type]');if(d){ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();menu(d.dataset.folderType,d.dataset.exam,d.dataset.subject,d.dataset.chapter);return;}const b=ev.target.closest&&ev.target.closest('[data-folder-open="1"]');if(!b)return;ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();if(b.dataset.folderType==='subject'&&window.openSubject)window.openSubject(b.dataset.subject);else if(window.selectChapter)window.selectChapter(b.dataset.chapter);},true);
const pf=window.onQuestionFoldersLoaded;window.onQuestionFoldersLoaded=function(rows){if(pf)pf.apply(this,arguments);cleanup(rows);setTimeout(()=>{if(typeof currentExam!=='undefined'&&currentExam)render(currentExam);if(typeof currentSubject!=='undefined'&&currentSubject)renderCh(currentExam,currentSubject);},0);};
const pq=window.onQuestionBankLoaded;window.onQuestionBankLoaded=function(){if(pq)pq.apply(this,arguments);setTimeout(()=>{if(typeof currentExam!=='undefined'&&currentExam)render(currentExam);if(typeof currentSubject!=='undefined'&&currentSubject)renderCh(currentExam,currentSubject);},0);};
const css=document.createElement('style');css.textContent='#rrbF3Dialog{display:none;position:fixed;inset:0;z-index:99999;background:#0008;align-items:center;justify-content:center;padding:18px}#rrbF3Dialog.open{display:flex}#rrbF3Dialog section{width:min(420px,100%);background:var(--card,#fff);color:var(--text,#111);border-radius:16px;padding:18px}#rrbF3Dialog input{width:100%;box-sizing:border-box;padding:12px;background:var(--input-bg,#fff);color:var(--text,#111);border:1px solid var(--line,#aaa);border-radius:9px}#rrbF3Btns{display:flex;gap:8px;justify-content:flex-end;margin-top:14px}#rrbF3Btns button,#rrbF3Body button{padding:10px 14px;border:0;border-radius:9px;background:var(--line,#ddd);color:var(--text,#111)}#rrbF3Btns .primary{background:#2563eb;color:#fff}#rrbF3Btns .danger,#rrbF3Body .danger{background:#dc2626;color:white}.rrb-f3-dot{border:0;background:transparent;color:inherit;font-size:22px}';document.head.appendChild(css);
setTimeout(()=>{if(cache().length)cleanup(cache());},500);window.__rrbQuestionDrivenFoldersV3=true;
})();
</script>
"""
if '</body>' not in h: raise SystemExit('No </body> found')
HTML.write_text(h.replace('</body>',js+'\n</body>',1),encoding='utf-8')
print('Installed question-driven folder model; question records are never changed by folder CRUD.')
