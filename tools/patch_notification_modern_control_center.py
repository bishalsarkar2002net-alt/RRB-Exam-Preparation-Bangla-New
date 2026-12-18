from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-notification-modern-control-center"'
if marker in s:
    raise SystemExit("Modern notification control center patch already applied")

css = r"""
<style id="rrb-notification-modern-control-center-css">
#rrbNoticeStyleControls{
 --ncc-accent:#2563eb;--ncc-border:#d7dce3;--ncc-panel:#ffffff;--ncc-muted:#64748b;
 position:relative!important;isolation:isolate;margin:14px 0!important;padding:16px!important;
 border:1px solid var(--ncc-border)!important;border-radius:14px!important;
 background:#f1f3f6!important;color:#202733!important;
 box-shadow:0 5px 18px rgba(15,23,42,.07)!important;
 max-height:64vh!important;overflow:auto!important;scrollbar-width:thin;
}
#rrbNoticeStyleControls:before{content:"NOTIFICATION EDITOR  /  DESIGN WORKSPACE";display:block;font-size:9px;letter-spacing:1.35px;font-weight:800;color:#64748b;margin:0 0 8px}
#rrbNoticeStyleControls>b{font-size:17px!important;font-weight:800!important;letter-spacing:-.25px;display:flex!important;align-items:center;gap:8px;margin:0 0 14px!important;color:#182230!important}
#rrbNoticeStyleControls .rrb-ncc-presets{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 14px}
#rrbNoticeStyleControls .rrb-ncc-preset{min-width:0;min-height:58px;padding:9px 5px;border-radius:9px;border:1px solid #d4d9e1;background:#fff;color:#273244;font-size:10px;font-weight:750;line-height:1.25;cursor:pointer;box-shadow:none}
#rrbNoticeStyleControls .rrb-ncc-preset:active{background:#e9eef6}
#rrbNoticeStyleControls .rrb-ncc-preset span{display:block;font-size:15px;margin-bottom:3px;color:#475569}
#rrbNoticeStyleControls>div[style*="grid-template-columns"]{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:9px!important}
#rrbNoticeStyleControls .rrb-ncc-group{grid-column:1/-1;margin:8px 0 0;padding:7px 9px;border-left:3px solid var(--ncc-accent);border-radius:4px;background:#e8edf5;color:#465366;font-size:9px;font-weight:850;letter-spacing:1px;text-transform:uppercase}
#rrbNoticeStyleControls label{display:block!important;min-width:0;padding:10px!important;border:1px solid #d8dde5!important;border-radius:9px!important;background:#fff!important;color:#344054!important;font-size:11px!important;font-weight:750!important;box-shadow:none!important}
#rrbNoticeStyleControls label select{width:100%!important;min-height:38px;margin-top:7px!important;padding:8px 9px!important;border-radius:7px!important;border:1px solid #cfd5de!important;background:#fff!important;color:#202733!important;font:inherit!important;font-size:12px!important}
#rrbNoticeStyleControls label input[type=color]{height:38px!important;width:100%!important;margin-top:7px!important;border:1px solid #cfd5de!important;border-radius:7px!important;padding:3px!important;background:#fff!important}
#rrbNoticeStyleControls label input[type=range]{width:100%!important;accent-color:var(--ncc-accent);margin:10px 0 2px!important}
#rrbNoticeStyleControls output{float:right;color:#2563eb;font-weight:800}
#rrbNoticeStyleControls #rrbNSPreview{position:relative;margin-top:14px!important;padding:18px 14px!important;min-height:66px;display:flex;align-items:center;justify-content:center;text-align:center;border:1px solid #cbd3df!important;border-radius:10px!important;box-shadow:inset 0 1px 2px rgba(15,23,42,.05);overflow-wrap:anywhere}
#rrbNoticeStyleControls #rrbNSReset{width:100%;min-height:42px;margin-top:12px!important;border-radius:8px!important;border:1px solid #cbd5e1!important;background:#fff!important;color:#344054!important;font-weight:800!important}
#rrbNoticeStyleControls p{font-size:10px!important;line-height:1.5!important;color:#64748b}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls{--ncc-border:#394452;background:#1d242d!important;color:#e5eaf0!important;box-shadow:0 8px 22px rgba(0,0,0,.22)!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls:before{color:#9aa8b8}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls>b{color:#f1f5f9!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls label,html[data-rrb-theme="dark"] #rrbNoticeStyleControls .rrb-ncc-preset{background:#252e39!important;border-color:#414d5b!important;color:#e8edf3!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls label select{background:#171e26!important;border-color:#465261!important;color:#f1f5f9!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls .rrb-ncc-group{background:#283545;color:#b9c7d8}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls #rrbNSReset{background:#252e39!important;border-color:#465261!important;color:#f1f5f9!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls p{color:#aab6c4}
@media(max-width:380px){#rrbNoticeStyleControls{padding:12px!important}#rrbNoticeStyleControls .rrb-ncc-presets{grid-template-columns:repeat(2,minmax(0,1fr))}#rrbNoticeStyleControls>div[style*="grid-template-columns"]{grid-template-columns:1fr!important}}
</style>
"""
js = r"""
<script id="rrb-notification-modern-control-center">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const presets=[
  {name:'Modern Dark',icon:'◼',v:{fontFamily:'system-ui',fontLanguage:'auto',fontStyle:'bold',textColor:'#f8fafc',backgroundColor:'#202a38',backgroundOpacity:100,fontSize:18,shadow:2,glow:0,glowColor:'#64748b'}},
  {name:'Classic',icon:'▤',v:{fontFamily:'Noto Sans',fontLanguage:'en',fontStyle:'normal',textColor:'#202733',backgroundColor:'#ffffff',backgroundOpacity:100,fontSize:16,shadow:1,glow:0,glowColor:'#64748b'}},
  {name:'Minimal',icon:'□',v:{fontFamily:'system-ui',fontLanguage:'auto',fontStyle:'normal',textColor:'#334155',backgroundColor:'#f1f5f9',backgroundOpacity:100,fontSize:16,shadow:0,glow:0,glowColor:'#64748b'}},
  {name:'Glass',icon:'▧',v:{fontFamily:'system-ui',fontLanguage:'auto',fontStyle:'bold',textColor:'#ffffff',backgroundColor:'#334155',backgroundOpacity:88,fontSize:18,shadow:3,glow:0,glowColor:'#64748b'}}
 ];
 function set(id,value){const el=$(id);if(!el)return;el.value=String(value);el.dispatchEvent(new Event('input',{bubbles:true}));}
 function apply(v){const f=(v.fontFamily||'system-ui')+'|'+(v.fontLanguage||'auto');set('rrbNSFont',f);set('rrbNSStyle',v.fontStyle);set('rrbNSText',v.textColor);set('rrbNSBg',v.backgroundColor);set('rrbNSSize',v.fontSize);set('rrbNSOpacity',v.backgroundOpacity);set('rrbNSShadow',v.shadow);set('rrbNSGlow',v.glow);set('rrbNSGlowColor',v.glowColor);}
 function decorate(){
  const panel=$('rrbNoticeStyleControls');if(!panel||panel.dataset.modernized==='1')return;
  panel.dataset.modernized='1';
  const title=panel.querySelector('b');
  if(title){title.innerHTML='<span aria-hidden="true">◧</span> Notification Design Studio <span style="margin-left:auto;font-size:9px;padding:4px 7px;border:1px solid #94a3b8;border-radius:5px;color:#64748b">EDITOR 2.0</span>';}
  const quick=document.createElement('div');quick.className='rrb-ncc-presets';quick.setAttribute('aria-label','Quick design presets');
  quick.innerHTML=presets.map((p,i)=>'<button type="button" class="rrb-ncc-preset" data-ncc-preset="'+i+'"><span>'+p.icon+'</span>'+p.name+'</button>').join('');
  if(title)title.insertAdjacentElement('afterend',quick);else panel.prepend(quick);
  quick.querySelectorAll('[data-ncc-preset]').forEach(btn=>btn.addEventListener('click',()=>apply(presets[Number(btn.dataset.nccPreset)].v)));
  const grid=panel.querySelector('div[style*="grid-template-columns"]');
  if(grid){
   const groups=[
    {name:'01  Typography',ids:['rrbNSFont','rrbNSStyle','rrbNSSize']},
    {name:'02  Colour & Surface',ids:['rrbNSText','rrbNSBg','rrbNSOpacity']},
    {name:'03  Depth & Effects',ids:['rrbNSShadow','rrbNSGlow','rrbNSGlowColor']}
   ];
   groups.forEach(g=>{
    const first=g.ids.map(id=>$(id)).find(el=>el&&grid.contains(el));
    if(first){const h=document.createElement('div');h.className='rrb-ncc-group';h.textContent=g.name;first.closest('label').insertAdjacentElement('beforebegin',h);}
   });
  }
  const preview=$('rrbNSPreview');if(preview){preview.setAttribute('aria-live','polite');preview.textContent='Live Preview  /  Notification appearance';}
  panel.setAttribute('aria-label','Notification design and adjustment control center');
 }
 const observer=new MutationObserver(()=>decorate());
 function start(){decorate();const target=$('rrbAdminPostCard')||document.body;if(target)observer.observe(target,{childList:true,subtree:true});}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 setTimeout(start,300);setTimeout(start,900);
})();
</script>
"""
s=s.replace("</head>",css+"\n</head>",1)
s=s.replace("</body>",js+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("Professional Notification Editor UI installed; existing control IDs, style saving and notification rendering remain unchanged.")
