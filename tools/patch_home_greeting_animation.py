from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-home-greeting-cyclic-animation"' in s:
    raise SystemExit("Home greeting animation already applied")

css = r"""
<style id="rrb-home-greeting-cyclic-animation-css">
#rrbStudentGreeting .rrb-greeting-animation-text{
 display:inline-block;position:relative;white-space:nowrap;isolation:isolate;
}
#rrbStudentGreeting .rrb-greeting-char{
 display:inline-block;position:relative;z-index:1;will-change:transform,text-shadow,filter;
}
#rrbStudentGreeting .rrb-greeting-bang{
 z-index:5;transform-origin:center center;color:#ef233c!important;
 text-shadow:0 1px 2px #0005;
}
#rrbStudentGreeting.rrb-admin-account .rrb-greeting-bang{
 color:#080808!important;text-shadow:0 1px 2px #ffffff55;
}
#rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-bang{
 animation:rrbBangOrbit3D 2600ms cubic-bezier(.42,0,.25,1) both;
}
@keyframes rrbBangOrbit3D{
 0%{transform:translate(0,0) scale(1);z-index:5;filter:drop-shadow(0 2px 2px #0006)}
 12%{transform:translate(0,-16px) scale(1.75);z-index:5;filter:drop-shadow(0 4px 4px #0008)}
 28%{transform:translate(var(--rrb-orbit-right),-16px) scale(1.75);z-index:5}
 42%{transform:translate(var(--rrb-orbit-right),0) scale(1.55);z-index:5}
 54%{transform:translate(var(--rrb-orbit-right),var(--rrb-orbit-down)) scale(1.45);z-index:0;filter:drop-shadow(0 1px 1px #0005)}
 68%{transform:translate(var(--rrb-orbit-left),var(--rrb-orbit-down)) scale(1.45);z-index:0}
 82%{transform:translate(var(--rrb-orbit-left),-16px) scale(1.65);z-index:5}
 94%{transform:translate(0,-10px) scale(1.7);z-index:5}
 100%{transform:translate(0,0) scale(1);z-index:5;filter:none}
}
@media(prefers-reduced-motion:reduce){
 #rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-bang{animation-duration:1ms!important}
}
</style>
"""
s = s.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="rrb-home-greeting-cyclic-animation">
(function(){
 'use strict';
 var greetingId='rrbStudentGreeting',timer=null,running=false;
 function visible(el){
  if(!el||!el.isConnected)return false;
  var st=getComputedStyle(el),r=el.getBoundingClientRect();
  return st.display!=='none'&&st.visibility!=='hidden'&&Number(st.opacity)!==0&&r.width>0&&r.height>0;
 }
 function isHome(){
  if(document.visibilityState==='hidden')return false;
  var g=document.getElementById(greetingId);if(!visible(g))return false;
  var pages=document.querySelectorAll('.screen.active,.page.active,.tab-page.active,[data-page].active,[role="tabpanel"]:not([hidden])');
  for(var i=0;i<pages.length;i++){
   if(!visible(pages[i]))continue;
   var id=((pages[i].id||'')+' '+(pages[i].getAttribute('data-page')||'')+' '+(pages[i].getAttribute('aria-label')||'')).toLowerCase();
   if(/home|হোম/.test(id))return true;
   if(/notification|profile|my.?test|setting|নোটিফিকেশন|প্রোফাইল/.test(id))return false;
  }
  var tabs=document.querySelectorAll('.tab.active,.tabbar .active,.nav-item.active,[role="tab"][aria-selected="true"],button[aria-current="page"]');
  for(var j=0;j<tabs.length;j++){
   if(!visible(tabs[j]))continue;
   var label=(tabs[j].innerText||tabs[j].textContent||tabs[j].getAttribute('aria-label')||'').trim().toLowerCase();
   if(/^(home|হোম)(\b|$)/.test(label))return true;
   if(/notification|profile|my test|settings|নোটিফিকেশন|প্রোফাইল|আমার টেস্ট/.test(label))return false;
  }
  return true;
 }
 function adminAccount(){
  var state=window.rrbQuestionAdminState||{};
  return !!(state.admin||state.owner||state.isAdmin||state.isOwner);
 }
 function render(){
  var g=document.getElementById(greetingId);if(!g)return;
  g.classList.toggle('rrb-admin-account',adminAccount());
  var wrap=g.querySelector(':scope > .rrb-greeting-animation-text'),source='';
  if(wrap)source=wrap.getAttribute('data-source')||'';
  else for(var i=0;i<g.childNodes.length;i++)if(g.childNodes[i].nodeType===3)source+=g.childNodes[i].nodeValue;
  if(!source)return;
  if(wrap&&wrap.getAttribute('data-source')===source){prepareOrbit();return;}
  if(!wrap){
   wrap=document.createElement('span');wrap.className='rrb-greeting-animation-text';
   var node=null;for(var n=0;n<g.childNodes.length;n++)if(g.childNodes[n].nodeType===3){node=g.childNodes[n];break;}
   if(!node)return;g.insertBefore(wrap,node);node.remove();
  }
  wrap.setAttribute('data-source',source);while(wrap.firstChild)wrap.removeChild(wrap.firstChild);
  for(var c=0;c<source.length;c++){
   var span=document.createElement('span');
   span.className='rrb-greeting-char'+(source.charAt(c)==='!'?' rrb-greeting-bang':'');
   span.textContent=source.charAt(c);wrap.appendChild(span);
  }
  prepareOrbit();
 }
 function prepareOrbit(){
  var g=document.getElementById(greetingId),wrap=g&&g.querySelector('.rrb-greeting-animation-text'),bang=wrap&&wrap.querySelector('.rrb-greeting-bang');
  if(!wrap||!bang)return;
  var w=wrap.offsetWidth,h=wrap.offsetHeight,x=bang.offsetLeft+bang.offsetWidth/2,y=bang.offsetTop+bang.offsetHeight/2;
  var left=Math.max(0,8-x),right=Math.max(0,w+8-x),down=Math.max(8,h+8-y);
  wrap.style.setProperty('--rrb-orbit-left',left+'px');
  wrap.style.setProperty('--rrb-orbit-right',right+'px');
  wrap.style.setProperty('--rrb-orbit-down',down+'px');
 }
 function cycle(){
  if(!isHome()){running=false;return;}
  var g=document.getElementById(greetingId);if(!g){running=false;return;}
  render();prepareOrbit();g.classList.remove('rrb-greeting-orbit');void g.offsetWidth;g.classList.add('rrb-greeting-orbit');
  timer=setTimeout(function(){
   var current=document.getElementById(greetingId);if(current)current.classList.remove('rrb-greeting-orbit');
   if(isHome())cycle();else running=false;
  },10000);
 }
 function sync(){
  render();
  var home=isHome();
  if(home&&!running){running=true;cycle();}
  if(!home&&running){
   if(timer)clearTimeout(timer);timer=null;running=false;
   var g=document.getElementById(greetingId);if(g)g.classList.remove('rrb-greeting-orbit');
  }
 }
 function init(){
  render();sync();
  var g=document.getElementById(greetingId);
  if(g)new MutationObserver(function(){render();}).observe(g,{childList:true,characterData:true,subtree:true});
  new MutationObserver(function(){sync();}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','style','hidden','aria-selected','aria-current']});
  document.addEventListener('visibilitychange',sync);window.addEventListener('pageshow',sync);window.addEventListener('focus',sync);
  document.addEventListener('click',function(){setTimeout(sync,80);},true);
  setInterval(sync,1000);
  window.addEventListener('resize',prepareOrbit);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Applied oversized red student / black admin 3D exclamation orbit; removed diamond shimmer.")
