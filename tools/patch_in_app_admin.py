from pathlib import Path
import re

HTML = Path("app/src/main/assets/index.html")
JAVA = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
html = HTML.read_text(encoding="utf-8")
java = JAVA.read_text(encoding="utf-8")
if "import android.webkit.CookieManager;" not in java:
    java = java.replace("import android.webkit.WebChromeClient;", "import android.webkit.WebChromeClient;" + chr(10) + "import android.webkit.CookieManager;", 1)
if "CookieManager.getInstance().setAcceptThirdPartyCookies(webView, true);" not in java:
    java = java.replace("WebSettings settings = webView.getSettings();", "CookieManager.getInstance().setAcceptThirdPartyCookies(webView, true);" + chr(10) + "        WebSettings settings = webView.getSettings();", 1)
java = java.replace("'profilePage'];", "'profilePage','adminPage'];")


# Add an in-app Admin destination. The hosted admin panel is rendered inside
# the app WebView; it never launches an external browser.
nav = re.search(r'<nav class="tabbar">.*?</nav>', html, re.S)
if not nav:
    raise SystemExit("Student bottom navigation not found")
nav_text = nav.group(0)
if 'id="rrbAdminTab"' not in nav_text:
    nav_text = nav_text.replace(
        "</nav>",
        '<button id="rrbAdminTab" style="display:none" onclick="showAdminPage()"><b>⚙</b>Admin</button></nav>'
    )
    html = html[:nav.start()] + nav_text + html[nav.end():]

if 'id="adminPage"' not in html:
    page = """
<section id="adminPage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button><span class="chip">Admin Control</span></div>
 <h2>Admin Control Panel</h2>
 <p class="small">অনুমোদিত Admin / Super Admin এখান থেকে প্রশ্ন ও ফোল্ডার পরিচালনা করতে পারবেন।</p>
 <iframe id="rrbAdminFrame" title="RRB Admin Control Panel" src="https://rrb-exam-preparation-bangla.web.app/" style="width:100%;height:calc(100vh - 210px);min-height:650px;border:1px solid var(--line);border-radius:12px;background:#fff" referrerpolicy="strict-origin-when-cross-origin"></iframe>
</section>
"""
    marker = '<nav class="tabbar">'
    if marker not in html:
        raise SystemExit("Could not locate navigation insertion point")
    html = html.replace(marker, page + marker, 1)

# Navigation is wrapped at runtime below so nested callbacks are not rewritten.

# Add app-side admin gating and Firestore-backed published question/folder sync.
app_script = r"""
<script id="rrb-in-app-admin-and-live-bank">
(function(){
 var adminAllowed=false;
 function mergePublishedBank(){
  if(typeof questionBank==='undefined'||!Array.isArray(questionBank))return;
  questionBank=questionBank.filter(function(q){return !String(q.id||'').startsWith('admin-');});
  (window.__rrbPublishedBank||[]).forEach(function(q){
   if(!q||!q.question||!q.options||q.answer===undefined)return;
   var item=Object.assign({},q,{id:'admin-'+String(q.id||''),source:'Online Question Bank'});
   questionBank.push(item);
  });
 }
 var previousApplyLive=window.applyLiveContent;
 if(typeof previousApplyLive==='function'){
  window.applyLiveContent=function(data){
   var result=previousApplyLive.apply(this,arguments);mergePublishedBank();
   if(typeof liveContentData!=='undefined'&&Array.isArray(window.__rrbPublishedBank)){
    var merged=(Array.isArray(liveContentData.questions)?liveContentData.questions:[]).concat(window.__rrbPublishedBank),seen={};
    liveContentData.questions=merged.filter(function(q){var id=String(q.id||'');if(seen[id])return false;seen[id]=true;return true;});
    if(typeof renderNotifications==='function')renderNotifications();
   }
   return result;
  };
 }
 function byId(id){return document.getElementById(id);}
 var originalHideAll=window.hideAll;window.hideAll=function(){if(typeof originalHideAll==='function')originalHideAll();if(byId('adminPage'))byId('adminPage').classList.add('hidden');};
 function safeText(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];});}
 function setAdminTab(show){var b=byId('rrbAdminTab');if(b)b.style.display=show?'':'none';}
 window.rrbAdminAccess=function(allowed){
  adminAllowed=!!allowed;setAdminTab(adminAllowed);
  if(!adminAllowed&&byId('adminPage'))byId('adminPage').classList.add('hidden');
 };
 window.showAdminPage=function(){
  if(!adminAllowed){alert('এই পেজটি শুধুমাত্র অনুমোদিত Admin-দের জন্য।');return;}
  if(typeof hideAll==='function')hideAll();
  if(byId('adminPage'))byId('adminPage').classList.remove('hidden');
 };
 window.rrbRemoteDataReceived=function(data){
  if(!data||!Array.isArray(data.questions)||!Array.isArray(data.folders))return;
  window.rrbRemoteFolders=data.folders.map(function(f){return Object.assign({},f,{type:f.type||(f.chapter?'chapter':'subject')});});window.__rrbPublishedBank=data.questions;
  if(!window.__rrbStaticFolderMaps){
   window.__rrbStaticFolderMaps={
    exams:typeof exams!=='undefined'?exams.map(function(x){return x.slice();}):[],
    subjects:typeof rrbSubjectMap!=='undefined'?JSON.parse(JSON.stringify(rrbSubjectMap)):{},
    chapters:typeof chapterBank!=='undefined'?JSON.parse(JSON.stringify(chapterBank)):{}
   };
  }
  if(typeof exams!=='undefined'){exams.splice(0,exams.length);window.__rrbStaticFolderMaps.exams.forEach(function(x){exams.push(x.slice());});}
  if(typeof rrbSubjectMap!=='undefined'){Object.keys(rrbSubjectMap).forEach(function(k){delete rrbSubjectMap[k];});Object.assign(rrbSubjectMap,JSON.parse(JSON.stringify(window.__rrbStaticFolderMaps.subjects)));}
  if(typeof chapterBank!=='undefined'){Object.keys(chapterBank).forEach(function(k){delete chapterBank[k];});Object.assign(chapterBank,JSON.parse(JSON.stringify(window.__rrbStaticFolderMaps.chapters)));}
  try{
   mergePublishedBank();
   var prior=(typeof liveContentData!=='undefined'&&liveContentData)||{version:1,currentAffairs:[],notifications:[]};
   if(typeof liveContentData!=='undefined')liveContentData={version:prior.version||1,updatedAt:new Date().toISOString(),questions:data.questions,currentAffairs:Array.isArray(prior.currentAffairs)?prior.currentAffairs:[],notifications:Array.isArray(prior.notifications)?prior.notifications:[]};
   var examsArray=(typeof exams!=='undefined'?exams:null);
   data.folders.forEach(function(f){
    if(!f||!f.exam)return;
    if(f.type==='exam'&&Array.isArray(examsArray)&&!examsArray.some(function(x){return x[0]===f.exam;}))examsArray.push([f.exam,'📁']);
    if(f.type==='subject'||f.type==='fullMock'){
     if(f.type==='subject'&&typeof rrbSubjectMap!=='undefined'){
      rrbSubjectMap[f.exam]=rrbSubjectMap[f.exam]||[];
      if(!rrbSubjectMap[f.exam].includes(f.subject))rrbSubjectMap[f.exam].push(f.subject);
     }
     if(typeof chapterBank!=='undefined'&&!Array.isArray(chapterBank[f.subject]))chapterBank[f.subject]=[];
    }
    if(f.type==='chapter'){
     if(typeof chapterBank!=='undefined'){
      chapterBank[f.subject]=chapterBank[f.subject]||[];
      if(f.chapter&&!chapterBank[f.subject].includes(f.chapter))chapterBank[f.subject].push(f.chapter);
     }
    }
   });
   if(!window.__rrbRemoteSubjectWrapper&&typeof window.openSubject==='function'){
    window.__rrbRemoteSubjectWrapper=true;
    window.__rrbStaticChapters=window.__rrbStaticFolderMaps?window.__rrbStaticFolderMaps.chapters:{};
    var previousOpenSubject=window.openSubject;
    window.openSubject=function(subject){
     previousOpenSubject(subject);
     var box=byId('chapterGrid');if(!box)return;
     var base=window.__rrbStaticChapters[subject]||[];
     var remote=(window.rrbRemoteFolders||[]).filter(function(f){return f.type==='chapter'&&f.exam===currentExam&&f.subject===subject&&f.chapter;}).map(function(f){return f.chapter;});
     var chapters=Array.from(new Set(base.concat(remote)));
     box.innerHTML='';
     chapters.forEach(function(ch,index){
      var b=document.createElement('button');b.className='subject';
      b.innerHTML='<b>📁 '+safeText(ch)+'</b><small>Chapter '+(index+1)+' → Mock Tests</small>';
      b.addEventListener('click',function(){selectChapter(ch);});box.appendChild(b);
     });
    };
   }
   if(typeof renderExams==='function')renderExams();
   if(typeof renderNotifications==='function')renderNotifications();
   var previousOpenExam=window.openExam;
   if(previousOpenExam&&!window.__rrbRemoteExamWrapper){
    window.__rrbRemoteExamWrapper=true;
    window.openExam=function(name){
     previousOpenExam(name);
     var box=byId('fullTests');if(!box)return;
     (window.rrbRemoteFolders||[]).filter(function(f){return f.exam===name&&f.type==='fullMock';}).forEach(function(f){
      var b=document.createElement('button');b.className='subject';b.innerHTML='<b>📝 '+safeText(f.subject)+'</b><small>Full Mock Test folder → Chapters</small>';
      b.addEventListener('click',function(){if(typeof openSubject==='function'){openSubject(f.subject);var title=byId('subjectTitle');if(title)title.textContent=name+' • Full Mock Test • '+f.subject;}});
      box.appendChild(b);
     });
    };
   }
  }catch(e){console.warn('Remote question bank merge failed',e);}
 };
 window.rrbRemoteDataError=function(message){console.warn('Online question sync:',message||'failed');};
 function syncRemoteData(){
  try{if(window.RRBAuth&&typeof RRBAuth.syncPublishedData==='function')RRBAuth.syncPublishedData();}catch(e){console.warn(e);}
 }
 function checkAdmin(){
  try{if(window.RRBAuth&&typeof RRBAuth.checkAdminAccess==='function')RRBAuth.checkAdminAccess();}catch(e){setAdminTab(false);}
 }
 var oldLogin=window.rrbAccountLoggedIn;
 window.rrbAccountLoggedIn=function(name,phone){
  if(typeof oldLogin==='function')oldLogin.apply(this,arguments);
  checkAdmin();syncRemoteData();
 };
 var oldLogout=window.rrbLoggedOut;
 window.rrbLoggedOut=function(){
  adminAllowed=false;setAdminTab(false);
  try{if(window.RRBAuth&&typeof RRBAuth.stopPublishedDataSync==='function')RRBAuth.stopPublishedDataSync();}catch(e){}
  window.__rrbPublishedBank=[];window.rrbRemoteFolders=[];
  if(typeof oldLogout==='function')oldLogout.apply(this,arguments);
 };
 document.addEventListener('DOMContentLoaded',function(){
  setAdminTab(false);
  try{var u=JSON.parse(RRBAuth.getCurrentUserInfo()||'{}');if(u.uid){checkAdmin();syncRemoteData();}}catch(e){}
 });
 document.addEventListener('visibilitychange',function(){if(!document.hidden)syncRemoteData();});
})();
</script>
"""
if 'id="rrb-in-app-admin-and-live-bank"' not in html:
    html = html.replace("</body>", app_script + "\n</body>", 1)

# The bridge checks the signed-in student's saved Gmail against the owner
# address or the approved-admin list. The admin website still re-authenticates
# and enforces verified email + Firestore rules before permitting any changes.
if "public void checkAdminAccess()" not in java:
    if "import com.google.firebase.firestore.FirebaseFirestore;" not in java:
        raise SystemExit("Firestore SDK bridge is missing; account-flow patch must run first")
    if "import com.google.firebase.firestore.ListenerRegistration;" not in java:
        java = java.replace("import com.google.firebase.firestore.FirebaseFirestore;", "import com.google.firebase.firestore.FirebaseFirestore;" + chr(10) + "import com.google.firebase.firestore.ListenerRegistration;", 1)
    if "private ListenerRegistration questionBankListener;" not in java:
        java = java.replace("private FirebaseFirestore firestore;", "private FirebaseFirestore firestore;" + chr(10) + "    private ListenerRegistration questionBankListener;" + chr(10) + "    private ListenerRegistration questionFoldersListener;" + chr(10) + '    private String cachedRemoteQuestions = "[]";' + chr(10) + '    private String cachedRemoteFolders = "[]";', 1)
    if "import org.json.JSONArray;" not in java:
        java = java.replace("import org.json.JSONObject;", "import org.json.JSONObject;" + chr(10) + "import org.json.JSONArray;", 1)
    if "import java.security.MessageDigest;" not in java:
        java = java.replace("import org.json.JSONObject;", "import org.json.JSONObject;" + chr(10) + "import java.security.MessageDigest;" + chr(10) + "import java.nio.charset.StandardCharsets;", 1)
    if "import java.util.HashMap;" not in java:
        java = java.replace("import org.json.JSONObject;", "import org.json.JSONObject;" + chr(10) + "import java.util.HashMap;" + chr(10) + "import java.util.Map;", 1)
    start = java.find("private class FirebaseBridge")
    brace = java.find("{", start)
    if start < 0 or brace < 0:
        raise SystemExit("FirebaseBridge class not found")
    depth = 0
    quote = None
    escaped = False
    close = -1
    for i in range(brace, len(java)):
        ch = java[i]
        if quote:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == quote: quote = None
            continue
        if ch in ("'", '"'): quote = ch
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                close = i
                break
    if close < 0:
        raise SystemExit("Could not match FirebaseBridge class end")
    methods = r"""
        @JavascriptInterface
        public void checkAdminAccess() {
            runOnUiThread(() -> {
                FirebaseUser user = firebaseAuth.getCurrentUser();
                if (user == null) { callJs("window.rrbAdminAccess(false);"); return; }
                firestore.collection("students").document(user.getUid()).get()
                    .addOnSuccessListener(profile -> {
                        String email = profile.getString("gmail");
                        if (email == null || email.trim().isEmpty()) {
                            callJs("window.rrbAdminAccess(false);"); return;
                        }
                        email = email.trim().toLowerCase();
                        if ("bishalsarkar2002.net@gmail.com".equals(email)) {
                            callJs("window.rrbAdminAccess(true);"); return;
                        }
                        try {
                            byte[] digest = MessageDigest.getInstance("SHA-256").digest(email.getBytes(StandardCharsets.UTF_8));
                            StringBuilder hex = new StringBuilder();
                            for (byte value : digest) hex.append(String.format("%02x", value));
                            String markerId = "admin-access-" + hex.toString();
                            firestore.collection("questionFolders").document(markerId).get()
                                .addOnSuccessListener(marker -> callJs("window.rrbAdminAccess(" +
                                    (marker.exists() && "adminAccess".equals(marker.getString("type")) &&
                                     "question_admin".equals(marker.getString("role"))) + ");"))
                                .addOnFailureListener(e -> callJs("window.rrbAdminAccess(false);"));
                        } catch (Exception e) { callJs("window.rrbAdminAccess(false);"); }
                    })
                    .addOnFailureListener(e -> callJs("window.rrbAdminAccess(false);"));
            });
        }

        private void emitRemoteData() {
            callJs("window.rrbRemoteDataReceived({questions:" + cachedRemoteQuestions + ",folders:" + cachedRemoteFolders + "});");
        }

        private void stopRemoteDataListeners() {
            if (questionBankListener != null) { questionBankListener.remove(); questionBankListener = null; }
            if (questionFoldersListener != null) { questionFoldersListener.remove(); questionFoldersListener = null; }
            cachedRemoteQuestions = "[]";
            cachedRemoteFolders = "[]";
            emitRemoteData();
        }

        @JavascriptInterface
        public void stopPublishedDataSync() {
            runOnUiThread(() -> stopRemoteDataListeners());
        }

        @JavascriptInterface
        public void syncPublishedData() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) {
                    stopRemoteDataListeners();
                    callJs("window.rrbRemoteDataError('Student login required');");
                    return;
                }
                if (questionBankListener == null) {
                    questionBankListener = firestore.collection("questionBank")
                        .whereEqualTo("published", true)
                        .addSnapshotListener((questionSnap, error) -> {
                            if (error != null) {
                                callJs("window.rrbRemoteDataError(" + JSONObject.quote(error.getLocalizedMessage() == null ? "Question live sync failed" : error.getLocalizedMessage()) + ");");
                                return;
                            }
                            if (questionSnap == null) return;
                            JSONArray questions = new JSONArray();
                            for (com.google.firebase.firestore.DocumentSnapshot d : questionSnap.getDocuments()) {
                                Map<String,Object> item = new HashMap<>(d.getData() == null ? new HashMap<>() : d.getData());
                                item.remove("createdAt"); item.remove("updatedAt");
                                if (!item.containsKey("id")) item.put("id", d.getId());
                                questions.put(new JSONObject(item));
                            }
                            cachedRemoteQuestions = questions.toString();
                            emitRemoteData();
                        });
                }
                if (questionFoldersListener == null) {
                    questionFoldersListener = firestore.collection("questionFolders")
                        .addSnapshotListener((folderSnap, error) -> {
                            if (error != null) {
                                callJs("window.rrbRemoteDataError(" + JSONObject.quote(error.getLocalizedMessage() == null ? "Folder live sync failed" : error.getLocalizedMessage()) + ");");
                                return;
                            }
                            if (folderSnap == null) return;
                            JSONArray folders = new JSONArray();
                            for (com.google.firebase.firestore.DocumentSnapshot d : folderSnap.getDocuments()) {
                                Map<String,Object> item = new HashMap<>(d.getData() == null ? new HashMap<>() : d.getData());
                                item.remove("createdAt"); item.remove("updatedAt");
                                if (!item.containsKey("id")) item.put("id", d.getId());
                                folders.put(new JSONObject(item));
                            }
                            cachedRemoteFolders = folders.toString();
                            emitRemoteData();
                        });
                }
            });
        }
"""
    java = java[:close] + methods + java[close:]

JAVA.write_text(java, encoding="utf-8")
HTML.write_text(html, encoding="utf-8")
print("Integrated an Admin-only in-app page and Firebase sync for published questions and folder metadata.")
