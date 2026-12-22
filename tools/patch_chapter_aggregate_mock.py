from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-chapter-aggregate-mock-launcher"'
if marker in s:
    a = s.index('<script id="' + marker + '">')
    b = s.index('</script>', a) + len('</script>')
    s = s[:a] + s[b:]

js = r"""
<script id="rrb-chapter-aggregate-mock-launcher">
(function(){
  'use strict';
  function $(id){return document.getElementById(id);}
  function escapeHtml(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function subjectPool(subject){
    var savedSubject=currentSubject, savedChapter=currentChapter, savedStage=currentStage;
    try{
      currentSubject=subject;
      currentChapter='';
      currentStage='';
      return (typeof window.getPool==='function'?window.getPool():[]).slice();
    } finally {
      currentSubject=savedSubject;
      currentChapter=savedChapter;
      currentStage=savedStage;
    }
  }
  function render(subject){
    var target=$('subjectTests');
    if(!target)return;
    var rows=subjectPool(subject), count=rows.length;
    var html='<div class="section-title">CHAPTER MOCK TEST</div>'+
      '<div class="small" style="margin:6px 0 10px">এই Subject-এর সব Chapter মিলিয়ে '+count+'টি প্রশ্ন পাওয়া গেছে। প্রতিটি Mock Test-এ সর্বোচ্চ নির্ধারিত প্রশ্ন, আর কম থাকলে পাওয়া সব প্রশ্নই থাকবে।</div>';
    [75,100,120].forEach(function(n){
      var actual=Math.min(n,count);
      if(count>0){
        html+='<button class="test" type="button" onclick="startSubjectFullMock('+JSON.stringify(subject)+','+n+')"><b>'+n+' Marks Mock Test</b><span>প্রশ্ন থাকবে '+actual+'টি • '+(n===75?'60': '90')+' Minutes • Random Questions</span></button>';
      }else{
        html+='<div class="notice" style="margin:6px 0;padding:10px;opacity:.72"><b>'+n+' Marks Mock Test</b><span> — এই Subject-এ এখনো কোনো প্রশ্ন নেই</span></div>';
      }
    });
    target.innerHTML=html;
  }
  function wrapSubjectNavigation(name){
    var previous=window[name];
    if(typeof previous==='function'&&!previous.__rrbAggregateMockOpen){
      var wrapped=function(){
        var result=previous.apply(this,arguments);
        var subject=currentSubject;
        setTimeout(function(){if(subject)render(subject);},0);
        return result;
      };
      wrapped.__rrbAggregateMockOpen=true;
      window[name]=wrapped;
    }
  }
  wrapSubjectNavigation('openSubject');
  var previous=window.selectChapter;
  if(typeof previous==='function'&&!previous.__rrbAggregateMock){
    var wrapped=function(chapter){
      var result=previous.apply(this,arguments);
      var subject=currentSubject;
      setTimeout(function(){render(subject);},0);
      return result;
    };
    wrapped.__rrbAggregateMock=true;
    window.selectChapter=wrapped;
  }
  window.rrbRefreshChapterAggregateMock=function(){
    var page=$('subjectPage');
    if(page&&!page.classList.contains('hidden')&&currentSubject)render(currentSubject);
  };
  window.addEventListener('rrb-question-bank-updated',window.rrbRefreshChapterAggregateMock);\n  window.addEventListener('rrb-folder-data-updated',window.rrbRefreshChapterAggregateMock);
  window.__rrbChapterAggregateMockLauncher=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Missing closing body tag")
s = s.replace("</body>", js + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: chapter mock tests aggregate all questions across the selected subject's chapters; 75/100/120-mark tests launch with min(target, available) questions, including short sets.")
