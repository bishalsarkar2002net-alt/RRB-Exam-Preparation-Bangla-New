from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = "rrb-live-chapter-question-counts"
if marker in s:
    print("PASS: live chapter question counts already installed.")
    raise SystemExit(0)

script = r"""
<script id="rrb-live-chapter-question-counts">
(function(){
 function chapterCount(subject, chapter){
  const exam = (typeof currentExam !== 'undefined' ? currentExam : '');
  const folder = (exam === 'RPF Constable' || exam === 'RPF SI') ? 'RPF' : exam;
  const bank = (typeof questionBank !== 'undefined' && Array.isArray(questionBank)) ? questionBank : [];
  return bank.filter(q => {
   const folders = Array.isArray(q.folders) ? q.folders : [];
   if (!folders.includes(folder)) return false;
   if (String(q.subject || '').trim().toLowerCase() !== String(subject || '').trim().toLowerCase()) return false;
   if (String(q.chapter || '').trim().toLowerCase() !== String(chapter || '').trim().toLowerCase()) return false;
   if (q.reviewRequired) return false;
   const source = String(q.exam || '');
   if (exam === 'RPF Constable' && !/RPF\s+Constable/i.test(source)) return false;
   if (exam === 'RPF SI' && !/RPF\s+SI/i.test(source)) return false;
   if (exam === 'NTPC G' && /NTPC\s+UG/i.test(source)) return false;
   if (exam === 'NTPC UG' && /NTPC\s+GRADUATE/i.test(source)) return false;
   return true;
  }).length;
 }
 function refresh(){
  const grid = document.getElementById('chapterGrid');
  if (!grid) return;
  const subject = (typeof currentSubject !== 'undefined' ? currentSubject : '');
  Array.from(grid.querySelectorAll('button.subject')).forEach((button, index) => {
   const chapterNode = button.querySelector('b');
   const chapter = chapterNode ? chapterNode.textContent.replace(/^📁\s*/, '').trim() : '';
   if (!chapter) return;
   const small = button.querySelector('small');
   if (small) { const label = 'Chapter ' + (index + 1) + ' • ' + chapterCount(subject, chapter) + ' Questions'; if (small.textContent !== label) small.textContent = label; }
  });
 }
 function install(){
  if (typeof window.openSubject === 'function' && !window.openSubject.__rrbCountWrapped){
   const original = window.openSubject;
   const wrapped = function(subject){
    const result = original.apply(this, arguments);
    refresh();
    Promise.resolve().then(refresh);
    return result;
   };
   wrapped.__rrbCountWrapped = true;
   window.openSubject = wrapped;
  }
  refresh();
 }
 if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install, {once:true});
 else install();
 const observer = new MutationObserver(() => {
  if (window.__rrbChapterCountRefreshQueued) return;
  window.__rrbChapterCountRefreshQueued = true;
  Promise.resolve().then(() => { window.__rrbChapterCountRefreshQueued = false; refresh(); });
 });
 const observedGrid = document.getElementById('chapterGrid');
 if (observedGrid) observer.observe(observedGrid, {childList:true, subtree:true});
 window.addEventListener('rrb-question-bank-updated', refresh);
 window.rrbRefreshChapterQuestionCounts = refresh;
})();
</script>
"""
if "</body>" in s:
    s = s.replace("</body>", script + "\n</body>", 1)
else:
    s += "\n" + script

p.write_text(s, encoding="utf-8")
print("PASS: chapter folders display live question counts and refresh after question-bank updates.")
