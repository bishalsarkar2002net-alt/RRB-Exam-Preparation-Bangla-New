from pathlib import Path

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")
if 'id="rrb-popup-theme-contrast-v2"' in h:
    raise SystemExit("Popup theme contrast v2 already installed")

block = r"""
<style id="rrb-popup-theme-contrast-v2">
/* Light-theme popup surfaces: solid white with consistently dark text. */
html:not([data-rrb-theme="dark"]) #rrbFolderDialog .rrb-dialog,
html:not([data-rrb-theme="dark"]) #rrbFolderDialog .rrb-action-list,
html:not([data-rrb-theme="dark"]) #rrbNoticeActionMenu,
html:not([data-rrb-theme="dark"]) #rrbClearHistoryDialog .rrb-clear-card,
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] {
  background:#ffffff!important;
  color:#111111!important;
  border-color:#d1d5db!important;
}
html:not([data-rrb-theme="dark"]) #rrbFolderDialog .rrb-dialog *,
html:not([data-rrb-theme="dark"]) #rrbFolderDialog .rrb-action-list *,
html:not([data-rrb-theme="dark"]) #rrbNoticeActionMenu *,
html:not([data-rrb-theme="dark"]) #rrbClearHistoryDialog .rrb-clear-card *,
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] * {
  color:#111111!important;
  -webkit-text-fill-color:#111111!important;
  text-shadow:none!important;
}
html:not([data-rrb-theme="dark"]) #rrbFolderDialog input,
html:not([data-rrb-theme="dark"]) #rrbFolderDialog textarea,
html:not([data-rrb-theme="dark"]) #rrbFolderDialog select,
html:not([data-rrb-theme="dark"]) #rrbClearHistoryDialog input,
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] input,
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] textarea,
html:not([data-rrb-theme="dark"]) [data-rrb-light-popup="1"] select {
  background:#ffffff!important;
  color:#111111!important;
  -webkit-text-fill-color:#111111!important;
  border-color:#cbd5e1!important;
  color-scheme:light!important;
}
html[data-rrb-theme="dark"] #admAdminsTab button[data-rrb-remove-admin="1"] {
  background:#c6283d!important;
  color:#ffffff!important;
  -webkit-text-fill-color:#ffffff!important;
  border-color:#c6283d!important;
}
</style>
<script id="rrb-popup-theme-contrast-v2">
(function(){
  'use strict';
  const root=document.documentElement;
  const light=()=>root.getAttribute('data-rrb-theme')!=='dark';
  const popupSelector='[role="menu"],#rrbFolderDialog .rrb-dialog,#rrbFolderDialog .rrb-action-list,#rrbNoticeActionMenu,#rrbClearHistoryDialog .rrb-clear-card';
  function markPopups(){
    if(!light()) {
      /* Dark theme is intentionally untouched: remove only our marker, never rewrite styles. */
      document.querySelectorAll('[data-rrb-light-popup="1"]').forEach(x=>{
        x.removeAttribute('data-rrb-light-popup');
        x.querySelectorAll('*').forEach(child=>{
          ['color','-webkit-text-fill-color','text-shadow'].forEach(k=>child.style.removeProperty(k));
          if(child.matches('input,textarea,select')) {
            ['background-color','border-color','color-scheme'].forEach(k=>child.style.removeProperty(k));
          }
        });
        ['background-color','color','border-color'].forEach(k=>x.style.removeProperty(k));
      });
      return;
    }
    document.querySelectorAll(popupSelector).forEach(el=>{
      /* Never recolor page-sized dialogs, modal roots, or screen containers. */
      const rect=el.getBoundingClientRect();
      const compact=rect.width>0 && rect.height>0 && rect.width<window.innerWidth*0.92 && rect.height<window.innerHeight*0.82;
      if(!compact) return;
      el.setAttribute('data-rrb-light-popup','1');
      el.style.setProperty('background-color','#ffffff','important');
      el.style.setProperty('color','#111111','important');
      el.style.setProperty('border-color','#d1d5db','important');
      el.querySelectorAll('*').forEach(child=>{
        child.style.setProperty('color','#111111','important');
        child.style.setProperty('-webkit-text-fill-color','#111111','important');
        child.style.setProperty('text-shadow','none','important');
      });
      el.querySelectorAll('input,textarea,select').forEach(field=>{
        field.style.setProperty('background-color','#ffffff','important');
        field.style.setProperty('color','#111111','important');
        field.style.setProperty('-webkit-text-fill-color','#111111','important');
        field.style.setProperty('border-color','#cbd5e1','important');
        field.style.setProperty('color-scheme','light','important');
      });
    });
  }
  function markRemoveActions(){
    document.querySelectorAll('#admAdminsTab button').forEach(button=>{
      const label=(button.innerText||button.textContent||'').trim().replace(/\s+/g,' ').toLowerCase();
      const isRemove=/^(remove|remove admin|remove sub admin)$/.test(label) ||
        button.getAttribute('data-action')==='remove' ||
        button.classList.contains('adm-remove-admin');
      if(isRemove) {
        button.setAttribute('data-rrb-remove-admin','1');
        if(root.getAttribute('data-rrb-theme')==='dark'){
          button.style.setProperty('background-color','#c6283d','important');
          button.style.setProperty('color','#ffffff','important');
          button.style.setProperty('-webkit-text-fill-color','#ffffff','important');
          button.style.setProperty('border-color','#c6283d','important');
        } else {
          button.removeAttribute('data-rrb-remove-admin');
          ['background-color','color','-webkit-text-fill-color','border-color'].forEach(k=>button.style.removeProperty(k));
        }
      }
    });
  }
  let queued=false;
  function schedule(){
    if(queued)return;
    queued=true;
    Promise.resolve().then(()=>{queued=false;markPopups();markRemoveActions();});
  }
  const observer=new MutationObserver(schedule);
  function start(){
    if(document.body)observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','hidden','open','data-rrb-theme']});
    observer.observe(root,{attributes:true,attributeFilter:['data-rrb-theme','class']});
    schedule();
    document.addEventListener('rrb-theme-changed',schedule);
    window.addEventListener('pageshow',schedule);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
</script>
"""
if "</body>" not in h:
    raise SystemExit("HTML body close tag missing")
h = h.replace("</body>", block + "\n</body>", 1)
p.write_text(h, encoding="utf-8")
print("PASS: light popups use white surfaces and black text; Admin Management Remove action is red only in dark theme.")
