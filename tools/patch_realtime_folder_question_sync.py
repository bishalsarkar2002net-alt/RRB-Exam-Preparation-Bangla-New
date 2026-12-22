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

def find_closing_brace(source, opening):
    depth = 0
    quote = None
    escaped = False
    for i in range(opening, len(source)):
        ch = source[i]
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
                return i
    return -1

def replace_native_method(name, replacement):
    global s
    # First locate the bridge class. If an earlier patch omitted a method,
    # install it here instead of aborting the entire APK build.
    bridge = re.search(r"private\s+class\s+FirebaseBridge\b", s)
    if not bridge:
        raise SystemExit("FirebaseBridge class not found for " + name)
    bridge_open = s.find("{", bridge.start())
    bridge_close = find_closing_brace(s, bridge_open)
    if bridge_close < 0:
        raise SystemExit("FirebaseBridge closing brace not found")
    declaration = re.search(
        r"public\s+void\s+" + re.escape(name) + r"\s*\(\s*\)\s*\{",
        s[bridge_open:bridge_close]
    )
    body = replacement.strip()
    if not declaration:
        s = s[:bridge_close] + "\\n" + body + "\\n" + s[bridge_close:]
        print("Installed missing FirebaseBridge method: " + name)
        return
    # The existing annotation (if any) remains before the declaration.\n    # Do not insert a second @JavascriptInterface when replacing its body.\n    body = re.sub(r"^\\s*@JavascriptInterface\\s*", "", body)\n    absolute_start = bridge_open + declaration.start()\n    opening = s.find("{", absolute_start)
    closing = find_closing_brace(s, opening)
    if closing < 0 or closing >= bridge_close:
        raise SystemExit("Unbalanced Java method body for " + name)
    s = s[:absolute_start] + body + s[closing + 1:]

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
