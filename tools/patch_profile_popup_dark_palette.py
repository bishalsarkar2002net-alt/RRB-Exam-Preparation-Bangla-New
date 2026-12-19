from pathlib import Path
p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")
if 'id="rrb-profile-popup-dark-palette"' in h:
    raise SystemExit("Profile popup dark palette already installed")
block=r"""
<style id="rrb-profile-popup-dark-palette">
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog,
html[data-rrb-theme="dark"] #rrbClearHistoryDialog .rrb-clear-card,
html[data-rrb-theme="dark"] [role="dialog"],
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog,
html[data-rrb-admin-theme] #rrbClearHistoryDialog .rrb-clear-card,
html[data-rrb-admin-theme] [role="dialog"]{background:#182235!important;color:#f8fafc!important;border-color:#3a4b65!important;box-shadow:0 22px 64px rgba(0,0,0,.58)!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog-hint,
html[data-rrb-theme="dark"] #rrbFolderDialog label,
html[data-rrb-theme="dark"] [role="dialog"] p,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog-hint,
html[data-rrb-admin-theme] #rrbFolderDialog label{color:#cbd5e1!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog-input,
html[data-rrb-theme="dark"] [role="dialog"] input,
html[data-rrb-theme="dark"] [role="dialog"] textarea,
html[data-rrb-theme="dark"] [role="dialog"] select,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog-input,
html[data-rrb-admin-theme] [role="dialog"] input,
html[data-rrb-admin-theme] [role="dialog"] textarea,
html[data-rrb-admin-theme] [role="dialog"] select{background:#101a2a!important;color:#f8fafc!important;border-color:#465a76!important;color-scheme:dark}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog-btn:not(.primary):not(.danger),
html[data-rrb-theme="dark"] #rrbClearHistoryDialog button:not(.rrb-clear-confirm),
html[data-rrb-theme="dark"] [role="dialog"] button:not(.primary):not(.danger):not(.adm-danger),
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog-btn:not(.primary):not(.danger),
html[data-rrb-admin-theme] [role="dialog"] button:not(.primary):not(.danger):not(.adm-danger){background:#26364d!important;color:#f8fafc!important;border-color:#4b607d!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog-btn.primary,
html[data-rrb-theme="dark"] #rrbClearHistoryDialog button.rrb-clear-confirm,
html[data-rrb-theme="dark"] [role="dialog"] button.primary,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog-btn.primary,
html[data-rrb-admin-theme] [role="dialog"] button.primary{background:#1457c5!important;color:#fff!important;border-color:#1457c5!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-dialog-btn.danger,
html[data-rrb-theme="dark"] #rrbClearHistoryDialog button.rrb-clear-confirm,
html[data-rrb-theme="dark"] [role="dialog"] button.danger,
html[data-rrb-theme="dark"] [role="dialog"] button.adm-danger,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-dialog-btn.danger,
html[data-rrb-admin-theme] [role="dialog"] button.danger,
html[data-rrb-admin-theme] [role="dialog"] button.adm-danger{background:#c6283d!important;color:#fff!important;border-color:#c6283d!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-action-list button,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-action-list button{background:#223149!important;color:#f8fafc!important;border-color:#40536e!important}
html[data-rrb-theme="dark"] #rrbFolderDialog .rrb-action-list button.danger,
html[data-rrb-admin-theme] #rrbFolderDialog .rrb-action-list button.danger{background:#c6283d!important;color:#fff!important;border-color:#c6283d!important}
</style>
<script id="rrb-profile-popup-dark-palette">
(function(){
 const root=document.documentElement;
 const dark=()=>root.getAttribute('data-rrb-theme')==='dark'||root.hasAttribute('data-rrb-admin-theme')||root.classList.contains('dark')||root.classList.contains('dark-mode');
 function paintButton(b){
  const t=(b.innerText||b.textContent||'').trim().toLowerCase();
  const danger=/^(delete|clear|confirm delete|delete permanently)/.test(t)||b.classList.contains('danger')||b.classList.contains('adm-danger')||b.id==='rrbDeleteAction'||b.dataset.action==='delete';
  const save=/^(save|confirm save|update|apply crop)/.test(t)||b.classList.contains('primary');
  b.style.setProperty('color','#fff','important');
  b.style.setProperty('background',danger?'#c6283d':save?'#1457c5':'#26364d','important');
  b.style.setProperty('border-color',danger?'#c6283d':save?'#1457c5':'#4b607d','important');
 }
 function scan(){
  if(!dark())return;
  document.querySelectorAll('#rrbFolderDialog .rrb-dialog,#rrbClearHistoryDialog .rrb-clear-card,[role="dialog"]').forEach(p=>{
   p.style.setProperty('background','#182235','important');p.style.setProperty('color','#f8fafc','important');p.style.setProperty('border-color','#3a4b65','important');
   p.querySelectorAll('input,textarea,select').forEach(x=>{x.style.setProperty('background','#101a2a','important');x.style.setProperty('color','#f8fafc','important');x.style.setProperty('border-color','#465a76','important');x.style.colorScheme='dark';});
   p.querySelectorAll('button').forEach(paintButton);
  });
  document.querySelectorAll('#rrbFolderDialog .rrb-action-list button,#rrbNoticeActionMenu button[data-action],body > div[style*="position: fixed"] button[data-action]').forEach(paintButton);
 }
 new MutationObserver(scan).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','data-rrb-theme','data-rrb-admin-theme']});
 scan();
})();
</script>
"""
if "</body>" not in h: raise SystemExit("HTML body close tag missing")
h=h.replace("</body>",block+"\n</body>",1)
p.write_text(h,encoding="utf-8")
print("PASS: shared dark popup palette installed across profile folder and notification actions; delete buttons red and save/update buttons blue.")
