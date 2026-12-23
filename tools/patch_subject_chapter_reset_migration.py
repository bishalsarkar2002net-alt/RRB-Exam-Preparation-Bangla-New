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

bridge = re.search(r"private\s+class\s+FirebaseBridge\b", java)
if not bridge:
    raise SystemExit("FirebaseBridge class not found")
bridge_open = java.find("{", bridge.start())
bridge_close = closing_brace(java, bridge_open)
if bridge_close < 0:
    raise SystemExit("FirebaseBridge closing brace not found")

if "rrbFolderResetInProgress" not in java:
    java = java[:bridge_open+1] + "\n        private boolean rrbFolderResetInProgress;\n" + java[bridge_open+1:]
    bridge = re.search(r"private\s+class\s+FirebaseBridge\b", java)
    bridge_open = java.find("{", bridge.start())
    bridge_close = closing_brace(java, bridge_open)

if "resetSubjectChapterFolders()" not in java:
    methods = r"""
        @JavascriptInterface
        public void resetSubjectChapterFolders() {
            runOnUiThread(() -> {
                if (!isOwnerAccount() || rrbFolderResetInProgress) return;
                rrbFolderResetInProgress = true;
                com.google.firebase.firestore.DocumentReference markerRef =
                    firestore.collection("questionFolders").document("__rrb_subject_chapter_reset_v2__");
                markerRef.get().addOnSuccessListener(marker -> {
                    if (marker.exists()) { rrbFolderResetInProgress = false; return; }
                    firestore.collection("questionFolders").get().addOnSuccessListener(snapshot -> {
                        java.util.List<com.google.firebase.firestore.DocumentReference> remove = new java.util.ArrayList<>();
                        for (com.google.firebase.firestore.DocumentSnapshot doc : snapshot.getDocuments()) {
                            if (doc.getId().equals("__rrb_subject_chapter_reset_v2__")) continue;
                            String subject = doc.getString("subject");
                            String chapter = doc.getString("chapter");
                            String type = doc.getString("folderType");
                            boolean examFolder = "__EXAM__".equals(subject) || "exam".equals(type);
                            boolean subjectOrChapter = "subject".equals(type) || "chapter".equals(type)
                                || (subject != null && !subject.trim().isEmpty() && !examFolder)
                                || (chapter != null && !chapter.trim().isEmpty());
                            if (subjectOrChapter && !examFolder) remove.add(doc.getReference());
                        }
                        commitRrbSubjectChapterFolderReset(remove, 0, markerRef);
                    }).addOnFailureListener(error -> {
                        rrbFolderResetInProgress = false;
                        callJs("window.onSubjectChapterFolderResetComplete(false);");
                    });
                }).addOnFailureListener(error -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onSubjectChapterFolderResetComplete(false);");
                });
            });
        }

        private void commitRrbSubjectChapterFolderReset(
            java.util.List<com.google.firebase.firestore.DocumentReference> docs,
            int offset,
            com.google.firebase.firestore.DocumentReference markerRef
        ) {
            if (offset >= docs.size()) {
                java.util.Map<String,Object> marker = new java.util.HashMap<>();
                marker.put("id", "__rrb_subject_chapter_reset_v2__");
                marker.put("exam", "");
                marker.put("subject", "__EXAM__");
                marker.put("chapter", "");
                marker.put("folderType", "migration");
                marker.put("rrbFolderV3", true);
                marker.put("createdAt", com.google.firebase.firestore.FieldValue.serverTimestamp());
                markerRef.set(marker).addOnSuccessListener(done -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onSubjectChapterFolderResetComplete(true);");
                }).addOnFailureListener(error -> {
                    rrbFolderResetInProgress = false;
                    callJs("window.onSubjectChapterFolderResetComplete(false);");
                });
                return;
            }
            com.google.firebase.firestore.WriteBatch batch = firestore.batch();
            int end = Math.min(offset + 450, docs.size());
            for (int i = offset; i < end; i++) batch.delete(docs.get(i));
            batch.commit().addOnSuccessListener(done ->
                commitRrbSubjectChapterFolderReset(docs, end, markerRef)
            ).addOnFailureListener(error -> {
                rrbFolderResetInProgress = false;
                callJs("window.onSubjectChapterFolderResetComplete(false);");
            });
        }
"""
    java = java[:bridge_close] + "\n" + methods + "\n" + java[bridge_close:]
    JAVA.write_text(java, encoding="utf-8")
else:
    JAVA.write_text(java, encoding="utf-8")

html = HTML.read_text(encoding="utf-8")
marker = '<script id="rrb-subject-chapter-folder-reset-v2">'
if marker not in html:
    addon = r"""
<script id="rrb-subject-chapter-folder-reset-v2">
(function(){
 'use strict';
 function maybeReset(){
  const state=window.rrbQuestionAdminState||{};
  const bridge=window.RRBAuth;
  if(state.owner&&state.verified&&bridge&&typeof bridge.resetSubjectChapterFolders==='function'){
   bridge.resetSubjectChapterFolders();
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
 window.onSubjectChapterFolderResetComplete=function(ok){
  if(ok){
   window.dispatchEvent(new Event('rrb-folder-data-updated'));
   window.dispatchEvent(new Event('rrb-question-bank-updated'));
   if(typeof window.rrbRefreshSubjectChapterFolders==='function')window.rrbRefreshSubjectChapterFolders();
  }else{
   console.warn('Subject/chapter folder metadata reset did not complete; question records were not changed.');
  }
 };
})();
</script>
"""
    if "</body>" not in html:
        raise SystemExit("HTML closing body tag missing")
    html = html.replace("</body>", addon + "\n</body>", 1)
    HTML.write_text(html, encoding="utf-8")

assert "resetSubjectChapterFolders()" in JAVA.read_text(encoding="utf-8")
assert marker in HTML.read_text(encoding="utf-8")
print("PASS: owner-only, one-time Firebase folder metadata cleanup installed; questionBank documents and exam-folder metadata are untouched.")
