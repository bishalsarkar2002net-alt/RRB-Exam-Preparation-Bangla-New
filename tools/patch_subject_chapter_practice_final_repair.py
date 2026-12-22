from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-subject-chapter-practice-final-repair"'
if marker in s:
    print("PASS: final subject/chapter practice repair already installed.")
    raise SystemExit(0)

script = r"""
<script id="rrb-subject-chapter-practice-final-repair">
(function(){
  function norm(v){return String(v||'').toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]/g,'');}
  function folderForExam(){
    return (currentExam==='RPF Constable'||currentExam==='RPF SI')?'RPF':currentExam;
  }
  function placementsOf(q){return Array.isArray(q&&q.placements)?q.placements:[];}
  function belongsToExam(q){
    var folder=folderForExam(), placements=placementsOf(q);
    var tagged=(Array.isArray(q&&q.folders)&&q.folders.indexOf(folder)>=0) ||
      placements.some(function(p){return p && (p.exam===folder || p.exam===currentExam);});
    if(!tagged)return false;
    var source=String(q.exam||'');
    if(currentExam==='RPF Constable' && !/RPF\s+Constable/i.test(source) && !placements.some(function(p){return p&&p.exam===folder;}))return false;
    if(currentExam==='RPF SI' && !/RPF\s+SI/i.test(source) && !placements.some(function(p){return p&&p.exam===folder;}))return false;
    if(currentExam==='NTPC G' && /NTPC\s+UG/i.test(source))return false;
    if(currentExam==='NTPC UG' && /NTPC\s+GRADUATE|NTPC\s+G\b/i.test(source))return false;
    if(currentStage && q.stage && norm(q.stage)!==norm(currentStage))return false;
    return true;
  }
  function hasSubject(q,subject){
    var wanted=norm(subject);
    if(norm(q.subject)===wanted)return true;
    return placementsOf(q).some(function(p){
      return p && (p.exam===folderForExam() || p.exam===currentExam) && norm(p.subject)===wanted;
    });
  }
  function hasChapter(q,subject,chapter){
    var wanted=norm(chapter);
    if(norm(q.chapter)===wanted && (!q.subject || norm(q.subject)===norm(subject)))return true;
    return placementsOf(q).some(function(p){
      return p && (p.exam===folderForExam() || p.exam===currentExam) &&
        norm(p.subject)===norm(subject) && norm(p.chapter)===wanted;
    });
  }
  function examRows(){
    return (Array.isArray(questionBank)?questionBank:[]).filter(function(q){return q && !q.reviewRequired && belongsToExam(q);});
  }
  window.getPool=function(){
    return examRows().filter(function(q){
      if(currentSubject && !hasSubject(q,currentSubject))return false;
      if(currentChapter && !hasChapter(q,currentSubject,currentChapter))return false;
      return true;
    });
  };
  function subjectsForExam(){
    var map=(typeof rrbSubjectMap!=='undefined' && rrbSubjectMap) ? rrbSubjectMap : {};
    return map[currentExam] || map[folderForExam()] || [];
  }
  window.openExam=function(name){
    currentExam=name;currentStage='';currentSubject='';currentChapter='';
    hideAll();
    document.getElementById('examPage').classList.remove('hidden');
    document.getElementById('examTitle').textContent=name;
    var cards=subjectsForExam().map(function(subject){
      currentSubject=subject;currentChapter='';
      return {name:subject,count:window.getPool().length};
    }).filter(function(item){return item.count>0;});
    currentSubject='';currentChapter='';
    document.getElementById('subjectGrid').innerHTML=cards.map(function(item,i){
      return '<button class="subject" onclick="openSubject('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Subject '+(i+1)+' • '+item.count+' Questions → Chapters</small></button>';
    }).join('');
    if(!cards.length)document.getElementById('subjectGrid').innerHTML='<div class="notice">এই পরীক্ষার জন্য এখনো কোনো প্রশ্ন পাওয়া যায়নি। Admin প্রশ্ন যোগ করলে Sync হওয়ার পর Subject Folder এখানে দেখা যাবে।</div>';
    document.getElementById('fullTests').innerHTML='<button class="subject" onclick="openFullMockFolder()"><b>📝 Full Mock Test</b><small>All available subjects together</small></button>';
  };
  window.openSubject=function(subject){
    currentSubject=subject;currentChapter='';currentStage='';
    hideAll();
    document.getElementById('subjectPage').classList.remove('hidden');
    var panel=document.getElementById('practicePanel');if(panel)panel.classList.add('hidden');
    document.getElementById('subjectTitle').textContent=currentExam+' • '+subject;
    var rows=window.getPool(), names=[];
    rows.forEach(function(q){
      if(q.chapter && String(q.chapter).trim())names.push(String(q.chapter).trim());
      placementsOf(q).forEach(function(p){
        if(p && norm(p.subject)===norm(subject) && p.chapter && String(p.chapter).trim())names.push(String(p.chapter).trim());
      });
    });
    var seen={};
    var chapters=names.filter(function(n){var k=norm(n);if(!k||seen[k])return false;seen[k]=true;return true;});
    var cards=chapters.map(function(chapter){
      currentChapter=chapter;
      return {name:chapter,count:window.getPool().length};
    }).filter(function(x){return x.count>0;});
    currentChapter='';
    document.getElementById('chapterGrid').innerHTML=cards.map(function(item,i){
      return '<button class="subject" onclick="selectChapter('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Chapter '+(i+1)+' • '+item.count+' Questions</small></button>';
    }).join('');
    document.getElementById('subjectTests').innerHTML='';
    document.getElementById('chapterNotice').textContent=cards.length?'প্রশ্ন থাকা Chapter Folder নির্বাচন করুন।':'এই Subject-এ এখনো কোনো Chapter প্রশ্ন পাওয়া যায়নি।';
  };
  var practiceList=[], practiceAt=0, practiceChosen={};
  function renderPractice(){
    var q=practiceList[practiceAt];if(!q)return;
    document.getElementById('practiceProgress').textContent='Question '+(practiceAt+1)+' of '+practiceList.length+' • No Timer';
    document.getElementById('practiceQuestion').textContent=q.question||'';
    var wrap=document.getElementById('practiceOptions');wrap.innerHTML='';
    ['A','B','C','D'].forEach(function(k){
      var b=document.createElement('button'), selected=practiceChosen[q.id]||'';
      b.className='option'+(selected?(k===q.answer?' correct':(k===selected?' wrong':'')):'');
      b.style.display='block';b.style.width='100%';b.style.textAlign='left';b.style.margin='8px 0';
      b.textContent=k+'. '+((q.options&&q.options[k])||'');
      b.addEventListener('click',function(){
        if(practiceChosen[q.id])return;
        practiceChosen[q.id]=k;renderPractice();
      });
      wrap.appendChild(b);
    });
    var prev=document.getElementById('practicePanel').querySelector('button[onclick="practicePrevious()"]');
    var next=document.getElementById('practicePanel').querySelector('button[onclick="practiceNext()"]');
    if(prev)prev.disabled=practiceAt===0;
    if(next)next.disabled=practiceAt===practiceList.length-1;
  }
  window.startPracticeMode=function(){
    practiceList=window.getPool();practiceAt=0;practiceChosen={};
    if(!practiceList.length){alert('এই Chapter-এ কোনো প্রশ্ন পাওয়া যায়নি।');return;}
    var panel=document.getElementById('practicePanel');
    panel.classList.remove('hidden');
    document.getElementById('subjectTests').innerHTML='';
    renderPractice();
    panel.scrollIntoView({behavior:'smooth',block:'start'});
  };
  window.practicePrevious=function(){if(practiceAt>0){practiceAt--;renderPractice();}};
  window.practiceNext=function(){if(practiceAt<practiceList.length-1){practiceAt++;renderPractice();}};
  window.selectChapter=function(chapter){
    currentChapter=chapter;currentStage='';
    var pool=window.getPool();
    if(!pool.length){document.getElementById('chapterNotice').textContent='এই Chapter-এ কোনো প্রশ্ন পাওয়া যায়নি।';return;}
    window.startPracticeMode();
  };
  window.rrbRefreshSubjectChapterFolders=function(){
    var examPage=document.getElementById('examPage'), subjectPage=document.getElementById('subjectPage');
    if(examPage && !examPage.classList.contains('hidden'))window.openExam(currentExam);
    else if(subjectPage && !subjectPage.classList.contains('hidden'))window.openSubject(currentSubject);
  };
  window.addEventListener('rrb-question-bank-updated',window.rrbRefreshSubjectChapterFolders);
  var oldApply=window.applyLiveContent;
  if(typeof oldApply==='function'&&!oldApply.__rrbFinalFolderRefresh){
    var wrapped=function(data){var result=oldApply.apply(this,arguments);window.rrbRefreshSubjectChapterFolders();return result;};
    wrapped.__rrbFinalFolderRefresh=true;window.applyLiveContent=wrapped;
  }
  window.__rrbSubjectChapterPracticeFinalRepair=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install final subject/chapter repair: closing body tag missing")
s=s.replace("</body>",script+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: subject and chapter discovery includes placement metadata; chapter opens untimed sequential practice with only Previous and Next.")
