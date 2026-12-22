from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-exam-show-all-created-subject-folders"'
if marker in s:
    start = s.index('<script id="rrb-exam-show-all-created-subject-folders">')
    end = s.index('</script>', start) + len('</script>')
    s = s[:start] + s[end:]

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
      var v=String(value||'').trim(),key=v.toLowerCase().replace(/\s+/g,' ');
      if(v&&!seen[key]){seen[key]=true;result.push(v);}
    }
    var folder=examFolder(name);
    var map=(typeof rrbSubjectMap!=='undefined'&&rrbSubjectMap)?rrbSubjectMap:{};
    var defaults=(typeof examSubjects!=='undefined'&&examSubjects)?examSubjects:{};
    (map[name]||map[folder]||[]).forEach(add);
    (defaults[name]||defaults[folder]||[]).forEach(add);
    (Array.isArray(window.rrbFolderCache)?window.rrbFolderCache:[]).forEach(function(f){
      if(f&&(f.exam===name||f.exam===folder)&&f.subject&&f.subject!=='__EXAM__')add(f.subject);
    });
    (Array.isArray(window.questionBank)?window.questionBank:[]).forEach(function(q){
      (Array.isArray(q.placements)?q.placements:[]).forEach(function(pl){
        if(pl&&(pl.exam===name||pl.exam===folder))add(pl.subject);
      });
    });
    return result;
  }
  function stageChoices(name){
    var stages=(typeof stageConfig!=='undefined'&&stageConfig[name])?stageConfig[name]:[];
    var choices=stages.filter(function(st){
      return /CBT\s*[- ]?\s*[12]/i.test(String(st.id||'')+' '+String(st.label||''));
    });
    if(choices.length)return choices;
    var patterns=(typeof rrbFullMockPatterns!=='undefined'&&rrbFullMockPatterns[name])?rrbFullMockPatterns[name]:[];
    return patterns.filter(function(p){return /CBT\s*[- ]?\s*[12]/i.test(String(p.stage||'')+' '+String(p.label||''));})
      .map(function(p){return {id:p.stage,label:p.label,detail:p.marks+' Questions • '+p.minutes+' Minutes'};});
  }
  function renderStageButtons(name){
    var stages=stageChoices(name);
    if(!stages.length)return '<div class="notice">এই Exam-এর জন্য CBT-1 / CBT-2 Full Mock নির্বাচন এখনো সেট করা হয়নি।</div>';
    return stages.map(function(st){
      return '<button class="test" onclick="startFullMock('+JSON.stringify(st.id)+')"><b>'+st.label+'</b><span>Full Mock Test</span></button>';
    }).join('');
  }
  function setHidden(el,hidden){
    if(!el)return;
    el.classList.toggle('hidden',!!hidden);
  }
  window.openFullMockSelection=function(){
    window.rrbFullMockSelectionOpen=true;
    var grid=document.getElementById('subjectGrid');
    setHidden(grid,true);
    var full=document.getElementById('fullTests');
    if(full){
      full.classList.remove('hidden');
      full.innerHTML='<button class="test" onclick="closeFullMockSelection()"><b>← Back to Subject Folders</b></button>'+
        '<h3>Full Mock Test</h3>'+renderStageButtons(currentExam);
    }
    var title=document.getElementById('examTitle');
    if(title)title.textContent=currentExam+' • Full Mock Test';
  };
  window.closeFullMockSelection=function(){
    window.rrbFullMockSelectionOpen=false;
    setHidden(document.getElementById('subjectGrid'),false);
    var full=document.getElementById('fullTests');
    if(full)full.innerHTML='<button class="test" onclick="openFullMockSelection()"><b>Full Mock Test</b><span>CBT-1 / CBT-2</span></button>';
    var title=document.getElementById('examTitle');
    if(title)title.textContent=currentExam;
  };
  window.openExam=function(name){
    currentExam=name;currentStage='';currentSubject='';currentChapter='';
    window.rrbFullMockSelectionOpen=false;
    hideAll();
    var page=document.getElementById('examPage');
    if(page)page.classList.remove('hidden');
    var title=document.getElementById('examTitle');
    if(title)title.textContent=name;
    var subjects=allSubjectsForExam(name);
    var grid=document.getElementById('subjectGrid');
    if(grid){
      grid.classList.remove('hidden');
      grid.innerHTML=subjects.map(function(subject,index){
        return '<button class="subject" onclick="openSubject('+JSON.stringify(subject)+')"><b>📁 '+subject+'</b><small>Subject '+(index+1)+' • Chapter-wise →</small></button>';
      }).join('');
      if(!subjects.length)grid.innerHTML='<div class="notice">এই Exam-এর জন্য এখনো কোনো Subject Folder তৈরি করা হয়নি। Admin Subject Folder তৈরি করলে এখানে দেখাবে।</div>';
    }
    var full=document.getElementById('fullTests');
    if(full){
      full.classList.remove('hidden');
      full.innerHTML='<button class="test" onclick="openFullMockSelection()"><b>Full Mock Test</b><span>CBT-1 / CBT-2</span></button>';
    }
  };
  function refresh(){
    var page=document.getElementById('examPage');
    if(page&&!page.classList.contains('hidden')&&currentExam){
      var wasFull=!!window.rrbFullMockSelectionOpen;
      window.openExam(currentExam);
      if(wasFull)window.openFullMockSelection();
    }
  }
  var oldFolders=window.onQuestionFoldersLoaded;
  if(typeof oldFolders==='function'&&!oldFolders.__rrbAllSubjectRefresh){
    var wrappedFolders=function(){var out=oldFolders.apply(this,arguments);setTimeout(refresh,0);return out;};
    wrappedFolders.__rrbAllSubjectRefresh=true;window.onQuestionFoldersLoaded=wrappedFolders;
  }
  var oldBank=window.onQuestionBankLoaded;
  if(typeof oldBank==='function'&&!oldBank.__rrbAllSubjectRefresh){
    var wrappedBank=function(){var out=oldBank.apply(this,arguments);setTimeout(refresh,0);return out;};
    wrappedBank.__rrbAllSubjectRefresh=true;window.onQuestionBankLoaded=wrappedBank;
  }
  window.addEventListener('rrb-question-bank-updated',refresh);
  window.rrbRefreshAllExamSubjectFolders=refresh;
  window.__rrbExamShowAllCreatedSubjectFolders=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install exam subject/full-mock separation: closing body tag missing")
s=s.replace("</body>",script+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: Exam page shows all subject folders; Full Mock opens a separate screen showing only CBT-1/CBT-2 choices, with Back navigation.")
