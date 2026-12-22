from pathlib import Path
import re

ROOT = Path("app/src/main")
html_path = ROOT / "assets" / "index.html"
java_path = ROOT / "java/com/rrbexam/bangla/MainActivity.java"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

OWNER = "bishalsarkar2002.net@gmail.com"

# Native Firestore bridge: authorization is enforced again by firestore.rules.
imports = [
    "import com.google.firebase.firestore.FirebaseFirestore;",
    "import com.google.firebase.firestore.FieldValue;",
    "import com.google.firebase.firestore.SetOptions;",
    "import com.google.firebase.Timestamp;",
    "import org.json.JSONArray;",
    "import java.util.ArrayList;",
    "import java.util.HashMap;",
    "import java.util.Map;",
    "import java.util.List;",
    "import java.util.Iterator;"
]
for item in imports:
    if item not in java:
        java = java.replace("import org.json.JSONObject;", "import org.json.JSONObject;\n" + item, 1)

native_methods = r"""
        private String adminEmail() {
            FirebaseUser u = firebaseAuth.getCurrentUser();
            return u == null || u.getEmail() == null ? "" : u.getEmail().trim().toLowerCase();
        }
        private boolean isOwnerAccount() {
            FirebaseUser u = firebaseAuth.getCurrentUser();
            return u != null && u.isEmailVerified() && "bishalsarkar2002.net@gmail.com".equals(adminEmail());
        }
        private void adminDenied() {
            callJs("window.onQuestionAdminError('Permission denied. Only the owner or an approved question admin can do this.');");
        }
        private void withQuestionAdmin(Runnable action) {
            FirebaseUser u = firebaseAuth.getCurrentUser();
            String email = adminEmail();
            if (u == null || email.isEmpty()) { adminDenied(); return; }
            if (isOwnerAccount()) { action.run(); return; }
            firestore.collection("admins").document(email).get()
                .addOnSuccessListener(doc -> { if (doc.exists() && "question_admin".equals(doc.getString("role"))) action.run(); else adminDenied(); })
                .addOnFailureListener(e -> adminDenied());
        }
        private Object jsonToValue(Object value) throws Exception {
            if (value instanceof JSONObject) return jsonObjectToMap((JSONObject)value);
            if (value instanceof JSONArray) {
                List<Object> list = new ArrayList<>();
                JSONArray arr = (JSONArray)value;
                for (int i=0;i<arr.length();i++) list.add(jsonToValue(arr.get(i)));
                return list;
            }
            return value == JSONObject.NULL ? null : value;
        }
        private Map<String,Object> jsonObjectToMap(JSONObject obj) throws Exception {
            Map<String,Object> out = new HashMap<>();
            Iterator<String> keys = obj.keys();
            while (keys.hasNext()) {
                String key = keys.next();
                out.put(key, jsonToValue(obj.get(key)));
            }
            return out;
        }
        private String snapshotArray(com.google.firebase.firestore.QuerySnapshot snap) {
            JSONArray arr = new JSONArray();
            for (com.google.firebase.firestore.DocumentSnapshot doc : snap.getDocuments()) {
                try {
                    Map<String,Object> data = doc.getData();
                    if (data == null) data = new HashMap<>();
                    data.put("id", doc.getId());
                    for (String key : new ArrayList<>(data.keySet())) {
                        Object value = data.get(key);
                        if (value instanceof Timestamp) data.put(key, value.toString());
                    }
                    arr.put(new JSONObject(data));
                } catch (Exception ignored) { }
            }
            return arr.toString();
        }

        @JavascriptInterface
        public void getQuestionAdminState() {
            runOnUiThread(() -> {
                FirebaseUser u = firebaseAuth.getCurrentUser();
                String email = adminEmail();
                if (u == null || email.isEmpty()) {
                    callJs("window.onQuestionAdminState({owner:false,admin:false,verified:false,email:''});");
                    return;
                }
                if (!u.isEmailVerified()) {
                    if ("bishalsarkar2002.net@gmail.com".equals(email)) {
                        callJs("window.onQuestionAdminState({owner:false,admin:false,invited:false,verified:false,email:" + JSONObject.quote(email) + "});");
                    } else {
                        firestore.collection("admins").document(email).get()
                            .addOnSuccessListener(doc -> callJs("window.onQuestionAdminState({owner:false,admin:false,invited:" + "question_admin".equals(doc.getString("role")) + ",verified:false,email:" + JSONObject.quote(email) + "});"))
                            .addOnFailureListener(e -> callJs("window.onQuestionAdminState({owner:false,admin:false,invited:false,verified:false,email:" + JSONObject.quote(email) + "});"));
                    }
                    return;
                }
                if (isOwnerAccount()) {
                    callJs("window.onQuestionAdminState({owner:true,admin:true,verified:true,email:" + JSONObject.quote(email) + "});");
                    return;
                }
                firestore.collection("admins").document(email).get()
                    .addOnSuccessListener(doc -> callJs("window.onQuestionAdminState({owner:false,admin:" + "question_admin".equals(doc.getString("role")) + ",verified:true,email:" + JSONObject.quote(email) + "});"))
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminState({owner:false,admin:false,email:" + JSONObject.quote(email) + "});"));
            });
        }

        @JavascriptInterface
        public void sendQuestionAdminVerification() {
            runOnUiThread(() -> {
                FirebaseUser u = firebaseAuth.getCurrentUser();
                if (u == null) { adminDenied(); return; }
                u.sendEmailVerification()
                    .addOnSuccessListener(v -> callJs("window.onQuestionAdminVerificationSent('Verification email sent. Open the link in your Gmail, then return and tap Check Verification.');"))
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not send verification email." : e.getLocalizedMessage()) + ");"));
            });
        }

        @JavascriptInterface
        public void refreshQuestionAdminVerification() {
            runOnUiThread(() -> {
                FirebaseUser u = firebaseAuth.getCurrentUser();
                if (u == null) { getQuestionAdminState(); return; }
                u.reload().addOnCompleteListener(task -> getQuestionAdminState());
            });
        }

        @JavascriptInterface
        public void listQuestionAdmins() {
            runOnUiThread(() -> {
                if (!isOwnerAccount()) { adminDenied(); return; }
                firestore.collection("admins").get()
                    .addOnSuccessListener(snap -> callJs("window.onQuestionAdminsLoaded(" + snapshotArray(snap) + ");"))
                    .addOnFailureListener(e -> adminDenied());
            });
        }

        @JavascriptInterface
        public void addQuestionAdmin(String rawEmail) {
            runOnUiThread(() -> {
                if (!isOwnerAccount()) { adminDenied(); return; }
                String email = rawEmail == null ? "" : rawEmail.trim().toLowerCase();
                if (!email.matches("^[a-z0-9._%+-]+@gmail\\.com$") || email.equals("bishalsarkar2002.net@gmail.com")) {
                    callJs("window.onQuestionAdminError('Enter another valid Gmail address.');"); return;
                }
                Map<String,Object> role = new HashMap<>();
                role.put("email", email); role.put("role", "question_admin");
                role.put("createdBy", adminEmail()); role.put("createdAt", FieldValue.serverTimestamp());
                firestore.collection("admins").document(email).set(role)
                    .addOnSuccessListener(v -> { callJs("window.onQuestionAdminSaved('Admin added successfully.');"); listQuestionAdmins(); })
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not add admin." : e.getLocalizedMessage()) + ");"));
            });
        }

        @JavascriptInterface
        public void removeQuestionAdmin(String rawEmail) {
            runOnUiThread(() -> {
                if (!isOwnerAccount()) { adminDenied(); return; }
                String email = rawEmail == null ? "" : rawEmail.trim().toLowerCase();
                if (email.isEmpty() || email.equals("bishalsarkar2002.net@gmail.com")) { adminDenied(); return; }
                firestore.collection("admins").document(email).delete()
                    .addOnSuccessListener(v -> { callJs("window.onQuestionAdminSaved('Admin permission removed.');"); listQuestionAdmins(); })
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not remove admin." : e.getLocalizedMessage()) + ");"));
            });
        }

        @JavascriptInterface
        public void loadQuestionBank() {
            runOnUiThread(() -> {
                FirebaseUser u = firebaseAuth.getCurrentUser();
                if (u == null) { callJs("window.onQuestionBankLoaded([],false);"); return; }
                String email = adminEmail();
                if (isOwnerAccount()) {
                    firestore.collection("questionBank").get()
                        .addOnSuccessListener(snap -> callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);"))
                        .addOnFailureListener(e -> callJs("window.onQuestionBankLoaded([],false);"));
                    return;
                }
                firestore.collection("admins").document(email).get().addOnSuccessListener(role -> {
                    com.google.firebase.firestore.Query query = firestore.collection("questionBank");
                    if (!role.exists()) query = query.whereEqualTo("published", true);
                    query.get().addOnSuccessListener(snap -> callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);"))
                        .addOnFailureListener(e -> callJs("window.onQuestionBankLoaded([],false);"));
                }).addOnFailureListener(e -> {
                    firestore.collection("questionBank").whereEqualTo("published", true).get()
                        .addOnSuccessListener(snap -> callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);"))
                        .addOnFailureListener(err -> callJs("window.onQuestionBankLoaded([],false);"));
                });
            });
        }

        @JavascriptInterface
        public void loadQuestionFolders() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) { callJs("window.onQuestionFoldersLoaded([]);"); return; }
                firestore.collection("questionFolders").get()
                    .addOnSuccessListener(snap -> callJs("window.onQuestionFoldersLoaded(" + snapshotArray(snap) + ");"))
                    .addOnFailureListener(e -> callJs("window.onQuestionFoldersLoaded([]);"));
            });
        }

        @JavascriptInterface
        public void saveQuestionFolder(String rawJson) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                try {
                    JSONObject obj = new JSONObject(rawJson == null ? "{}" : rawJson);
                    String exam = obj.optString("exam", "").trim();
                    String subject = obj.optString("subject", "").trim();
                    String chapter = obj.optString("chapter", "").trim();
                    if (exam.isEmpty() || subject.isEmpty()) throw new IllegalArgumentException("Exam and subject are required.");
                    String id = obj.optString("id", "").trim();
                    if (id.isEmpty()) id = (exam + "|" + subject + "|" + chapter).replace("/", "_");
                    Map<String,Object> data = jsonObjectToMap(obj);
                    data.put("id", id); data.put("updatedBy", adminEmail()); data.put("updatedAt", FieldValue.serverTimestamp());
                    firestore.collection("questionFolders").document(id).set(data, SetOptions.merge())
                        .addOnSuccessListener(v -> { callJs("window.onQuestionFolderSaved('Folder saved.');"); loadQuestionFolders(); })
                        .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not save folder." : e.getLocalizedMessage()) + ");"));
                } catch (Exception e) {
                    callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getMessage() == null ? "Invalid folder data." : e.getMessage()) + ");");
                }
            }));
        }

        @JavascriptInterface
        public void deleteQuestionFolder(String id) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String clean = id == null ? "" : id.trim();
                if (clean.isEmpty()) { adminDenied(); return; }
                firestore.collection("questionFolders").document(clean).delete()
                    .addOnSuccessListener(v -> { callJs("window.onQuestionFolderSaved('Folder deleted.');"); loadQuestionFolders(); })
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not delete folder." : e.getLocalizedMessage()) + ");"));
            }));
        }

        @JavascriptInterface
        public void saveQuestionRecord(String rawJson) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                try {
                    JSONObject obj = new JSONObject(rawJson == null ? "{}" : rawJson);
                    String question = obj.optString("question", "").trim();
                    JSONObject opts = obj.optJSONObject("options");
                    String answer = obj.optString("answer", "");
                    JSONArray placements = obj.optJSONArray("placements");
                    if (question.isEmpty() || opts == null || placements == null || placements.length() == 0 || !answer.matches("[ABCD]")) {
                        throw new IllegalArgumentException("Question, four options, correct answer and at least one Exam/Subject/Chapter placement are required.");
                    }
                    for (String k : new String[]{"A","B","C","D"}) if (opts.optString(k, "").trim().isEmpty()) throw new IllegalArgumentException("All four options are required.");
                    String id = obj.optString("id", "").trim();
                    boolean isNew = id.isEmpty();
                    if (isNew) id = "q-" + java.util.UUID.randomUUID().toString();
                    obj.put("id", id);
                    JSONArray folders = new JSONArray();
                    java.util.HashSet<String> seen = new java.util.HashSet<>();
                    for (int i=0;i<placements.length();i++) {
                        JSONObject p = placements.optJSONObject(i);
                        if (p != null) {
                            String ex = p.optString("exam", "");
                            if (!ex.isEmpty() && seen.add(ex)) folders.put(ex);
                        }
                    }
                    obj.put("folders", folders);
                    obj.put("published", obj.optBoolean("published", true));
                    obj.put("updatedBy", adminEmail());
                    obj.put("updatedAt", System.currentTimeMillis());
                    if (isNew) obj.put("createdBy", adminEmail());
                    Map<String,Object> data = jsonObjectToMap(obj);
                    data.put("updatedAt", FieldValue.serverTimestamp());
                    if (isNew) data.put("createdAt", FieldValue.serverTimestamp());
                    firestore.collection("questionBank").document(id).set(data, SetOptions.merge())
                        .addOnSuccessListener(v -> { callJs("window.onQuestionRecordSaved(" + JSONObject.quote(obj.optBoolean("published", true) ? "Question published to the online Question Bank." : "Draft saved. Students cannot see this question yet.") + ");"); loadQuestionBank(); })
                        .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not save question." : e.getLocalizedMessage()) + ");"));
                } catch (Exception e) {
                    callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getMessage() == null ? "Invalid question data." : e.getMessage()) + ");");
                }
            }));
        }

        @JavascriptInterface
        public void deleteQuestionRecord(String id) {
            runOnUiThread(() -> withQuestionAdmin(() -> {
                String clean = id == null ? "" : id.trim();
                if (clean.isEmpty()) { adminDenied(); return; }
                firestore.collection("questionBank").document(clean).delete()
                    .addOnSuccessListener(v -> { callJs("window.onQuestionRecordSaved('Question deleted.');"); loadQuestionBank(); })
                    .addOnFailureListener(e -> callJs("window.onQuestionAdminError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Could not delete question." : e.getLocalizedMessage()) + ");"));
            }));
        }
"""
# Merge native bridge methods individually. A pre-existing state method must
# never suppress the other methods required by the realtime-sync patch.
def find_method_blocks(source):
    found = {}
    pattern = re.compile(r"(?m)^\s*(?:@JavascriptInterface\s*)?((?:private|public|protected)\s+[^;{}]+?\([^;{}]*?\)\s*(?:throws\s+[\w.,\s]+)?\{)")
    for match in pattern.finditer(source):
        header = match.group(1).strip()
        name_match = re.search(r"([A-Za-z_$][\w$]*)\s*\([^()]*\)\s*(?:throws\s+[\w.,\s]+)?\{$", header)
        if not name_match:
            continue
        name = name_match.group(1)
        opening = source.find("{", match.start(1))
        depth = 0
        quote = None
        escaped = False
        closing = -1
        for pos in range(opening, len(source)):
            ch = source[pos]
            if quote:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == quote:
                    quote = None
                continue
            if ch in ('"', "'"):
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    closing = pos + 1
                    break
        if closing > 0:
            found.setdefault(name, []).append(source[match.start():closing])
    return found

start = java.find("private class FirebaseBridge")
opening = java.find("{", start)
if start < 0 or opening < 0:
    raise SystemExit("FirebaseBridge class not found after Firebase patches")

depth = 0
close = -1
quote = None
escaped = False
for pos in range(opening, len(java)):
    ch = java[pos]
    if quote:
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == quote:
            quote = None
        continue
    if ch in ('"', "'"):
        quote = ch
    elif ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            close = pos
            break
if close < 0:
    raise SystemExit("FirebaseBridge closing brace not found")

existing = find_method_blocks(java[opening:close])
required = find_method_blocks(native_methods)
missing_blocks = []
for method_name, blocks in required.items():
    if method_name not in existing:
        missing_blocks.extend(blocks)
if missing_blocks:
    java = java[:close] + "\n" + "\n".join(missing_blocks) + "\n" + java[close:]

# Normalize duplicate annotations introduced by overlapping native bridge patches.
annotation_pair = r"(?m)^([ \t]*@JavascriptInterface[ \t]*\n)(?:[ \t]*\n)*[ \t]*@JavascriptInterface[ \t]*\n"
while re.search(annotation_pair, java):
    java = re.sub(annotation_pair, r"\1", java)

# Allow local PDF selection from WebView; the PDF.js parser runs in the web layer.
if "private android.webkit.ValueCallback<android.net.Uri[]> adminFileCallback;" not in java:
    java = java.replace("private WebView webView;", """private WebView webView;
    private android.webkit.ValueCallback<android.net.Uri[]> adminFileCallback;
    private static final int ADMIN_FILE_PICKER = 7301;""", 1)
old_client = "webView.setWebChromeClient(new WebChromeClient());"
new_client = """webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, android.webkit.ValueCallback<android.net.Uri[]> callback, FileChooserParams params) {
                if (adminFileCallback != null) adminFileCallback.onReceiveValue(null);
                adminFileCallback = callback;
                try {
                    android.content.Intent intent = params.createIntent();
                    startActivityForResult(intent, ADMIN_FILE_PICKER);
                    return true;
                } catch (Exception e) {
                    adminFileCallback = null;
                    return false;
                }
            }
        });"""
if old_client in java:
    java = java.replace(old_client, new_client, 1)
if "protected void onActivityResult(int requestCode" not in java:
    pos = java.rfind("}")
    java = java[:pos] + """
    @Override
    protected void onActivityResult(int requestCode, int resultCode, android.content.Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == ADMIN_FILE_PICKER && adminFileCallback != null) {
            android.net.Uri[] result = WebChromeClient.FileChooserParams.parseResult(resultCode, data);
            adminFileCallback.onReceiveValue(result);
            adminFileCallback = null;
        }
    }
""" + java[pos:]
java_path.write_text(java, encoding="utf-8")

# Admin panel UI: only shown after native Firebase role lookup.
# Admin access is available only through Main Admin's dedicated Sub Admin shortcut.
# Keep the verification notice, but never place a Question/Admin Management shortcut on app pages.
if 'id="rrbAdminVerificationNotice"' not in html:
    notice_markup = """<div id="rrbAdminVerificationNotice" class="notice" style="display:none">Verify your Gmail address to activate admin access. <button class="adm-btn" onclick="adminSendVerification()">Send Verification Email</button> <button class="adm-btn" onclick="adminRefreshVerification()">Check Verification</button></div>"""
    welcome_match = re.search(r'<div class="welcome"[^>]*>.*?</div>', html, re.S)
    if not welcome_match:
        raise SystemExit("Could not locate home welcome area for verification notice")
    html = html[:welcome_match.end()] + "\n" + notice_markup + html[welcome_match.end():]
# Remove any shortcut left by an earlier version of this patch.
html = re.sub(r'<button id="rrbQuestionAdminHomeButton"[^>]*>.*?</button>\\s*', '', html, flags=re.S)

admin_css = r"""
<style id="rrb-question-admin-css">
#rrbQuestionAdminHomeButton{display:none!important} #admManageAdminsTab{display:none!important} #adminPanel{padding:14px 0} .adm-card{background:#f7faff;border:1px solid #dce7f5;border-radius:14px;padding:13px;margin:10px 0}
.adm-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.adm-btn{border:1px solid #d5e0ef;background:#fff;border-radius:10px;padding:10px;color:#174b91;font-weight:700}
.adm-field{width:100%;border:1px solid #cbd7e7;border-radius:10px;padding:11px;margin:5px 0 10px;font:inherit;background:#fff}
.adm-label{font-size:12px;font-weight:800;color:#334b6b;display:block;margin-top:8px}
.adm-placement{padding:9px;border:1px solid #cbd7e7;border-radius:10px;background:white;margin:7px 0;font-size:12px}
.adm-row{display:flex;gap:7px;align-items:center;flex-wrap:wrap}.adm-row>*{flex:1}
.adm-small{font-size:11px;color:#63748a}.adm-danger{color:#b42332;border-color:#f0c5c8}
.adm-question{padding:10px;border:1px solid #dce5f1;border-radius:10px;margin:7px 0;background:white}
@media(min-width:700px){#adminPanel{max-width:980px;margin:auto}.adm-grid{grid-template-columns:repeat(3,1fr)}}
</style>
"""
if 'id="rrb-question-admin-css"' not in html:
    html = html.replace("</head>", admin_css + "\n</head>", 1)

admin_markup = r"""
<section id="adminPanel" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button><span class="chip" id="admRoleLabel">Question Admin</span></div>
 <h2 id="admPanelTitle">Question Management</h2>
 <p class="small" id="admPanelDescription">Create, edit and publish questions to the shared online Question Bank.</p>
 <div class="adm-grid" id="admPanelNavigation">
  <button class="adm-btn" onclick="showAdminTab('folders')">📁 Exam / Subject / Chapter</button>
  <button class="adm-btn" onclick="showAdminTab('editor')">✍ Create / Edit Question</button>
  <button class="adm-btn" onclick="showAdminTab('bank')">☷ Online Question Bank</button>
  <button class="adm-btn" id="admManageAdminsTab" style="display:none" onclick="showAdminTab('admins')">♙ Admin Management</button>
 </div>
 <div id="admFoldersTab" class="adm-card">
  <h3>Folder Explorer</h3>
  <label class="adm-label">Exam</label><select class="adm-field" id="admExam" onchange="adminRefreshFolderChoices()"></select>
  <label class="adm-label">Subject</label><select class="adm-field" id="admSubject" onchange="adminRefreshChapters()"></select>
  <div class="adm-row"><input class="adm-field" id="admNewSubject" placeholder="New Subject name"><button class="adm-btn" onclick="adminCreateSubject()">+ Subject</button></div>
  <label class="adm-label">Chapter</label><select class="adm-field" id="admChapter"></select>
  <div class="adm-row"><input class="adm-field" id="admNewChapter" placeholder="New Chapter name"><button class="adm-btn" onclick="adminCreateChapter()">+ Chapter</button></div>
  <label class="adm-label"><input type="checkbox" id="admAllExams" onchange="adminToggleAllExamTargets(this.checked)"> Apply this folder path to all Exams</label>
  <div class="adm-label">Or select one or more Exams:</div><div id="admTargetExams" class="adm-grid"></div>
  <button class="primary" onclick="adminAddPlacement()">Add selected path to question</button>
  <div id="admFolderStatus" class="adm-small"></div>
  <h4>Existing folders</h4><div id="admFolderList" class="adm-small">Loading folders…</div>
 </div>
 <div id="admEditorTab" class="adm-card" style="display:none">
  <div class="row"><h3 id="admEditorTitle">Create Question</h3><button class="back" onclick="adminResetEditor()">New</button></div>
  <input type="hidden" id="admQuestionId">
  <label class="adm-label">Question (বাংলা / English)</label><textarea class="adm-field" id="admQuestionText" rows="3" placeholder="Write question here"></textarea>
  <div class="adm-grid">
   <div><label class="adm-label">Option A</label><input class="adm-field" id="admOptionA"></div>
   <div><label class="adm-label">Option B</label><input class="adm-field" id="admOptionB"></div>
   <div><label class="adm-label">Option C</label><input class="adm-field" id="admOptionC"></div>
   <div><label class="adm-label">Option D</label><input class="adm-field" id="admOptionD"></div>
  </div>
  <label class="adm-label">Correct Answer</label><select class="adm-field" id="admAnswer"><option value="">Choose correct option</option><option>A</option><option>B</option><option>C</option><option>D</option></select>
  <label class="adm-label">Explanation</label><textarea class="adm-field" id="admExplanation" rows="2"></textarea>
  <label class="adm-label">Exam Tag / Source label</label><input class="adm-field" id="admExamTag" placeholder="e.g. RRB ALP CBT-I 2024">
  <label class="adm-label">Stage / Shift / Year (optional)</label><input class="adm-field" id="admStage" placeholder="e.g. CBT-1 / Shift 2 / 2024">
  <label class="adm-label">Question status</label><select class="adm-field" id="admPublishStatus"><option value="true">Publish — visible to students</option><option value="false">Draft — hidden from students</option></select>
  <div class="row"><b>Selected Exam / Subject / Chapter paths</b><button class="back" onclick="showAdminTab('folders')">Add path</button></div>
  <div id="admPlacements" class="adm-small">No path selected yet.</div>
  <label class="adm-label">Import PDF (text-based PDF)</label><input class="adm-field" type="file" id="admPdfFile" accept="application/pdf" onchange="adminImportPdf(this.files&&this.files[0])">
  <p class="adm-small">PDF text will be extracted for review. Verify each question, option and answer before publishing. Scanned PDFs require OCR and manual checking.</p>
  <textarea class="adm-field" id="admPdfText" rows="4" placeholder="Extracted PDF text preview / paste question content"></textarea>
  <button class="primary" onclick="adminSaveQuestion()">Save / Publish Question</button>
  <div id="admEditorStatus" class="adm-small"></div>
 </div>
 <div id="admBankTab" class="adm-card" style="display:none">
  <h3>Online Question Bank</h3><input class="adm-field" id="admBankSearch" placeholder="Search question…" oninput="adminRenderBank()">
  <div id="admBankList"></div>
 </div>
 <div id="admAdminsTab" class="adm-card" style="display:none">
  <h3>Admin Management — Super Admin only</h3>
  <div class="adm-row"><input class="adm-field" id="admNewAdminEmail" type="email" placeholder="Admin Gmail address"><button class="adm-btn" onclick="adminAddAdmin()">Add Admin</button></div>
  <div id="admAdminList"></div>
 </div>
</section>
"""
if 'id="adminPanel"' not in html:
    pos = html.rfind("</main>")
    if pos < 0:
        raise SystemExit("Could not find main app container for Admin Panel")
    html = html[:pos] + '<div class="content">\n' + admin_markup + '\n</div>\n' + html[pos:]


# Ensure admin page participates in normal page navigation.
if "'adminPanel'" not in html:
    html = re.sub(r"(function hideAll\(\)\{\[[^\]]*)\]\.forEach", r"\1,'adminPanel'].forEach", html, count=1)

admin_js = r"""
<script id="rrb-question-admin-script">
(function(){
 const EXAMS=['ALP','Technician','NTPC G','NTPC UG','Group D','RPF','JE'];
 let role={owner:false,admin:false,email:''}, folders=[], bank=[], placements=[], editing=null;
 const $=id=>document.getElementById(id);
 function renderExamTargets(selected){const box=$('admTargetExams');if(!box)return;const chosen=new Set(selected||[]);box.innerHTML=EXAMS.map(ex=>'<label class="adm-label"><input type="checkbox" value="'+esc(ex)+'" '+(chosen.has(ex)?'checked':'')+'> '+esc(ex)+'</label>').join('');}
 window.adminToggleAllExamTargets=function(checked){const box=$('admTargetExams');if(box)box.querySelectorAll('input[type=checkbox]').forEach(c=>c.checked=!!checked);};
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const jsArg=s=>"'"+String(s).replace(/\\/g,'\\\\').replace(/'/g,"\\'")+"'";
 function native(){return window.RRBAuth;}
 window.onQuestionAdminState=function(v){
  role=v||{owner:false,admin:false};
  renderExamTargets([]);
  const notice=$('rrbAdminVerificationNotice');
  if(notice){notice.style.display=((role.email==='bishalsarkar2002.net@gmail.com'||role.invited)&&!role.verified)?'block':'none';}
  const homeAdminShortcut=$('rrbQuestionAdminHomeButton');if(homeAdminShortcut)homeAdminShortcut.style.display='none';
  const canManageAdmins=role.owner===true&&role.admin===true&&role.verified===true;
  $('admManageAdminsTab').style.display='none';
  $('admAdminsTab').style.display='none';
  $('admRoleLabel').textContent=role.owner?'Main Admin':(role.admin?'Sub Admin':'');
  if(role.admin){native().loadQuestionBank();native().loadQuestionFolders();if(role.owner)native().listQuestionAdmins();}
 };
 window.onQuestionAdminVerificationSent=function(m){const n=$('rrbAdminVerificationNotice');if(n){n.style.display='block';n.innerHTML=esc(m||'Verification email sent. Check Gmail.')+' <button class="adm-btn" onclick="adminRefreshVerification()">Check Verification</button>';}};
 window.adminSendVerification=function(){if(native())native().sendQuestionAdminVerification();};
 window.adminRefreshVerification=function(){if(native())native().refreshQuestionAdminVerification();};
 window.onQuestionAdminError=function(m){$('admEditorStatus').textContent=m||'Operation failed.';$('admFolderStatus').textContent=m||'';};
 window.onQuestionAdminSaved=function(m){$('admEditorStatus').textContent=m||'Saved.';$('admFolderStatus').textContent=m||'';};
 window.onQuestionRecordSaved=function(m){$('admEditorStatus').textContent=m||'Saved.';native().loadQuestionBank();};
 window.onQuestionBankLoaded=function(items,synced){
  bank=Array.isArray(items)?items:[];
  if(!synced&&!bank.length){try{bank=JSON.parse(localStorage.getItem('rrb_firestore_question_cache')||'[]');}catch(e){bank=[];}}
  if(synced){try{localStorage.setItem('rrb_firestore_question_cache',JSON.stringify(bank));}catch(e){}}
  if(typeof questionBank!=='undefined'&&Array.isArray(questionBank)){
   const keep=questionBank.filter(q=>!String(q.id||'').startsWith('q-')||!synced);
   const map=new Map(keep.map(q=>[String(q.id),q]));
   bank.forEach(q=>map.set(String(q.id),q));
   questionBank=Array.from(map.values());
   bank.forEach(q=>(q.placements||[]).forEach(p=>{
    if(p.exam&&p.subject&&p.chapter){
     if(!examSubjects[p.exam])examSubjects[p.exam]=[];
     if(!examSubjects[p.exam].includes(p.subject))examSubjects[p.exam].push(p.subject);
     if(!chapterBank[p.subject])chapterBank[p.subject]=[];
     if(!chapterBank[p.subject].includes(p.chapter))chapterBank[p.subject].push(p.chapter);
    }
   }));
  }
  adminRenderBank();
 };
 window.onQuestionFoldersLoaded=function(items){folders=Array.isArray(items)?items:[];adminRefreshFolderChoices();adminRenderFolders();};
 window.onQuestionFolderSaved=function(m){$('admFolderStatus').textContent=m;native().loadQuestionFolders();};
 window.onQuestionAdminsLoaded=function(items){
  $('admAdminList').innerHTML=(items||[]).map(x=>'<div class="adm-placement"><b>'+esc(x.email||x.id)+'</b><div class="adm-row"><span class="adm-small">Question upload/edit permission</span><button class="adm-btn adm-danger" onclick="adminRemoveAdmin('+jsArg(x.email||x.id)+')">Remove</button></div></div>').join('')||'<p class="adm-small">No additional admins.</p>';
 };
 window.openQuestionAdmin=function(){
  if(!role.admin||!role.verified){if(native())native().getQuestionAdminState();return;}
  hideAll();const panel=$('adminPanel');panel.classList.remove('hidden');panel.style.display='block';showAdminTab('folders');
  native().loadQuestionBank();native().loadQuestionFolders();if(role.owner)native().listQuestionAdmins();
 };
 // Keep Admin panel hidden on all ordinary app tabs. Main Admin's Sub Admin shortcut opens it explicitly.
 const originalHideAll=window.hideAll;
 if(typeof originalHideAll==='function')window.hideAll=function(){originalHideAll.apply(this,arguments);const panel=$('adminPanel');if(panel){panel.classList.add('hidden');panel.style.display='none';}};
 window.showAdminTab=function(tab){
  const canManageAdmins=role.owner===true&&role.admin===true&&role.verified===true;
  if(tab==='admins'&&!canManageAdmins)tab='folders';
  ['folders','editor','bank','admins'].forEach(k=>$('adm'+k[0].toUpperCase()+k.slice(1)+'Tab').style.display=k===tab?'block':'none');
  $('admManageAdminsTab').style.display='none';
  const adminOnly=tab==='admins'&&canManageAdmins;
  const title=$('admPanelTitle'),description=$('admPanelDescription'),navigation=$('admPanelNavigation');
  if(title)title.textContent=adminOnly?'Admin Management':'Question Management';
  if(description)description.style.display=adminOnly?'none':'';
  if(navigation)navigation.style.display=adminOnly?'none':'';
  if(tab==='admins'&&canManageAdmins)native().listQuestionAdmins();
  if(tab==='bank')adminRenderBank();
 };
 window.adminRefreshFolderChoices=function(){
  const ex=$('admExam').value, subj=$('admSubject'), chap=$('admChapter');
  if(!ex)return;
  const known=[...(examSubjects[ex]||[]),...folders.filter(f=>f.exam===ex).map(f=>f.subject)].filter(Boolean);
  const subjects=[...new Set(known)].sort();
  subj.innerHTML=subjects.map(s=>'<option>'+esc(s)+'</option>').join('')+'<option value="__new">+ New subject</option>';
  if(!subj.value&&subjects.length)subj.value=subjects[0];
  adminRefreshChapters();
 };
 window.adminRefreshChapters=function(){
  const ex=$('admExam').value, selected=$('admSubject').value, chap=$('admChapter');
  const chapters=folders.filter(f=>f.exam===ex&&f.subject===selected&&f.chapter).map(f=>f.chapter);
  const fromBank=bank.flatMap(q=>(q.placements||[]).filter(p=>p.exam===ex&&p.subject===selected).map(p=>p.chapter));
  const all=[...new Set([...(chapterBank[selected]||[]),...chapters,...fromBank].filter(Boolean))];
  chap.innerHTML=all.map(c=>'<option>'+esc(c)+'</option>').join('')+'<option value="__new">+ New chapter</option>';
 };
 function initFolders(){
  $('admExam').innerHTML=EXAMS.map(e=>'<option>'+e+'</option>').join('');
  adminRefreshFolderChoices();
 }
 window.adminCreateSubject=function(){
  const exam=$('admExam').value, subject=$('admNewSubject').value.trim();
  if(!subject){$('admFolderStatus').textContent='Enter a subject name.';return;}
  const id=encodeURIComponent(exam+'|'+subject+'|').replace(/%/g,'_');
  native().saveQuestionFolder(JSON.stringify({id,exam,subject,chapter:''}));$('admNewSubject').value='';
 };
 window.adminCreateChapter=function(){
  const exam=$('admExam').value, subject=$('admSubject').value==='__new'?$('admNewSubject').value.trim():$('admSubject').value;
  const chapter=$('admNewChapter').value.trim();
  if(!subject||!chapter){$('admFolderStatus').textContent='Choose a subject and enter a chapter.';return;}
  const id=encodeURIComponent(exam+'|'+subject+'|'+chapter).replace(/%/g,'_');
  native().saveQuestionFolder(JSON.stringify({id,exam,subject,chapter}));$('admNewChapter').value='';
 };
 window.adminRenderFolders=function(){
  const box=$('admFolderList');if(!box)return;
  box.innerHTML=folders.map(f=>'<div class="adm-placement"><b>'+esc(f.exam||'')+'</b> / '+esc(f.subject||'')+(f.chapter?' / '+esc(f.chapter):'')+
   '<div class="adm-row"><button class="adm-btn" onclick="adminEditFolder('+jsArg(f.id)+')">Edit</button><button class="adm-btn adm-danger" onclick="adminDeleteFolder('+jsArg(f.id)+')">Delete</button></div></div>').join('')||'<p class="adm-small">No custom folders yet.</p>';
 };
 window.adminEditFolder=function(id){
  const f=folders.find(x=>String(x.id)===String(id));if(!f)return;
  const oldName=f.chapter||f.subject, next=prompt('Edit folder name:',oldName||'');
  if(!next||!next.trim())return;
  const updated=Object.assign({},f);
  if(f.chapter)updated.chapter=next.trim();else updated.subject=next.trim();
  native().saveQuestionFolder(JSON.stringify(updated));
 };
 window.adminDeleteFolder=function(id){
  const f=folders.find(x=>String(x.id)===String(id));
  if(confirm('Delete folder '+(f?(f.exam+' / '+f.subject+(f.chapter?' / '+f.chapter:'')):id)+'?'))native().deleteQuestionFolder(id);
 };
 window.adminAddPlacement=function(){
  const exam=$('admExam').value, subject=$('admSubject').value==='__new'?$('admNewSubject').value.trim():$('admSubject').value;
  const chapter=$('admChapter').value==='__new'?$('admNewChapter').value.trim():$('admChapter').value;
  if(!subject||!chapter){$('admFolderStatus').textContent='Select or create both Subject and Chapter first.';return;}
  const selected=Array.from(($('admTargetExams')||document.createElement('div')).querySelectorAll('input[type=checkbox]:checked')).map(c=>c.value);
  const targets=$('admAllExams').checked?EXAMS:(selected.length?selected:[exam]);
  targets.forEach(ex=>{if(!placements.some(p=>p.exam===ex&&p.subject===subject&&p.chapter===chapter))placements.push({exam:ex,subject,chapter});});
  renderPlacements();$('admFolderStatus').textContent='Path added. You can add another path for a different subject or chapter.';
  targets.forEach(ex=>{
   const id=encodeURIComponent(ex+'|'+subject+'|'+chapter).replace(/%/g,'_');
   native().saveQuestionFolder(JSON.stringify({id,exam:ex,subject,chapter}));
  });
 };
 function renderPlacements(){
  $('admPlacements').innerHTML=placements.map((p,i)=>'<div class="adm-placement">'+esc(p.exam)+' → '+esc(p.subject)+' → '+esc(p.chapter)+' <button class="adm-btn adm-danger" onclick="adminRemovePlacement('+i+')">Remove</button></div>').join('')||'No path selected yet.';
 }
 window.adminRemovePlacement=function(i){placements.splice(i,1);renderPlacements();};
 window.adminResetEditor=function(){
  editing=null;placements=[];renderPlacements();$('admQuestionId').value='';$('admEditorTitle').textContent='Create Question';
  ['admQuestionText','admOptionA','admOptionB','admOptionC','admOptionD','admExplanation','admExamTag','admStage','admPdfText'].forEach(id=>$(id).value='');
  $('admAnswer').value='';$('admEditorStatus').textContent='';
 };
 window.adminSaveQuestion=function(){
  const question=$('admQuestionText').value.trim(), options={A:$('admOptionA').value.trim(),B:$('admOptionB').value.trim(),C:$('admOptionC').value.trim(),D:$('admOptionD').value.trim()}, answer=$('admAnswer').value;
  if(!question||Object.values(options).some(v=>!v)||!answer||!placements.length){$('admEditorStatus').textContent='Question, all four options, correct answer and at least one folder path are required.';return;}
  const p=placements[0];
  const published=$('admPublishStatus').value==='true';
  const data={id:$('admQuestionId').value||'',question,options,answer,explanation:$('admExplanation').value.trim(),exam:$('admExamTag').value.trim()||p.exam,stage:$('admStage').value.trim(),subject:p.subject,chapter:p.chapter,placements:placements.map(x=>({...x})),folders:[...new Set(placements.map(x=>x.exam))],published};
  $('admEditorStatus').textContent=published?'Publishing…':'Saving draft…';native().saveQuestionRecord(JSON.stringify(data));
 };
 window.adminEditQuestion=function(id){
  const q=bank.find(x=>String(x.id)===String(id));if(!q)return;
  editing=q;placements=(q.placements||[]).map(p=>({...p}));$('admQuestionId').value=q.id;$('admQuestionText').value=q.question||'';
  ['A','B','C','D'].forEach(k=>$('admOption'+k).value=(q.options||{})[k]||'');
  $('admAnswer').value=q.answer||'';$('admExplanation').value=q.explanation||'';$('admExamTag').value=q.exam||'';$('admStage').value=q.stage||'';
  $('admPublishStatus').value=q.published===false?'false':'true';
  $('admEditorTitle').textContent='Edit Question';renderPlacements();showAdminTab('editor');
 };
 window.adminDeleteQuestion=function(id){if(confirm('Delete this question from the online Question Bank?'))native().deleteQuestionRecord(id);};
 window.adminRenderBank=function(){
  const query=($('admBankSearch')?.value||'').toLowerCase();
  const list=bank.filter(q=>String(q.question||'').toLowerCase().includes(query));
  $('admBankList').innerHTML=list.map(q=>'<div class="adm-question"><b>'+esc(q.question||'')+'</b><div class="adm-small">'+(q.published===false?'DRAFT — hidden from students':'PUBLISHED — visible to students')+'</div><div class="adm-small">'+esc((q.placements||[]).map(p=>p.exam+' / '+p.subject+' / '+p.chapter).join(' • '))+'</div><div class="adm-row"><button class="adm-btn" onclick="adminEditQuestion('+jsArg(q.id)+')">Edit</button><button class="adm-btn adm-danger" onclick="adminDeleteQuestion('+jsArg(q.id)+')">Delete</button></div></div>').join('')||'<p class="adm-small">No matching questions found.</p>';
 };
 window.adminAddAdmin=function(){
  const email=$('admNewAdminEmail').value.trim().toLowerCase();
  if(!/^[a-z0-9._%+-]+@gmail\.com$/.test(email)){ $('admAdminList').textContent='Enter a valid Gmail address.';return;}
  native().addQuestionAdmin(email);$('admNewAdminEmail').value='';
 };
 window.adminRemoveAdmin=function(email){if(confirm('Remove question-admin access for '+email+'?'))native().removeQuestionAdmin(email);};
 window.adminImportPdf=async function(file){
  if(!file)return;
  if(!window.pdfjsLib){$('admEditorStatus').textContent='PDF reader could not load. Check internet and try again.';return;}
  try{
   $('admEditorStatus').textContent='Reading PDF…';
   const buf=await file.arrayBuffer(), pdf=await pdfjsLib.getDocument({data:buf}).promise;
   let text='';
   for(let n=1;n<=pdf.numPages;n++){const page=await pdf.getPage(n),content=await page.getTextContent();text+=content.items.map(x=>x.str).join(' ')+'\n';}
   $('admPdfText').value=text;$('admEditorStatus').textContent='PDF text extracted from '+pdf.numPages+' pages. Review and enter each question before publishing.';
  }catch(e){$('admEditorStatus').textContent='Could not extract text. Scanned PDFs need OCR or manual entry.';}
 };
 const oldLogin=window.rrbAccountLoggedIn;
 if(oldLogin)window.rrbAccountLoggedIn=function(){oldLogin.apply(this,arguments);setTimeout(()=>{if(native())native().getQuestionAdminState();},350);};
 function init(){
  initFolders();
  try{if(native()){native().getQuestionAdminState();native().loadQuestionBank();native().loadQuestionFolders();}}catch(e){}
  setInterval(function(){try{if(native()&&role.admin)native().loadQuestionBank();}catch(e){}},300000);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
if 'id="rrb-question-admin-script"' not in html:
    html = html.replace("</body>", '<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>\n' + admin_js + "\n</body>", 1)

html_path.write_text(html, encoding="utf-8")
print("Admin Question Management UI and native Firestore bridge added.")
