from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-subject-chapter-navigation-repair"'
if marker not in s:
    patch = r"""
<script id="rrb-subject-chapter-navigation-repair">
(function(){
  function textOfFolderButton(button){
    var label = button.querySelector('b');
    var value = label ? label.textContent : button.textContent;
    return String(value || '').replace(/^\s*[📁📂]\s*/, '').trim();
  }
  function bindFolderGrid(id, openFolder){
    var grid = document.getElementById(id);
    if (!grid || grid.__rrbFolderNavigationBound) return;
    grid.__rrbFolderNavigationBound = true;
    grid.addEventListener('click', function(event){
      var button = event.target && event.target.closest ? event.target.closest('button.subject') : null;
      if (!button || !grid.contains(button)) return;
      var name = textOfFolderButton(button);
      if (!name) return;
      event.preventDefault();
      event.stopPropagation();
      if (typeof event.stopImmediatePropagation === 'function') event.stopImmediatePropagation();
      openFolder(name);
    }, true);
  }
  function bind(){
    bindFolderGrid('subjectGrid', function(name){
      if (typeof window.openSubject === 'function') window.openSubject(name);
    });
    bindFolderGrid('chapterGrid', function(name){
      if (typeof window.selectChapter === 'function') window.selectChapter(name);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind, {once:true});
  else bind();
  var observerRoot = document.getElementById('examPage') || document.body;
  if (window.MutationObserver && observerRoot) {
    var observer = new MutationObserver(bind);
    observer.observe(observerRoot, {childList:true, subtree:true});
  }
  window.__rrbSubjectChapterNavigationRepair = true;
})();
</script>
"""
    if "</body>" not in s: raise SystemExit("Cannot inject navigation repair: </body> not found")
    s = s.replace("</body>", patch + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
html = p.read_text(encoding="utf-8")
assert marker in html
assert "bindFolderGrid('subjectGrid'" in html
assert "bindFolderGrid('chapterGrid'" in html
print("PASS: Subject and chapter folder buttons have delegated, capture-phase navigation handlers.")
