from pathlib import Path

hp=Path("app/src/main/assets/index.html")
h=hp.read_text(encoding="utf-8")
if 'id="rrb-admin-theme-switch"' in h:
    raise SystemExit("Admin theme switch already exists")
css=r"""
<style id="rrb-admin-theme-switch-css">
/* Admin mode responsive viewport and horizontal overflow containment */
html,body{width:100%;max-width:100%;min-width:0;margin:0;overflow-x:hidden!important;overscroll-behavior-x:none;touch-action:pan-y pinch-zoom}
html{overflow-x:clip!important}
body{position:relative}
*,*::before,*::after{box-sizing:border-box;max-width:100%}
.app,#app,.screen,.page,.content,.top{min-width:0;max-width:100%}
img,video,canvas,svg,iframe{max-width:100%;height:auto}
input,select,textarea,button{max-width:100%;min-width:0}
pre,code,.long-text,.question-text{overflow-wrap:anywhere;word-break:break-word}
#rrbAdminThemeTransition{position:fixed!important;inset:0!important;width:100%!important;height:100%!important;max-width:100vw!important;overflow:hidden!important;contain:strict;clip-path:inset(0)}

#rrbStudentGreeting{position:relative!important}
#rrbAdminThemeSwitch{position:absolute;right:13px;top:50%;transform:translateY(calc(-50% + 8mm)) rotate(-7deg);width:48px;height:25px;padding:0;border:1px solid #ffffffc9;border-radius:44% 56% 42% 58% / 55% 40% 60% 45%;background:#0005;display:flex;align-items:center;justify-content:flex-start;cursor:pointer;z-index:20;box-shadow:0 2px 9px #0018;transition:background .35s,box-shadow .35s}
/* Remove Android WebView/browser tap and focus highlight without changing the switch visuals */
#rrbAdminThemeSwitch,#rrbAdminThemeSwitch:focus,#rrbAdminThemeSwitch:focus-visible,#rrbAdminThemeSwitch:active{outline:none!important;box-shadow:0 2px 9px #0018!important;-webkit-tap-highlight-color:transparent!important;-webkit-appearance:none;appearance:none;}
#rrbAdminThemeSwitch::-moz-focus-inner{border:0!important;}
#rrbAdminThemeSwitch{-webkit-user-select:none;user-select:none;touch-action:manipulation;}
/* Suppress WebView's rectangular pressed/focus overlay while preserving the switch's own animation */
#rrbAdminThemeSwitch,
#rrbAdminThemeSwitch:hover,
#rrbAdminThemeSwitch:active,
#rrbAdminThemeSwitch:focus,
#rrbAdminThemeSwitch:focus-visible{
  outline:0!important;
  -webkit-tap-highlight-color:rgba(0,0,0,0)!important;
  -webkit-focus-ring-color:transparent!important;
  -webkit-appearance:none!important;
  appearance:none!important;
  background-image:none!important;
  -webkit-user-select:none!important;
  user-select:none!important;
  -webkit-touch-callout:none!important;
}
#rrbAdminThemeSwitch::-moz-focus-inner{border:0!important;padding:0!important}
#rrbAdminThemeSwitch:focus{box-shadow:0 2px 9px #0018!important}
#rrbAdminThemeSwitch *{-webkit-tap-highlight-color:transparent!important}
#rrbAdminThemeSwitch .rrb-switch-knob{width:17px;height:17px;margin:2px;border-radius:48% 52% 50% 50%;background:#fff;box-shadow:0 1px 5px #0006;transition:transform .42s cubic-bezier(.2,.8,.2,1)}
#rrbAdminThemeSwitch::before{content:"";position:absolute;left:10px;top:10px;width:27px;height:6px;border-top:2px solid #ffffff80;border-radius:50%;transform:rotate(-5deg);pointer-events:none}
#rrbAdminThemeSwitch[aria-checked="true"] .rrb-switch-knob{transform:translateX(22px) rotate(180deg)}
#rrbAdminThemeSwitch[aria-checked="true"]{justify-content:flex-end;background:#ffffff55}
#rrbMainAdminSubButton{position:absolute;right:0;top:calc(50% + 8mm + 17px);display:none;align-items:center;justify-content:center;gap:3px;min-height:18px;padding:1px 5px;border:1px solid #ffffffa8;border-radius:9px;background:#ffffff24;color:#fff;font-size:9px;font-weight:700;line-height:1;white-space:nowrap;cursor:pointer;z-index:21;text-shadow:0 1px 2px #0008;box-shadow:0 1px 5px #0015}#rrbMainAdminSubButton:active{transform:scale(.96)}
html[data-rrb-admin-theme="main"]{--blue:#c99a18;--blue2:#fff3c4}
html[data-rrb-admin-theme="main"] .top,html[data-rrb-admin-theme="main"] #rrbStudentGreeting{background:linear-gradient(120deg,#9b7110,#e4bd45 52%,#b88712)!important;color:#fff!important}
html[data-rrb-admin-theme="main"] .primary,html[data-rrb-admin-theme="main"] .progress>div,html[data-rrb-admin-theme="main"] .tabbar b{background:#c99a18!important;color:#fff!important}
html[data-rrb-admin-theme="main"] .test b,html[data-rrb-admin-theme="main"] .score,html[data-rrb-admin-theme="main"] .back,html[data-rrb-admin-theme="main"] .secondary{color:#a87908!important}
html[data-rrb-admin-theme="main"] .chip{background:#fff3c4!important;color:#a87908!important}
html[data-rrb-admin-theme="main"] .option.selected{border-color:#c99a18!important;background:#fff9e7!important}
html[data-rrb-admin-theme="main"] .option input{accent-color:#c99a18!important}
html[data-rrb-admin-theme="sub"]{--blue:#a51f32;--blue2:#35131b}
html[data-rrb-admin-theme="sub"] .top,html[data-rrb-admin-theme="sub"] #rrbStudentGreeting{background:linear-gradient(120deg,#100d10,#35131b 58%,#711827)!important;color:#fff!important}
html[data-rrb-admin-theme="sub"] .primary,html[data-rrb-admin-theme="sub"] .progress>div,html[data-rrb-admin-theme="sub"] .tabbar b{background:#8f1d30!important;color:#fff!important}
html[data-rrb-admin-theme="sub"] .test b,html[data-rrb-admin-theme="sub"] .score,html[data-rrb-admin-theme="sub"] .back,html[data-rrb-admin-theme="sub"] .secondary{color:#a51f32!important}
html[data-rrb-admin-theme="sub"] .chip{background:#35131b!important;color:#ffd9df!important}
html[data-rrb-admin-theme="sub"] .option.selected{border-color:#a51f32!important;background:#fff0f2!important}
html[data-rrb-admin-theme="sub"] .option input{accent-color:#a51f32!important}
#rrbAdminThemeTransition{position:fixed;inset:0;z-index:2147483000;pointer-events:none;opacity:0;overflow:hidden}
#rrbAdminThemeTransition.active{opacity:1}
#rrbAdminThemeTransition .core{position:absolute;left:50%;top:50%;width:12vmax;height:12vmax;transform:translate(-50%,-50%) scale(.05);border-radius:50%;filter:blur(2px);opacity:0}
#rrbAdminThemeTransition.active .core{animation:rrbExpand 1250ms cubic-bezier(.12,.72,.18,1) both}
#rrbAdminThemeTransition .ring{position:absolute;left:50%;top:50%;width:18vmax;height:18vmax;border:2px solid currentColor;border-radius:50%;transform:translate(-50%,-50%) scale(.08);opacity:0;box-shadow:0 0 22px currentColor,inset 0 0 22px currentColor}
#rrbAdminThemeTransition.active .ring{animation:rrbRing 1150ms ease-out both}
#rrbAdminThemeTransition .flash{position:absolute;inset:0;opacity:0;background:radial-gradient(circle at center,currentColor,transparent 67%)}
#rrbAdminThemeTransition.active .flash{animation:rrbFlash 950ms ease-out both}
#rrbAdminThemeTransition .particle{position:absolute;left:50%;top:50%;width:5px;height:5px;border-radius:50%;background:currentColor;box-shadow:0 0 10px currentColor,0 0 22px currentColor;opacity:0}
#rrbAdminThemeTransition.active .particle{animation:rrbParticle 1050ms ease-out both}
#rrbAdminThemeTransition.main{color:#ffd75a;background:radial-gradient(circle,#3d2b08,#130f08 48%,#050505)}
#rrbAdminThemeTransition.sub{color:#ff354f;background:radial-gradient(circle,#48101b,#160d12 48%,#030303)}
#rrbAdminThemeTransition.blue{color:#72b7ff;background:radial-gradient(circle,#164b9b,#071b3a 48%,#030814)}
@keyframes rrbExpand{0%{transform:translate(-50%,-50%) scale(.04);opacity:0}18%{opacity:.95}100%{transform:translate(-50%,-50%) scale(28);opacity:0}}
@keyframes rrbRing{0%{transform:translate(-50%,-50%) scale(.08);opacity:0}18%{opacity:.95}100%{transform:translate(-50%,-50%) scale(13);opacity:0}}
@keyframes rrbFlash{0%{opacity:0}22%{opacity:.32}100%{opacity:0}}
@keyframes rrbParticle{0%{opacity:0;transform:translate(-50%,-50%) rotate(var(--a)) translateX(0)}15%{opacity:1}100%{opacity:0;transform:translate(-50%,-50%) rotate(var(--a)) translateX(var(--d))}}
@media(prefers-reduced-motion:reduce){#rrbAdminThemeTransition.active *{animation-duration:180ms!important}}
</style>
"""
h=h.replace("</head>",css+"\n</head>",1)
js=r"""
<script id="rrb-admin-theme-switch">
(function(){
 let role={owner:false,admin:false,email:''},busy=false,sessionReady=false,activeSessionEmail='';
 const root=document.documentElement;
 function theme(){return root.getAttribute('data-rrb-admin-theme')||'';}
 function syncSubAdminButton(){const x=document.getElementById('rrbMainAdminSubButton');if(x)x.style.display=!!(role.owner&&role.admin&&theme())?'flex':'none';}
 function nativeTheme(t){try{if(window.RRBSystemBars&&RRBSystemBars.setAdminTheme)RRBSystemBars.setAdminTheme(t||'blue');}catch(e){}}
 function setTheme(t,animate){
  if(t!=='main'&&t!=='sub')t='';
  const o=document.getElementById('rrbAdminThemeTransition'),b=document.getElementById('rrbAdminThemeSwitch');
  if(t)root.setAttribute('data-rrb-admin-theme',t);else root.removeAttribute('data-rrb-admin-theme');
  nativeTheme(t||'blue');if(b)b.setAttribute('aria-checked',t?'true':'false');syncSubAdminButton();
  if(animate&&o){o.className=t==='main'?'main':t==='sub'?'sub':'blue';o.classList.remove('active');void o.offsetWidth;o.classList.add('active');busy=true;setTimeout(()=>{o.classList.remove('active');busy=false;},1320);}
 }
 function ensure(){
  const g=document.getElementById('rrbStudentGreeting');if(!g)return;
  if(!document.getElementById('rrbAdminThemeSwitch')){
   const b=document.createElement('button');b.id='rrbAdminThemeSwitch';b.type='button';b.setAttribute('role','switch');b.setAttribute('aria-label','Admin colour theme');b.setAttribute('aria-checked','false');b.innerHTML='<span class="rrb-switch-knob"></span>';
   b.onclick=function(){this.blur();if(!role.admin||busy)return;setTheme(theme()?'':(role.owner?'main':'sub'),true);};g.appendChild(b);
  }
  if(!document.getElementById('rrbMainAdminSubButton')){
   const x=document.createElement('button');x.id='rrbMainAdminSubButton';x.type='button';x.innerHTML='👤 <span>Sub Admin</span>';x.setAttribute('aria-label','Sub Admin যোগ করুন');
   x.onclick=function(){if(!role.owner||!role.admin||!theme())return;if(typeof window.openQuestionAdmin==='function'){window.openQuestionAdmin();if(typeof window.showAdminTab==='function')window.showAdminTab('admins');}};
   g.appendChild(x);
  }
  // A tab/header re-render can recreate the switch while the session theme is
  // still active. Always hydrate the visual switch state from the live theme.
  const liveSwitch=document.getElementById('rrbAdminThemeSwitch');
  if(liveSwitch){
   liveSwitch.setAttribute('aria-checked',theme()?'true':'false');
   liveSwitch.style.display=!!(role.admin&&role.verified)?'flex':'none';
  }
  syncSubAdminButton();
  if(!document.getElementById('rrbAdminThemeTransition')){
   const o=document.createElement('div');o.id='rrbAdminThemeTransition';o.setAttribute('aria-hidden','true');
   o.innerHTML='<div class="core"></div><div class="ring"></div><div class="flash"></div>'+Array.from({length:24},(_,i)=>'<i class="particle" style="--a:'+(i*15)+'deg;--d:'+(38+(i%6)*13)+'vmax;animation-delay:'+((i%6)*18)+'ms"></i>').join('');
   document.body.appendChild(o);
  }
 }
 function apply(v){
  const next=v||{owner:false,admin:false,email:''};
  const nextEmail=String(next.email||'').trim().toLowerCase();
  const allowed=!!next.admin&&!!next.verified;
  const newSession=!sessionReady||(!!nextEmail&&nextEmail!==activeSessionEmail);
  role=next;ensure();
  const b=document.getElementById('rrbAdminThemeSwitch');
  if(b)b.style.display=allowed?'flex':'none';
  if(!allowed){setTheme('',false);if(!next.admin){sessionReady=false;activeSessionEmail='';}return;}
  if(newSession){activeSessionEmail=nextEmail;sessionReady=true;setTheme('',false);}
  else if(theme()==='main'&&!role.owner){setTheme('',false);}
  else if(theme()==='sub'&&role.owner){setTheme('',false);}
  else{if(b)b.setAttribute('aria-checked',theme()?'true':'false');syncSubAdminButton();}
 }
 const prev=window.onQuestionAdminState;
 window.onQuestionAdminState=function(v){try{if(prev)prev.apply(this,arguments);}finally{apply(v);}};
 function requestAdminState(){try{const a=window.RRBAuth;if(a&&typeof a.getQuestionAdminState==='function'){a.getQuestionAdminState();return true;}}catch(e){}return false;}
 const login=window.rrbAccountLoggedIn;
 if(login)window.rrbAccountLoggedIn=function(){sessionReady=false;activeSessionEmail='';setTheme('',false);const r=login.apply(this,arguments);setTimeout(()=>{ensure();requestAdminState();},250);return r;};
 const logout=window.rrbLoggedOut;
 if(logout)window.rrbLoggedOut=function(){setTheme('',false);role={owner:false,admin:false,email:''};sessionReady=false;activeSessionEmail='';const b=document.getElementById('rrbAdminThemeSwitch');if(b)b.style.display='none';if(logout)logout.apply(this,arguments);};
 function init(){ensure();let tries=0;const poll=setInterval(()=>{ensure();if(requestAdminState()||++tries>=30)clearInterval(poll);},400);}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
 const greetingObserver=new MutationObserver(()=>{ensure();});
 const watchGreeting=()=>{const g=document.getElementById('rrbStudentGreeting');if(g)greetingObserver.observe(g,{childList:true,subtree:false});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',watchGreeting);else watchGreeting();
})();
</script>
"""
h=h.replace("</body>",js+"\n</body>",1)
hp.write_text(h,encoding="utf-8")

mp=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j=mp.read_text(encoding="utf-8")
# Prevent pinch/double-tap zoom and horizontal WebView panning on all devices.
if "settings.setSupportZoom(false);" not in j:
    j=j.replace("settings.setBuiltInZoomControls(false);", "settings.setSupportZoom(false); settings.setBuiltInZoomControls(false); settings.setDisplayZoomControls(false); settings.setUseWideViewPort(false); settings.setLoadWithOverviewMode(true);")
if "webView.setHorizontalScrollBarEnabled(false);" not in j:
    j=j.replace("webView.setWebViewClient(new WebViewClient());", "webView.setHorizontalScrollBarEnabled(false); webView.setVerticalScrollBarEnabled(false); webView.setOverScrollMode(android.view.View.OVER_SCROLL_NEVER); webView.setWebViewClient(new WebViewClient());")
if "public void setAdminTheme(String theme)" not in j:
 marker="public void setTheme(String theme) {"
 if marker not in j: raise SystemExit("SystemBarsBridge.setTheme was not found")
 method='''public void setAdminTheme(String theme) {
            runOnUiThread(() -> {
                int status = Color.parseColor("main".equalsIgnoreCase(theme) ? "#c99a18" : "sub".equalsIgnoreCase(theme) ? "#241116" : "#1457c5");
                getWindow().setStatusBarColor(status);
            });
        }

        '''
 method = method.replace(
  "runOnUiThread(() -> {",
  "runOnUiThread(() -> {\\n                rrbAdminTheme = (\"main\".equalsIgnoreCase(theme) || \"sub\".equalsIgnoreCase(theme)) ? theme : \"\";"
 )
 j=j.replace(marker,method+marker,1)
 mp.write_text(j,encoding="utf-8")
print("Admin-only animated theme switch added with per-account preference and status-bar sync.")
