from pathlib import Path
import re

java_path=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
s=java_path.read_text(encoding="utf-8")

imp="import com.google.firebase.firestore.ListenerRegistration;"
if imp not in s:
    s=s.replace("import com.google.firebase.firestore.FirebaseFirestore;", "import com.google.firebase.firestore.FirebaseFirestore;\n"+imp, 1)

class_match=re.search(r"(public\\s+class\\s+MainActivity[^\\{]*\\{)",s)
if not class_match:
    raise SystemExit("MainActivity class declaration not found")
fields="\n    private ListenerRegistration rrbQuestionBankListener;\n    private ListenerRegistration rrbQuestionFoldersListener;\n"
if "rrbQuestionBankListener" not in s:
    s=s[:class_match.end()]+fields+s[class_match.end():]

def replace_native_method(name, replacement):
    global s
    pattern=r"        @JavascriptInterface\\s+public void "+re.escape(name)+r"\\(\\)\\s*\\{.*?\\n        \\}"
    s2,n=re.subn(pattern,replacement,s,count=1,flags=re.S)
    if n!=1:
        raise SystemExit("Could not safely replace native method "+name)
    s=s2

bank_method=r"""        @JavascriptInterface
        public void loadQuestionBank() {
            runOnUiThread(() -> {
                FirebaseUser u = firebaseAuth.getCurrentUser();
                if (u == null) {
                    if (rrbQuestionBankListener != null) { rrbQuestionBankListener.remove(); rrbQuestionBankListener = null; }
                    callJs("window.onQuestionBankLoaded([],false);");
                    return;
                }
                if (rrbQuestionBankListener != null) { rrbQuestionBankListener.remove(); rrbQuestionBankListener = null; }
                String email = adminEmail();
                com.google.firebase.firestore.Query base = firestore.collection("questionBank");
                if (!isOwnerAccount()) {
                    firestore.collection("admins").document(email).get().addOnSuccessListener(role -> {
                        com.google.firebase.firestore.Query visible = firestore.collection("questionBank");
                        if (!role.exists() || !"question_admin".equals(role.getString("role"))) visible = visible.whereEqualTo("published", true);
                        rrbQuestionBankListener = visible.addSnapshotListener((snap,error) -> {
                            if (error != null || snap == null) { callJs("window.onQuestionBankLoaded([],false);"); return; }
                            callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);window.dispatchEvent(new Event('rrb-question-bank-updated'));window.dispatchEvent(new Event('rrb-questions-updated'));");
                        });
                    }).addOnFailureListener(e -> {
                        rrbQuestionBankListener = base.whereEqualTo("published", true).addSnapshotListener((snap,error) -> {
                            if (error != null || snap == null) { callJs("window.onQuestionBankLoaded([],false);"); return; }
                            callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);window.dispatchEvent(new Event('rrb-question-bank-updated'));window.dispatchEvent(new Event('rrb-questions-updated'));");
                        });
                    });
                    return;
                }
                rrbQuestionBankListener = base.addSnapshotListener((snap,error) -> {
                    if (error != null || snap == null) { callJs("window.onQuestionBankLoaded([],false);"); return; }
                    callJs("window.onQuestionBankLoaded(" + snapshotArray(snap) + ",true);window.dispatchEvent(new Event('rrb-question-bank-updated'));window.dispatchEvent(new Event('rrb-questions-updated'));");
                });
            });
        }"""
folders_method=r"""        @JavascriptInterface
        public void loadQuestionFolders() {
            runOnUiThread(() -> {
                if (firebaseAuth.getCurrentUser() == null) {
                    if (rrbQuestionFoldersListener != null) { rrbQuestionFoldersListener.remove(); rrbQuestionFoldersListener = null; }
                    callJs("window.onQuestionFoldersLoaded([]);");
                    return;
                }
                if (rrbQuestionFoldersListener != null) { rrbQuestionFoldersListener.remove(); rrbQuestionFoldersListener = null; }
                rrbQuestionFoldersListener = firestore.collection("questionFolders").addSnapshotListener((snap,error) -> {
                    if (error != null || snap == null) { callJs("window.onQuestionFoldersLoaded([]);"); return; }
                    callJs("window.onQuestionFoldersLoaded(" + snapshotArray(snap) + ");window.dispatchEvent(new Event('rrb-folder-data-updated'));window.dispatchEvent(new Event('rrb-question-bank-updated'));");
                });
            });
        }"""
replace_native_method("loadQuestionBank",bank_method)
replace_native_method("loadQuestionFolders",folders_method)
java_path.write_text(s,encoding="utf-8")
print("PASS: Firestore snapshot listeners installed for live question and folder changes.")
