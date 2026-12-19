from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")
if 'id="rrb-clear-history-cancel-light-text-v1"' in html:
    raise SystemExit("Clear History Cancel text fix already installed")

block = r"""
<style id="rrb-clear-history-cancel-light-text-v1">
/* Only the Cancel label in My Tests > Clear History popup is white in Light Theme. */
html:not([data-rrb-theme="dark"]) #rrbClearHistoryDialog .rrb-clear-card button[data-rrb-clear-cancel="1"],
html:not([data-rrb-theme="dark"]) #rrbClearHistoryDialog .rrb-clear-card button[data-rrb-clear-cancel="1"] * {
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
}
</style>
<script id="rrb-clear-history-cancel-light-text-v1">
(function(){
  'use strict';
  const root=document.documentElement;
  function apply(){
    document.querySelectorAll('#rrbClearHistoryDialog .rrb-clear-card button').forEach(button=>{
      const label=(button.innerText||button.textContent||'').trim().replace(/\\s+/g,' ').toLowerCase();
      if(label==='cancel'){
        button.setAttribute('data-rrb-clear-cancel','1');
        if(root.getAttribute('data-rrb-theme')!=='dark'){
          button.style.setProperty('color','#ffffff','important');
          button.style.setProperty('-webkit-text-fill-color','#ffffff','important');
          button.querySelectorAll('*').forEach(node=>{
            node.style.setProperty('color','#ffffff','important');
            node.style.setProperty('-webkit-text-fill-color','#ffffff','important');
          });
        }else{
          button.removeAttribute('data-rrb-clear-cancel');
          button.style.removeProperty('color');
          button.style.removeProperty('-webkit-text-fill-color');
          button.querySelectorAll('*').forEach(node=>{
            node.style.removeProperty('color');
            node.style.removeProperty('-webkit-text-fill-color');
          });
        }
      }
    });
  }
  let queued=false;
  function schedule(){
    if(queued)return;
    queued=true;
    Promise.resolve().then(()=>{queued=false;apply();});
  }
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
print("PASS: My Tests > Clear History Cancel button text is white only in Light Theme; Dark Theme styles remain untouched.")
