from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-home-greeting-cyclic-animation"' in s:
    raise SystemExit("Home greeting animation already applied")

css = r"""
<style id="rrb-home-greeting-cyclic-animation-css">
#rrbStudentGreeting .rrb-greeting-animation-text{display:inline-block;position:relative;white-space:nowrap}
#rrbStudentGreeting .rrb-greeting-char{display:inline-block;position:relative;will-change:transform,text-shadow,filter}
#rrbStudentGreeting .rrb-greeting-bang{z-index:2;transform-origin:center}
#rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-bang{animation:rrbBangOrbit 2200ms cubic-bezier(.42,0,.25,1) both}
#rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-char:not(.rrb-greeting-bang){animation:rrbOrbitTextGlow 2200ms ease-out both}
@keyframes rrbOrbitTextGlow{
  0%,100%{text-shadow:none;filter:none}
  35%,70%{text-shadow:0 0 5px #fff,0 0 11px rgba(255,255,255,.95);filter:brightness(1.3)}
}
#rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-char{color:inherit}
.rrb-header-diamond-sweep{position:absolute!important;inset:0!important;z-index:20!important;pointer-events:none!important;overflow:hidden!important;border-radius:inherit!important;opacity:0}
.rrb-header-diamond-sweep::before{content:"";position:absolute;top:-45%;bottom:-45%;left:-42%;width:30%;transform:skewX(-24deg);background:linear-gradient(90deg,transparent 0%,rgba(255,255,255,.10) 25%,rgba(255,255,255,.95) 48%,rgba(255,255,255,.24) 62%,transparent 100%);filter:drop-shadow(0 0 5px rgba(255,255,255,.95)) drop-shadow(0 0 12px rgba(255,255,255,.7))}
.rrb-header-diamond-sweep.rrb-sweep-active{opacity:1}
.rrb-header-diamond-sweep.rrb-sweep-active::before{animation:rrbDiamondSweep 1350ms cubic-bezier(.18,.68,.3,1) both}
@keyframes rrbDiamondSweep{0%{left:-42%;opacity:0}12%{opacity:1}85%{opacity:.9}100%{left:112%;opacity:0}}
@media(prefers-reduced-motion:reduce){
 #rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-bang,
 #rrbStudentGreeting.rrb-greeting-orbit .rrb-greeting-char{animation-duration:1ms!important}
 .rrb-header-diamond-sweep.rrb-sweep-active::before{animation-duration:1ms!important}
}
</style>
"""
s = s.replace("</head>", css + "\\n</head>", 1)

js = r"""
<script id="rrb-home-greeting-cyclic-animation">
(function(){
 'use strict';
 var greetingId='rrbStudentGreeting', timer=null, running=false, sweepTimer=null, sweepHost=null, sweepNode=null;
 function visible(el){
  if(!el||!el.isConnected)return false;
  var st=getComputedStyle(el),r=el.getBoundingClientRect();
  return st.display!=='none'&&st.visibility!=='hidden'&&Number(st.opacity)!==0&&r.width>0&&r.height>0;
 }
 function isHome(){
  if(document.visibilityState==='hidden')return false;
  var g=document.getElementById(greetingId); if(!visible(g))return false;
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
 function render(){
  var g=document.getElementById(greetingId);if(!g)return;
  var wrap=g.querySelector(':scope > .rrb-greeting-animation-text'),source='';
  if(wrap)source=wrap.getAttribute('data-source')||'';
  else for(var i=0;i<g.childNodes.length;i++)if(g.childNodes[i].nodeType===3)source+=g.childNodes[i].nodeValue;
  if(!source)return;
  if(wrap&&wrap.getAttribute('data-source')===source)return;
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
  var pad=7,left=pad-x,top=pad-y,right=w+pad-x,bottom=h+pad-y;
  var path=[
   '0%{transform:translate(0,0)}',
   '12%{transform:translate('+left+'px,'+top+'px)}',
   '35%{transform:translate('+right+'px,'+top+'px)}',
   '58%{transform:translate('+right+'px,'+bottom+'px)}',
   '81%{transform:translate('+left+'px,'+bottom+'px)}',
   '94%{transform:translate('+left+'px,'+top+'px)}',
   '100%{transform:translate(0,0)}'
  ].join('');
  var style=document.getElementById('rrb-bang-orbit-dynamic');
  if(!style){style=document.createElement('style');style.id='rrb-bang-orbit-dynamic';document.head.appendChild(style);}
  style.textContent='@keyframes rrbBangOrbit{'+path+'}';
 }
 function clearSweep(){
  if(sweepTimer)clearTimeout(sweepTimer);sweepTimer=null;
  if(sweepNode&&sweepNode.parentNode)sweepNode.parentNode.removeChild(sweepNode);
  sweepNode=null;sweepHost=null;
 }
 function findHeader(g){
  return g.closest('header,.home-header,.app-header,.top-header')||g.parentElement;
 }
 function runSweep(){
  if(!isHome())return;
  var g=document.getElementById(greetingId),host=g&&findHeader(g);
  if(!host)return;
  if(host!==sweepHost){clearSweep();sweepHost=host;}
  if(!sweepNode){
   var st=getComputedStyle(host);if(st.position==='static')host.style.position='relative';
   sweepNode=document.createElement('span');sweepNode.className='rrb-header-diamond-sweep';sweepNode.setAttribute('aria-hidden','true');host.appendChild(sweepNode);
  }
  sweepNode.classList.remove('rrb-sweep-active');void sweepNode.offsetWidth;sweepNode.classList.add('rrb-sweep-active');
  sweepTimer=setTimeout(function(){if(sweepNode)sweepNode.classList.remove('rrb-sweep-active');},1450);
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
  render();var home=isHome();
  if(home&&!running){running=true;cycle();runSweep();}
  if(!home&&running){if(timer)clearTimeout(timer);timer=null;running=false;var g=document.getElementById(greetingId);if(g)g.classList.remove('rrb-greeting-orbit');clearSweep();}
 }
 function init(){
  render();sync();
  var g=document.getElementById(greetingId);
  if(g)new MutationObserver(function(){render();}).observe(g,{childList:true,characterData:true,subtree:true});
  new MutationObserver(function(){sync();}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','style','hidden','aria-selected','aria-current']});
  document.addEventListener('visibilitychange',sync);window.addEventListener('pageshow',sync);window.addEventListener('focus',sync);
  document.addEventListener('click',function(){setTimeout(sync,80);},true);
  setInterval(function(){sync();if(isHome()&&!sweepTimer)runSweep();},1000);
  window.addEventListener('resize',prepareOrbit);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
s=s.replace("</body>",js+"\\n</body>",1)
p.write_text(s,encoding="utf-8")
print("Updated Home greeting to white-only exclamation orbit and periodic diamond shimmer across the header.")
