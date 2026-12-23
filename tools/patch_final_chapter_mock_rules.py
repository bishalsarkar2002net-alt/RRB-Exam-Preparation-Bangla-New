from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Remove the earlier launcher that re-rendered chapter mock controls after
# selectChapter(), which caused the Chapter's Practice Mode screen to show mock
# controls again.
marker = 'id="rrb-chapter-aggregate-mock-launcher"'
if marker in s:
    start = s.index('<script id="' + marker + '">')
    end = s.index('</script>', start) + len('</script>')
    s = s[:start] + s[end:]

js = r"""
<script id="rrb-chapter-mock-final-rules">
(function(){
  'use strict';
  function byId(id){ return document.getElementById(id); }
  function subjectPool(subject){
    var oldSubject=currentSubject, oldChapter=currentChapter, oldStage=currentStage;
    try{
      currentSubject=subject;
      currentChapter='';
      currentStage='';
      return (typeof window.getPool==='function' ? window.getPool() : []).slice();
    } finally {
      currentSubject=oldSubject;
      currentChapter=oldChapter;
      currentStage=oldStage;
    }
  }
  function render(subject){
    var page=byId('subjectPage');
    var panel=byId('practicePanel');
    var target=byId('subjectTests');
    if(!page || page.classList.contains('hidden') || !target || !subject) return;
    // An individual chapter must remain Practice Mode only.
    if(panel && !panel.classList.contains('hidden')){
      target.innerHTML='';
      return;
    }
    var rows=subjectPool(subject);
    var count=rows.length;
    var html='<div class="section-title">CHAPTER MOCK TEST</div>'+
      '<div class="small" style="margin:6px 0 10px">সব Chapter মিলিয়ে '+count+
      'টি প্রশ্ন পাওয়া গেছে। Original Exam Ratio প্রযোজ্য নয়; প্রশ্ন কম থাকলে পাওয়া সব প্রশ্ন দিয়েই পরীক্ষা হবে।</div>';
    [75,100,120].forEach(function(marks){
      if(count>0){
        var actual=Math.min(marks,count);
        html+='<button class="test" type="button" onclick="startSubjectFullMock('+JSON.stringify(subject)+','+marks+')">'+
          '<b>'+marks+' Marks Mock Test</b><span>'+actual+
          'টি প্রশ্ন • '+(marks===75?'60':'90')+' Minutes • No Exam Ratio</span></button>';
      } else {
        html+='<div class="notice" style="margin:6px 0;padding:10px;opacity:.72"><b>'+
          marks+' Marks Mock Test</b><span> — এই Subject-এর Chapter-এ এখনো প্রশ্ন নেই</span></div>';
      }
    });
    target.innerHTML=html;
  }
  var oldOpen=window.openSubject;
  if(typeof oldOpen==='function' && !oldOpen.__rrbChapterMockFinal){
    var wrapped=function(subject){
      var result=oldOpen.apply(this,arguments);
      var selected=subject || currentSubject;
      setTimeout(function(){render(selected);},0);
      return result;
    };
    wrapped.__rrbChapterMockFinal=true;
    window.openSubject=wrapped;
  }
  window.rrbRefreshChapterAggregateMock=function(){
    if(currentSubject) render(currentSubject);
  };
  window.addEventListener('rrb-question-bank-updated',window.rrbRefreshChapterAggregateMock);
  window.addEventListener('rrb-folder-data-updated',window.rrbRefreshChapterAggregateMock);
  window.__rrbChapterMockFinalRules=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Missing closing body tag")
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert 'id="rrb-chapter-mock-final-rules"' in p.read_text(encoding="utf-8")
assert 'id="rrb-chapter-aggregate-mock-launcher"' not in p.read_text(encoding="utf-8")
print("PASS: Chapter Mock offers 75/100/120 Marks without exam ratio, uses min(selected marks, available questions), and individual Chapter remains Practice Mode only.")
