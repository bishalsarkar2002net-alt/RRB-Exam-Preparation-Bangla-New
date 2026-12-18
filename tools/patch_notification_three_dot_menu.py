from pathlib import Path
import re

ROOT = Path("app/src/main")
html_path = ROOT / "assets/index.html"
java_path = ROOT / "java/com/rrbexam/bangla/MainActivity.java"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

if 'id="rrb-notification-three-dot-menu"' in html:
    raise SystemExit("Three-dot notification menu patch already applied")

# Admin notification cards are decorated after the existing renderer runs.\n# New posts are Public unless the admin changes visibility later.
needle = 'data.put("body", title);'
if needle not in java:
    raise SystemExit("Could not locate admin notification create payload")
java = java.replace(needle, needle + '\n                    data.put("visibility", "public");', 1)

# Preserve the original expiry when editing a post.
old_edit = """                long expiry = System.currentTimeMillis() + 30L * 60L * 1000L;
                Map<String,Object> update = new HashMap<>();
                update.put("title", cleanTitle);
                update.put("body", cleanTitle);
                update.put("expiresAt", new Timestamp(new java.util.Date(expiry)));
                update.put("expiresAtMs", expiry);"""
new_edit = """                Map<String,Object> update = new HashMap<>();
                update.put("title", cleanTitle);
                update.put("body", cleanTitle);"""
if old_edit not in java:
    raise SystemExit("Could not locate the edit expiry-reset code")
java = java.replace(old_edit, new_edit, 1)
java = java.replace("Notification updated. Its 30-minute period restarted.", "Notification updated. Original expiry time preserved.", 1)

# Students must query only Public documents; admins can query all documents.
load_pattern = r'        @JavascriptInterface\s+public void loadAdminNotifications\(\) \{.*?\n        \}\n\n        private void cleanupExpiredAdminNotifications'
load_replacement = r"""        @JavascriptInterface
        public void loadAdminNotifications() {
            runOnUiThread(() -> loadAdminNotificationsForCurrentUser(false));
        }

        private void loadAdminNotificationsForCurrentUser(boolean listen) {
            if (firebaseAuth.getCurrentUser() == null) {
                callJs("window.onAdminNotificationsLoaded([]);");
                return;
            }
            String email = adminEmail();
            if (isOwnerAccount()) {
                queryAdminNotifications(true, listen);
                return;
            }
            firestore.collection("admins").document(email).get()
                .addOnSuccessListener(doc -> queryAdminNotifications(doc.exists(), listen))
                .addOnFailureListener(e -> queryAdminNotifications(false, listen));
        }

        private void queryAdminNotifications(boolean admin, boolean listen) {
            com.google.firebase.firestore.Query query = firestore.collection("adminNotifications");
            if (!admin) query = query.whereEqualTo("visibility", "public");
            if (admin) cleanupExpiredAdminNotifications();
            if (listen) {
                if (adminNotificationRegistration != null) adminNotificationRegistration.remove();
                adminNotificationRegistration = query.addSnapshotListener((snap, error) -> {
                    if (error != null || snap == null) return;
                    if (admin) migrateLegacyPublicNotifications(snap);
                    callJs("window.onAdminNotificationsLoaded(" + snapshotArray(snap) + ");");
                });
            } else {
                query.get()
                    .addOnSuccessListener(snap -> {
                        if (admin) migrateLegacyPublicNotifications(snap);
                        callJs("window.onAdminNotificationsLoaded(" + snapshotArray(snap) + ");");
                    })
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationsLoaded([]);"));
            }
        }

        private void migrateLegacyPublicNotifications(com.google.firebase.firestore.QuerySnapshot snap) {
            for (com.google.firebase.firestore.DocumentSnapshot doc : snap.getDocuments()) {
                if (!doc.contains("visibility") && doc.getLong("expiresAtMs") != null
                        && doc.getLong("expiresAtMs") > System.currentTimeMillis()) {
                    Map<String,Object> migration = new HashMap<>();
                    migration.put("visibility", "public");
                    doc.getReference().update(migration);
                }
            }
        }

        private void cleanupExpiredAdminNotifications"""
java, n = re.subn(load_pattern, load_replacement, java, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not replace loadAdminNotifications with role-aware query")

# Add the authenticated Admin-only visibility and duration update bridges.
if "public void setAdminNotificationVisibility(" not in java:
    marker = "        private void attachPublishedQuestionListener(boolean includeDrafts)"
    visibility_method = r"""
        @JavascriptInterface
        public void setAdminNotificationVisibility(String id, String visibility) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String cleanId = id == null ? "" : id.trim();
                String cleanVisibility = visibility == null ? "" : visibility.trim().toLowerCase(java.util.Locale.ROOT);
                if (cleanId.isEmpty() || !("public".equals(cleanVisibility) || "private".equals(cleanVisibility))) {
                    callJs("window.onAdminNotificationError('Invalid notification visibility.');");
                    return;
                }
                Map<String,Object> update = new HashMap<>();
                update.put("visibility", cleanVisibility);
                firestore.collection("adminNotifications").document(cleanId).update(update)
                    .addOnSuccessListener(v -> {
                        callJs("window.onAdminNotificationSaved('Notification visibility updated.');");
                        loadAdminNotifications();
                    })
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not change visibility." : e.getLocalizedMessage()) + ");"));
            }));
        }

"""
    if marker not in java:
        raise SystemExit("Could not find FirebaseBridge insertion point for visibility method")
    java = java.replace(marker, visibility_method + marker, 1)

if "public void setAdminNotificationDuration(" not in java:
    marker = "        private void attachPublishedQuestionListener(boolean includeDrafts)"
    duration_method = r"""
        @JavascriptInterface
        public void setAdminNotificationDuration(String id, String durationValue) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String cleanId = id == null ? "" : id.trim();
                int minutes;
                try { minutes = Integer.parseInt(durationValue == null ? "" : durationValue.trim()); }
                catch (Exception ex) { minutes = -1; }
                if (cleanId.isEmpty() || !(minutes == 30 || minutes == 45 || minutes == 60
                        || minutes == 90 || minutes == 120 || minutes == 150 || minutes == 180)) {
                    callJs("window.onAdminNotificationError('Invalid notification duration.');");
                    return;
                }
                long expiry = System.currentTimeMillis() + minutes * 60L * 1000L;
                Map<String,Object> update = new HashMap<>();
                update.put("durationMinutes", minutes);
                update.put("expiresAt", new Timestamp(new java.util.Date(expiry)));
                update.put("expiresAtMs", expiry);
                firestore.collection("adminNotifications").document(cleanId).update(update)
                    .addOnSuccessListener(v -> {
                        callJs("window.onAdminNotificationSaved('Notification duration updated.');");
                        loadAdminNotifications();
                    })
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not change notification duration." : e.getLocalizedMessage()) + ");"));
            }));
        }

"""
    if marker not in java:
        raise SystemExit("Could not find FirebaseBridge insertion point for duration method")
    java = java.replace(marker, duration_method + marker, 1)

# Route the realtime listener through the same role-aware query.
listener_pattern = r'        @JavascriptInterface\s+public void startAdminNotificationListener\(\) \{.*?\n        \}'
listener_replacement = """        @JavascriptInterface
        public void startAdminNotificationListener() {
            runOnUiThread(() -> loadAdminNotificationsForCurrentUser(true));
        }"""
java, n = re.subn(listener_pattern, listener_replacement, java, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not replace Admin notification realtime listener")

# Remove legacy prompt()/confirm() entry points; the in-app three-dot menu owns these actions.
html = html.replace(
    "  window.rrbEditAdminNotice=function(id){if(!isAdmin()||!native())return;const item=adminNotices.find(n=>String(n.id)===String(id));const next=prompt('Edit notification text:',item?item.title:'');if(next&&next.trim())native().editAdminNotification(id,next.trim());};\n  window.rrbDeleteAdminNotice=function(id){if(!isAdmin()||!native())return;if(confirm('এই Admin Notification মুছে ফেলবেন?'))native().deleteAdminNotification(id);};",
    "  window.rrbEditAdminNotice=function(id){if(window.rrbOpenAdminNoticeMenu)window.rrbOpenAdminNoticeMenu(id);};\n  window.rrbDeleteAdminNotice=function(id){if(window.rrbOpenAdminNoticeMenu)window.rrbOpenAdminNoticeMenu(id);};",
    1
)

menu_script = r"""
<script id="rrb-notification-three-dot-menu">
(function(){
  'use strict';
  const $=id=>document.getElementById(id);
  const role=()=>window.rrbQuestionAdminState||{};
  const adminModeOn=()=>{
    const sw=$('rrbAdminThemeSwitch');
    return role().admin===true && !!sw && sw.getAttribute('aria-checked')==='true'
      && !!document.documentElement.getAttribute('data-rrb-admin-theme');
  };
  let activeId='', activeMenu=null, activeModal=null;
  const native=()=>window.RRBAuth||null;
  function closeMenu(){if(activeMenu){activeMenu.remove();activeMenu=null;}}
  function closeModal(){if(activeModal){activeModal.remove();activeModal=null;}activeId='';}
  function showToast(message){
    let t=$('rrbNoticeActionToast');
    if(!t){t=document.createElement('div');t.id='rrbNoticeActionToast';t.style.cssText='position:fixed;left:16px;right:16px;bottom:24px;z-index:2147483646;background:#172033;color:white;padding:12px 15px;border-radius:10px;text-align:center;box-shadow:0 5px 20px #0004';document.body.appendChild(t);}
    t.textContent=message;t.style.display='block';clearTimeout(t.__hide);t.__hide=setTimeout(()=>{t.style.display='none';},2400);
  }
  function openModal(mode,id){
    if(!adminModeOn())return;
    const items=Array.isArray(window.__rrbAdminNotices)?window.__rrbAdminNotices:[];
    const card=document.querySelector('.rrb-admin-notice[data-notification-id="'+CSS.escape(String(id))+'"]');
    const item=items.find(x=>String(x.id)===String(id));
    const currentTitle=item?(item.title||item.body||''):(card&&card.querySelector('b')?card.querySelector('b').textContent:'');
    closeMenu();closeModal();activeId=String(id);
    const overlay=document.createElement('div');activeModal=overlay;
    overlay.style.cssText='position:fixed;inset:0;z-index:2147483645;background:#0009;display:flex;align-items:center;justify-content:center;padding:18px;box-sizing:border-box';
    const editing=mode==='edit';
    overlay.innerHTML='<section role="dialog" aria-modal="true" style="width:100%;max-width:440px;background:var(--card,#fff);color:var(--text,#172033);border-radius:16px;padding:18px;box-shadow:0 12px 40px #0005"><b style="font-size:18px">'+(editing?'Edit Notification':'Delete Notification?')+'</b>'+(editing?'<textarea id="rrbNoticeMenuEditText" maxlength="500" style="display:block;width:100%;min-height:120px;box-sizing:border-box;margin:14px 0;padding:12px;border:1px solid var(--line,#cbd5e1);border-radius:10px;background:var(--bg,#fff);color:var(--text,#172033);font:inherit"></textarea>':'<p>এই নোটিফিকেশনটি স্থায়ীভাবে Delete করবেন?</p>')+'<p id="rrbNoticeMenuStatus" role="status" style="font-size:13px"></p><div style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap"><button type="button" id="rrbNoticeMenuCancel" class="back">Cancel</button><button type="button" id="rrbNoticeMenuConfirm" class="'+(editing?'primary':'adm-btn adm-danger')+'">'+(editing?'Update':'Delete')+'</button></div></section>';
    document.body.appendChild(overlay);
    if(editing)$('rrbNoticeMenuEditText').value=currentTitle;
    $('rrbNoticeMenuCancel').onclick=closeModal;
    $('rrbNoticeMenuConfirm').onclick=function(){
      if(!adminModeOn()||!native())return;
      const status=$('rrbNoticeMenuStatus');
      if(editing){
        const value=($('rrbNoticeMenuEditText').value||'').trim();
        if(!value){status.textContent='Notification text লিখুন।';return;}
        status.textContent='Updating…';native().editAdminNotification(activeId,value);
      }else{
        status.textContent='Deleting…';native().deleteAdminNotification(activeId);
      }
    };
  }
  window.rrbOpenAdminNoticeMenu=function(id,trigger){
    if(!adminModeOn())return;
    closeMenu();
    activeId=String(id);
    const card=trigger&&trigger.closest('.rrb-admin-notice');
    const visibility=(card&&card.getAttribute('data-visibility')||'public').toLowerCase();
    const rect=trigger?trigger.getBoundingClientRect():{bottom:70,right:window.innerWidth-16};
    const menu=document.createElement('div');activeMenu=menu;
    menu.style.cssText='position:fixed;z-index:2147483644;top:'+Math.max(8,Math.min(rect.bottom+4,window.innerHeight-330))+'px;right:'+Math.max(8,window.innerWidth-rect.right)+'px;min-width:168px;padding:6px;background:var(--card,#fff);color:var(--text,#172033);border:1px solid var(--line,#cbd5e1);border-radius:12px;box-shadow:0 8px 28px #0003;max-height:calc(100vh - 16px);overflow-y:auto';
    const options=[['edit','✏️  Edit'],['delete','🗑  Delete'],['private','🔒  Private'],['public','🌐  Public'],['duration','⏱  Duration']];
    menu.innerHTML=options.map(([v,label])=>'<button type="button" data-action="'+v+'" style="display:block;width:100%;text-align:left;padding:10px 12px;margin:2px 0;border:0;border-radius:8px;background:'+(v===visibility?'var(--line,#e2e8f0)':'transparent')+';color:var(--text,#172033);font:inherit;font-weight:'+(v===visibility?'800':'600')+'">'+label+(v===visibility?' ✓':'')+'</button>').join('');
    menu.addEventListener('click',function(e){
      const b=e.target.closest('button[data-action]');if(!b)return;
      if(!adminModeOn())return closeMenu();
      const action=b.getAttribute('data-action');
      if(action==='edit'||action==='delete'){openModal(action,id);return;}
      if(action==='duration'){
        const choices=[30,45,60,90,120,150,180];
        menu.innerHTML='<div style="padding:8px 10px;font-weight:800">Notification Duration</div><button type="button" data-action="back" style="display:block;width:100%;text-align:left;padding:9px 10px;border:0;background:transparent;color:var(--text,#172033)">‹ Back</button>'+choices.map(v=>'<button type="button" data-action="set-duration" data-minutes="'+v+'" style="display:block;width:100%;text-align:left;padding:9px 10px;border:0;border-radius:8px;background:transparent;color:var(--text,#172033);font:inherit">'+v+' min</button>').join('');
        return;
      }
      if(action==='back'){window.rrbOpenAdminNoticeMenu(id,trigger);return;}
      if(action==='set-duration'){
        const minutes=Number(b.getAttribute('data-minutes'));
        closeMenu();
        if(!native()||typeof native().setAdminNotificationDuration!=='function'){showToast('Duration service unavailable.');return;}
        showToast('Duration updating…');
        native().setAdminNotificationDuration(String(id),String(minutes));
        return;
      }
      if(action==='private'||action==='public'){
        closeMenu();
        if(action===visibility){showToast('এই পোস্টটি ইতিমধ্যেই '+(action==='public'?'Public':'Private')+' আছে।');return;}
        if(!native()||typeof native().setAdminNotificationVisibility!=='function'){showToast('Visibility service unavailable.');return;}
        showToast('Visibility পরিবর্তন হচ্ছে…');
        native().setAdminNotificationVisibility(String(id),action);
      }
    });
    document.body.appendChild(menu);
    setTimeout(()=>document.addEventListener('click',outside,true),0);
    function outside(e){if(activeMenu===menu&&!menu.contains(e.target)&&e.target!==trigger){closeMenu();document.removeEventListener('click',outside,true);}}
  };
  const oldSaved=window.onAdminNotificationSaved;
  window.onAdminNotificationSaved=function(message){
    if(oldSaved)oldSaved.apply(this,arguments);
    closeMenu();closeModal();showToast(message||'Saved.');
  };
  const oldError=window.onAdminNotificationError;
  window.onAdminNotificationError=function(message){
    if(oldError)oldError.apply(this,arguments);
    const status=$('rrbNoticeMenuStatus');
    if(status)status.textContent=message||'Operation failed.';
    else showToast(message||'Operation failed.');
  };
  const oldLoaded=window.onAdminNotificationsLoaded;
  window.onAdminNotificationsLoaded=function(items){
    if(oldLoaded)oldLoaded.apply(this,arguments);
    window.__rrbAdminNotices=Array.isArray(items)?items:[];
    setTimeout(function(){if(typeof window.renderNotifications==='function')window.renderNotifications();},0);
  };
  function updateNoticeCountdown(node){
    const expiry=Number(node&&node.getAttribute('data-expires-at')||0);
    const remaining=Math.max(0,expiry-Date.now());
    const total=Math.floor(remaining/1000);
    const hours=Math.floor(total/3600),minutes=Math.floor((total%3600)/60),seconds=total%60;
    const pad=n=>String(n).padStart(2,'0');
    node.textContent='⏳ '+(hours>0?hours+':'+pad(minutes)+':'+pad(seconds):pad(minutes)+':'+pad(seconds));
    node.style.display=remaining>0?'block':'none';
  }
  function decorateCards(){
    const items=(Array.isArray(window.__rrbAdminNotices)?window.__rrbAdminNotices:[])
      .filter(x=>Number(x.expiresAtMs||0)>Date.now()).slice().reverse();
    const cards=Array.from(document.querySelectorAll('.rrb-admin-notice'));
    cards.forEach((card,index)=>{
      const item=items[index];if(!item)return;
      const id=String(item.id);
      const visibility=String(item.visibility||'public').toLowerCase()==='private'?'private':'public';
      // Students see only the topic; never expose expiry/duration metadata.
      card.querySelectorAll('p,small').forEach(node=>node.remove());
      card.setAttribute('data-notification-id',id);
      card.setAttribute('data-visibility',visibility);
      card.querySelectorAll('button').forEach(button=>button.remove());
      let row=card.querySelector('.row');
      if(!row){row=document.createElement('div');row.className='row';card.insertBefore(row,card.firstChild);}
      row.style.display='flex';row.style.justifyContent='space-between';row.style.alignItems='flex-start';row.style.gap='8px';
      row.querySelectorAll('.chip').forEach(chip=>chip.remove());
      const titleBox=row.querySelector('div')||row;
      // Bright, theme-independent topic ribbon: natural text width, bounded to
      // roughly the left half of the notice row, with responsive type sizing.
      if(titleBox!==row){
        titleBox.setAttribute('data-rrb-notice-topic-ribbon','1');
        titleBox.style.cssText='display:inline-block;flex:0 1 auto;width:fit-content;max-width:min(64vw,calc(100% - 54px));box-sizing:border-box;align-self:flex-start;margin:0;padding:7px 11px;border-radius:7px;background:#ffeb3b;color:#d50000;box-shadow:0 0 5px #ffeb3b,0 0 11px #ff5252;overflow:hidden';
        const topic=titleBox.querySelector('b,strong,h1,h2,h3')||titleBox;
        topic.style.cssText='display:block;margin:0;color:#d50000!important;font-size:clamp(14px,4.2vw,21px);font-weight:900;line-height:1.2;letter-spacing:.1px;text-shadow:0 0 2px #ff5252,0 0 6px #ff1744;white-space:normal;overflow-wrap:anywhere;word-break:normal';
        topic.setAttribute('data-rrb-notice-topic-text','1');
        const fitTopic=()=>{
          let size=Math.min(21,Math.max(14,window.innerWidth*.042));
          topic.style.fontSize=size+'px';
          const maxWidth=Math.max(90,Math.min(window.innerWidth*.64,(row.clientWidth||window.innerWidth)-54));
          titleBox.style.maxWidth=maxWidth+'px';
          while(size>12 && (topic.scrollWidth>titleBox.clientWidth+1 || topic.scrollHeight>Math.max(52,titleBox.clientHeight+2))){
            size-=.5;topic.style.fontSize=size+'px';
          }
        };
        fitTopic();
        if(!titleBox.__rrbTopicResize){titleBox.__rrbTopicResize=new ResizeObserver(fitTopic);titleBox.__rrbTopicResize.observe(row);}
      }
      if(role().admin===true){
        let timer=titleBox.querySelector('[data-rrb-notice-countdown]');
        if(!timer){timer=document.createElement('span');timer.setAttribute('data-rrb-notice-countdown','1');timer.style.cssText='display:block;margin-top:4px;font-size:0.78em;line-height:1.25;font-weight:500;opacity:.78;font-variant-numeric:tabular-nums';titleBox.appendChild(timer);}
        timer.setAttribute('data-expires-at',String(Number(item.expiresAtMs||0)));
        updateNoticeCountdown(timer);
        const tools=document.createElement('div');
        tools.style.cssText='display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:3px;flex:0 0 auto;min-width:46px';
        const button=document.createElement('button');
        button.type='button';button.className='rrb-admin-dot rrb-notice-menu-trigger';
        button.setAttribute('aria-label','Notification options');button.title='Options';button.textContent='⋮';
        button.style.cssText='min-width:26px;min-height:26px;width:26px;height:26px;padding:0;font-size:17px;line-height:1;display:'+(adminModeOn()?'inline-flex':'none');
        button.addEventListener('click',function(){window.rrbOpenAdminNoticeMenu(id,button);});
        const badges=document.createElement('div');
        badges.style.cssText='display:flex;align-items:center;justify-content:center;gap:3px;white-space:nowrap';
        [['Admin','admin'],[visibility==='private'?'Private':'Public','visibility']].forEach(([label,type])=>{
          const badge=document.createElement('span');badge.textContent=label;badge.setAttribute('data-rrb-'+type,'1');
          badge.style.cssText='font-size:9px;line-height:1.2;padding:2px 4px;border-radius:5px;background:var(--chip-bg,var(--line,#e2e8f0));color:var(--text,#334155);font-weight:600';
          badges.appendChild(badge);
        });
        tools.append(button,badges);row.appendChild(tools);
      }else{
        row.querySelectorAll('[data-rrb-notice-countdown]').forEach(node=>node.remove());
      }
    });
  }
  setInterval(function(){document.querySelectorAll('[data-rrb-notice-countdown]').forEach(updateNoticeCountdown);},1000);
  const oldRender=window.renderNotifications;
  window.renderNotifications=function(){
    if(oldRender)oldRender.apply(this,arguments);
    decorateCards();
    if(!adminModeOn())closeMenu();
  };
  const oldAdminState=window.onQuestionAdminState;
  window.onQuestionAdminState=function(value){
    if(oldAdminState)oldAdminState.apply(this,arguments);
    setTimeout(decorateCards,0);
  };
  const switchObserver=new MutationObserver(decorateCards);
  function observeAdminSwitch(){
    const sw=$('rrbAdminThemeSwitch');
    if(sw)switchObserver.observe(sw,{attributes:true,attributeFilter:['aria-checked']});
    decorateCards();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',observeAdminSwitch);
  else observeAdminSwitch();
  document.addEventListener('click',function(e){
    if(e.target.closest('.rrb-notice-menu-trigger')&&!adminModeOn()){e.preventDefault();e.stopPropagation();closeMenu();}
  },true);
  document.addEventListener('visibilitychange',function(){if(document.hidden){closeMenu();closeModal();}});
})();
</script>
"""
html = html.replace("</body>", menu_script + "\n</body>", 1)
html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")
print("Installed Admin-only three-dot notification menu, visibility actions, role-aware Firestore reads, and preserved 30-minute expiry.")
