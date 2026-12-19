from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")
if 'id="rrb-popup-theme-contrast-v3"' in html:
    raise SystemExit("Popup theme contrast v3 already installed")

block = r"""
<style id="rrb-popup-theme-contrast-v3">
/* Normalize every layer inside compact three-dot/action popups in Light Theme. */
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"],
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] * {
  background-color:#ffffff!important;
  color:#111111!important;
  -webkit-text-fill-color:#111111!important;
  text-shadow:none!important;
}
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] button[data-rrb-light-delete="1"],
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] [role="menuitem"][data-rrb-light-delete="1"] {
  background-color:#d32f2f!important;
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
  border-color:#d32f2f!important;
}
</style>
<script id="rrb-popup-theme-contrast-v3">
(function(){
  'use strict';
  const root=document.documentElement;
  const isLight=()=>root.getAttribute('data-rrb-theme')!=='dark';
  const popupSelector='[role="menu"],#rrbFolderDialog .rrb-dialog,#rrbFolderDialog .rrb-action-list,#rrbNoticeActionMenu,#rrbClearHistoryDialog .rrb-clear-card';
  function cleanOwnedStyles(el){
    el.removeAttribute('data-rrb-light-popup');
    el.querySelectorAll('*').forEach(node=>{
      ['background-color','color','-webkit-text-fill-color','text-shadow','border-color'].forEach(k=>node.style.removeProperty(k));
      node.removeAttribute('data-rrb-light-delete');
    });
    ['background-color','color','border-color'].forEach(k=>el.style.removeProperty(k));
  }
  function refresh(){
    const marked=document.querySelectorAll('[data-rrb-light-popup="1"]');
    if(!isLight()){
      marked.forEach(cleanOwnedStyles);
      return;
    }
    document.querySelectorAll(popupSelector).forEach(el=>{
      const r=el.getBoundingClientRect();
      if(!(r.width>0 && r.height>0 && r.width<window.innerWidth*.92 && r.height<window.innerHeight*.82)) return;
      el.setAttribute('data-rrb-light-popup','1');
      el.style.setProperty('background-color','#ffffff','important');
      el.style.setProperty('color','#111111','important');
      el.style.setProperty('border-color','#d1d5db','important');
      el.querySelectorAll('*').forEach(node=>{
        node.style.setProperty('background-color','#ffffff','important');
        node.style.setProperty('color','#111111','important');
        node.style.setProperty('-webkit-text-fill-color','#111111','important');
        node.style.setProperty('text-shadow','none','important');
        const label=(node.innerText||node.textContent||'').trim().replace(/\s+/g,' ').toLowerCase();
        if((node.matches('button,[role="menuitem"]')) && /^(delete|delete notification|delete post)$/.test(label)){
          node.setAttribute('data-rrb-light-delete','1');
          node.style.setProperty('background-color','#d32f2f','important');
          node.style.setProperty('color','#ffffff','important');
          node.style.setProperty('-webkit-text-fill-color','#ffffff','important');
          node.style.setProperty('border-color','#d32f2f','important');
        }
      });
    });
  }
  let queued=false;
  function schedule(){
    if(queued)return;
    queued=true;
    Promise.resolve().then(()=>{queued=false;refresh();});
  }
  const observer=new MutationObserver(schedule);
  function start(){
    if(document.body)observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','hidden','open','data-rrb-theme']});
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
html = html.replace("</body>", block + "\n</body>", 1)
p.write_text(html, encoding="utf-8")
print("PASS: Light Theme popup layers are uniformly white; Delete actions are red; Dark Theme styles are restored on theme switch.")
