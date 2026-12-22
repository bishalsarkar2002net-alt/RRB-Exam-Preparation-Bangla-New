from pathlib import Path
import re

java_path=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
s=java_path.read_text(encoding="utf-8")

imp="import com.google.firebase.firestore.ListenerRegistration;"
if imp not in s:
    s=s.replace("import com.google.firebase.firestore.FirebaseFirestore;", "import com.google.firebase.firestore.FirebaseFirestore;\n"+imp, 1)

class_match=re.search(r"(public\s+class\s+MainActivity[^\{]*\{)",s)
if not class_match:
    raise SystemExit("MainActivity class declaration not found")
fields="\n    private ListenerRegistration rrbQuestionBankListener;\n    private ListenerRegistration rrbQuestionFoldersListener;\n"
if "rrbQuestionBankListener" not in s:
    s=s[:class_match.end()]+fields+s[class_match.end():]

def replace_native_method(name, replacement):
    global s
    # Methods are injected by patch_admin_question_management.py immediately
    # before this patch runs. Locate the declaration independently of
    # annotation/indentation, then replace its complete balanced-brace body.
    declaration = re.search(
        r"public\\s+void\\s+" + re.escape(name) + r"\\s*\\(\\s*\\)\\s*\\{",
        s
    )
    if not declaration:
        raise SystemExit("Could not find injected native method " + name + " after admin bridge patch")
    opening = s.find("{", declaration.start())
    depth = 0
    quote = None
    escaped = False
    closing = -1
    for i in range(opening, len(s)):
        ch = s[i]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ("\\\"", "'"):
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                closing = i + 1
                break
    if closing < 0:
        raise SystemExit("Unbalanced Java method body for " + name)
    # Keep any @JavascriptInterface annotation and indentation immediately
    # before the declaration; replace only the declaration through its body.
    s = s[:declaration.start()] + re.sub(r"^@JavascriptInterface\\s*", "", replacement.strip()) + s[closing:]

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
