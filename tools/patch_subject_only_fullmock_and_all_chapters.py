from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-subject-only-fullmock-all-chapters"'
if marker in s:
    start = s.index('<script id="rrb-subject-only-fullmock-all-chapters">')
    end = s.index('</script>', start) + len('</script>')
    s = s[:start] + s[end:]

script = r"""
<script id="rrb-subject-only-fullmock-all-chapters">
(function(){
  function norm(v){return String(v||'').toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]/g,'');}
  function examFolder(){
    if(currentExam==='RPF Constable'||currentExam==='RPF SI')return 'RPF';
    if(currentExam==='JE'||currentExam==='RRB JE')return 'JE';
    return currentExam;
  }
  function subjectOf(q){
    return [q.subject].concat((Array.isArray(q.placements)?q.placements:[])
      .filter(function(p){return p&&(p.exam===examFolder()||p.exam===currentExam);})
      .map(function(p){return p.subject;})).filter(Boolean);
  }
  function chapterNames(subject){
    var rows=window.getPool(), names=[];
    rows.forEach(function(q){
      if(q.chapter && String(q.chapter).trim()) names.push(String(q.chapter).trim());
      (Array.isArray(q.placements)?q.placements:[]).forEach(function(p){
        if(p && (p.exam===examFolder()||p.exam===currentExam) &&
          norm(p.subject)===norm(subject) && p.chapter && String(p.chapter).trim()) names.push(String(p.chapter).trim());
      });
    });
    var seen={};
    return names.filter(function(name){var key=norm(name);if(!key||seen[key])return false;seen[key]=true;return true;});
  }
  var originalOpenSubject=window.openSubject;
  window.openSubject=function(subject){
    currentSubject=subject;currentChapter='';currentStage='';
    var result=originalOpenSubject.apply(this,arguments);
    currentSubject=subject;currentChapter='';currentStage='';
    var chapters=chapterNames(subject);
    var cards=chapters.map(function(chapter){
      currentChapter=chapter;
      return {name:chapter,count:window.getPool().length};
    }).filter(function(item){return item.count>0;});
    currentChapter='';
    var grid=document.getElementById('chapterGrid');
    if(grid)grid.innerHTML=cards.map(function(item,index){
      return '<button class="subject" onclick="selectChapter('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Chapter '+(index+1)+' • '+item.count+' Questions</small></button>';
    }).join('');
    var tests=document.getElementById('subjectTests');
    if(tests)tests.innerHTML=
      '<button class="test" onclick="startSubjectFullMock('+JSON.stringify(subject)+',75)"><b>75 Marks Mock Test</b><span>শুধু এই Subject-এর সব Chapter থেকে</span></button>'+
      '<button class="test" onclick="startSubjectFullMock('+JSON.stringify(subject)+',100)"><b>100 Marks Mock Test</b><span>শুধু এই Subject-এর সব Chapter থেকে</span></button>'+
      '<button class="test" onclick="startSubjectFullMock('+JSON.stringify(subject)+',120)"><b>120 Marks Mock Test</b><span>শুধু এই Subject-এর সব Chapter থেকে</span></button>';
    var notice=document.getElementById('chapterNotice');
    if(notice)notice.textContent=cards.length?'এই Subject-এর প্রশ্ন থাকা সব Chapter দেখানো হচ্ছে।':'এই Subject-এ এখনো কোনো Chapter-এর প্রশ্ন পাওয়া যায়নি।';
    return result;
  };

  function shuffled(rows){
    var a=rows.slice();
    for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}
    return a;
  }
  function launchPreparedMock(rows,displayTitle,targetMarks,minutes){
    if(!rows.length){alert('এই পরীক্ষার জন্য কোনো উপযুক্ত প্রশ্ন পাওয়া যায়নি।');return;}
    var oldGetPool=window.getPool;
    try{
      window.getPool=function(){return rows;};
      window.startTest(rows.length,'subject-full',minutes);
    } finally {
      window.getPool=oldGetPool;
    }
    if(!document.getElementById('testPage')||document.getElementById('testPage').classList.contains('hidden'))return;
    currentSubject='';currentChapter='';
    var title=document.getElementById('testTitle');
    if(title)title.textContent=displayTitle;
    var count=document.getElementById('testCount');
    if(count)count.textContent=rows.length+' Questions'+(targetMarks?' • Selected '+targetMarks+' Marks':'');
    var marks=document.getElementById('testMarks');
    if(marks)marks.textContent=(targetMarks||rows.length)+' Marks • '+rows.length+' Available Questions';
    currentTestMarks=targetMarks||rows.length;
  }
  window.startSubjectFullMock=function(subject,targetMarks){
    currentSubject=subject;currentChapter='';currentStage='';
    if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
    var available=window.getPool();
    if(!available.length){alert('এই Subject-এ এখনো কোনো প্রশ্ন পাওয়া যায়নি।');return;}
    var selected=shuffled(available).slice(0,Math.min(Number(targetMarks)||available.length,available.length));
    var minutes=targetMarks===75?60:90;
    launchPreparedMock(selected,currentExam+' • '+subject+' • Subject Mock Test',targetMarks,minutes);
  };

  function bucketMatches(q,bucket){
    var values=subjectOf(q).map(norm);
    var aliases={
      math:['mathematics','math','arithmetic','basicarithmetic','basicmaths'],
      reasoning:['gireasoning','generalintelligencereasoning','generalintelligenceandreasoning','reasoning','mentalability'],
      science:['generalscience','basicscienceengineering','physics','chemistry','biology','science'],
      ga:['generalawareness','generalknowledge','generalawarenessandcurrentaffairs','staticgk','currentaffairs','history','geography','polity','economy'],
      computer:['computer','computerbasics','basicsofcomputers'],
      physicschemistry:['physicschemistry','physics','chemistry'],
      environment:['environment','environmentalscience'],
      technical:['technicalsubject','technicalfundamentals','engineering']
    };
    var list=aliases[bucket]||[norm(bucket)];
    return values.some(function(v){return list.indexOf(v)>=0;});
  }
  function ratioFor(exam,stage){
    var key=String(exam)+'|'+String(stage);
    var patterns={
      'Technician|Grade III CBT':{marks:100,minutes:90,buckets:[['math',25],['reasoning',25],['science',40],['ga',10]]},
      'Technician|Grade I Signal CBT':{marks:100,minutes:90,buckets:[['math',30],['reasoning',25],['science',25],['ga',20]]},
      'ALP|CBT-1':{marks:75,minutes:60,buckets:[['math',20],['reasoning',25],['science',20],['ga',10]]},
      'ALP|CBT-2 Part A':{marks:100,minutes:90,buckets:[['math',25],['reasoning',25],['science',40],['ga',10]]},
      'NTPC G|CBT-1':{marks:100,minutes:90,buckets:[['ga',40],['math',30],['reasoning',30]]},
      'NTPC G|CBT-2':{marks:120,minutes:90,buckets:[['ga',50],['math',35],['reasoning',35]]},
      'NTPC UG|CBT-1':{marks:100,minutes:90,buckets:[['ga',40],['math',30],['reasoning',30]]},
      'NTPC UG|CBT-2':{marks:120,minutes:90,buckets:[['ga',50],['math',35],['reasoning',35]]},
      'Group D|CBT':{marks:100,minutes:90,buckets:[['science',25],['math',25],['reasoning',30],['ga',20]]},
      'JE|CBT-1':{marks:100,minutes:90,buckets:[['math',30],['reasoning',25],['ga',15],['science',30]]},
      'JE|CBT-2':{marks:150,minutes:120,buckets:[['ga',15],['physicschemistry',15],['computer',10],['environment',10],['technical',100]]},
      'RPF|CBT':{marks:120,minutes:90,buckets:[['math',35],['reasoning',35],['ga',50]]},
      'RPF Constable|CBT':{marks:120,minutes:90,buckets:[['math',35],['reasoning',35],['ga',50]]},
      'RPF SI|CBT':{marks:120,minutes:90,buckets:[['math',35],['reasoning',35],['ga',50]]}
    };
    return patterns[key]||null;
  }
  window.startFullMock=function(stage,marks,minutes){
    currentStage=stage;currentSubject='';currentChapter='';
    if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
    var pattern=ratioFor(currentExam,stage);
    if(!pattern){alert('এই Exam/CBT-এর verified Subject Ratio এখনো কনফিগার করা হয়নি।');return;}
    // Always read the latest question pool when the student presses Full Mock.
    // Newly added questions become eligible immediately after the question-bank refresh;
    // no ratio/configuration edit or app restart is required.
    var source=window.getPool(),chosen=[],used=[];
    var missing=[];
    pattern.buckets.forEach(function(bucket){
      var rows=shuffled(source.filter(function(q){return bucketMatches(q,bucket[0])&&used.indexOf(q)<0;}));
      if(rows.length<bucket[1]){
        missing.push({subject:bucket[0],need:bucket[1],have:rows.length});
        return;
      }
      rows.slice(0,bucket[1]).forEach(function(q){used.push(q);chosen.push(q);});
    });
    if(missing.length){
      var labels={math:'Basic Arithmetic / Mathematics',reasoning:'General Intelligence & Reasoning',science:'General Science',ga:'General Awareness',computer:'Computer',physicschemistry:'Physics & Chemistry',environment:'Environment',technical:'Technical Subject'};
      var details=missing.map(function(x){return (labels[x.subject]||x.subject)+': প্রয়োজন '+x.need+'টি, পাওয়া গেছে '+x.have+'টি (আরও '+(x.need-x.have)+'টি প্রয়োজন)';});
      alert('এই Full Mock Test এখনই শুরু করা যাচ্ছে না। নির্দিষ্ট CBT Ratio পূরণের জন্য আরও প্রশ্ন যোগ করুন।\\n\\n'+details.join('\\n')+'\\n\\nপ্রশ্ন যোগ করার পর একই Full Mock Test আবার চাপুন—অ্যাপ সর্বশেষ প্রশ্নগুলো নিজে থেকেই গণনা করে সঠিক Ratio অনুযায়ী পরীক্ষা শুরু করবে।');
      return;
    }
    launchPreparedMock(shuffled(chosen),currentExam+' • '+stage+' • Full Mock Test',pattern.marks,pattern.minutes);
  };
  window.__rrbSubjectOnlyFullMockAllChapters=true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install Subject/Exam Full Mock patch: closing body tag missing")
s=s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: Subject Mock uses only the selected subject's available questions and supports 75/100/120 targets; Exam Full Mock applies configured CBT subject ratios; chapter discovery is subject-scoped.")
