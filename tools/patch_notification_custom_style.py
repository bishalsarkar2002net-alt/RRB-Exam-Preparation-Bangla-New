from pathlib import Path

root = Path("app/src/main")
html_path = root / "assets/index.html"
java_path = root / "java/com/rrbexam/bangla/MainActivity.java"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

if 'id="rrb-notification-custom-style"' in html:
    raise SystemExit("Notification custom style patch already applied")

marker = "        private void attachPublishedQuestionListener(boolean includeDrafts)"
if marker not in java:
    raise SystemExit("Could not find FirebaseBridge insertion point for notification style")

method = r"""
        @JavascriptInterface
        public void setAdminNotificationStyle(String id, String styleJson) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String cleanId = id == null ? "" : id.trim();
                if (cleanId.isEmpty()) {
                    callJs("window.onAdminNotificationError('Invalid notification ID.');");
                    return;
                }
                try {
                    JSONObject parsed = new JSONObject(styleJson == null ? "{}" : styleJson);
                    Map<String,Object> style = new HashMap<>();
                    String[] keys = new String[]{"fontFamily","fontLanguage","textColor","backgroundColor","backgroundOpacity","fontSize","fontStyle","shadow","glow","glowColor"};
                    for (String key : keys) {
                        if (parsed.has(key) && !parsed.isNull(key)) style.put(key, parsed.get(key));
                    }
                    Map<String,Object> update = new HashMap<>();
                    update.put("style", style);
                    firestore.collection("adminNotifications").document(cleanId).update(update)
                        .addOnSuccessListener(v -> {
                            callJs("window.onAdminNotificationSaved('Notification design saved.');");
                            loadAdminNotifications();
                        })
                        .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not save notification design." : e.getLocalizedMessage()) + ");"));
                } catch (Exception ex) {
                    callJs("window.onAdminNotificationError('Invalid notification style.');");
                }
            }));
        }

"""
java = java.replace(marker, method + marker, 1)

script = r"""
<script id="rrb-notification-custom-style">
(function(){
  'use strict';
  const $=id=>document.getElementById(id);
  const role=()=>window.rrbQuestionAdminState||{};
  const adminOn=()=>{const sw=$('rrbAdminThemeSwitch');return role().admin===true&&!!sw&&sw.getAttribute('aria-checked')==='true'&&!!document.documentElement.getAttribute('data-rrb-admin-theme');};
  const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const defaults={fontFamily:'system-ui',fontLanguage:'auto',textColor:'#172033',backgroundColor:'#ffffff',backgroundOpacity:100,fontSize:18,fontStyle:'bold',shadow:2,glow:0,glowColor:'#60a5fa'};
  let pending=null,pendingTitle='',applying=false;
  function controls(){
    const modal=$('rrbAdminPostModal');if(!modal||!adminOn())return;
    let panel=$('rrbNoticeStyleControls');if(panel)return;
    panel=document.createElement('section');panel.id='rrbNoticeStyleControls';
    panel.style.cssText='margin:12px 0;padding:13px;border:1px solid var(--line,#cbd5e1);border-radius:12px;background:var(--bg,#f8fafc);color:var(--text,#172033);max-height:42vh;overflow:auto';
    panel.innerHTML='<b style="display:block;margin-bottom:10px">🎨 Notification Custom Design</b>'+
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">'+
      '<label style="font-size:12px;font-weight:700">Font / Language<select id="rrbNSFont" style="display:block;width:100%;padding:8px;margin-top:4px"><option value="system-ui|auto">Auto / System</option><option value="Noto Sans Bengali|bn">বাংলা — Noto Sans Bengali</option><option value="Hind Siliguri|bn">বাংলা — Hind Siliguri</option><option value="Noto Sans|en">English — Noto Sans</option><option value="Arial|en">English — Arial</option><option value="Georgia|en">English — Georgia</option><option value="Verdana|en">English — Verdana</option><option value="Times New Roman|en">English — Times New Roman</option><option value="monospace|en">English — Monospace</option></select></label>'+
      '<label style="font-size:12px;font-weight:700">Letter Style<select id="rrbNSStyle" style="display:block;width:100%;padding:8px;margin-top:4px"><option value="normal">Normal</option><option value="bold" selected>Bold</option><option value="italic">Italic</option><option value="italic-bold">Italic Bold</option></select></label>'+
      '<label style="font-size:12px;font-weight:700">Text Colour<input id="rrbNSText" type="color" value="#172033" style="display:block;width:100%;height:36px;margin-top:4px"></label>'+
      '<label style="font-size:12px;font-weight:700">Background Colour<input id="rrbNSBg" type="color" value="#ffffff" style="display:block;width:100%;height:36px;margin-top:4px"></label>'+
      '<label style="font-size:12px;font-weight:700">Letter Size <output id="rrbNSSizeOut">18 px</output><input id="rrbNSSize" type="range" min="12" max="32" value="18" style="display:block;width:100%"></label>'+
      '<label style="font-size:12px;font-weight:700">Background Opacity <output id="rrbNSOpacityOut">100%</output><input id="rrbNSOpacity" type="range" min="10" max="100" value="100" style="display:block;width:100%"></label>'+
      '<label style="font-size:12px;font-weight:700">Shadow <output id="rrbNSShadowOut">2</output><input id="rrbNSShadow" type="range" min="0" max="20" value="2" style="display:block;width:100%"></label>'+
      '<label style="font-size:12px;font-weight:700">Glow <output id="rrbNSGlowOut">0</output><input id="rrbNSGlow" type="range" min="0" max="24" value="0" style="display:block;width:100%"></label>'+
      '<label style="font-size:12px;font-weight:700">Glow Colour<input id="rrbNSGlowColor" type="color" value="#60a5fa" style="display:block;width:100%;height:36px;margin-top:4px"></label>'+
      '</div><div id="rrbNSPreview" style="margin-top:12px;padding:10px;border-radius:9px;background:#fff;color:#172033;font-size:18px;font-weight:700">Notification Preview • নোটিফিকেশন</div>'+
      '<button type="button" id="rrbNSReset" class="back" style="margin-top:10px">Reset Design</button><p style="font-size:11px;opacity:.75;margin:8px 0 0">এই ডিজাইনটি পোস্টের সঙ্গে সংরক্ষিত হবে এবং শিক্ষার্থীদের কাছেও একইভাবে দেখা যাবে।</p>';
    const submit=modal.querySelector('button[onclick*="rrbSubmitAdminPost"],#rrbAdminPostSubmit,button[type="submit"]');
    (submit&&submit.parentElement?submit.parentElement:modal).insertBefore(panel,submit||null);
    const ids=['rrbNSFont','rrbNSStyle','rrbNSText','rrbNSBg','rrbNSSize','rrbNSOpacity','rrbNSShadow','rrbNSGlow','rrbNSGlowColor'];
    ids.forEach(id=>$(id).addEventListener('input',preview));
    $('rrbNSReset').onclick=()=>{setControls(defaults);preview();};
    preview();
  }
  function setControls(s){
    const v=Object.assign({},defaults,s||{});
    $('rrbNSFont').value=(v.fontFamily||'system-ui')+'|'+(v.fontLanguage||'auto');
    $('rrbNSStyle').value=v.fontStyle||'bold';$('rrbNSText').value=v.textColor||defaults.textColor;
    $('rrbNSBg').value=v.backgroundColor||defaults.backgroundColor;$('rrbNSSize').value=v.fontSize||18;
    $('rrbNSOpacity').value=v.backgroundOpacity==null?100:v.backgroundOpacity;$('rrbNSShadow').value=v.shadow||0;
    $('rrbNSGlow').value=v.glow||0;$('rrbNSGlowColor').value=v.glowColor||defaults.glowColor;
    preview();
  }
  function readStyle(){
    const f=$('rrbNSFont').value.split('|');
    return {fontFamily:f[0]||'system-ui',fontLanguage:f[1]||'auto',textColor:$('rrbNSText').value,backgroundColor:$('rrbNSBg').value,
      backgroundOpacity:Number($('rrbNSOpacity').value),fontSize:Number($('rrbNSSize').value),fontStyle:$('rrbNSStyle').value,
      shadow:Number($('rrbNSShadow').value),glow:Number($('rrbNSGlow').value),glowColor:$('rrbNSGlowColor').value};
  }
  function rgba(hex,alpha){const n=parseInt(String(hex).replace('#',''),16);return 'rgba('+((n>>16)&255)+','+((n>>8)&255)+','+(n&255)+','+(alpha/100)+')';}
  function paint(node,s){
    if(!node||!s)return;
    const style=s.fontStyle||'bold';
    node.style.setProperty('color',s.textColor||defaults.textColor,'important');
    node.style.setProperty('font-family','"'+String(s.fontFamily||'system-ui').replace(/["\\]/g,'')+'",sans-serif','important');
    node.style.setProperty('font-size',Math.max(12,Math.min(32,Number(s.fontSize)||18))+'px','important');
    node.style.setProperty('font-weight',style==='bold'||style==='italic-bold'?'900':'400','important');
    node.style.setProperty('font-style',style==='italic'||style==='italic-bold'?'italic':'normal','important');
    const sh=Math.max(0,Math.min(20,Number(s.shadow)||0)),gl=Math.max(0,Math.min(24,Number(s.glow)||0));
    node.style.setProperty('text-shadow',gl>0?'0 0 '+gl+'px '+(s.glowColor||'#60a5fa')+', 0 0 '+(gl*1.6)+'px '+(s.glowColor||'#60a5fa'):(sh>0?'0 '+Math.max(1,sh/2)+'px '+sh+'px rgba(0,0,0,.45)':'none'),'important');
    const box=node.closest('[data-rrb-notice-topic-ribbon]')||node.parentElement;
    if(box){box.style.setProperty('background-color',rgba(s.backgroundColor||'#ffffff',Math.max(10,Math.min(100,Number(s.backgroundOpacity)||100))),'important');box.style.setProperty('box-shadow',sh>0?'0 '+Math.max(1,sh/2)+'px '+sh+'px rgba(0,0,0,.35)':'none','important');box.style.setProperty('border-radius','9px','important');}
  }
  function preview(){
    if(!$('rrbNSPreview'))return;
    const s=readStyle(),p=$('rrbNSPreview');
    paint(p,s);p.style.backgroundColor=rgba(s.backgroundColor,s.backgroundOpacity);
    $('rrbNSSizeOut').textContent=s.fontSize+' px';$('rrbNSOpacityOut').textContent=s.backgroundOpacity+'%';
    $('rrbNSShadowOut').textContent=String(s.shadow);$('rrbNSGlowOut').textContent=String(s.glow);
  }
  function titleInput(modal){
    const fields=Array.from(modal.querySelectorAll('input:not([type=color]):not([type=range]),textarea'));
    return fields.find(x=>!x.closest('#rrbNoticeStyleControls'))||null;
  }
  const oldOpen=window.rrbOpenAdminPost;
  window.rrbOpenAdminPost=function(){if(!adminOn())return;const r=oldOpen&&oldOpen.apply(this,arguments);setTimeout(()=>{controls();setControls(defaults);},30);return r;};
  const oldSubmit=window.rrbSubmitAdminPost;
  window.rrbSubmitAdminPost=function(){
    if(!adminOn())return;
    const modal=$('rrbAdminPostModal'),title=modal&&titleInput(modal);
    pending=readStyle();pendingTitle=title?title.value.trim():'';
    if(oldSubmit)return oldSubmit.apply(this,arguments);
  };
  function savePendingStyle(){
    if(!pending||!pendingTitle||!window.RRBAuth||typeof window.RRBAuth.setAdminNotificationStyle!=='function')return;
    const items=Array.isArray(window.__rrbAdminNotices)?window.__rrbAdminNotices:[];
    const match=items.filter(x=>String(x.title||x.body||'').trim()===pendingTitle).sort((a,b)=>Number(b.createdAtMs||b.expiresAtMs||0)-Number(a.createdAtMs||a.expiresAtMs||0))[0];
    if(match){window.RRBAuth.setAdminNotificationStyle(String(match.id),JSON.stringify(pending));pending=null;pendingTitle='';}
  }
  const oldLoaded=window.onAdminNotificationsLoaded;
  window.onAdminNotificationsLoaded=function(items){if(oldLoaded)oldLoaded.apply(this,arguments);window.__rrbAdminNotices=Array.isArray(items)?items:[];savePendingStyle();setTimeout(applyAll,0);};
  const oldSaved=window.onAdminNotificationSaved;
  window.onAdminNotificationSaved=function(message){if(oldSaved)oldSaved.apply(this,arguments);setTimeout(savePendingStyle,250);};
  function applyAll(){
    document.querySelectorAll('.rrb-admin-notice').forEach(card=>{
      const id=card.getAttribute('data-notification-id');
      const item=(window.__rrbAdminNotices||[]).find(x=>String(x.id)===String(id));
      const topic=card.querySelector('[data-rrb-notice-topic-text]')||card.querySelector('b,strong,h1,h2,h3');
      if(item&&item.style&&topic)paint(topic,item.style);
      else if(topic&&!applying){applying=true;topic.style.removeProperty('color');topic.style.removeProperty('font-size');topic.style.removeProperty('font-weight');topic.style.removeProperty('font-style');topic.style.removeProperty('text-shadow');const box=topic.closest('[data-rrb-notice-topic-ribbon]');if(box){box.style.removeProperty('background');box.style.removeProperty('background-color');box.style.removeProperty('box-shadow');}applying=false;}
    });
  }
  const oldRender=window.renderNotifications;
  window.renderNotifications=function(){if(oldRender)oldRender.apply(this,arguments);setTimeout(applyAll,0);};
  const observer=new MutationObserver(()=>{if(adminOn()&&$('rrbAdminPostModal')&&$('rrbAdminPostModal').style.display!=='none')controls();});
  function init(){const m=$('rrbAdminPostModal');if(m)observer.observe(m,{attributes:true,childList:true,subtree:true});applyAll();}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
  setTimeout(init,400);
})();
</script>
"""
html = html.replace("</body>", script + "\n</body>", 1)
html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")
print("Installed Admin notification custom typography, color, background, shadow and glow controls.")
