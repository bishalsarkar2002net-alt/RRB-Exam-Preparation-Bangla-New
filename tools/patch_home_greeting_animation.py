from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-home-greeting-cyclic-animation"' in s:
    raise SystemExit("Home greeting animation already applied")

css = r"""
<style id="rrb-home-greeting-cyclic-animation-css">
#rrbStudentGreeting .rrb-greeting-animation-text{display:inline-block;white-space:nowrap}
#rrbStudentGreeting .rrb-greeting-char{display:inline-block;position:relative;will-change:transform,filter,text-shadow}
#rrbStudentGreeting .rrb-greeting-char.rrb-greeting-bang{transform-origin:center}
#rrbStudentGreeting.rrb-greeting-phase-one .rrb-greeting-char{
  animation:rrbGreetingWaveOne 1450ms cubic-bezier(.2,.75,.25,1) both;
  animation-delay:calc(var(--rrb-char-order,0)*32ms)
}
#rrbStudentGreeting.rrb-greeting-phase-two .rrb-greeting-char{
  animation:rrbGreetingWaveTwo 1650ms cubic-bezier(.15,.8,.2,1) both;
  animation-delay:calc(var(--rrb-char-order,0)*25ms)
}
#rrbStudentGreeting.rrb-greeting-phase-one .rrb-greeting-bang,
#rrbStudentGreeting.rrb-greeting-phase-two .rrb-greeting-bang{z-index:1}
@keyframes rrbGreetingWaveOne{
  0%{transform:translateY(0) scale(1);filter:brightness(1);text-shadow:none}
  22%{transform:translateY(-3px) scale(1.12);filter:brightness(1.65);text-shadow:0 0 5px #fff,0 0 12px #9edcff,0 0 20px #65baff}
  58%{transform:translateY(1px) scale(1.04);filter:brightness(1.35);text-shadow:0 0 8px #d9f3ff,0 0 15px #55b8ff}
  100%{transform:translateY(0) scale(1);filter:brightness(1);text-shadow:none}
}
@keyframes rrbGreetingWaveTwo{
  0%{transform:translateY(0) rotate(0) scale(1);color:inherit;text-shadow:none}
  25%{transform:translateY(-2px) rotate(-5deg) scale(1.13);color:#fff5a8;text-shadow:0 0 6px #fff,0 0 13px #ffd65e,0 0 22px #ffad33}
  52%{transform:translateY(1px) rotate(4deg) scale(1.07);color:#ffffff;text-shadow:0 0 7px #fff,0 0 16px #ffcf66}
  100%{transform:translateY(0) rotate(0) scale(1);color:inherit;text-shadow:none}
}
@media(prefers-reduced-motion:reduce){
 #rrbStudentGreeting.rrb-greeting-phase-one .rrb-greeting-char,
 #rrbStudentGreeting.rrb-greeting-phase-two .rrb-greeting-char{animation-duration:1ms!important;animation-delay:0ms!important}
}
</style>
"""
s = s.replace("</head>", css + "\n</head>", 1)

js = r"""
<script id="rrb-home-greeting-cyclic-animation">
(function(){
  'use strict';
  var greetingId='rrbStudentGreeting', phaseTimer=null, running=false, lastHome=false;
  function visible(el){
    if(!el || !el.isConnected) return false;
    var st=getComputedStyle(el), r=el.getBoundingClientRect();
    return st.display!=='none' && st.visibility!=='hidden' && Number(st.opacity)!==0 && r.width>0 && r.height>0;
  }
  function isHome(){
    if(document.visibilityState==='hidden') return false;
    var g=document.getElementById(greetingId);
    if(!visible(g)) return false;

    var activePages=document.querySelectorAll(
      '.screen.active,.page.active,.tab-page.active,[data-page].active,[role="tabpanel"]:not([hidden])'
    );
    if(activePages.length){
      var homePage=false;
      for(var i=0;i<activePages.length;i++){
        var p=activePages[i], id=((p.id||'')+' '+(p.getAttribute('data-page')||'')+' '+(p.getAttribute('aria-label')||'')).toLowerCase();
        if(/home|হোম/.test(id) && visible(p)){homePage=true;break;}
      }
      if(homePage) return true;
      var hasNamedPages=false;
      for(var j=0;j<activePages.length;j++){
        var q=activePages[j], qid=((q.id||'')+' '+(q.getAttribute('data-page')||'')).toLowerCase();
        if(/home|notification|profile|test|setting|হোম|নোটিফিকেশন|প্রোফাইল/.test(qid)){hasNamedPages=true;break;}
      }
      if(hasNamedPages) return false;
    }

    var selected=document.querySelectorAll(
      '.tab.active,.tabbar .active,.nav-item.active,[role="tab"][aria-selected="true"],button[aria-current="page"]'
    );
    for(var k=0;k<selected.length;k++){
      if(!visible(selected[k])) continue;
      var label=(selected[k].innerText||selected[k].textContent||selected[k].getAttribute('aria-label')||'').trim().toLowerCase();
      if(/^(home|হোম)(\\b|$)/.test(label)) return true;
      if(/notification|profile|my test|settings|নোটিফিকেশন|প্রোফাইল|আমার টেস্ট/.test(label)) return false;
    }
    // In this app the greeting is the Home header; use its visibility as a safe fallback.
    return true;
  }
  function render(){
    var g=document.getElementById(greetingId); if(!g) return;
    var wrapper=g.querySelector(':scope > .rrb-greeting-animation-text');
    var source='';
    if(wrapper) source=wrapper.getAttribute('data-source')||'';
    else{
      for(var i=0;i<g.childNodes.length;i++) if(g.childNodes[i].nodeType===3) source+=g.childNodes[i].nodeValue;
    }
    if(!source) return;
    if(wrapper && wrapper.getAttribute('data-source')===source) return;
    if(!wrapper){
      wrapper=document.createElement('span');
      wrapper.className='rrb-greeting-animation-text';
      var firstText=null;
      for(var n=0;n<g.childNodes.length;n++) if(g.childNodes[n].nodeType===3){firstText=g.childNodes[n];break;}
      if(!firstText) return;
      g.insertBefore(wrapper,firstText);
      firstText.remove();
    }
    wrapper.setAttribute('data-source',source);
    while(wrapper.firstChild) wrapper.removeChild(wrapper.firstChild);
    var bang=source.indexOf('!');
    for(var c=0;c<source.length;c++){
      var span=document.createElement('span');
      span.className='rrb-greeting-char'+(c===bang?' rrb-greeting-bang':'');
      span.style.setProperty('--rrb-char-order',String(bang>=0?Math.max(0,c-bang):c));
      span.textContent=source.charAt(c);
      wrapper.appendChild(span);
    }
  }
  function clearPhase(){
    var g=document.getElementById(greetingId);
    if(g) g.classList.remove('rrb-greeting-phase-one','rrb-greeting-phase-two');
  }
  function runCycle(){
    if(!isHome()){running=false;clearPhase();return;}
    running=true; render();
    var g=document.getElementById(greetingId); if(!g){running=false;return;}
    g.classList.remove('rrb-greeting-phase-two');
    g.classList.remove('rrb-greeting-phase-one');
    void g.offsetWidth;
    g.classList.add('rrb-greeting-phase-one');
    phaseTimer=setTimeout(function(){
      if(!isHome()){running=false;clearPhase();return;}
      var current=document.getElementById(greetingId); if(!current){running=false;return;}
      current.classList.remove('rrb-greeting-phase-one');
      void current.offsetWidth;
      current.classList.add('rrb-greeting-phase-two');
      phaseTimer=setTimeout(function(){
        clearPhase();
        if(isHome()) runCycle();
        else running=false;
      },8000);
    },8000);
  }
  function sync(){
    render();
    var home=isHome();
    if(home && !running){if(phaseTimer)clearTimeout(phaseTimer);runCycle();}
    else if(!home && running){if(phaseTimer)clearTimeout(phaseTimer);phaseTimer=null;running=false;clearPhase();}
    lastHome=home;
  }
  function init(){
    render();sync();
    var g=document.getElementById(greetingId);
    if(g){
      new MutationObserver(function(){render();}).observe(g,{childList:true,characterData:true,subtree:true});
    }
    new MutationObserver(function(){sync();}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','style','hidden','aria-selected','aria-current']});
    document.addEventListener('visibilitychange',sync);
    window.addEventListener('pageshow',sync);
    window.addEventListener('focus',sync);
    document.addEventListener('click',function(){setTimeout(sync,80);},true);
    setInterval(sync,1000);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init);
  else init();
})();
</script>
"""
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Added looping two-style greeting animation, starting at the exclamation mark.")
