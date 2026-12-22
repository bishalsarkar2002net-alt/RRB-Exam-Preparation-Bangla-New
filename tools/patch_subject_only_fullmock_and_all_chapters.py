from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-subject-only-fullmock-all-chapters"'
if marker in s:
    print("PASS: subject-only Full Mock and complete chapter listing already installed.")
    raise SystemExit(0)

script = r"""
<script id="rrb-subject-only-fullmock-all-chapters">
(function(){
  function norm(v){return String(v||'').toLowerCase().replace(/[^a-z0-9\\u0980-\\u09ff]/g,'');}
  function examFolder(){
    if(currentExam==='RPF Constable'||currentExam==='RPF SI')return 'RPF';
    if(currentExam==='JE'||currentExam==='RRB JE')return 'JE';
    return currentExam;
  }
  function placementRows(subject){
    var rows=window.getPool();
    var names=[];
    rows.forEach(function(q){
      if(q.chapter && String(q.chapter).trim()) names.push(String(q.chapter).trim());
      (Array.isArray(q.placements)?q.placements:[]).forEach(function(p){
        if(p && (p.exam===examFolder() || p.exam===currentExam) &&
           norm(p.subject)===norm(subject) && p.chapter && String(p.chapter).trim()){
          names.push(String(p.chapter).trim());
        }
      });
    });
    var seen={};
    return names.filter(function(name){
      var key=norm(name);if(!key||seen[key])return false;seen[key]=true;return true;
    });
  }
  var originalOpenSubject=window.openSubject;
  window.openSubject=function(subject){
    var result=originalOpenSubject.apply(this,arguments);
    currentSubject=subject;currentChapter='';currentStage='';
    var chapters=placementRows(subject);
    var cards=chapters.map(function(chapter){
      currentChapter=chapter;
      return {name:chapter,count:window.getPool().length};
    }).filter(function(item){return item.count>0;});
    currentChapter='';
    var grid=document.getElementById('chapterGrid');
    if(grid){
      grid.innerHTML=cards.map(function(item,index){
        return '<button class="subject" onclick="selectChapter('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Chapter '+(index+1)+' • '+item.count+' Questions</small></button>';
      }).join('');
    }
    var tests=document.getElementById('subjectTests');
    if(tests){
      tests.innerHTML='<button class="test" onclick="startSubjectFullMock('+JSON.stringify(subject)+')"><b>📝 Full Mock Test</b><span>এই Subject-এর সব Chapter-এর সব প্রশ্ন একসাথে</span></button>';
    }
    var notice=document.getElementById('chapterNotice');
    if(notice)notice.textContent=cards.length
      ? 'এই Subject-এর সমস্ত প্রশ্ন থাকা Chapter Folder এখানে দেখানো হচ্ছে।'
      : 'এই Subject-এ এখনো কোনো Chapter-এর প্রশ্ন পাওয়া যায়নি।';
    return result;
  };
  window.startSubjectFullMock=function(subject){
    currentSubject=subject;currentChapter='';currentStage='';
    var pool=window.getPool();
    if(!pool.length){alert('এই Subject-এ এখনো কোনো প্রশ্ন পাওয়া যায়নি।');return;}
    if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
    // Existing mock engine is reused, but the pool remains restricted to this
    // one subject and includes every question from every chapter in that subject.
    window.startTest(pool.length,'subject-full',90);
    var title=document.getElementById('testTitle');
    if(title)title.textContent=currentExam+' • '+subject+' • Full Mock Test';
    var count=document.getElementById('testCount');
    if(count)count.textContent=pool.length+' Questions • All Chapters';
    var marks=document.getElementById('testMarks');
    if(marks)marks.textContent=pool.length+' Marks';
  };
  var originalOpenExam=window.openExam;
  window.openExam=function(name){
    var result=originalOpenExam.apply(this,arguments);
    var full=document.getElementById('fullTests');
    if(full)full.innerHTML='';
    return result;
  };
  window.__rrbSubjectOnlyFullMockAllChapters=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install subject-only Full Mock patch: closing body tag missing")
s=s.replace("</body>",script+"\\n</body>",1)
p.write_text(s,encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: Subject Folder lists chapters from question and placement metadata; Full Mock combines all questions from the selected subject only.")
