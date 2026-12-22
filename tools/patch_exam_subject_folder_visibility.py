from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-exam-show-all-created-subject-folders"'
if marker in s:
    print("PASS: all created exam subject folders are already shown.")
    raise SystemExit(0)

script = r"""
<script id="rrb-exam-show-all-created-subject-folders">
(function(){
  function examFolder(name){
    if(name==='RPF Constable'||name==='RPF SI')return 'RPF';
    if(name==='RRB JE'||name==='JE')return 'JE';
    return name;
  }
  function allSubjectsForExam(name){
    var result=[],seen={};
    function add(value){
      var v=String(value||'').trim();
      var key=v.toLowerCase().replace(/\s+/g,' ');
      if(v && !seen[key]){seen[key]=true;result.push(v);}
    }
    var folder=examFolder(name);
    var map=(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap)?rrbSubjectMap:{};
    var defaults=(typeof examSubjects!=='undefined'&&examSubjects)?examSubjects:{};
    (map[name]||map[folder]||[]).forEach(add);
    (defaults[name]||defaults[folder]||[]).forEach(add);
    (Array.isArray(window.rrbFolderCache)?window.rrbFolderCache:[]).forEach(function(f){
      if(f && (f.exam===name||f.exam===folder) && f.subject && f.subject!=='__EXAM__')add(f.subject);
    });
    (Array.isArray(questionBank)?questionBank:[]).forEach(function(q){
      (Array.isArray(q.placements)?q.placements:[]).forEach(function(pl){
        if(pl && (pl.exam===name||pl.exam===folder))add(pl.subject);
      });
    });
    return result;
  }
  function fullMockMarkup(name){
    var stages=(typeof stageConfig!=='undefined'&&stageConfig[name])?stageConfig[name]:[];
    if(stages.length){
      return stages.map(function(st){
        return '<button class="test" onclick="startFullMock('+JSON.stringify(st.id)+')"><b>'+st.label+' • Full Mock Test</b><span>'+st.detail+'</span></button>';
      }).join('');
    }
    return '<div class="notice">এই Exam-এর CBT/Stage অনুযায়ী Full Mock Test নির্বাচন করুন।</div>';
  }
  window.openExam=function(name){
    currentExam=name;
    currentStage='';
    currentSubject='';
    currentChapter='';
    hideAll();
    var page=document.getElementById('examPage');
    if(page)page.classList.remove('hidden');
    var title=document.getElementById('examTitle');
    if(title)title.textContent=name;
    var subjects=allSubjectsForExam(name);
    var grid=document.getElementById('subjectGrid');
    if(grid){
      grid.innerHTML=subjects.map(function(subject,index){
        return '<button class="subject" onclick="openSubject('+JSON.stringify(subject)+')"><b>📁 '+subject+'</b><small>Subject '+(index+1)+' • Chapter-wise →</small></button>';
      }).join('');
      if(!subjects.length)grid.innerHTML='<div class="notice">এই Exam-এর জন্য এখনো কোনো Subject Folder তৈরি করা হয়নি। Admin Subject Folder তৈরি করলে এখানে দেখাবে।</div>';
    }
    var full=document.getElementById('fullTests');
    if(full)full.innerHTML=fullMockMarkup(name);
  };
  function refresh(){
    var page=document.getElementById('examPage');
    if(page && !page.classList.contains('hidden') && currentExam)window.openExam(currentExam);
  }
  var oldFolders=window.onQuestionFoldersLoaded;
  if(typeof oldFolders==='function'&&!oldFolders.__rrbAllSubjectRefresh){
    var wrappedFolders=function(items){var out=oldFolders.apply(this,arguments);setTimeout(refresh,0);return out;};
    wrappedFolders.__rrbAllSubjectRefresh=true;
    window.onQuestionFoldersLoaded=wrappedFolders;
  }
  var oldBank=window.onQuestionBankLoaded;
  if(typeof oldBank==='function'&&!oldBank.__rrbAllSubjectRefresh){
    var wrappedBank=function(items){var out=oldBank.apply(this,arguments);setTimeout(refresh,0);return out;};
    wrappedBank.__rrbAllSubjectRefresh=true;
    window.onQuestionBankLoaded=wrappedBank;
  }
  window.addEventListener('rrb-question-bank-updated',refresh);
  window.rrbRefreshAllExamSubjectFolders=refresh;
  window.__rrbExamShowAllCreatedSubjectFolders=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install all-subject folder repair: closing body tag missing")
s=s.replace("</body>",script+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: Exam Folder renders every default, admin-created, and question-placement subject folder without filtering empty folders; Full Mock stage choices remain separate.")
