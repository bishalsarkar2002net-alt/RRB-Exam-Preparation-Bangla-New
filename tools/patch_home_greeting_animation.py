from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Replace the previous orbit implementation completely; never layer two animation engines.
import re
s = re.sub(r'<style id="rrb-home-greeting-cyclic-animation-css">.*?</style>\s*', '', s, flags=re.S)
s = re.sub(r'<script id="rrb-home-greeting-cyclic-animation">.*?</script>\s*', '', s, flags=re.S)

css = r"""
<style id="rrb-home-greeting-cyclic-animation-css">
#rrbStudentGreeting{position:relative!important;overflow:visible!important}
#rrbStudentGreeting .rrb-greeting-animation-text{
 display:inline-block;position:relative;white-space:nowrap;isolation:isolate;overflow:visible;
}
#rrbStudentGreeting .rrb-greeting-char{
 display:inline-block;position:relative;z-index:2;will-change:transform;
}
#rrbStudentGreeting .rrb-greeting-bang{
 position:relative!important;z-index:4!important;color:#ff172f!important;
 -webkit-text-fill-color:#ff172f!important;
 text-shadow:0 0 3px #fff8,0 2px 5px #0008!important;
 transform-origin:center center;will-change:transform,filter;
}
#rrbStudentGreeting.rrb-greeting-sequence .rrb-greeting-bang{
 animation:rrbBangBehindOrbit 6200ms cubic-bezier(.45,0,.2,1) both;
}
@keyframes rrbBangBehindOrbit{
 0%,17%{transform:translate3d(0,0,0) scale(1);z-index:4;filter:none}
 23%{transform:translate3d(0,-17px,0) scale(1.55);z-index:4;filter:drop-shadow(0 4px 4px #0008)}
 34%{transform:translate3d(var(--rrb-orbit-right),-17px,0) scale(1.6);z-index:4}
 43%{transform:translate3d(var(--rrb-orbit-right),14px,0) scale(1.48);z-index:0;filter:drop-shadow(0 1px 2px #0006)}
 58%{transform:translate3d(var(--rrb-orbit-left),14px,0) scale(1.48);z-index:0}
 69%{transform:translate3d(var(--rrb-orbit-left),-17px,0) scale(1.58);z-index:4;filter:drop-shadow(0 4px 4px #0008)}
 79%{transform:translate3d(0,-12px,0) scale(1.55);z-index:4}
 88%,100%{transform:translate3d(0,0,0) scale(1);z-index:4;filter:none}
}
#rrbGreetingCurveTrails{position:fixed;left:0;top:0;width:100vw;height:100vh;pointer-events:none;z-index:2147482000;overflow:visible}
#rrbGreetingCurveTrails path{fill:none;stroke:#ff233b;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 4px #ff233b) drop-shadow(0 0 8px #ffffffa0);stroke-dasharray:100;stroke-dashoffset:100}
#rrbGreetingCurveTrails .rrb-left-curve{animation:rrbLeftCurve 6200ms ease-in-out both}
#rrbGreetingCurveTrails .rrb-right-curve{animation:rrbRightCurve 6200ms ease-in-out both}
@keyframes rrbLeftCurve{
 0%,2%{stroke-dashoffset:100;opacity:0}
 5%{opacity:1}
 17%{stroke-dashoffset:0;opacity:1}
 22%,100%{stroke-dashoffset:0;opacity:0}
}
@keyframes rrbRightCurve{
 0%,78%{stroke-dashoffset:100;opacity:0}
 83%{opacity:1}
 100%{stroke-dashoffset:0;opacity:0}
}
@media(prefers-reduced-motion:reduce){
 #rrbStudentGreeting.rrb-greeting-sequence .rrb-greeting-bang,
 #rrbGreetingCurveTrails path{animation-duration:1ms!important}
}
</style>
"""
s = s.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="rrb-home-greeting-cyclic-animation">
(function(){
 'use strict';
 var id='rrbStudentGreeting',timer=null,active=false,observer=null;
 function getGreeting(){return document.getElementById(id);}
 function getSource(g){
  var wrap=g.querySelector(':scope > .rrb-greeting-animation-text');
  if(wrap)return wrap.getAttribute('data-source')||'';
  var t='';for(var i=0;i<g.childNodes.length;i++)if(g.childNodes[i].nodeType===3)t+=g.childNodes[i].nodeValue;
  return t.trim();
 }
 function buildText(g){
  var source=getSource(g);if(!source)return null;
  var wrap=g.querySelector(':scope > .rrb-greeting-animation-text');
  if(wrap&&wrap.getAttribute('data-source')===source)return wrap;
  if(!wrap){
   var node=null;for(var i=0;i<g.childNodes.length;i++)if(g.childNodes[i].nodeType===3){node=g.childNodes[i];break;}
   if(!node)return null;
   wrap=document.createElement('span');wrap.className='rrb-greeting-animation-text';
   g.insertBefore(wrap,node);node.remove();
  }
  wrap.setAttribute('data-source',source);wrap.replaceChildren();
  for(var c=0;c<source.length;c++){
   var ch=document.createElement('span');
   ch.className='rrb-greeting-char'+(source.charAt(c)==='!'?' rrb-greeting-bang':'');
   ch.textContent=source.charAt(c);wrap.appendChild(ch);
  }
  return wrap;
 }
 function homeVisible(){
  var g=getGreeting();if(!g||!g.isConnected||document.visibilityState==='hidden')return false;
  var r=g.getBoundingClientRect(),cs=getComputedStyle(g);
  if(!r.width||!r.height||cs.display==='none'||cs.visibility==='hidden')return false;
  var pages=document.querySelectorAll('.screen.active,.page.active,.tab-page.active,[data-page].active,[role="tabpanel"]:not([hidden])');
  for(var i=0;i<pages.length;i++){
   var p=pages[i],pr=p.getBoundingClientRect();if(!pr.width||!pr.height)continue;
   var label=((p.id||'')+' '+(p.getAttribute('data-page')||'')+' '+(p.getAttribute('aria-label')||'')).toLowerCase();
   if(/notification|profile|my.?test|setting|নোটিফিকেশন|প্রোফাইল/.test(label))return false;
   if(/home|হোম/.test(label))return true;
  }
  var tabs=document.querySelectorAll('.tab.active,.tabbar .active,.nav-item.active,[role="tab"][aria-selected="true"],button[aria-current="page"]');
  for(var j=0;j<tabs.length;j++){
   var t=(tabs[j].innerText||tabs[j].textContent||tabs[j].getAttribute('aria-label')||'').trim().toLowerCase();
   if(/^(home|হোম)(\b|$)/.test(t))return true;
   if(/notification|profile|my test|settings|নোটিফিকেশন|প্রোফাইল|আমার টেস্ট/.test(t))return false;
  }
  return true;
 }
 function ensureTrails(){
  var svg=document.getElementById('rrbGreetingCurveTrails');
  if(!svg){svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.id='rrbGreetingCurveTrails';svg.setAttribute('aria-hidden','true');svg.innerHTML='<path class="rrb-left-curve" pathLength="100"></path><path class="rrb-right-curve" pathLength="100"></path>';document.body.appendChild(svg);}
  return svg;
 }
 function layout(){
  var g=getGreeting(),wrap=g&&buildText(g),bang=wrap&&wrap.querySelector('.rrb-greeting-bang');
  if(!g||!wrap||!bang)return;
  var gr=g.getBoundingClientRect(),wr=wrap.getBoundingClientRect(),br=bang.getBoundingClientRect();
  var right=Math.max(16,wr.right-br.left+16),left=Math.min(-16,wr.left-br.left-16);
  wrap.style.setProperty('--rrb-orbit-left',left+'px');
  wrap.style.setProperty('--rrb-orbit-right',right+'px');
  var svg=ensureTrails(),w=Math.max(document.documentElement.clientWidth,window.innerWidth||0),h=Math.max(document.documentElement.clientHeight,window.innerHeight||0);
  svg.setAttribute('viewBox','0 0 '+w+' '+h);
  svg.setAttribute('width',w);svg.setAttribute('height',h);
  var y=gr.top+gr.height/2,x1=Math.max(4,gr.left-7),x2=Math.min(w-4,gr.right+7);
  var startY=y+9,endY=y-8;
  var p1=svg.querySelector('.rrb-left-curve'),p2=svg.querySelector('.rrb-right-curve');
  p1.setAttribute('d','M -90 '+(y+30)+' Q '+(x1-115)+' '+(y-48)+' '+(x1-32)+' '+(y+3)+' Q '+(x1-10)+' '+(y+17)+' '+x1+' '+startY);
  p2.setAttribute('d','M '+x2+' '+endY+' Q '+(x2+35)+' '+(y-38)+' '+(x2+82)+' '+(y-5)+' Q '+(w-30)+' '+(y+34)+' '+(w+100)+' '+(y-26));
 }
 function run(){
  if(!homeVisible()){active=false;return;}
  var g=getGreeting();if(!g){active=false;return;}
  buildText(g);layout();
  g.classList.remove('rrb-greeting-sequence');void g.offsetWidth;g.classList.add('rrb-greeting-sequence');
  var svg=ensureTrails();svg.querySelectorAll('path').forEach(function(p){p.style.animation='none';void p.getBoundingClientRect();p.style.animation='';});
  timer=setTimeout(function(){
   var now=getGreeting();if(now)now.classList.remove('rrb-greeting-sequence');
   if(homeVisible())run();else active=false;
  },10000);
 }
 function sync(){
  var g=getGreeting();if(g)buildText(g);
  var show=homeVisible();
  if(show&&!active){active=true;run();}
  if(!show&&active){if(timer)clearTimeout(timer);timer=null;active=false;if(g)g.classList.remove('rrb-greeting-sequence');}
  if(show)layout();
 }
 function init(){
  sync();
  var g=getGreeting();
  if(g){observer=new MutationObserver(function(){var now=getGreeting();if(now)buildText(now);layout();});observer.observe(g,{childList:true,characterData:true,subtree:true});}
  new MutationObserver(sync).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','style','hidden','aria-selected','aria-current']});
  document.addEventListener('visibilitychange',sync);window.addEventListener('pageshow',sync);window.addEventListener('focus',sync);window.addEventListener('resize',layout);
  document.addEventListener('click',function(){setTimeout(sync,100);},true);
  setInterval(sync,1000);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Installed universal red exclamation orbit and two curved screen-edge trails.")
