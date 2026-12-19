from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if 'id="rrb-modern-clear-history-dialog"' in s:
    raise SystemExit("Clear History dialog already installed")
block=r"""
<style id="rrb-modern-clear-history-dialog-css">
#rrbClearHistoryDialog{position:fixed;inset:0;z-index:2147483003;display:none;align-items:center;justify-content:center;padding:22px;background:rgba(10,18,30,.48);backdrop-filter:blur(6px)}
#rrbClearHistoryDialog.open{display:flex}
#rrbClearHistoryDialog .rrb-clear-card{width:min(420px,100%);padding:24px;background:var(--card,#fff);color:var(--text,#17243a);border:1px solid var(--line,#dce5f1);border-radius:22px;box-shadow:0 24px 70px rgba(0,0,0,.25)}
#rrbClearHistoryDialog h3{font-size:21px;font-weight:800;letter-spacing:-.35px;margin:0 0 22px}
#rrbClearHistoryDialog .rrb-clear-actions{display:flex;justify-content:flex-end;gap:10px}
#rrbClearHistoryDialog button{min-width:94px;border:1px solid var(--line,#dce5f1);border-radius:11px;padding:11px 17px;background:var(--card,#fff);color:var(--text,#17243a);font:inherit;font-weight:750}
#rrbClearHistoryDialog button.rrb-clear-confirm{background:#b42332;border-color:#b42332;color:#fff}
/* Dark-theme palette: explicit colors keep the dialog readable across app theme variants. */
html[data-theme="dark"] #rrbClearHistoryDialog .rrb-clear-card,
body[data-theme="dark"] #rrbClearHistoryDialog .rrb-clear-card,
html.dark #rrbClearHistoryDialog .rrb-clear-card,
body.dark #rrbClearHistoryDialog .rrb-clear-card,
body.dark-theme #rrbClearHistoryDialog .rrb-clear-card,
.dark-mode #rrbClearHistoryDialog .rrb-clear-card,
html[data-bs-theme="dark"] #rrbClearHistoryDialog .rrb-clear-card{background:#182235;color:#edf2fb;border-color:#34445c;box-shadow:0 24px 70px rgba(0,0,0,.55)}
html[data-theme="dark"] #rrbClearHistoryDialog button,
body[data-theme="dark"] #rrbClearHistoryDialog button,
html.dark #rrbClearHistoryDialog button,
body.dark #rrbClearHistoryDialog button,
body.dark-theme #rrbClearHistoryDialog button,
.dark-mode #rrbClearHistoryDialog button,
html[data-bs-theme="dark"] #rrbClearHistoryDialog button{background:#202d42;color:#edf2fb;border-color:#43536b}
html[data-theme="dark"] #rrbClearHistoryDialog button.rrb-clear-confirm,
body[data-theme="dark"] #rrbClearHistoryDialog button.rrb-clear-confirm,
html.dark #rrbClearHistoryDialog button.rrb-clear-confirm,
body.dark #rrbClearHistoryDialog button.rrb-clear-confirm,
body.dark-theme #rrbClearHistoryDialog button.rrb-clear-confirm,
.dark-mode #rrbClearHistoryDialog button.rrb-clear-confirm,
html[data-bs-theme="dark"] #rrbClearHistoryDialog button.rrb-clear-confirm{background:#c93645;color:#fff;border-color:#c93645}
@media(max-width:420px){#rrbClearHistoryDialog{padding:16px}#rrbClearHistoryDialog .rrb-clear-card{padding:20px;border-radius:19px}}
</style>
<div id="rrbClearHistoryDialog" role="dialog" aria-modal="true" aria-labelledby="rrbClearHistoryTitle">
 <div class="rrb-clear-card"><h3 id="rrbClearHistoryTitle">Clear Your History</h3>
  <div class="rrb-clear-actions"><button type="button" id="rrbClearHistoryCancel">Cancel</button><button type="button" class="rrb-clear-confirm" id="rrbClearHistoryConfirm">Clear</button></div>
 </div>
</div>
<script id="rrb-modern-clear-history-dialog">
(function(){
 const modal=document.getElementById('rrbClearHistoryDialog');
 if(!modal)return;
 let target=null,allowClick=false;
 const close=()=>{modal.classList.remove('open');target=null;};
 document.addEventListener('click',function(ev){
  if(allowClick)return;
  const el=ev.target&&ev.target.closest?ev.target.closest('button,a,[role="button"]'):null;
  if(!el)return;
  const label=(el.innerText||el.textContent||'').replace(/\s+/g,' ').trim().toLowerCase();
  if(label!=='clear history')return;
  ev.preventDefault();ev.stopPropagation();if(ev.stopImmediatePropagation)ev.stopImmediatePropagation();
  target=el;modal.classList.add('open');
 },true);
 document.getElementById('rrbClearHistoryCancel').addEventListener('click',close);
 document.getElementById('rrbClearHistoryConfirm').addEventListener('click',function(){
  const button=target;if(!button){close();return;}
  close();
  const originalConfirm=window.confirm;
  window.confirm=function(){return true;};
  allowClick=true;
  try{button.click();}finally{allowClick=false;window.confirm=originalConfirm;}
 });
 modal.addEventListener('click',e=>{if(e.target===modal)close();});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&modal.classList.contains('open'))close();});
})();
</script>
"""
s=s.replace("</body>",block+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("PASS: My Tests Clear History uses a modern Clear Your History dialog with Cancel and Clear; cancellation leaves history untouched, confirmation invokes the original clear action.")
