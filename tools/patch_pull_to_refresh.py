from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-pull-to-refresh-feature"' in s:
    raise SystemExit("Pull-to-refresh feature already applied")

css = r"""
<style id="rrb-pull-to-refresh-css">
.rrb-ptr-indicator{
 position:fixed;top:calc(env(safe-area-inset-top,0px) + 10px);left:50%;
 width:42px;height:42px;margin-left:-21px;border-radius:50%;
 display:flex;align-items:center;justify-content:center;
 background:var(--card,#fff);color:var(--blue,#1457c5);
 border:1px solid var(--line,#dbe3ee);box-shadow:0 4px 16px #0b234222;
 z-index:2147482000;opacity:0;transform:translateY(-58px) scale(.82);
 pointer-events:none;transition:transform .18s ease,opacity .18s ease;
}
.rrb-ptr-indicator .rrb-ptr-ring{
 width:24px;height:24px;border:3px solid currentColor;border-right-color:transparent;
 border-radius:50%;transform:rotate(0deg);
}
.rrb-ptr-indicator .rrb-ptr-label{
 position:absolute;top:45px;left:50%;right:auto;
 transform:translateX(-50%);
 display:inline-flex;align-items:center;justify-content:center;
 width:max-content;min-width:max-content;max-width:calc(100vw - 24px);
 min-height:26px;height:auto;box-sizing:border-box;
 padding:5px 12px;border:1px solid var(--line,#dbe3ee);border-radius:999px;
 background:var(--card,#fff);color:var(--ink,#14233b);
 font-size:11px;line-height:1.35;font-weight:700;text-align:center;
 white-space:nowrap;overflow:visible;overflow-wrap:normal;
 box-shadow:0 2px 8px #0b23421c;
}
.rrb-ptr-indicator.visible{opacity:1;transform:translateY(0) scale(1)}
.rrb-ptr-indicator.refreshing .rrb-ptr-ring{animation:rrbPtrSpin .72s linear infinite}
.rrb-ptr-indicator.done .rrb-ptr-ring{border-color:#16a34a;border-right-color:#16a34a}
html[data-rrb-theme="dark"] .rrb-ptr-indicator{background:#1b293b;color:#93c5fd;border-color:#34445c}
html[data-rrb-theme="dark"] .rrb-ptr-indicator .rrb-ptr-label{background:#1b293b;color:#f8fafc;border-color:#34445c}
@keyframes rrbPtrSpin{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){.rrb-ptr-indicator,.rrb-ptr-indicator .rrb-ptr-ring{transition:none;animation-duration:1.5s}}
</style>
"""
s = s.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="rrb-pull-to-refresh-feature">
(function(){
 'use strict';
 const PAGE_IDS=['home','notificationsPage','myTestsPage'];
 const MIN_PULL=76, MAX_PULL=126;
 const states=new Map();
 const native=()=>window.RRBAuth||null;
 const $=id=>document.getElementById(id);
 function visible(el){return !!el&&!el.classList.contains('hidden')&&el.getClientRects().length>0;}
 function scrollHost(target,page){
  let el=target&&target.nodeType===1?target:null;
  while(el&&el!==page&&el!==document.body){
   const style=window.getComputedStyle(el);
   if((style.overflowY==='auto'||style.overflowY==='scroll')&&el.scrollHeight>el.clientHeight+2)return el;
   el=el.parentElement;
  }
  return document.scrollingElement||document.documentElement;
 }
 function atTop(host){return !host||host===document.scrollingElement||host===document.documentElement||host===document.body
  ?(window.scrollY<=1&&document.documentElement.scrollTop<=1&&document.body.scrollTop<=1)
  :host.scrollTop<=1;
 }
 function ensureIndicator(page,id){
  let el=$('rrbPtr-'+id);
  if(!el){el=document.createElement('div');el.id='rrbPtr-'+id;el.className='rrb-ptr-indicator';el.setAttribute('aria-hidden','true');el.innerHTML='<span class="rrb-ptr-ring"></span><span class="rrb-ptr-label">নিচে টানুন</span>';page.appendChild(el);}
  return el;
 }
 function setProgress(st,dy){
  const d=Math.max(0,Math.min(MAX_PULL,dy));
  const el=st.indicator;
  el.style.transform='translateY('+Math.min(12,d*.16)+'px) scale('+(.82+Math.min(1,d/MIN_PULL)*.18)+')';
  el.style.opacity=String(Math.min(1,d/(MIN_PULL*.65)));
  el.classList.add('visible');
  const ring=el.querySelector('.rrb-ptr-ring');
  if(ring)ring.style.transform='rotate('+Math.min(360,d/MIN_PULL*300)+'deg)';
  const label=el.querySelector('.rrb-ptr-label');
  if(label)label.textContent=d>=MIN_PULL?'ছেড়ে দিন রিফ্রেশ করতে':'নিচে টানুন';
 }
 function hide(st,done){
  const el=st.indicator;
  el.classList.remove('refreshing');if(done)el.classList.add('done');
  el.style.opacity='0';el.style.transform='translateY(-58px) scale(.82)';
  setTimeout(()=>{el.classList.remove('visible','done');el.style.transform='';el.style.opacity='';},260);
 }
 async function refreshHome(){
  const jobs=[];
  if(typeof window.syncLiveContent==='function')jobs.push(Promise.resolve().then(()=>window.syncLiveContent()));
  try{const a=native();if(a){if(typeof a.loadQuestionBank==='function')a.loadQuestionBank();if(typeof a.loadQuestionFolders==='function')a.loadQuestionFolders();if(typeof a.startQuestionFolderListener==='function')a.startQuestionFolderListener();if(typeof a.startPublishedQuestionListener==='function')a.startPublishedQuestionListener();if(typeof a.getStudentProfile==='function')a.getStudentProfile();}}catch(e){}
  if(typeof window.renderExams==='function')try{window.renderExams();}catch(e){}
  await Promise.allSettled(jobs);
  await new Promise(resolve=>setTimeout(resolve,700));
  if(typeof window.renderExams==='function')try{window.renderExams();}catch(e){}
  if(typeof window.rrbRefreshFolders==='function')try{window.rrbRefreshFolders();}catch(e){}
 }
 async function refreshNotifications(){
  const jobs=[];
  if(typeof window.syncLiveContent==='function')jobs.push(Promise.resolve().then(()=>window.syncLiveContent()));
  try{const a=native();if(a){if(typeof a.loadQuestionBank==='function')a.loadQuestionBank();if(typeof a.loadAdminNotifications==='function')a.loadAdminNotifications();if(typeof a.startAdminNotificationListener==='function')a.startAdminNotificationListener();if(typeof a.startPublishedQuestionListener==='function')a.startPublishedQuestionListener();}}catch(e){}
  if(typeof window.renderNotifications==='function')try{window.renderNotifications();}catch(e){}
  await Promise.allSettled(jobs);
  if(typeof window.renderNotifications==='function')try{window.renderNotifications();}catch(e){}
 }
 async function refreshMyTests(){
  if(typeof window.renderMyTests==='function')window.renderMyTests();
  else{
   // Fallback: re-read this device's saved attempts and refresh the existing list.
   try{const a=JSON.parse(localStorage.getItem('rrb_attempts')||'[]');if(typeof window.renderMyTests==='function')window.renderMyTests(a);}catch(e){}
  }
 }
 async function doRefresh(st){
  if(st.refreshing)return;
  st.refreshing=true;st.indicator.classList.add('visible','refreshing');
  st.indicator.style.opacity='1';st.indicator.style.transform='translateY(0) scale(1)';
  const label=st.indicator.querySelector('.rrb-ptr-label');if(label)label.textContent='রিফ্রেশ হচ্ছে…';
  const started=Date.now();
  try{
   if(st.id==='home')await refreshHome();
   else if(st.id==='notificationsPage')await refreshNotifications();
   else await refreshMyTests();
  }catch(e){/* Keep the current page usable if one data source is unavailable. */}
  const wait=Math.max(0,750-(Date.now()-started));
  setTimeout(()=>{
   if(label)label.textContent='আপডেট সম্পন্ন';
   st.indicator.classList.remove('refreshing');st.indicator.classList.add('done');
   setTimeout(()=>{hide(st,true);st.refreshing=false;},350);
  },wait);
 }
 function install(id){
  const page=$(id);if(!page||states.has(id))return;
  const st={id,page,indicator:ensureIndicator(page,id),startY:0,lastY:0,host:null,pulling:false,refreshing:false,prevent:false};
  states.set(id,st);
  page.addEventListener('touchstart',ev=>{
   if(st.refreshing||!visible(page)||!ev.touches||ev.touches.length!==1)return;
   st.host=scrollHost(ev.target,page);
   if(!atTop(st.host))return;
   st.startY=ev.touches[0].clientY;st.lastY=st.startY;st.pulling=true;st.prevent=false;
  },{passive:true});
  page.addEventListener('touchmove',ev=>{
   if(!st.pulling||st.refreshing||!visible(page)||!ev.touches||ev.touches.length!==1)return;
   const y=ev.touches[0].clientY,dy=y-st.startY;st.lastY=y;
   if(dy<=0){st.pulling=false;hide(st,false);return;}
   if(!atTop(st.host)){st.pulling=false;hide(st,false);return;}
   if(dy>8){st.prevent=true;if(ev.cancelable)ev.preventDefault();setProgress(st,dy);}
  },{passive:false});
  page.addEventListener('touchend',()=>{
   if(!st.pulling)return;
   const dy=st.lastY-st.startY;st.pulling=false;
   if(dy>=MIN_PULL&&atTop(st.host))doRefresh(st);else hide(st,false);
  },{passive:true});
  page.addEventListener('touchcancel',()=>{st.pulling=false;if(!st.refreshing)hide(st,false);},{passive:true});
 }
 function init(){PAGE_IDS.forEach(install);}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
 // Pages may be reconstructed by navigation/auth code; attach to them when they appear.
 const observer=new MutationObserver(()=>{PAGE_IDS.forEach(id=>{const p=$(id);if(p&&!states.has(id))install(id);});});
 observer.observe(document.body,{childList:true,subtree:true});
})();
</script>
"""
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Enabled Home pull-to-refresh and Firestore refresh; retained independent refresh on Notifications and My Tests.")
