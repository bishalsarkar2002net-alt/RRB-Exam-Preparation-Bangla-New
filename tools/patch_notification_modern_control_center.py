from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-notification-modern-control-center"'
if marker in s:
    raise SystemExit("Modern notification control center patch already applied")

css = r"""
<style id="rrb-notification-modern-control-center-css">
#rrbNoticeStyleControls{
  --ncc-accent:#2563eb;--ncc-accent2:#7c3aed;
  position:relative!important;isolation:isolate;
  margin:14px 0!important;padding:16px!important;
  border:1px solid color-mix(in srgb,var(--ncc-accent) 24%,var(--line,#cbd5e1))!important;
  border-radius:20px!important;
  background:linear-gradient(145deg,color-mix(in srgb,var(--ncc-accent) 8%,var(--card,#fff)),var(--bg,#f8fafc) 58%,color-mix(in srgb,var(--ncc-accent2) 7%,var(--card,#fff)))!important;
  box-shadow:0 12px 34px rgba(15,23,42,.10),inset 0 1px 0 rgba(255,255,255,.65)!important;
  max-height:56vh!important;overflow:auto!important;scrollbar-width:thin;
}
#rrbNoticeStyleControls:before{content:"DESIGN STUDIO  •  LIVE CUSTOMIZER";display:block;font-size:10px;letter-spacing:1.6px;font-weight:900;color:var(--ncc-accent);margin:0 0 8px}
#rrbNoticeStyleControls>b{font-size:17px!important;font-weight:900!important;letter-spacing:-.35px;display:flex!important;align-items:center;gap:8px;margin:0 0 13px!important}
#rrbNoticeStyleControls .rrb-ncc-presets{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin:0 0 14px}
#rrbNoticeStyleControls .rrb-ncc-preset{min-width:0;padding:9px 5px;border-radius:12px;border:1px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--text,#172033);font-size:10px;font-weight:850;line-height:1.25;cursor:pointer;box-shadow:0 2px 6px rgba(15,23,42,.05)}
#rrbNoticeStyleControls .rrb-ncc-preset:active{transform:scale(.97)}
#rrbNoticeStyleControls .rrb-ncc-preset span{display:block;font-size:17px;margin-bottom:3px}
#rrbNoticeStyleControls>div[style*="grid-template-columns"]{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:9px!important}
#rrbNoticeStyleControls .rrb-ncc-group{grid-column:1/-1;margin:8px 0 0;padding:7px 10px;border-radius:9px;background:color-mix(in srgb,var(--ncc-accent) 9%,transparent);color:var(--ncc-accent);font-size:10px;font-weight:950;letter-spacing:1px;text-transform:uppercase}
#rrbNoticeStyleControls label{display:block!important;min-width:0;padding:10px!important;border:1px solid var(--line,#dbe3ee)!important;border-radius:13px!important;background:var(--card,#fff)!important;color:var(--text,#172033)!important;font-size:11px!important;font-weight:800!important;box-shadow:0 2px 8px rgba(15,23,42,.035)}
#rrbNoticeStyleControls label select{width:100%!important;min-height:38px;margin-top:7px!important;padding:8px 9px!important;border-radius:9px!important;border:1px solid var(--line,#cbd5e1)!important;background:var(--bg,#fff)!important;color:var(--text,#172033)!important;font:inherit!important;font-size:12px!important}
#rrbNoticeStyleControls label input[type=color]{height:40px!important;width:100%!important;margin-top:7px!important;border:1px solid var(--line,#cbd5e1)!important;border-radius:9px!important;padding:3px!important;background:var(--bg,#fff)!important}
#rrbNoticeStyleControls label input[type=range]{width:100%!important;accent-color:var(--ncc-accent);margin:10px 0 2px!important}
#rrbNoticeStyleControls output{float:right;color:var(--ncc-accent);font-weight:950}
#rrbNoticeStyleControls #rrbNSPreview{position:relative;margin-top:14px!important;padding:17px 14px!important;min-height:64px;display:flex;align-items:center;justify-content:center;text-align:center;border:1px dashed color-mix(in srgb,var(--ncc-accent) 48%,var(--line,#cbd5e1))!important;border-radius:15px!important;box-shadow:0 8px 22px rgba(15,23,42,.08);overflow-wrap:anywhere}
#rrbNoticeStyleControls #rrbNSReset{width:100%;min-height:42px;margin-top:12px!important;border-radius:12px!important;border:1px solid var(--line,#cbd5e1)!important;background:var(--card,#fff)!important;color:var(--text,#172033)!important;font-weight:850!important}
#rrbNoticeStyleControls p{font-size:10px!important;line-height:1.5!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls{--ncc-accent:#60a5fa;--ncc-accent2:#a78bfa;background:linear-gradient(145deg,#172b46,#111c30 62%,#242044)!important;border-color:#344c70!important;box-shadow:0 14px 34px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.06)!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls label,html[data-rrb-theme="dark"] #rrbNoticeStyleControls .rrb-ncc-preset{background:#1c2b41!important;border-color:#3a4d68!important;color:#f1f5f9!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls label select{background:#111d30!important;border-color:#40536e!important;color:#f8fafc!important}
html[data-rrb-theme="dark"] #rrbNoticeStyleControls #rrbNSReset{background:#1c2b41!important;border-color:#40536e!important;color:#f8fafc!important}
@media(max-width:380px){#rrbNoticeStyleControls{padding:12px!important}#rrbNoticeStyleControls .rrb-ncc-presets{grid-template-columns:repeat(2,minmax(0,1fr))}#rrbNoticeStyleControls>div[style*="grid-template-columns"]{grid-template-columns:1fr!important}}
</style>
"""
js = r"""
<script id="rrb-notification-modern-control-center">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const presets=[
  {name:'Ocean',icon:'🌊',v:{fontFamily:'system-ui',fontLanguage:'auto',fontStyle:'bold',textColor:'#ffffff',backgroundColor:'#123b78',backgroundOpacity:100,fontSize:20,shadow:4,glow:3,glowColor:'#60a5fa'}},
  {name:'Bangla',icon:'বাংলা',v:{fontFamily:'Hind Siliguri',fontLanguage:'bn',fontStyle:'bold',textColor:'#172033',backgroundColor:'#fef3c7',backgroundOpacity:100,fontSize:20,shadow:2,glow:0,glowColor:'#60a5fa'}},
  {name:'Neon',icon:'✨',v:{fontFamily:'system-ui',fontLanguage:'auto',fontStyle:'italic-bold',textColor:'#fef08a',backgroundColor:'#17132f',backgroundOpacity:100,fontSize:21,shadow:5,glow:14,glowColor:'#a855f7'}},
  {name:'Minimal',icon:'◻️',v:{fontFamily:'Noto Sans',fontLanguage:'en',fontStyle:'normal',textColor:'#1e293b',backgroundColor:'#f8fafc',backgroundOpacity:100,fontSize:16,shadow:0,glow:0,glowColor:'#60a5fa'}}
 ];
 function set(id,value){const el=$(id);if(!el)return;el.value=String(value);el.dispatchEvent(new Event('input',{bubbles:true}));}
 function apply(v){const f=(v.fontFamily||'system-ui')+'|'+(v.fontLanguage||'auto');set('rrbNSFont',f);set('rrbNSStyle',v.fontStyle);set('rrbNSText',v.textColor);set('rrbNSBg',v.backgroundColor);set('rrbNSSize',v.fontSize);set('rrbNSOpacity',v.backgroundOpacity);set('rrbNSShadow',v.shadow);set('rrbNSGlow',v.glow);set('rrbNSGlowColor',v.glowColor);}
 function decorate(){
  const panel=$('rrbNoticeStyleControls');if(!panel||panel.dataset.modernized==='1')return;
  panel.dataset.modernized='1';
  const title=panel.querySelector('b');
  if(title){title.innerHTML='<span aria-hidden="true">🎨</span> Notification Design Studio <span style="margin-left:auto;font-size:9px;padding:5px 8px;border-radius:99px;background:rgba(37,99,235,.12);color:#2563eb">LIVE</span>';}
  const quick=document.createElement('div');quick.className='rrb-ncc-presets';quick.setAttribute('aria-label','Quick design presets');
  quick.innerHTML=presets.map((p,i)=>'<button type="button" class="rrb-ncc-preset" data-ncc-preset="'+i+'"><span>'+p.icon+'</span>'+p.name+'</button>').join('');
  if(title)title.insertAdjacentElement('afterend',quick);else panel.prepend(quick);
  quick.querySelectorAll('[data-ncc-preset]').forEach(btn=>btn.addEventListener('click',()=>apply(presets[Number(btn.dataset.nccPreset)].v)));
  const grid=panel.querySelector('div[style*="grid-template-columns"]');
  if(grid){
   const groups=[
    {name:'01  Typography',ids:['rrbNSFont','rrbNSStyle','rrbNSSize']},
    {name:'02  Colour & Surface',ids:['rrbNSText','rrbNSBg','rrbNSOpacity']},
    {name:'03  Depth & Glow',ids:['rrbNSShadow','rrbNSGlow','rrbNSGlowColor']}
   ];
   groups.forEach(g=>{
    const first=g.ids.map(id=>$(id)).find(el=>el&&grid.contains(el));
    if(first){const h=document.createElement('div');h.className='rrb-ncc-group';h.textContent=g.name;first.closest('label').insertAdjacentElement('beforebegin',h);}
   });
  }
  const preview=$('rrbNSPreview');if(preview){preview.setAttribute('aria-live','polite');preview.textContent='✨ Live Preview  •  নোটিফিকেশন কেমন দেখাবে';}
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
print("Modern Notification Design Studio installed; all existing style control IDs and save/render behavior preserved.")
