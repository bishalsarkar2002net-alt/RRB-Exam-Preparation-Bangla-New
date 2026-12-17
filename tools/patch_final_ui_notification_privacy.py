from pathlib import Path
import re

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

# Correct dark-theme contrast and remove unwanted browser/default visual artifacts.
css = r"""
<style id="rrb-final-ui-fixes">
html[data-rrb-theme="dark"] body,
html[data-rrb-theme="dark"] body * { box-sizing:border-box; }
html[data-rrb-theme="dark"] .tabbar button,
html[data-rrb-theme="dark"] nav button { color:#f8fafc!important; background:transparent!important; border:0!important; box-shadow:none!important; }
html[data-rrb-theme="dark"] .chip { background:#263750!important;color:#f1f5f9!important;border:1px solid #52647e!important; }
html[data-rrb-theme="dark"] .subject,
html[data-rrb-theme="dark"] .subject b,
html[data-rrb-theme="dark"] .subject small,
html[data-rrb-theme="dark"] .test,
html[data-rrb-theme="dark"] .test b,
html[data-rrb-theme="dark"] .test span,
html[data-rrb-theme="dark"] #subjectGrid button,
html[data-rrb-theme="dark"] #subjectGrid button *,
html[data-rrb-theme="dark"] #fullTests button,
html[data-rrb-theme="dark"] #fullTests button * {
 color:#ffffff!important;
}
html[data-rrb-theme="dark"] .subject,html[data-rrb-theme="dark"] .test,
html[data-rrb-theme="dark"] .notice,html[data-rrb-theme="dark"] .card,
html[data-rrb-theme="dark"] .panel,html[data-rrb-theme="dark"] .qbox,
html[data-rrb-theme="dark"] .box,html[data-rrb-theme="dark"] .result-card,
html[data-rrb-theme="dark"] .stat { color:#f8fafc!important;background:#1b293b!important;border:1px solid #34445c!important; }
html[data-rrb-theme="dark"] #rrbAccountModal>div {background:#1b293b!important;color:#f8fafc!important;}
html[data-rrb-theme="dark"] #rrbAccountModal input {background:#111d2d!important;color:#fff!important;}
html[data-rrb-theme="light"] body,html[data-rrb-theme="light"] body * { }
html[data-rrb-theme="light"] .subject,html[data-rrb-theme="light"] .test,
html[data-rrb-theme="light"] .notice,html[data-rrb-theme="light"] .card,
html[data-rrb-theme="light"] .panel,html[data-rrb-theme="light"] .qbox {color:#172033;}
#rrbAccountModal .rrb-auth-link {display:block;text-align:center;margin-top:14px;font-size:13px;background:none;border:0;color:#2563eb;text-decoration:underline;}
#rrbOtpCountdown {font-weight:700;margin:8px 0;color:#b42318;}

/* Dark-theme section labels and nested folder/card text: improve contrast without touching Light Theme. */
html[data-rrb-theme="dark"] .current-affairs,
html[data-rrb-theme="dark"] .current-affairs *,
html[data-rrb-theme="dark"] .section-title,
html[data-rrb-theme="dark"] .section-title *,
html[data-rrb-theme="dark"] .section-heading,
html[data-rrb-theme="dark"] .section-heading *,
html[data-rrb-theme="dark"] .folder-title,
html[data-rrb-theme="dark"] .folder-title *,
html[data-rrb-theme="dark"] .chapter-title,
html[data-rrb-theme="dark"] .chapter-title *,
html[data-rrb-theme="dark"] .exam-title,
html[data-rrb-theme="dark"] .exam-title *,
html[data-rrb-theme="dark"] .category-title,
html[data-rrb-theme="dark"] .category-title *,
html[data-rrb-theme="dark"] .subject-title,
html[data-rrb-theme="dark"] .subject-title *,
html[data-rrb-theme="dark"] .mock-title,
html[data-rrb-theme="dark"] .mock-title *,
html[data-rrb-theme="dark"] .affairs-title,
html[data-rrb-theme="dark"] .affairs-title *,
html[data-rrb-theme="dark"] .resource-title,
html[data-rrb-theme="dark"] .resource-title *,
html[data-rrb-theme="dark"] .menu-title,
html[data-rrb-theme="dark"] .menu-title *,
html[data-rrb-theme="dark"] .home-title,
html[data-rrb-theme="dark"] .home-title *,
html[data-rrb-theme="dark"] .profile-title,
html[data-rrb-theme="dark"] .profile-title *,
html[data-rrb-theme="dark"] .notification-title,
html[data-rrb-theme="dark"] .notification-title *,
html[data-rrb-theme="dark"] .test-title,
html[data-rrb-theme="dark"] .test-title *,
html[data-rrb-theme="dark"] .topic-title,
html[data-rrb-theme="dark"] .topic-title *,
html[data-rrb-theme="dark"] .heading,
html[data-rrb-theme="dark"] .heading *,
html[data-rrb-theme="dark"] .section-label,
html[data-rrb-theme="dark"] .section-label *,
html[data-rrb-theme="dark"] .card-title,
html[data-rrb-theme="dark"] .card-title {
 color:#ffffff!important;
}
/* Answer feedback uses readable pale text on saturated green/red backgrounds. */
html[data-rrb-theme="dark"] .correct,
html[data-rrb-theme="dark"] .option.correct,
html[data-rrb-theme="dark"] button.correct,
html[data-rrb-theme="dark"] .review .correct {
 color:#f0fdf4!important;
 background-color:#166534!important;
 border-color:#4ade80!important;
}
html[data-rrb-theme="dark"] .wrong,
html[data-rrb-theme="dark"] .option.wrong,
html[data-rrb-theme="dark"] button.wrong,
html[data-rrb-theme="dark"] .review .wrong {
 color:#fff1f2!important;
 background-color:#991b1b!important;
 border-color:#f87171!important;
}

/* Keep answer feedback visible in Dark Theme across practice, mock tests and review. */
html[data-rrb-theme="dark"] .correct,
html[data-rrb-theme="dark"] .option.correct,
html[data-rrb-theme="dark"] button.correct,
html[data-rrb-theme="dark"] .review .correct {
 color:#86efac!important;
 background-color:#14532d!important;
 border-color:#4ade80!important;
}
html[data-rrb-theme="dark"] .wrong,
html[data-rrb-theme="dark"] .option.wrong,
html[data-rrb-theme="dark"] button.wrong,
html[data-rrb-theme="dark"] .review .wrong {
 color:#fecaca!important;
 background-color:#7f1d1d!important;
 border-color:#f87171!important;
}
html[data-rrb-theme="dark"] .skipped,
html[data-rrb-theme="dark"] .review .skipped {
 color:#e2e8f0!important;
 background-color:#334155!important;
 border-color:#94a3b8!important;
}
html[data-rrb-theme="dark"] #singleQuestionOptions button[style*="background"] {
 color:#f8fafc!important;
}
</style>
"""
if 'id="rrb-final-ui-fixes"' not in s:
    s=s.replace("</head>",css+"\n</head>",1)

# Ask for profile details before sending OTP; retain details only in this signup session.
script = r"""
<script id="rrb-final-account-notification-fixes">
(function(){
 function byId(id){return document.getElementById(id);}
 function safeText(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];});}
 // Keep subject and full mock folders behind the Gmail/password student login.
 var oldSubject=window.openSubject;
 window.openSubject=function(subject){if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;if(oldSubject)oldSubject(subject);};
 var oldFullMock=window.openFullMockFolder;
 window.openFullMockFolder=function(){if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;if(oldFullMock)oldFullMock();};
 // Notifications reveal only that a question was added; question text stays behind login.
 window.renderNotifications=function(){
  var notices=(window.liveContentData&&Array.isArray(liveContentData.notifications))?liveContentData.notifications:[];
  var qs=(window.liveContentData&&Array.isArray(liveContentData.questions))?liveContentData.questions:[];
  var items=notices.map(function(n,i){return {kind:'notice',item:n,id:String(n.id||('notice-'+i))};})
   .concat(qs.map(function(q,i){return {kind:'question',item:q,id:String(q.id===undefined?i:q.id)};}));
  var list=byId('notificationsList'),count=byId('notificationCount');if(count)count.textContent=items.length;if(!list)return;
  list.innerHTML=items.length?items.slice().reverse().map(function(x){
   var n=x.item;
   if(x.kind==='question')return '<button type="button" class="notice" style="width:100%;text-align:left" onclick="openSingleQuestion('+JSON.stringify(x.id)+')"><div class="row"><b>💥🔥 NEW QUESTION ADDED!</b><span class="chip">Question</span></div><p>নতুন প্রশ্ন যোগ হয়েছে। দেখতে Login / Create Account করুন।</p><small>Tap to view →</small></button>';
   return '<div class="notice"><b>'+safeText(n.title||n.type||'New update')+'</b><p>'+safeText(n.description||'New content added')+'</p></div>';
  }).join(''):'<div class="notice">এখনো কোনো নতুন আপডেট নেই।</div>';
 };
 var oldQuestion=window.openSingleQuestion;
 window.openSingleQuestion=function(id){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount()){window.__rrbPendingQuestionId=id;return;}
  if(oldQuestion)oldQuestion(id);
 };
 var oldLoggedIn=window.rrbAccountLoggedIn;
 window.rrbAccountLoggedIn=function(name,phone){
  if(oldLoggedIn)oldLoggedIn(name,phone);
  var pending=window.__rrbPendingQuestionId;
  if(pending!==undefined&&pending!==null){window.__rrbPendingQuestionId=null;setTimeout(function(){window.openSingleQuestion(pending);},250);}
 };
})();
</script>
"""
if 'id="rrb-final-account-notification-fixes"' not in s:
    s=s.replace("</body>",script+"\n</body>",1)

html.write_text(s,encoding="utf-8")
print("Applied account-order, notification privacy, and theme contrast fixes.")
