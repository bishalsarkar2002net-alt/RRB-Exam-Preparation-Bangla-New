from pathlib import Path

p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
marker='id="rrb-hide-empty-folder-question-label"'
if marker in s:
    print("PASS: empty Questions 0 folder label suppression already installed.")
    raise SystemExit(0)
js=r"""
<script id="rrb-hide-empty-folder-question-label">
(function(){
  function clean(){
    document.querySelectorAll('#examGrid button.subject small,#subjectGrid button.subject small,#chapterGrid button.subject small,.subject-list button.subject small').forEach(function(el){
      var value=String(el.textContent||'').replace(/\s+/g,' ').trim();
      // Hide only the redundant empty counter. Keep labels such as "Chapter 2 • 0 Questions".
      if(/^Questions\s*0$/i.test(value)){
        el.setAttribute('data-rrb-empty-question-count','1');
        el.style.setProperty('display','none','important');
      }
    });
  }
  var queued=false;
  var observer=new MutationObserver(function(){
    if(queued)return;
    queued=true;
    Promise.resolve().then(function(){queued=false;clean();});
  });
  function init(){
    ['examGrid','subjectGrid','chapterGrid'].forEach(function(id){
      var el=document.getElementById(id);
      if(el)observer.observe(el,{childList:true,subtree:true,characterData:true});
    });
    clean();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
  window.addEventListener('rrb-question-bank-updated',clean);
  window.addEventListener('rrb-folder-data-updated',clean);
  window.rrbHideEmptyQuestionLabels=clean;
})();
</script>
"""
if "</body>" not in s: raise SystemExit("Missing body close")
s=s.replace("</body>",js+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("PASS: redundant Questions 0 labels hidden; numbered chapter question counts preserved.")

# Included in the final verified APK build.
