from pathlib import Path
import re

HTML = Path("app/src/main/assets/index.html")
JAVA = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
h = HTML.read_text(encoding="utf-8")
j = JAVA.read_text(encoding="utf-8")

# Keep the online Firestore Question Bank intact, but never import it into the
# installed app. Also clear bundled/local question data so stale nested folders
# cannot be reconstructed from the APK.
if "rrb-question-bank-app-import-disabled-v1" not in h:
    addon = r"""
<script id="rrb-question-bank-app-import-disabled-v1">
(function(){
 'use strict';
 try {
  if (typeof questionBank !== 'undefined' && Array.isArray(questionBank)) {
   questionBank.length = 0;
  }
 } catch(e) { console.warn('Could not clear bundled question data', e); }
 window.rrbQuestionBankAppImportDisabled = true;
 window.onQuestionBankLoaded = function(){ 
  if (typeof questionBank !== 'undefined' && Array.isArray(questionBank)) questionBank.length = 0;
  if (typeof window.rrbRefreshSubjectChapterFolders === 'function') window.rrbRefreshSubjectChapterFolders();
 };
 window.applyLiveContent = function(data){
  if (!data || typeof data !== 'object') return false;
  window.liveContentData = {
   version:Number(data.version)||0,
   updatedAt:data.updatedAt||'',
   questions:[],
   currentAffairs:[],
   notifications:Array.isArray(data.notifications)?data.notifications:[]
  };
  if (typeof renderNotifications === 'function') renderNotifications();
  return true;
 };
})();
</script>
"""
    if "</body>" not in h:
        raise SystemExit("HTML closing body tag missing")
    h = h.replace("</body>", addon + "\n</body>", 1)
HTML.write_text(h, encoding="utf-8")

def close_brace(src, opening):
    depth=0; quote=None; escaped=False
    for i in range(opening,len(src)):
        ch=src[i]
        if quote:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch==quote: quote=None
            continue
        if ch in ('"', "'"): quote=ch
        elif ch=="{":
            depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return i
    return -1

bridge=re.search(r"private\s+class\s+FirebaseBridge\b",j)
if not bridge: raise SystemExit("FirebaseBridge class not found")
bo=j.find("{",bridge.start()); bc=close_brace(j,bo)
if bc<0: raise SystemExit("FirebaseBridge braces invalid")
m=re.search(r"public\s+void\s+loadQuestionBank\s*\(\s*\)\s*\{",j[bo:bc])
if not m: raise SystemExit("loadQuestionBank method not found")
start=bo+m.start(); op=j.find("{",start); end=close_brace(j,op)
if end<0 or end>bc: raise SystemExit("loadQuestionBank body invalid")
replacement=r"""public void loadQuestionBank() {
            runOnUiThread(() -> {
                if (rrbQuestionBankListener != null) {
                    rrbQuestionBankListener.remove();
                    rrbQuestionBankListener = null;
                }
                callJs("window.onQuestionBankLoaded([],false);");
            });
        }"""
j=j[:start]+replacement+j[end+1:]
JAVA.write_text(j,encoding="utf-8")
assert "rrb-question-bank-app-import-disabled-v1" in HTML.read_text(encoding="utf-8")
assert "window.onQuestionBankLoaded([],false);" in JAVA.read_text(encoding="utf-8")
print("PASS: app-side Question Bank import disabled; online Firestore questionBank collection is untouched.")
