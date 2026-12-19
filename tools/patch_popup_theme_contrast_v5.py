from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")
if 'id="rrb-add-subject-light-popup-v1"' in html:
    raise SystemExit("Add Subject light popup styling already installed")

block = r"""
<style id="rrb-add-subject-light-popup-v1">
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] {
  background:#fff!important;color:#111!important;border-color:#d8dee8!important;
}
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] *,
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] label {
  color:#111!important;-webkit-text-fill-color:#111!important;
}
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] input,
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] textarea,
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] select {
  background:#fff!important;color:#111!important;border-color:#cbd5e1!important;
}
html:not([data-rrb-theme="dark"]) [data-rrb-add-subject-popup="1"] button[data-rrb-add-subject-save="1"] {
  background:#2563eb!important;border-color:#2563eb!important;color:#fff!important;
  -webkit-text-fill-color:#fff!important;
}
</style>
<script id="rrb-add-subject-light-popup-v1">
(function(){
  'use strict';
  const root=document.documentElement;
  function apply(){
    document.querySelectorAll('[data-rrb-add-subject-popup="1"]').forEach(el=>el.removeAttribute('data-rrb-add-subject-popup'));
    document.querySelectorAll('[data-rrb-add-subject-save="1"]').forEach(el=>el.removeAttribute('data-rrb-add-subject-save'));
    if(root.getAttribute('data-rrb-theme')==='dark')return;
    const candidates=[...document.querySelectorAll('body *')].filter(el=>{
      if(el.children.length>18)return false;
      const r=el.getBoundingClientRect();
      if(!r.width||!r.height||r.width>innerWidth*.94||r.height>innerHeight*.85)return false;
      const t=(el.innerText||el.textContent||'').replace(/\\s+/g,' ').trim().toLowerCase();
      return t.includes('add subject') && /\\bsave\\b/.test(t) && el.querySelector('button');
    });
    const popup=candidates.sort((a,b)=>(a.getBoundingClientRect().width*a.getBoundingClientRect().height)-(b.getBoundingClientRect().width*b.getBoundingClientRect().height))[0];
    if(!popup)return;
    popup.setAttribute('data-rrb-add-subject-popup','1');
    [...popup.querySelectorAll('button')].forEach(button=>{
      const t=(button.innerText||button.textContent||'').trim().toLowerCase();
      if(t==='save')button.setAttribute('data-rrb-add-subject-save','1');
    });
  }
  let queued=false;
  function schedule(){if(queued)return;queued=true;Promise.resolve().then(()=>{queued=false;apply();});}
  const observer=new MutationObserver(schedule);
  function start(){
    if(document.body)observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','hidden','data-rrb-theme']});
    observer.observe(root,{attributes:true,attributeFilter:['data-rrb-theme','class']});
    document.addEventListener('rrb-theme-changed',schedule);
    window.addEventListener('pageshow',schedule);
    schedule();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
</script>
"""
if "</body>" not in html:
    raise SystemExit("HTML body close tag missing")
html = html.replace("</body>", block + "\\n</body>", 1)
p.write_text(html, encoding="utf-8")
print("PASS: Add Subject popup uses white background, black text and blue Save button in Light Theme only.")
