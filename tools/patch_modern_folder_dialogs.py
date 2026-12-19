from pathlib import Path

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")
if 'id="rrb-modern-folder-dialogs"' in h:
    raise SystemExit("Modern folder dialogs already installed")

style = r"""
<style id="rrb-modern-folder-dialogs-css">
#rrbFolderDialog{position:fixed;inset:0;z-index:99999;display:none;align-items:center;justify-content:center;padding:22px;background:rgba(12,22,38,.48);backdrop-filter:blur(5px)}
#rrbFolderDialog.open{display:flex}
#rrbFolderDialog .rrb-dialog{width:min(440px,100%);background:var(--card,#fff);color:var(--text,#17243a);border:1px solid var(--line,#dce5f1);border-radius:22px;padding:22px;box-shadow:0 24px 70px rgba(0,0,0,.24)}
#rrbFolderDialog .rrb-dialog-title{font-size:20px;font-weight:800;letter-spacing:-.3px;margin:0 0 7px}
#rrbFolderDialog .rrb-dialog-hint{font-size:13px;line-height:1.5;color:var(--muted,#64748b);margin:0 0 17px}
#rrbFolderDialog .rrb-dialog-input{width:100%;min-height:48px;border:1px solid var(--line,#dce5f1);border-radius:12px;background:var(--input-bg,#f8fafc);color:inherit;padding:12px 14px;font:inherit;outline:none}
#rrbFolderDialog .rrb-dialog-input:focus{border-color:#3978d5;box-shadow:0 0 0 3px rgba(57,120,213,.13)}
#rrbFolderDialog .rrb-icon-row{display:flex;align-items:center;gap:10px}
#rrbFolderDialog .rrb-icon-row .rrb-dialog-input{flex:1;min-width:0}
#rrbFolderDialog .rrb-pick-icon{width:48px;height:48px;flex:0 0 48px;border:1px solid var(--line,#dce5f1);border-radius:12px;background:var(--card,#fff);color:var(--blue,#1457c5);font-size:24px;font-weight:800}
#rrbFolderDialog .rrb-icon-preview{width:48px;height:48px;flex:0 0 48px;display:grid;place-items:center;border:1px solid var(--line,#dce5f1);border-radius:12px;background:var(--input-bg,#f8fafc);font-size:26px;overflow:hidden}
#rrbFolderDialog .rrb-icon-preview img{width:100%;height:100%;object-fit:contain}
#rrbFolderDialog .rrb-dialog-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:22px}
#rrbFolderDialog .rrb-dialog-btn{min-width:94px;border:1px solid var(--line,#dce5f1);border-radius:11px;padding:11px 16px;background:var(--card,#fff);color:var(--text,#17243a);font:inherit;font-weight:750}
#rrbFolderDialog .rrb-dialog-btn.primary{background:#1457c5;border-color:#1457c5;color:#fff}
#rrbFolderDialog .rrb-dialog-btn.danger{background:#b42332;border-color:#b42332;color:#fff}
#rrbFolderDialog .rrb-dialog-btn:disabled{opacity:.45}
#rrbFolderDialog .rrb-action-list{display:grid;gap:9px;margin-top:16px}
#rrbFolderDialog .rrb-action-list button{width:100%;text-align:left;border:1px solid var(--line,#dce5f1);border-radius:13px;padding:14px;background:var(--card,#fff);color:inherit;font:inherit;font-weight:750}
#rrbFolderDialog .rrb-action-list button.danger{color:#b42332}
#rrbFolderDialog .rrb-confirm-name{font-weight:800;overflow-wrap:anywhere}\n#rrbFolderDialog .rrb-crop-stage{width:144px;height:144px;margin:10px auto;border:1px solid var(--line,#dce5f1);border-radius:16px;overflow:hidden;background:repeating-conic-gradient(#eee 0 25%,#fff 0 50%) 0/16px 16px}\n#rrbFolderDialog .rrb-crop-stage canvas{width:100%;height:100%;display:block}\n#rrbFolderDialog input[type=range]{width:100%;margin:7px 0 12px;accent-color:#1457c5}\n#rrbFolderDialog label{display:block;font-size:12px;color:var(--muted,#64748b);margin-top:8px}
@media(max-width:420px){#rrbFolderDialog{padding:15px}#rrbFolderDialog .rrb-dialog{padding:19px;border-radius:19px}}
</style>
"""
js = r"""
<div id="rrbFolderDialog" role="dialog" aria-modal="true" aria-labelledby="rrbDialogTitle">
 <div class="rrb-dialog">
  <h3 class="rrb-dialog-title" id="rrbDialogTitle"></h3>
  <p class="rrb-dialog-hint" id="rrbDialogHint"></p>
  <div id="rrbDialogBody"></div>
  <div class="rrb-dialog-actions" id="rrbDialogActions"></div>
 </div>
</div>
<input id="rrbFolderIconPicker" type="file" accept="image/*,.png,.jpg,.jpeg" hidden>
<script id="rrb-modern-folder-dialogs">
(function(){
 const $=id=>document.getElementById(id), native=()=>window.RRBAuth||null, adminOn=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin&&document.documentElement.getAttribute('data-rrb-admin-theme'));
 const modal=$('rrbFolderDialog'), title=$('rrbDialogTitle'), hint=$('rrbDialogHint'), body=$('rrbDialogBody'), actions=$('rrbDialogActions');
 let ctx=null, iconValue='📁', pendingFile=null, cropImage=null, cropZoom=1, cropX=50, cropY=50;
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function close(){modal.classList.remove('open');ctx=null;pendingFile=null;}
 function show(t,h,b,buttons){title.textContent=t;hint.textContent=h||'';body.innerHTML=b||'';actions.innerHTML='';buttons.forEach(x=>{const z=document.createElement('button');z.type='button';z.className='rrb-dialog-btn '+(x.kind||'');z.textContent=x.label;z.onclick=x.run;actions.appendChild(z)});modal.classList.add('open');}
 function cancelTo(page){close();if(page==='subject'){if(typeof openExam==='function')openExam(currentExam);}else if(page==='home'){if(typeof goHome==='function')goHome();}}
 function inputDialog(t,h,value,placeholder,onSave,cancelPage){
  show(t,h,'<input id="rrbDialogInput" class="rrb-dialog-input" type="text" maxlength="70" autocomplete="off" placeholder="'+esc(placeholder||'Enter name')+'" value="'+esc(value||'')+'">',[
   {label:'Cancel',run:()=>cancelTo(cancelPage)},
   {label:'Save',kind:'primary',run:()=>{const v=$('rrbDialogInput').value.trim();if(!v){$('rrbDialogInput').focus();return;}onSave(v);}}
  ]);
  const inp=$('rrbDialogInput');inp.focus();inp.select();
 }
 function confirmDialog(t,h,label,kind,onConfirm,cancelPage){
  show(t,h,'',[
   {label:'Cancel',run:()=>cancelTo(cancelPage)},
   {label:label,kind:kind||'primary',run:()=>{close();onConfirm();}}
  ]);
 }
 function saveFolder(e,s,c,icon){const id=encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');if(native())native().saveQuestionFolder(JSON.stringify({id,exam:e,subject:s,chapter:c||'',icon:icon||''}));const cache=window.rrbFolderCache||[];const i=cache.findIndex(f=>f.id===id);const item={id,exam:e,subject:s,chapter:c||'',icon:icon||''};if(i>=0)cache[i]=item;else cache.push(item);window.rrbFolderCache=cache;}
 function refresh(){const a=native();if(a){if(typeof a.loadQuestionFolders==='function')a.loadQuestionFolders();if(typeof a.loadQuestionBank==='function')a.loadQuestionBank();if(typeof a.startQuestionFolderListener==='function')a.startQuestionFolderListener();}if(typeof window.renderExams==='function')window.renderExams();if(typeof window.rrbRefreshFolders==='function')window.rrbRefreshFolders();setTimeout(()=>{if(typeof window.renderExams==='function')window.renderExams();if(typeof window.rrbRefreshFolders==='function')window.rrbRefreshFolders();applyFolderIcons();},650);}
 function drawCrop(){const cv=$('rrbCropCanvas');if(!cv||!cropImage)return;const size=512;cv.width=size;cv.height=size;const g=cv.getContext('2d');g.clearRect(0,0,size,size);const scale=Math.max(size/cropImage.width,size/cropImage.height)*cropZoom;const w=cropImage.width*scale,h=cropImage.height*scale;const x=(size-w)*(cropX/100),y=(size-h)*(cropY/100);g.drawImage(cropImage,x,y,w,h);}
 function showCropDialog(name){show('Crop Folder Icon','Adjust the image. The square preview will fit the existing icon area.','<div class="rrb-crop-stage"><canvas id="rrbCropCanvas" width="512" height="512"></canvas></div><label>Zoom <span id="rrbZoomValue">1.0×</span><input id="rrbCropZoom" type="range" min="1" max="3" step="0.05" value="1"></label><label>Horizontal position<input id="rrbCropX" type="range" min="0" max="100" value="50"></label><label>Vertical position<input id="rrbCropY" type="range" min="0" max="100" value="50"></label>',[{label:'Cancel',run:()=>showNewIcon(name,ctx&&ctx.oldIcon||'📁')},{label:'Apply Crop',kind:'primary',run:()=>{const cv=$('rrbCropCanvas');iconValue=cv.toDataURL('image/webp',.86);if(iconValue.length>780000){show('Image too large','Please crop or resize the image further.','',[{label:'OK',kind:'primary',run:()=>showCropDialog(name)}]);return;}pendingFile=true;showNewIcon(name,iconValue);}}]);['rrbCropZoom','rrbCropX','rrbCropY'].forEach(id=>$(id).addEventListener('input',()=>{cropZoom=Number($('rrbCropZoom').value);cropX=Number($('rrbCropX').value);cropY=Number($('rrbCropY').value);$('rrbZoomValue').textContent=cropZoom.toFixed(1)+'×';drawCrop();}));drawCrop();}
 function showNewIcon(name,existingIcon){
  iconValue=existingIcon||'📁';pendingFile=null;
  const preview=()=>iconValue.indexOf('data:image/')===0?'<img src="'+iconValue+'">':esc(iconValue);
  show(ctx&&ctx.edit?'Edit Folder Icon':'New File Icon','Choose an emoji, symbol, or select an image from your device.','<div class="rrb-icon-row"><div class="rrb-icon-preview" id="rrbIconPreview">'+preview()+'</div><input id="rrbDialogIcon" class="rrb-dialog-input" maxlength="16" value="'+esc(iconValue.indexOf('data:image/')===0?'':iconValue)+'" aria-label="File icon"><button type="button" class="rrb-pick-icon" id="rrbPickIcon" aria-label="Choose image">＋</button></div>',[
   {label:'Cancel',run:()=>cancelTo(ctx&&ctx.cancelPage||'home')},
   {label:'Save',kind:'primary',run:()=>{const v=$('rrbDialogIcon');if(v&&v.value.trim())iconValue=v.value.trim();showConfirmNew(name);}}
  ]);
  $('rrbPickIcon').onclick=()=>$('rrbFolderIconPicker').click();
  $('rrbDialogIcon').oninput=e=>{iconValue=e.target.value;pendingFile=null;$('rrbIconPreview').textContent=iconValue||'📁';};
 }
 function showConfirmNew(name){
  const preview=iconValue.indexOf('data:image/')===0?'<img src="'+iconValue+'">':esc(iconValue);
  show('Confirm Save',ctx&&ctx.edit?'Update the icon for “'+name+'” across signed-in accounts.':'The new file will be published to all signed-in accounts.','<div class="rrb-icon-row"><div class="rrb-icon-preview">'+preview+'</div><div class="rrb-confirm-name">'+esc(name)+'</div></div>',[
   {label:'Cancel',run:()=>cancelTo(ctx&&ctx.cancelPage||'home')},
   {label:'Confirm Save',kind:'primary',run:()=>{if(ctx&&ctx.edit){const x=ctx;saveFolder(x.e,x.s,x.c,iconValue);close();setTimeout(()=>{if(x.type==='exam')refresh();else if(x.type==='subject'&&typeof openExam==='function')openExam(x.e);else if(typeof openSubject==='function')openSubject(x.s);},180);}else{saveFolder(name,'__EXAM__','',iconValue);close();setTimeout(refresh,150);}}}
  ]);
 }
 $('rrbFolderIconPicker').addEventListener('change',e=>{
  const f=e.target.files&&e.target.files[0];if(!f)return;
  if(!f.type.startsWith('image/')){e.target.value='';return;}
  if(f.size>10*1024*1024){show('Image too large','Please choose a JPG or PNG image smaller than 10 MB.','',[{label:'OK',kind:'primary',run:()=>showNewIcon(ctx&&ctx.name||'')}]);return;}
  const reader=new FileReader();reader.onload=()=>{const im=new Image();im.onload=()=>{cropImage=im;cropZoom=1;cropX=50;cropY=50;showCropDialog(ctx&&ctx.name||'');};im.onerror=()=>show('Invalid image','Could not open this JPG or PNG image.','',[{label:'OK',kind:'primary',run:()=>showNewIcon(ctx&&ctx.name||'')}]);im.src=String(reader.result||'');};reader.readAsDataURL(f);e.target.value='';
 });
 window.rrbAddExam=function(){if(!adminOn())return;ctx={name:''};inputDialog('New File Name','Enter a name for the new exam file.','','New File Name',n=>{ctx={name:n};showNewIcon(n);},'home');};
 window.rrbAddSubject=function(){if(!adminOn())return;inputDialog('New Folder Name','Create a subject folder inside '+currentExam+'.','','New Folder Name',n=>confirmDialog('Confirm Save','Create the new folder “'+n+'” inside '+currentExam+'?','Confirm Save','primary',()=>{saveFolder(currentExam,n,'');setTimeout(()=>{if(typeof openExam==='function')openExam(currentExam);},150);},'subject'),'subject');};
 window.rrbAddChapter=function(){if(!adminOn())return;inputDialog('New Folder Name','Create a chapter folder inside '+currentSubject+'.','','New Folder Name',n=>confirmDialog('Confirm Save','Create the new folder “'+n+'” inside '+currentSubject+'?','Confirm Save','primary',()=>{saveFolder(currentExam,currentSubject,n,'');setTimeout(()=>{if(typeof openSubject==='function')openSubject(currentSubject);},150);},'subject'),'subject');};
 function updateQuestions(type,e,s,c,next){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank)||!native())return;
  questionBank.slice().forEach(q=>{const ps=Array.isArray(q.placements)?q.placements:[];const changed=ps.map(p=>{const hit=type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c;if(!hit)return p;return type==='exam'?Object.assign({},p,{exam:next}):type==='subject'?Object.assign({},p,{subject:next}):Object.assign({},p,{chapter:next});});if(JSON.stringify(changed)!==JSON.stringify(ps)){q.placements=changed;q.folders=[...new Set(changed.map(p=>p.exam))];if(changed.length){q.exam=changed[0].exam;q.subject=changed[0].subject;q.chapter=changed[0].chapter;native().saveQuestionRecord(JSON.stringify(q));}}});
 }
 function deleteQuestions(type,e,s,c){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank)||!native())return;
  questionBank.slice().forEach(q=>{const before=Array.isArray(q.placements)?q.placements:[];const after=before.filter(p=>!(type==='exam'?p.exam===e:type==='subject'?p.exam===e&&p.subject===s:p.exam===e&&p.subject===s&&p.chapter===c));if(after.length!==before.length){if(after.length){q.placements=after;q.folders=[...new Set(after.map(p=>p.exam))];q.exam=after[0].exam;q.subject=after[0].subject;q.chapter=after[0].chapter;native().saveQuestionRecord(JSON.stringify(q));}else native().deleteQuestionRecord(q.id);}});
 }
 function folderId(e,s,c){return encodeURIComponent(e+'|'+s+'|'+(c||'')).replace(/%/g,'_');}
 function rename(type,e,s,c,n){
  updateQuestions(type,e,s,c,n);
  if(type==='exam'){
   if(window.rrbUnregisterExam)window.rrbUnregisterExam(e);
   (window.rrbFolderCache||[]).filter(f=>f.exam===e).forEach(f=>{const old=f.id||folderId(f.exam,f.subject,f.chapter);const x=Object.assign({},f,{exam:n,id:folderId(n,f.subject,f.chapter)});native().saveQuestionFolder(JSON.stringify(x));native().deleteQuestionFolder(old);});
   native().saveQuestionFolder(JSON.stringify({id:folderId(n,'__EXAM__',''),exam:n,subject:'__EXAM__',chapter:'',icon:(window.rrbFolderCache||[]).find(f=>f.exam===e&&f.subject==='__EXAM__')?.icon||'📁'}));
  }else if(type==='subject'){
   if(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[e])rrbSubjectMap[e]=rrbSubjectMap[e].map(x=>x===s?n:x);
   if(window.rrbFolderCache)window.rrbFolderCache.filter(f=>f.exam===e&&f.subject===s).forEach(f=>{const old=f.id||folderId(f.exam,f.subject,f.chapter);const x=Object.assign({},f,{subject:n,id:folderId(e,n,f.chapter)});native().saveQuestionFolder(JSON.stringify(x));native().deleteQuestionFolder(old);});
   else {saveFolder(e,n,'');native().deleteQuestionFolder(folderId(e,s,''));}
  }else{if(typeof chapterBank!=='undefined'&&chapterBank[s])chapterBank[s]=chapterBank[s].map(x=>x===c?n:x);saveFolder(e,s,n);native().deleteQuestionFolder(folderId(e,s,c));}
  const cache=window.rrbFolderCache||[];
  if(type==='exam'){cache.forEach(f=>{if(f.exam===e){f.exam=n;f.id=folderId(n,f.subject,f.chapter);}});}
  else if(type==='subject'){cache.forEach(f=>{if(f.exam===e&&f.subject===s){f.subject=n;f.id=folderId(e,n,f.chapter);}});}
  else{cache.forEach(f=>{if(f.exam===e&&f.subject===s&&f.chapter===c){f.chapter=n;f.id=folderId(e,s,n);}});}
  window.rrbFolderCache=cache;
  close();setTimeout(()=>{if(type==='exam')refresh();else if(type==='subject')openExam(e);else openSubject(s);},180);
 }
 function editIcon(type,e,s,c){const old=(window.rrbFolderCache||[]).find(f=>f.exam===e&&(type==='exam'?f.subject==='__EXAM__':type==='subject'?f.subject===s&&!f.chapter:f.subject===s&&f.chapter===c));ctx={name:c||s||e,edit:true,type,e,s,c,cancelPage:type==='exam'?'home':'subject',oldIcon:old&&old.icon||'📁'};showNewIcon(ctx.name,ctx.oldIcon);}
 function remove(type,e,s,c){
  deleteQuestions(type,e,s,c);
  if(type==='exam'){if(window.rrbUnregisterExam)window.rrbUnregisterExam(e);(window.rrbFolderCache||[]).filter(f=>f.exam===e).forEach(f=>native().deleteQuestionFolder(f.id));}
  else if(type==='subject'){if(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap[e])rrbSubjectMap[e]=rrbSubjectMap[e].filter(x=>x!==s);(window.rrbFolderCache||[]).filter(f=>f.exam===e&&f.subject===s).forEach(f=>native().deleteQuestionFolder(f.id));}
  else {if(typeof chapterBank!=='undefined'&&chapterBank[s])chapterBank[s]=chapterBank[s].filter(x=>x!==c);native().deleteQuestionFolder(folderId(e,s,c));}
  close();setTimeout(()=>{if(type==='exam')refresh();else if(type==='subject')openExam(e);else openSubject(s);},180);
 }
 window.rrbFolderMenu=function(type,e,s,c){
  if(!adminOn())return;
  const name=c||s||e;
  show('Folder options: '+name,'Choose an action for this folder.','<div class="rrb-action-list"><button id="rrbRenameAction">Rename</button><button id="rrbEditAction">Edit</button><button id="rrbDeleteAction" class="danger">Delete</button></div>',[{label:'Cancel',run:()=>close()}]);
  $('rrbEditAction').onclick=()=>editIcon(type,e,s,c);
  $('rrbRenameAction').onclick=()=>inputDialog('Rename File','Enter the new name for '+name+'.',name,'Rename File',n=>confirmDialog('Confirm Save','Save the new name “'+n+'”?','Confirm Save','primary',()=>rename(type,e,s,c,n),type==='subject'||type==='chapter'?'subject':'home'),type==='subject'||type==='chapter'?'subject':'home');
  $('rrbDeleteAction').onclick=()=>confirmDialog('Delete File Name','You are about to delete: '+name+'.','Delete','danger',()=>confirmDialog('Confirm Delete','Permanently delete “'+name+'” and its folder placements?','Confirm Delete','danger',()=>remove(type,e,s,c),type==='subject'||type==='chapter'?'subject':'home'),type==='subject'||type==='chapter'?'subject':'home');
 };
 // Render stored image icons as images rather than exposing their data URI as text.
 function iconFor(e,s,c){const f=(window.rrbFolderCache||[]).find(x=>x.exam===e&&x.subject===s&&(x.chapter||'')===(c||''));return f&&f.icon?f.icon:'';}
 function iconMarkup(value,fallback,name){if(typeof value==='string'&&value.startsWith('data:image/'))return '<img alt="" src="'+value+'"> '+esc(name||'');return esc(value||fallback||'📁')+(name?' '+esc(name):'');}
 function applyFolderIcons(){
  const grid=$('examGrid');if(grid)grid.querySelectorAll('.exam').forEach(card=>{const strong=card.querySelector('strong');if(!strong)return;const name=strong.textContent.trim();const meta=iconFor(name,'__EXAM__','');const item=(window.exams||[]).find(x=>x[0]===name);const value=meta||(item&&item[1])||'📁';const ico=card.querySelector('.ico');if(ico)ico.innerHTML=iconMarkup(value,'📁','');});
  const sg=$('subjectGrid');if(sg)sg.querySelectorAll('.rrb-admin-folder-row > .subject').forEach(card=>{const b=card.querySelector('b');if(!b)return;const name=b.textContent.replace(/^📁\s*/,'').trim();const value=iconFor(currentExam,name,'');b.innerHTML=iconMarkup(value,'📁',name);});
  const cg=$('chapterGrid');if(cg)cg.querySelectorAll('.rrb-admin-folder-row > .subject').forEach(card=>{const b=card.querySelector('b');if(!b)return;const name=b.textContent.replace(/^📁\s*/,'').trim();const value=iconFor(currentExam,currentSubject,name);b.innerHTML=iconMarkup(value,'📁',name);});
 }
 const priorRender=window.renderExams;
 if(priorRender)window.renderExams=function(list){priorRender.apply(this,arguments);setTimeout(applyFolderIcons,0);};
 const priorOpenExam=window.openExam;if(priorOpenExam)window.openExam=function(){priorOpenExam.apply(this,arguments);setTimeout(applyFolderIcons,0);};
 const priorOpenSubject=window.openSubject;if(priorOpenSubject)window.openSubject=function(){priorOpenSubject.apply(this,arguments);setTimeout(applyFolderIcons,0);};
 const css=document.createElement('style');css.textContent='#examGrid .exam .ico img{width:28px;height:28px;object-fit:contain;display:block}#subjectGrid .subject b img,#chapterGrid .subject b img{width:28px;height:28px;object-fit:contain;vertical-align:middle;display:inline-block}';document.head.appendChild(css);
 modal.addEventListener('click',e=>{if(e.target===modal)close();});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&modal.classList.contains('open'))close();});
})();
</script>
"""
h = h.replace("</head>", style + "\n</head>", 1)
h = h.replace("</body>", js + "\n</body>", 1)
p.write_text(h, encoding="utf-8")
print("Installed modern two-step folder dialogs and image icon picker.")
