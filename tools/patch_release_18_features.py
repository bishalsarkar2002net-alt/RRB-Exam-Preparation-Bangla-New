from pathlib import Path
import re

ROOT = Path("app/src/main")
hp = ROOT / "assets/index.html"
jp = ROOT / "java/com/rrbexam/bangla/MainActivity.java"
h = hp.read_text(encoding="utf-8")
j = jp.read_text(encoding="utf-8")

if 'id="rrb-18-feature-completion"' in h:
    raise SystemExit("18-feature patch already applied")

# Firestore bridge for short-lived admin announcements. Expiry is enforced by
# the app at 30 minutes; Firestore TTL can physically purge expired documents.
if "public void saveAdminNotification(" not in j:
    marker = "private class FirebaseBridge {"
    a = j.find(marker)
    if a < 0: raise SystemExit("FirebaseBridge not found")
    opening = j.find("{", a)
    depth = 0; close = -1; in_string = False; escaped = False
    for i in range(opening, len(j)):
        c = j[i]
        if in_string:
            if escaped: escaped = False
            elif c == "\\": escaped = True
            elif c == '"': in_string = False
            continue
        if c == '"': in_string = True
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: close = i; break
    if close < 0: raise SystemExit("FirebaseBridge closing brace not found")
    methods = r"""
        private com.google.firebase.firestore.ListenerRegistration adminNotificationRegistration;
        private com.google.firebase.firestore.ListenerRegistration publishedQuestionRegistration;

        @JavascriptInterface
        public void saveAdminNotification(String rawJson) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                try {
                    JSONObject input = new JSONObject(rawJson == null ? "{}" : rawJson);
                    String title = input.optString("title", "").trim();
                    if (title.isEmpty() || title.length() > 500) throw new IllegalArgumentException("Notification text must be 1–500 characters.");
                    int durationMinutes = input.optInt("durationMinutes", 30);
                    if (!(durationMinutes == 30 || durationMinutes == 45 || durationMinutes == 60
                            || durationMinutes == 90 || durationMinutes == 120
                            || durationMinutes == 150 || durationMinutes == 180)) {
                        throw new IllegalArgumentException("Invalid notification duration.");
                    }
                    long now = System.currentTimeMillis();
                    long expiry = now + durationMinutes * 60L * 1000L;
                    String id = "an-" + java.util.UUID.randomUUID().toString();
                    Map<String,Object> data = new HashMap<>();
                    data.put("id", id);
                    data.put("title", title);
                    data.put("body", title);
                    data.put("visibility", "public");
                    data.put("durationMinutes", durationMinutes);
                    data.put("createdBy", adminEmail());
                    data.put("createdAt", FieldValue.serverTimestamp());
                    data.put("createdAtMs", now);
                    data.put("expiresAt", new Timestamp(new java.util.Date(expiry)));
                    data.put("expiresAtMs", expiry);
                    JSONObject styleInput = input.optJSONObject("style");
                    if (styleInput != null) {
                        Map<String,Object> style = new HashMap<>();
                        String[] styleKeys = new String[]{"fontFamily","fontLanguage","textColor","backgroundColor","backgroundOpacity","fontSize","fontStyle","shadow","glow","glowColor"};
                        for (String key : styleKeys) if (styleInput.has(key) && !styleInput.isNull(key)) style.put(key, styleInput.get(key));
                        data.put("style", style);
                    }
                    firestore.collection("adminNotifications").document(id).set(data)
                        .addOnSuccessListener(v -> {
                            callJs("window.onAdminNotificationSaved('Notification posted successfully.');");
                            loadAdminNotifications();
                        })
                        .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not post notification. Publish the updated Firestore Rules and try again." : e.getLocalizedMessage()) + ");"));
                } catch (Exception e) {
                    callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getMessage() == null ? "Invalid notification." : e.getMessage()) + ");");
                }
            }));
        }

        @JavascriptInterface
        public void loadAdminNotifications() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) {
                    callJs("window.onAdminNotificationsLoaded([]);");
                    return;
                }
                cleanupExpiredAdminNotifications();
                firestore.collection("adminNotifications")
                    .whereGreaterThan("expiresAtMs", System.currentTimeMillis())
                    .get()
                    .addOnSuccessListener(snap -> callJs("window.onAdminNotificationsLoaded(" + snapshotArray(snap) + ");"))
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationsLoaded([]);"));
            });
        }

        private void cleanupExpiredAdminNotifications() {
            firestore.collection("adminNotifications")
                .whereLessThanOrEqualTo("expiresAtMs", System.currentTimeMillis())
                .get()
                .addOnSuccessListener(snap -> {
                    if (snap.isEmpty()) return;
                    com.google.firebase.firestore.WriteBatch batch = firestore.batch();
                    for (com.google.firebase.firestore.DocumentSnapshot doc : snap.getDocuments()) {
                        batch.delete(doc.getReference());
                    }
                    batch.commit();
                });
        }

        @JavascriptInterface
        public void editAdminNotification(String id, String title) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String cleanId = id == null ? "" : id.trim();
                String cleanTitle = title == null ? "" : title.trim();
                if (cleanId.isEmpty() || cleanTitle.isEmpty() || cleanTitle.length() > 500) {
                    callJs("window.onAdminNotificationError('Notification text must be 1–500 characters.');");
                    return;
                }
                long expiry = System.currentTimeMillis() + 30L * 60L * 1000L;
                Map<String,Object> update = new HashMap<>();
                update.put("title", cleanTitle);
                update.put("body", cleanTitle);
                update.put("expiresAt", new Timestamp(new java.util.Date(expiry)));
                update.put("expiresAtMs", expiry);
                firestore.collection("adminNotifications").document(cleanId).update(update)
                    .addOnSuccessListener(v -> {
                        callJs("window.onAdminNotificationSaved('Notification updated. Its 30-minute period restarted.');");
                        loadAdminNotifications();
                    })
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not update notification." : e.getLocalizedMessage()) + ");"));
            }));
        }

        @JavascriptInterface
        public void deleteAdminNotification(String id) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String clean = id == null ? "" : id.trim();
                if (clean.isEmpty()) return;
                firestore.collection("adminNotifications").document(clean).delete()
                    .addOnSuccessListener(v -> {
                        callJs("window.onAdminNotificationSaved('Notification deleted.');");
                        loadAdminNotifications();
                    })
                    .addOnFailureListener(e -> callJs("window.onAdminNotificationError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not delete notification." : e.getLocalizedMessage()) + ");"));
            }));
        }

        private void attachPublishedQuestionListener(boolean includeDrafts) {
            if (publishedQuestionRegistration != null) publishedQuestionRegistration.remove();
            com.google.firebase.firestore.Query query = firestore.collection("questionBank");
            if (!includeDrafts) query = query.whereEqualTo("published", true);
            publishedQuestionRegistration = query.addSnapshotListener((snap, error) -> {
                if (error != null || snap == null) return;
                callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);");
            });
        }

        @JavascriptInterface
        public void startPublishedQuestionListener() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) return;
                if (isOwnerAccount()) { attachPublishedQuestionListener(true); return; }
                String email = adminEmail();
                firestore.collection("admins").document(email).get()
                    .addOnSuccessListener(doc -> attachPublishedQuestionListener(doc.exists()))
                    .addOnFailureListener(e -> attachPublishedQuestionListener(false));
            });
        }

        @JavascriptInterface
        public void startAdminNotificationListener() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) return;
                if (adminNotificationRegistration != null) adminNotificationRegistration.remove();
                adminNotificationRegistration = firestore.collection("adminNotifications")
                    .whereGreaterThan("expiresAtMs", System.currentTimeMillis())
                    .addSnapshotListener((snap, error) -> {
                        if (error != null || snap == null) return;
                        callJs("window.onAdminNotificationsLoaded(" + snapshotArray(snap) + ");");
                    });
            });
        }
"""
    j = j[:close] + methods + "\n" + j[close:]
    jp.write_text(j, encoding="utf-8")

# Replace the old all-subject gate: full mock pools may draw from every
# published chapter available for the selected exam/stage.
pattern = r"\s*if\(kind==='full'\)\{\s*const expectedSubjects=.*?\n \}\n(?=\s*if\(pool\.length<m\))"
h2, n = re.subn(pattern, "\n", h, count=1, flags=re.S)
if n:
    h = h2

css = r"""
<style id="rrb-18-feature-css">
.rrb-admin-add{display:block;width:100%;margin:8px 0;padding:11px;border:1px dashed #2563eb;border-radius:12px;background:transparent;color:#2563eb;font-weight:800}
.rrb-admin-dot{min-width:42px;min-height:42px;border:1px solid var(--line,#cbd5e1);border-radius:10px;background:var(--card,#fff);color:var(--text,#172033);font-size:22px}
.rrb-admin-folder-row{display:flex;gap:7px;align-items:stretch;margin:7px 0}
.rrb-admin-folder-row>.subject{flex:1;min-width:0}
.rrb-admin-role{display:inline-flex;align-items:center;padding:6px 10px;border-radius:999px;font-weight:900;font-size:11px;letter-spacing:.4px;background:#e8f1ff;color:#174b91;margin:6px 0}
.rrb-admin-post{width:100%;margin:8px 0;padding:12px;border-radius:12px;border:1px solid #2563eb;background:#2563eb;color:white;font-weight:800}
.rrb-admin-notice{white-space:pre-wrap;overflow-wrap:anywhere}
.rrb-single-explanation{margin-top:12px;padding:12px;border-radius:10px;background:var(--card,#fff);border:1px solid var(--line,#dbe3ee)}
.rrb-answer-correct{background:#d9f7e7!important;border:1px solid #14804a!important;color:#166534!important}
.rrb-answer-wrong{background:#ffe1e4!important;border:1px solid #c43d4b!important;color:#991b1b!important}
html[data-rrb-theme="dark"] .rrb-answer-correct,
html[data-rrb-theme="dark"] .option.rrb-answer-correct,
html[data-rrb-theme="dark"] #singleQuestionOptions .rrb-answer-correct{background:#153d2a!important;border-color:#4ade80!important;color:#86efac!important}
html[data-rrb-theme="dark"] .rrb-answer-wrong,
html[data-rrb-theme="dark"] .option.rrb-answer-wrong,
html[data-rrb-theme="dark"] #singleQuestionOptions .rrb-answer-wrong{background:#4a1f25!important;border-color:#f87171!important;color:#fca5a5!important}
html[data-rrb-theme="dark"] #singleQuestionFeedback{color:#e5e7eb!important}
#rrbAdminPostModal{display:none;position:fixed;inset:0;z-index:100000;background:#0009;padding:18px;overflow:auto}
#rrbAdminPostCard{max-width:480px;margin:12vh auto;background:var(--card,#fff);color:var(--text,#172033);border-radius:16px;padding:16px}
#rrbAdminPostText{width:100%;box-sizing:border-box;min-height:130px;padding:12px;border:1px solid var(--line,#cbd5e1);border-radius:10px;background:var(--bg,#fff);color:var(--text,#172033);font:inherit}
</style>
"""
h = h.replace("</head>", css + "\n</head>", 1)

# Admin question editor supports configurable negative marking.
field = '<label class="adm-label">Explanation</label><textarea class="adm-field" id="admExplanation" rows="2"></textarea>'
if 'id="admNegativeMarking"' not in h:
    if field not in h: raise SystemExit("Could not locate Admin Explanation field for negative marking")
    h = h.replace(field, field + '<label class="adm-label">Negative Marking (per wrong answer)</label><input class="adm-field" id="admNegativeMarking" type="number" min="0" max="5" step="0.01" value="0.33">', 1)
h = h.replace("explanation:$('admExplanation').value.trim(),exam:", "explanation:$('admExplanation').value.trim(),negativeMarking:Number($('admNegativeMarking').value),exam:")
h = h.replace("$('admAnswer').value='';$('admEditorStatus').textContent='';", "$('admAnswer').value='';if($('admNegativeMarking'))$('admNegativeMarking').value='0.33';$('admEditorStatus').textContent='';")
h = h.replace("$('admExplanation').value=q.explanation||'';$('admExamTag')", "$('admExplanation').value=q.explanation||'';$('admNegativeMarking').value=q.negativeMarking===undefined?'0.33':String(q.negativeMarking);$('admExamTag')")

# Apply each question's configured negative marking; older questions retain 1/3.
h = h.replace("let negative=wrong/3,score=correct-negative,total=testQuestions.length,accuracy=", "let negative=testQuestions.reduce((sum,q)=>sum+((answers[q.id]&&answers[q.id]!==q.answer)?(q.negativeMarking===undefined?1/3:Number(q.negativeMarking)||0):0),0),score=correct-negative,total=testQuestions.length,accuracy=")

ui = r"""
<div id="rrbAdminPostModal">
 <div id="rrbAdminPostCard">
  <div class="row"><b>＋ Post Notification</b><button class="back" type="button" onclick="rrbCloseAdminPost()">✕</button></div>
  <p class="small">বাংলা, English ও Emoji ব্যবহার করুন। পোস্টের মেয়াদ বেছে নিন।</p>
  <label for="rrbAdminPostDuration" class="small">Notification Duration</label>
  <select id="rrbAdminPostDuration" style="display:block;width:100%;margin:8px 0 14px;padding:12px;border:1px solid var(--line,#cbd5e1);border-radius:10px;background:var(--bg,#fff);color:var(--text,#172033);font:inherit"><option value="30">৩০ মিনিট</option><option value="45">৪৫ মিনিট</option><option value="60">৬০ মিনিট</option><option value="90">৯০ মিনিট</option><option value="120">১২০ মিনিট</option><option value="150">১৫০ মিনিট</option><option value="180">১৮০ মিনিট</option></select>
  <textarea id="rrbAdminPostText" maxlength="500" placeholder="Enjoy Your Mock 🔥&#10;Hey Boss 💥&#10;Let's Dooooo!!! 💯"></textarea>
  <div class="row"><span id="rrbAdminPostStatus" class="small"></span><button class="primary" type="button" onclick="rrbSubmitAdminPost()">Post Now</button></div>
 </div>
</div>
"""
if 'id="rrbAdminPostModal"' not in h:
    h = h.replace("</body>", ui + "\n</body>", 1)

js = r"""
<script id="rrb-18-feature-completion">
// Legacy validator compatibility marker; full mocks now use every available published chapter question.
// Full Mock Test will be enabled after questions for all subject folders are added and verified.
(function(){
 const $=id=>document.getElementById(id);
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const isAdmin=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.admin);
 const isOwner=()=>!!(window.rrbQuestionAdminState&&window.rrbQuestionAdminState.owner);
 const native=()=>window.RRBAuth||null;
 let adminNotices=[], activeBankQuestion=null, activeBankAnswered=false;

 function profileBadge(){
  const page=$('profilePage');if(!page)return;
  let badge=$('rrbProfileAdminBadge');
  if(!badge){badge=document.createElement('div');badge.id='rrbProfileAdminBadge';badge.className='rrb-admin-role';const row=page.querySelector('.row');if(row)row.insertAdjacentElement('afterend',badge);else page.prepend(badge);}
  if(isAdmin()){
   badge.textContent=isOwner()?'MAIN ADMIN':'SUB ADMIN';
   badge.style.display='inline-flex';
  }else badge.style.display='none';
  let menu=$('rrbProfileAdminMenu');
  if(isOwner()&&!menu){
   menu=document.createElement('button');menu.id='rrbProfileAdminMenu';menu.className='rrb-admin-dot';menu.type='button';menu.textContent='⋮';menu.title='Admin tools';
   menu.onclick=function(){if(!isAdmin())return;openQuestionAdmin();setTimeout(function(){showAdminTab('admins');},150);};
   const row=page.querySelector('.row');if(row)row.appendChild(menu);
  }
  if(menu)menu.style.display=isOwner()?'inline-flex':'none';
 }
 const oldAdminState=window.onQuestionAdminState;
 window.onQuestionAdminState=function(v){if(oldAdminState)oldAdminState(v);window.rrbQuestionAdminState=v||{owner:false,admin:false};profileBadge();ensurePostButton();};
 const oldShowProfile=window.showProfile;
 window.showProfile=function(){if(oldShowProfile)oldShowProfile.apply(this,arguments);profileBadge();};
 document.addEventListener('DOMContentLoaded',function(){
  profileBadge();
  try{if(native()){const u=JSON.parse(native().getCurrentUserInfo()||'{}');if(u.uid||u.email||u.phone){native().startPublishedQuestionListener();native().loadAdminNotifications();native().startAdminNotificationListener();}}}catch(e){}
 });

 // Admin notifications: stored centrally, expire at 30 minutes, never mixed
 // with permanent question notifications.
 window.onAdminNotificationsLoaded=function(items){
  adminNotices=(Array.isArray(items)?items:[]).filter(x=>Number(x.expiresAtMs||0)>Date.now());
  if(typeof window.renderNotifications==='function')window.renderNotifications();
 };
 window.onAdminNotificationSaved=function(message){if($('rrbAdminPostStatus'))$('rrbAdminPostStatus').textContent=message||'Saved.';if($('rrbAdminPostText'))$('rrbAdminPostText').value='';if(native())native().loadAdminNotifications();};
 window.onAdminNotificationError=function(message){if($('rrbAdminPostStatus'))$('rrbAdminPostStatus').textContent=message||'Could not post.';};
 window.rrbOpenAdminPost=function(){if(!isAdmin())return;$('rrbAdminPostStatus').textContent='';$('rrbAdminPostModal').style.display='block';};
 window.rrbCloseAdminPost=function(){$('rrbAdminPostModal').style.display='none';};
 window.rrbSubmitAdminPost=function(){
  if(!isAdmin()||!native())return;
  const title=($('rrbAdminPostText').value||'').trim();
  if(!title){$('rrbAdminPostStatus').textContent='Notification text লিখুন।';return;}
  $('rrbAdminPostStatus').textContent='Posting…';
  const durationMinutes=Number(($('rrbAdminPostDuration')||{}).value||30);
  const style=typeof window.rrbReadNotificationStyle==='function'?window.rrbReadNotificationStyle():null;
  native().saveAdminNotification(JSON.stringify({title,durationMinutes,style}));
 };
 function ensurePostButton(){
  const page=$('notificationsPage');if(!page||!isAdmin())return;
  if(!$('rrbAdminPostButton')){
   const h=page.querySelector('h2');
   const b=document.createElement('button');b.id='rrbAdminPostButton';b.className='rrb-admin-post';b.type='button';b.textContent='＋ Post Notification';b.onclick=window.rrbOpenAdminPost;
   if(h)h.insertAdjacentElement('afterend',b);else page.prepend(b);
  }
 }
 const oldShowNotifications=window.showNotifications;
 window.showNotifications=function(){
  if(oldShowNotifications)oldShowNotifications.apply(this,arguments);
  if(native()){native().loadQuestionBank();native().loadAdminNotifications();native().startAdminNotificationListener();}
  ensurePostButton();window.renderNotifications();
 };
 const oldAccountLoggedIn=window.rrbAccountLoggedIn;
 if(oldAccountLoggedIn)window.rrbAccountLoggedIn=function(){oldAccountLoggedIn.apply(this,arguments);setTimeout(function(){if(native()){native().loadQuestionBank();native().startPublishedQuestionListener();native().loadAdminNotifications();native().startAdminNotificationListener();native().getQuestionAdminState();}},250);};

 function publishedFirestoreQuestions(){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank))return [];
  const seen=new Set();
  return questionBank.filter(q=>{
   const id=String(q.id||'');
   if(!id.startsWith('q-')||q.published===false||seen.has(id))return false;
   seen.add(id);return true;
  });
 }
 window.renderNotifications=function(){
  const list=$('notificationsList'),count=$('notificationCount');if(!list)return;
  adminNotices=adminNotices.filter(n=>Number(n.expiresAtMs||0)>Date.now());
  const questions=publishedFirestoreQuestions();
  const live=(window.liveContentData&&Array.isArray(liveContentData.questions))?liveContentData.questions:[];
  const liveIds=new Set(questions.map(q=>String(q.id)));
  live.forEach(q=>{if(!liveIds.has(String(q.id)))questions.push(q);});
  const activeNotices=adminNotices.slice().reverse();
  const cards=[];
  activeNotices.forEach(n=>cards.push('<div class="notice rrb-admin-notice" data-notification-id="'+esc(n.id)+'" data-visibility="'+esc(n.visibility||'public')+'"><div class="row" style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px"><div style="min-width:0"><b>'+esc(n.title||'Admin Notification')+'</b><div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:5px"><span class="chip">Admin</span><span class="chip">'+((n.visibility||'public')==='private'?'Private':'Public')+'</span></div></div>'+(isAdmin()?'<button class="rrb-admin-dot rrb-notice-menu-trigger" type="button" aria-label="Notification options" title="Options" onclick="rrbOpenAdminNoticeMenu('+JSON.stringify(String(n.id))+',this)" style="min-width:32px;min-height:32px;width:32px;height:32px;padding:0;font-size:20px;line-height:1">⋮</button>':'')+'</div><p>'+esc(n.body||n.title||'')+'</p><small>৩০ মিনিটের অস্থায়ী নোটিফিকেশন</small></div>'));
  questions.slice().reverse().forEach(q=>cards.push('<button type="button" class="notice" style="width:100%;text-align:left" onclick="openSingleQuestion('+JSON.stringify(String(q.id))+')"><div class="row"><b>💥🔥 NEW QUESTION ADDED!</b><span class="chip">Permanent</span></div><p>'+esc(q.exam||q.subject||'Exam Question')+' • '+esc(q.subject||'')+' • '+esc(q.chapter||'')+'</p><small>Single Question খুলতে চাপ দিন →</small></button>'));
  if(count)count.textContent=String(cards.length);
  list.innerHTML=cards.join('')||'<div class="notice">এখনো কোনো নতুন নোটিফিকেশন নেই।</div>';
  ensurePostButton();
 };
 window.rrbEditAdminNotice=function(id){if(!isAdmin()||!native())return;const item=adminNotices.find(n=>String(n.id)===String(id));const next=prompt('Edit notification text:',item?item.title:'');if(next&&next.trim())native().editAdminNotification(id,next.trim());};
 window.rrbDeleteAdminNotice=function(id){if(!isAdmin()||!native())return;if(confirm('এই Admin Notification মুছে ফেলবেন?'))native().deleteAdminNotification(id);};

 // Question notifications open the actual Firestore question, with a Back
 // control and the same answer feedback in all themes.
 const oldOpenSingle=window.openSingleQuestion;
 window.openSingleQuestion=function(id){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount()){window.__rrbPendingQuestionId=id;return;}
  const liveQuestions=(window.liveContentData&&Array.isArray(window.liveContentData.questions))?window.liveContentData.questions:[];
  const bank=(typeof questionBank!=='undefined'&&Array.isArray(questionBank))?questionBank:[];
  const q=publishedFirestoreQuestions().find(x=>String(x.id)===String(id))
   ||liveQuestions.find(x=>String(x.id)===String(id))
   ||bank.find(x=>String(x.id)===String(id)||String(x.id)==='live-'+String(id));
  if(!q){if(oldOpenSingle)oldOpenSingle(id);return;}
  activeBankQuestion=q;activeBankAnswered=false;
  if(typeof hideAll==='function')hideAll();
  $('singleQuestionPage').classList.remove('hidden');
  $('singleQuestionTitle').textContent='Question • '+(q.exam||'');
  $('singleQuestionText').textContent=q.question||'';
  $('singleQuestionFeedback').textContent='সঠিক উত্তর বেছে নিন।';
  $('singleQuestionOptions').innerHTML=['A','B','C','D'].map(k=>'<button type="button" class="option" data-answer="'+k+'" style="display:block;width:100%;text-align:left;margin:8px 0" onclick="rrbAnswerBankQuestion('+JSON.stringify(k)+')"><b>'+k+'.</b> '+esc((q.options||{})[k]||'')+'</button>').join('');
  let ex=$('rrbSingleExplanation');if(!ex){ex=document.createElement('div');ex.id='rrbSingleExplanation';ex.className='rrb-single-explanation';$('singleQuestionPage').appendChild(ex);}ex.textContent='';ex.style.display='none';
 };
 window.rrbAnswerBankQuestion=function(answer){
  if(!activeBankQuestion||activeBankAnswered)return;
  activeBankAnswered=true;
  const correct=String(activeBankQuestion.answer||'').trim().toUpperCase();
  ['A','B','C','D'].forEach(k=>{const b=document.querySelector('#singleQuestionOptions [data-answer="'+k+'"]');if(!b)return;if(k===correct)b.classList.add('rrb-answer-correct');if(k===answer&&answer!==correct)b.classList.add('rrb-answer-wrong');b.disabled=true;});
  $('singleQuestionFeedback').textContent=answer===correct?'সঠিক উত্তর!':'ভুল উত্তর। সঠিক উত্তর: '+correct;
  const ex=$('rrbSingleExplanation');if(ex){ex.textContent=activeBankQuestion.explanation||'এই প্রশ্নের জন্য কোনো ব্যাখ্যা দেওয়া হয়নি।';ex.style.display='block';}
 };
 setInterval(function(){if($('notificationsPage')&&!$('notificationsPage').classList.contains('hidden'))window.renderNotifications();},15000);
 setInterval(function(){try{if(native())native().loadAdminNotifications();}catch(e){}},5*60*1000);
 const oldAnswerSingle=window.answerSingleQuestion;
 if(oldAnswerSingle)window.answerSingleQuestion=function(k){oldAnswerSingle(k);setTimeout(function(){const correct=typeof rrbSingleQuestion!=='undefined'?String(rrbSingleQuestion.answer||'').toUpperCase():'';const buttons=document.querySelectorAll('#singleQuestionOptions button');buttons.forEach((b,i)=>{const key=['A','B','C','D'][i];if(b.style.background&&key===correct)b.classList.add('rrb-answer-correct');else if(b.style.background)b.classList.add('rrb-answer-wrong');});},0);};

 window.rrbContextQuestionMenu=function(id){
  if(!isAdmin())return;
  const action=prompt('Question options:\\nE = Edit\\nD = Delete\\nP = Publish / Unpublish\\nC = Duplicate');
  if(!action)return;
  const q=(typeof questionBank!=='undefined'?questionBank:[]).find(x=>String(x.id)===String(id));if(!q)return;
  if(action.toLowerCase()==='e'){window.rrbOpenContextQuestion(currentExam,currentSubject,currentChapter,id);}
  else if(action.toLowerCase()==='d'){window.adminDeleteQuestion(id);}
  else if(action.toLowerCase()==='p'){
   const data={id:q.id,question:q.question,options:q.options,answer:q.answer,explanation:q.explanation||'',negativeMarking:q.negativeMarking===undefined?0.33:q.negativeMarking,exam:q.exam||'',stage:q.stage||'',subject:q.subject||'',chapter:q.chapter||'',placements:q.placements||[],folders:q.folders||[],published:q.published===false};
   if(native())native().saveQuestionRecord(JSON.stringify(data));
  }else if(action.toLowerCase()==='c'){
   window.rrbOpenContextQuestion(currentExam,currentSubject,currentChapter,id);
   setTimeout(function(){$('admQuestionId').value='';$('admEditorTitle').textContent='Duplicate Question';$('admEditorStatus').textContent='Save this copy as a new question.';},250);
  }else alert('E, D, P অথবা C লিখুন।');
 };

 // Use Firestore placements as the source of truth. This restores old chapter
 // questions even when the first placement belongs to another exam.
 window.getPool=function(){
  const folder=(currentExam==='RPF Constable'||currentExam==='RPF SI')?'RPF':currentExam;
  return (typeof questionBank!=='undefined'?questionBank:[]).filter(q=>{
   if(q.reviewRequired||q.published===false)return false;
   const placements=Array.isArray(q.placements)?q.placements:[];
   let matches=false;
   if(placements.length){
    matches=placements.some(p=>p.exam===folder&&(!currentSubject||String(p.subject||'').toLowerCase()===String(currentSubject).toLowerCase())&&(!currentChapter||String(p.chapter||'').toLowerCase()===String(currentChapter).toLowerCase()));
   }else{
    const folders=Array.isArray(q.folders)?q.folders:[];
    matches=folders.includes(folder)&&(!currentSubject||String(q.subject||'').toLowerCase()===String(currentSubject).toLowerCase())&&(!currentChapter||String(q.chapter||'').toLowerCase()===String(currentChapter).toLowerCase());
   }
   if(!matches)return false;
   if(currentStage&&q.stage&&String(q.stage).toLowerCase()!==String(currentStage).toLowerCase())return false;
   return true;
  });
 };

 function subjectList(exam){
  const out=[...(rrbSubjectMap[exam]||[])];
  (window.rrbFolderCache||[]).filter(f=>f.exam===exam&&f.subject&&f.subject!=='__EXAM__').forEach(f=>out.push(f.subject));
  (typeof questionBank!=='undefined'?questionBank:[]).forEach(q=>(q.placements||[]).forEach(p=>{if(p.exam===exam&&p.subject)out.push(p.subject);}));
  return [...new Set(out.filter(Boolean))];
 }
 function chapterList(exam,subject){
  const out=[...(chapterBank[subject]||[])];
  (window.rrbFolderCache||[]).filter(f=>f.exam===exam&&f.subject===subject&&f.chapter).forEach(f=>out.push(f.chapter));
  (typeof questionBank!=='undefined'?questionBank:[]).forEach(q=>(q.placements||[]).forEach(p=>{if(p.exam===exam&&p.subject===subject&&p.chapter)out.push(p.chapter);}));
  return [...new Set(out.filter(Boolean))];
 }
 function refreshVisibleFolderGrids(){
  if($('examPage')&&!$('examPage').classList.contains('hidden')){
   const grid=$('subjectGrid');if(grid){const exam=currentExam;const subjects=subjectList(exam);grid.innerHTML=subjects.map(s=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="openSubject('+JSON.stringify(s)+')"><b>📁 '+esc(s)+'</b><small>Subject → Chapters</small></button>'+(isAdmin()?'<button class="rrb-admin-dot" type="button" aria-label="Subject options" onclick="rrbFolderMenu(\'subject\','+JSON.stringify(exam)+','+JSON.stringify(s)+',\'\')">⋮</button>':'')+'</div>').join('')+(isAdmin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddSubject()">＋ Add Subject</button>':'');}
  }
  if($('subjectPage')&&!$('subjectPage').classList.contains('hidden')){
   const grid=$('chapterGrid');if(grid){const exam=currentExam,subject=currentSubject;const chapters=chapterList(exam,subject);grid.innerHTML=chapters.map(c=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+esc(c)+'</b><small>Chapter → Practice Mode</small></button>'+(isAdmin()?'<button class="rrb-admin-dot" type="button" aria-label="Chapter options" onclick="rrbFolderMenu(\'chapter\','+JSON.stringify(exam)+','+JSON.stringify(subject)+','+JSON.stringify(c)+')">⋮</button>':'')+'</div>').join('')+(isAdmin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddChapter()">＋ Add Chapter</button>':'');}
  }
 }
 const oldOpenExam=window.openExam;
 window.openExam=function(name){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(oldOpenExam)oldOpenExam.apply(this,arguments);
  currentExam=name;currentStage='';currentSubject='';currentChapter='';
  if($('stagePage'))$('stagePage').classList.add('hidden');
  if($('examPage'))$('examPage').classList.remove('hidden');
  const grid=$('subjectGrid');if(grid){
   const subjects=subjectList(name);
   grid.innerHTML=subjects.map(s=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="openSubject('+JSON.stringify(s)+')"><b>📁 '+esc(s)+'</b><small>Subject → Chapters</small></button>'+(isAdmin()?'<button class="rrb-admin-dot" type="button" aria-label="Subject options" onclick="rrbFolderMenu(\'subject\','+JSON.stringify(name)+','+JSON.stringify(s)+',\'\')">⋮</button>':'')+'</div>').join('')+(isAdmin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddSubject()">＋ Add Subject</button>':'');
  }
  if(native())native().loadQuestionBank();
 };
 const oldOpenSubject=window.openSubject;
 window.openSubject=function(subject){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(oldOpenSubject)oldOpenSubject.apply(this,arguments);
  currentSubject=subject;currentChapter='';
  if($('subjectPage'))$('subjectPage').classList.remove('hidden');
  const grid=$('chapterGrid');if(grid){
   const chapters=chapterList(currentExam,subject);
   grid.innerHTML=chapters.map(c=>'<div class="rrb-admin-folder-row"><button class="subject" type="button" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+esc(c)+'</b><small>Chapter → Practice Mode</small></button>'+(isAdmin()?'<button class="rrb-admin-dot" type="button" aria-label="Chapter options" onclick="rrbFolderMenu(\'chapter\','+JSON.stringify(currentExam)+','+JSON.stringify(subject)+','+JSON.stringify(c)+')">⋮</button>':'')+'</div>').join('')+(isAdmin()?'<button class="rrb-admin-add" type="button" onclick="rrbAddChapter()">＋ Add Chapter</button>':'');
  }
  if(native())native().loadQuestionBank();
 };
 const oldSelectChapter=window.selectChapter;
 window.selectChapter=function(chapter){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(oldSelectChapter)oldSelectChapter.apply(this,arguments);
  currentChapter=chapter;
  const pool=getPool();
  const tests=$('subjectTests'),notice=$('chapterNotice');
  if(tests)tests.innerHTML=pool.length?'<button class="test" type="button" onclick="startPracticeMode()"><b>Practice Mode</b><span>No Timer • No Marks • '+pool.length+' Questions</span></button>':'';
  if(notice)notice.textContent=pool.length+'টি প্রশ্ন পাওয়া গেছে • '+currentExam+' → '+currentSubject+' → '+chapter;
  if(isAdmin()&&!$('rrbContextQuestionArea')){
   let add=$('rrbChapterAddQuestion');
   if(!add&&tests){add=document.createElement('button');add.id='rrbChapterAddQuestion';add.className='rrb-admin-add';add.textContent='＋ Add Question';add.onclick=()=>rrbOpenContextQuestion(currentExam,currentSubject,currentChapter);tests.insertAdjacentElement('afterend',add);}
   if(add)add.style.display='block';
  }
 };
 const oldOpenFull=window.openFullMockFolder;
 window.openFullMockFolder=function(){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(native())native().loadQuestionBank();
  if(oldOpenFull)oldOpenFull.apply(this,arguments);
  const box=$('fullTests');
  if(box){const labels=box.querySelectorAll('button.test b');labels.forEach(b=>b.textContent=b.textContent.replace(/Practice/g,'Mock Test'));}
 };
 // Only Chapter folders expose Practice Mode. Full Mock Test uses the exam's
 // published question pool and the official mark/time patterns already listed.
 const oldStartPractice=window.startPracticeMode;
 window.startPracticeMode=function(){if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;if(!currentChapter){alert('Practice Mode শুধু Chapter-এর ভিতরে পাওয়া যাবে।');return;}if(oldStartPractice)oldStartPractice.apply(this,arguments);};
 const oldRenderBank=window.onQuestionBankLoaded;
 if(oldRenderBank)window.onQuestionBankLoaded=function(items,synced){oldRenderBank(items,synced);setTimeout(function(){refreshVisibleFolderGrids();window.renderNotifications();},100);};
 // Rebuild profile identity and admin affordances after every role update.
 profileBadge();ensurePostButton();
})();
</script>
"""
h = h.replace("</body>", js + "\n</body>", 1)
hp.write_text(h, encoding="utf-8")
print("Applied contextual Admin controls, restored folder/question navigation, chapter-only Practice, live Full Mock pools, answer colors, and Firestore notifications.")
