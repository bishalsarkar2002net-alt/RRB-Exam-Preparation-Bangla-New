from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

navigation = r"""
function hideAll(){
 ['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage','dailyAffairsPage','notificationsPage','myTestsPage','singleQuestionPage'].forEach(function(id){var el=document.getElementById(id);if(el)el.classList.add('hidden');});
}
function openExam(name){
 currentExam=name;currentStage='';currentSubject='';currentChapter='';
 hideAll();document.getElementById('examPage').classList.remove('hidden');
 document.getElementById('examTitle').textContent=name;
 var subjects=(rrbSubjectMap&&rrbSubjectMap[name])||[];
 document.getElementById('subjectGrid').innerHTML=subjects.map(function(subject,i){
  return '<button class="subject" onclick=\'openSubject('+JSON.stringify(subject)+')\'><b>📁 '+subject+'</b><small>Chapter-wise • '+(i+1)+'</small></button>';
 }).join('');
 document.getElementById('fullTests').innerHTML='<button class="subject" onclick="openFullMockFolder()"><b>📝 Full Mock Test</b><small>Open exam-wise full-length tests</small></button>';
}
function openFullMockFolder(){
 currentSubject='';currentChapter='';
 var box=document.getElementById('fullTests');
 var patterns=(rrbFullMockPatterns&&rrbFullMockPatterns[currentExam])||[];
 box.innerHTML='<button class="back" onclick=\'openExam('+JSON.stringify(currentExam)+')\'>← Back to folders</button><p class="small">পরীক্ষার নির্দিষ্ট ধাপ অনুযায়ী সম্পূর্ণ সিলেবাসের Full Mock Test নির্বাচন করুন।</p>'+
 patterns.map(function(p){return '<button class="test" onclick=\'startFullMock('+JSON.stringify(p.stage)+','+p.marks+','+p.minutes+')\'><b>'+p.label+'</b><span>'+p.marks+' Questions • '+p.minutes+' Minutes</span></button>';}).join('');
}
function openSubject(subject){
 currentSubject=subject;currentChapter='';currentStage='';
 hideAll();document.getElementById('subjectPage').classList.remove('hidden');
 var practicePanel=document.getElementById('practicePanel');if(practicePanel)practicePanel.classList.add('hidden');
 document.getElementById('subjectTitle').textContent=currentExam+' • '+subject;
 var folder=(typeof rrbFolderForExam==='function')?rrbFolderForExam():currentExam;
 var fromBank=(chapterBank&&chapterBank[subject])||[];
 var fromOnline=(Array.isArray(questionBank)?questionBank:[]).filter(function(q){
  return (Array.isArray(q.folders)?q.folders:[]).includes(folder)&&String(q.subject||'').trim().toLowerCase()===String(subject).trim().toLowerCase()&&q.chapter;
 }).map(function(q){return String(q.chapter).trim();});
 var chapters=Array.from(new Set(fromBank.concat(fromOnline)));
 document.getElementById('chapterGrid').innerHTML=chapters.map(function(chapter,i){
  return '<button class="subject" onclick=\'selectChapter('+JSON.stringify(chapter)+')\'><b>📁 '+chapter+'</b><small>Chapter '+(i+1)+' • Open Mock Tests</small></button>';
 }).join('');
 document.getElementById('subjectTests').innerHTML='';
 document.getElementById('chapterNotice').textContent=chapters.length?'একটি অধ্যায় নির্বাচন করুন। নতুন প্রশ্নের সঙ্গে নতুন অধ্যায়ও এখানে যুক্ত হবে।':'এই বিষয়ে এখনো অধ্যায়ের প্রশ্ন অনলাইনে যোগ হয়নি। নতুন প্রশ্ন এলে অধ্যায়ের ফোল্ডার স্বয়ংক্রিয়ভাবে দেখা যাবে।';
}
function selectChapter(chapter){
 currentChapter=chapter;
 var practicePanel=document.getElementById('practicePanel');if(practicePanel)practicePanel.classList.add('hidden');
 var n=(typeof getPool==='function')?getPool().length:0;
 var tests=document.getElementById('subjectTests');
 if(!n){
  tests.innerHTML='';
  document.getElementById('chapterNotice').textContent='এই অধ্যায়ে এখনো কোনো প্রশ্ন যোগ করা হয়নি। প্রশ্ন যুক্ত হলে Practice Mode ও Mock Test চালু হবে।';
  return;
 }
 tests.innerHTML='<button class="test" onclick="startPracticeMode()"><b>Practice Mode</b><span>No Timer • No Marks • One question at a time</span></button>'+
  [10,20,75,100,120].map(function(m){
   return '<button class="test" onclick="startTest('+m+',\\'chapter\\')"><b>'+m+' Marks</b><span>'+durationLabel(m)+' • Mock Test</span></button>';
  }).join('');
 document.getElementById('chapterNotice').textContent=n+'টি মিল থাকা প্রশ্ন পাওয়া গেছে • '+currentExam+' → '+currentSubject+' → '+chapter+'। Practice Mode-এ টাইমার বা মার্কস নেই।';
}
"""
s = s.replace("</script>", navigation + "\n</script>", 1)

if 'id="questionStatusPanel"' not in s:
    s = s.replace(
      '<div class="navq"><button class="back" onclick="prevQ()">Previous</button><button class="back" onclick="nextQ()">Next</button></div>',
      '<div class="navq"><button class="back" onclick="prevQ()">Previous</button><button class="back" onclick="saveAndNext()">Save &amp; Next</button></div><div id="questionStatusPanel" class="notice"><div class="row" style="flex-wrap:wrap"><button class="back" onclick="markForReviewAndNext()">Mark for Review &amp; Next</button><button class="back" onclick="clearCurrentAnswer()">Clear / Unattempt</button><button class="back" onclick="nextQ()">Skip</button></div><p class="small">Attempted • Marked • Unattempted</p><div id="questionPalette" style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:7px"></div></div>',
      1
    )
    s = s.replace('<button class="primary" onclick="submitTest()">Submit Test</button>',
                  '<button class="primary" onclick="confirmSubmitTest()">Review Status &amp; Submit Test</button>',1)

if 'id="singleQuestionPage"' not in s:
    single_page = '<section id="singleQuestionPage" class="hidden"><div class="row"><button class="back" onclick="showNotifications()">← Notifications</button><span class="chip">One Question</span></div><h2 id="singleQuestionTitle">Question</h2><div class="qbox"><h3 id="singleQuestionText"></h3><div id="singleQuestionOptions"></div></div><p id="singleQuestionFeedback" class="small">একটি অপশন নির্বাচন করুন।</p></section>\n'
    s = s.replace('<nav class="tabbar">', single_page + '<nav class="tabbar">', 1)

interaction = r"""
let rrbQuestionStatus={};
const rrbOriginalStartTest=startTest;
startTest=function(){rrbQuestionStatus={};return rrbOriginalStartTest.apply(this,arguments);};
let rrbSingleQuestion=null;
let rrbSingleAnswered=false;
let rrbOriginalRenderQuestion=renderQuestion;
renderQuestion=function(){
 rrbOriginalRenderQuestion();
 var q=testQuestions[questionIndex];
 if(q&&!rrbQuestionStatus[q.id])rrbQuestionStatus[q.id]=answers[q.id]?'attempted':'unattempted';
 renderQuestionPalette();
};
function renderQuestionPalette(){
 var el=document.getElementById('questionPalette');if(!el||!testQuestions.length)return;
 var attempted=testQuestions.filter(function(q){return (rrbQuestionStatus[q.id]||'unattempted')==='attempted';}).length;
 var marked=testQuestions.filter(function(q){return String(rrbQuestionStatus[q.id]||'').indexOf('marked')===0;}).length;
 var skipped=testQuestions.length-attempted-marked;
 el.innerHTML='<div style="grid-column:1/-1;font-size:12px;margin-bottom:4px">Attempted: '+attempted+' • Marked: '+marked+' • Unattempted: '+skipped+'</div>'+
 testQuestions.map(function(q,i){
  var status=rrbQuestionStatus[q.id]||'unattempted';
  var bg=status.indexOf('marked')===0?'#fff2cc':status==='attempted'?'#d9f7e7':'#edf1f7';
  var border=i===questionIndex?'2px solid #1457c5':'1px solid #cbd5e1';
  return '<button type="button" onclick="goToQuestion('+i+')" style="min-height:38px;border:'+border+';border-radius:9px;background:'+bg+';font-weight:800">'+(i+1)+'</button>';
 }).join('');
}
function goToQuestion(i){if(i>=0&&i<testQuestions.length){questionIndex=i;renderQuestion();}}
function saveAndNext(){
 var q=testQuestions[questionIndex];if(q)rrbQuestionStatus[q.id]=answers[q.id]?'attempted':'unattempted';
 if(questionIndex<testQuestions.length-1){questionIndex++;renderQuestion();}else renderQuestionPalette();
}
function markForReviewAndNext(){
 var q=testQuestions[questionIndex];if(q)rrbQuestionStatus[q.id]=answers[q.id]?'marked-answered':'marked';
 if(questionIndex<testQuestions.length-1){questionIndex++;renderQuestion();}else renderQuestionPalette();
}
function clearCurrentAnswer(){
 var q=testQuestions[questionIndex];if(q){delete answers[q.id];rrbQuestionStatus[q.id]='unattempted';}
 renderQuestion();
}
function chooseAnswer(k){
 var q=testQuestions[questionIndex];if(!q)return;
 answers[q.id]=k;
 rrbQuestionStatus[q.id]=String(rrbQuestionStatus[q.id]||'').indexOf('marked')===0?'marked-answered':'attempted';
 renderQuestion();
}
function confirmSubmitTest(){
 var attempted=testQuestions.filter(function(q){return !!answers[q.id];}).length;
 var marked=testQuestions.filter(function(q){return String(rrbQuestionStatus[q.id]||'').indexOf('marked')===0;}).length;
 var unattempted=testQuestions.length-attempted-marked;
 if(confirm('পরীক্ষার অবস্থা:\\nAttempted: '+attempted+'\\nMarked: '+marked+'\\nUnattempted: '+unattempted+'\\nএখন কি Submit করবেন?'))submitTest();
}
function renderNotifications(){
 var notifications=(liveContentData&&Array.isArray(liveContentData.notifications))?liveContentData.notifications:[];
 var questions=(liveContentData&&Array.isArray(liveContentData.questions))?liveContentData.questions:[];
 var items=notifications.map(function(n,i){return Object.assign({},n,{_kind:'notice',_id:String(n.id||('notice-'+i))});})
  .concat(questions.map(function(q,i){return Object.assign({},q,{_kind:'question',_id:String(q.id===undefined?i:q.id),type:'New Question'});}));
 var list=document.getElementById('notificationsList'),count=document.getElementById('notificationCount');
 if(count)count.textContent=items.length;
 if(!list)return;
 list.innerHTML=items.length?items.slice().reverse().map(function(n){
  if(n._kind==='question')return '<button type="button" class="notice" style="width:100%;text-align:left;cursor:pointer" onclick=\'openSingleQuestion('+JSON.stringify(n._id)+')\'><div class="row"><b>'+safeLiveText(n.title||('Question '+(n.number||n.id||'')))+'</b><span class="chip">Question</span></div><p>'+safeLiveText(n.question||n.description||'প্রশ্নটি খুলতে চাপ দিন')+'</p><small>প্রশ্ন ও চারটি অপশন দেখতে চাপ দিন →</small></button>';
  return '<div class="notice"><div class="row"><b>'+safeLiveText(n.title||n.type||'New update')+'</b><span class="chip">'+safeLiveText(n.type||'Update')+'</span></div><p>'+safeLiveText(n.description||'New content added')+'</p></div>';
 }).join(''):'<div class="notice">এখনো কোনো নতুন প্রশ্ন নেই।</div>';
}
function openSingleQuestion(id){
 var all=(liveContentData&&Array.isArray(liveContentData.questions))?liveContentData.questions:[];
 rrbSingleQuestion=all.find(function(q,i){return String(q.id===undefined?i:q.id)===String(id);});
 if(!rrbSingleQuestion){alert('এই প্রশ্নটি এখন পাওয়া যাচ্ছে না। অনলাইন আপডেট চালু করে আবার চেষ্টা করুন।');return;}
 rrbSingleAnswered=false;hideAll();document.getElementById('singleQuestionPage').classList.remove('hidden');
 document.getElementById('singleQuestionTitle').textContent='Question '+(rrbSingleQuestion.id||'');
 document.getElementById('singleQuestionText').textContent=rrbSingleQuestion.question||'';
 document.getElementById('singleQuestionFeedback').textContent='একটি অপশন নির্বাচন করুন।';
 document.getElementById('singleQuestionOptions').innerHTML=['A','B','C','D'].map(function(k){
  return '<button type="button" class="option" style="display:block;width:100%;text-align:left;margin:8px 0" onclick="answerSingleQuestion(\''+k+'\')"><b>'+k+'.</b> '+safeLiveText((rrbSingleQuestion.options||{})[k]||'')+'</button>';
 }).join('');
}
function answerSingleQuestion(k){
 if(!rrbSingleQuestion||rrbSingleAnswered)return;
 rrbSingleAnswered=true;var correct=String(rrbSingleQuestion.answer||'').trim().toUpperCase();
 var buttons=document.querySelectorAll('#singleQuestionOptions button');
 ['A','B','C','D'].forEach(function(key,i){
  var b=buttons[i];if(!b)return;
  if(key===correct){b.style.background='#d9f7e7';b.style.borderColor='#14804a';}
  else if(key===k){b.style.background='#ffe1e4';b.style.borderColor='#c43d4b';}
 });
 var feedback=document.getElementById('singleQuestionFeedback');
 if(feedback){feedback.textContent=k===correct?'সঠিক উত্তর!':'ভুল উত্তর। সঠিক উত্তর: '+correct;feedback.style.color=k===correct?'#14804a':'#c43d4b';}
}
const rrbOriginalApplyLiveContent=applyLiveContent;
applyLiveContent=function(data){
 const ok=rrbOriginalApplyLiveContent(data);
 if(ok){
  if(currentSubject&&document.getElementById('subjectPage')&&!document.getElementById('subjectPage').classList.contains('hidden'))openSubject(currentSubject);
  if(document.getElementById('notificationsPage')&&!document.getElementById('notificationsPage').classList.contains('hidden'))renderNotifications();
 }
 return ok;
};
"""
if "let rrbQuestionStatus=" not in s:
    s = s.replace("</script>", interaction + "\n</script>", 1)

p.write_text(s, encoding="utf-8")
print("Fixed folder navigation; added mock-test question status palette and single-question notification view.")
