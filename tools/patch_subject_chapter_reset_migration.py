from pathlib import Path
import re

JAVA = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
HTML = Path("app/src/main/assets/index.html")
java = JAVA.read_text(encoding="utf-8")

def closing_brace(source, opening):
    depth = 0
    quote = None
    escaped = False
    for i in range(opening, len(source)):
        ch = source[i]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\\\":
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

bridge = re.search(r"private\\s+class\\s+FirebaseBridge\\b", java)
if not bridge:
    raise SystemExit("FirebaseBridge class not found")
bridge_open = java.find("{", bridge.start())
bridge_close = closing_brace(java, bridge_open)
if bridge_close < 0:
    raise SystemExit("FirebaseBridge closing brace not found")

if "rrbFolderResetInProgress" not in java:
    java = java[:bridge_open + 1] + "\\n        private boolean rrbFolderResetInProgress;\\n" + java[bridge_open + 1:]
    bridge = re.search(r"private\\s+class\\s+FirebaseBridge\\b", java)
    bridge_open = java.find("{", bridge.start())
    bridge_close = closing_brace(java, bridge_open)

if "resetAllQuestionFolders()" not in java:
    methods = r"""
        @JavascriptInterface
        public void resetAllQuestionFolders() {
            runOnUiThread(() -> {
                if (!isOwnerAccount() || rrbFolderResetInProgress) return;
                rrbFolderResetInProgress = true;
                com.google.firebase.firestore.DocumentReference markerRef =
                    firestore.collection("questionFolders").document("__rrb_all_folder_metadata_cleared_v3__");
                markerRef.get().addOnSuccessListener(marker -> {
                    if (marker.exists()) { rrbFolderResetInProgress = false; return; }
                    firestore.collection("questionFolders").get().addOnSuccessListener(snapshot -> {
                        java.util.List<com.google.firebase.firestore.DocumentReference> remove = new java.util.ArrayList<>();
                        for (com.google.firebase.firestore.DocumentSnapshot doc : snapshot.getDocuments()) {
                            if (!doc.getId().equals("__rrb_all_folder_metadata_cleared_v3__")) remove.add(doc.getReference());
                        }
                        commitRrbAllQuestionFoldersReset(remove, 0, markerRef);
                    }).addOnFailureListener(error -> {
                        rrbFolderResetInProgress = false;
                        callJs("window.onAllQuestionFoldersResetComplete(false);");
                    });
                }).addOnFailureListener(error -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onAllQuestionFoldersResetComplete(false);");
                });
            });
        }

        private void commitRrbAllQuestionFoldersReset(
            java.util.List<com.google.firebase.firestore.DocumentReference> docs,
            int offset,
            com.google.firebase.firestore.DocumentReference markerRef
        ) {
            if (offset >= docs.size()) {
                java.util.Map<String,Object> marker = new java.util.HashMap<>();
                marker.put("id", "__rrb_all_folder_metadata_cleared_v3__");
                marker.put("systemMarker", true);
                marker.put("folderType", "migration");
                marker.put("createdAt", com.google.firebase.firestore.FieldValue.serverTimestamp());
                markerRef.set(marker).addOnSuccessListener(done -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onAllQuestionFoldersResetComplete(true);");
                }).addOnFailureListener(error -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onAllQuestionFoldersResetComplete(false);");
                });
                return;
            }
            com.google.firebase.firestore.WriteBatch batch = firestore.batch();
            int end = Math.min(offset + 450, docs.size());
            for (int i = offset; i < end; i++) batch.delete(docs.get(i));
            batch.commit().addOnSuccessListener(done ->
                commitRrbAllQuestionFoldersReset(docs, end, markerRef)
            ).addOnFailureListener(error -> {
                rrbFolderResetInProgress = false;
                callJs("window.onAllQuestionFoldersResetComplete(false);");
            });
        }
"""
    java = java[:bridge_close] + "\\n" + methods + "\\n" + java[bridge_close:]
    JAVA.write_text(java, encoding="utf-8")
else:
    JAVA.write_text(java, encoding="utf-8")

html = HTML.read_text(encoding="utf-8")
marker = '<script id="rrb-all-question-folders-reset-v3">'
if marker not in html:
    addon = r"""
<script id="rrb-all-question-folders-reset-v3">
(function(){
 'use strict';
 function maybeReset(){
  const state=window.rrbQuestionAdminState||{};
  const bridge=window.RRBAuth;
  if(state.owner&&state.verified&&bridge&&typeof bridge.resetAllQuestionFolders==='function'){
   bridge.resetAllQuestionFolders();
  }
 }
 const oldAdmin=window.onQuestionAdminState;
 window.onQuestionAdminState=function(state){
  if(oldAdmin)oldAdmin.apply(this,arguments);
  setTimeout(maybeReset,0);
 };
 const oldFolders=window.onQuestionFoldersLoaded;
 window.onQuestionFoldersLoaded=function(rows){
  if(oldFolders)oldFolders.apply(this,arguments);
  setTimeout(maybeReset,0);
 };
 window.onAllQuestionFoldersResetComplete=function(ok){
  if(ok){
   window.dispatchEvent(new Event('rrb-folder-data-updated'));
   window.dispatchEvent(new Event('rrb-question-bank-updated'));
   if(typeof window.rrbRefreshSubjectChapterFolders==='function')window.rrbRefreshSubjectChapterFolders();
  }else{
   console.warn('Question folder metadata reset did not complete; questionBank records were not changed.');
  }
 };
})();
</script>
"""
    if "</body>" not in html:
        raise SystemExit("HTML closing body tag missing")
    html = html.replace("</body>", addon + "\\n</body>", 1)
    HTML.write_text(html, encoding="utf-8")

assert "resetAllQuestionFolders()" in JAVA.read_text(encoding="utf-8")
assert marker in HTML.read_text(encoding="utf-8")
print("PASS: owner-only full questionFolders metadata cleanup installed; questionBank documents are untouched.")
