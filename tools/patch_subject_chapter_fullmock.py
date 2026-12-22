from pathlib import Path
import json
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Keep the complete 422-question source bank in the APK. The online JSON only
# supplements/replaces matching IDs; it is not a replacement for the full PDF bank.
# Light chapters are discovered only from the online question bank.
s = s.replace("const chapterBank={'Physics':['Light'],", "const chapterBank={'Physics':['Light','Gravitation and Tides','Sound and Waves','Electricity','Friction and Lubrication','Atomic Physics','Physical Quantities'],")
s = s.replace('const chapterBank={"Physics":["Light"],', 'const chapterBank={"Physics":[],')
# Ensure every exam subject has a chapter folder, even before its question bank is imported.
s = re.sub(r"const chapterBank=\{.*?\};", "const chapterBank={'Physics':[],'Mathematics':['Number System','Percentage','Ratio & Proportion'],'Chemistry':['Matter','Atoms & Molecules','Stoichiometry','Acids, Bases and Indicators','Chemical Reactions'],'Biology':['Cell','Human Body','Plant Physiology','Ecology'],'GI / Reasoning':['Analogy','Series'],'Polity':['Indian Constitution','Fundamental Rights'],'History':['Ancient History','Medieval History','Modern History'],'Geography':['Indian Geography','Physical Geography'],'Static GK':['Indian Railways','Important Days','Awards & Honours'],'Computer':['Computer Fundamentals','MS Office','Internet'],'Computer Basics':['Computer Fundamentals','MS Office','Internet'],'Economy':['Basic Economics','Banking','Budget'],'General Awareness':['General Knowledge','Current Affairs'],'General Awareness & Current Affairs':['General Knowledge','Current Affairs'],'Current Affairs':['Daily Current Affairs'],'Basic Science & Engineering':['Basic Science','Engineering'],'Basics of Computers':['Computer Fundamentals','MS Office','Internet'],'Environment':['Environmental Science'],'Technical Subject':['Technical Fundamentals'],'ITI Trade (ALP CBT-2 Part B)':['Electronics Mechanic'],'Arithmetic':['Number System','Percentage','Ratio & Proportion']};", s, count=1, flags=re.S)
# Remove the old in-APK Light import notice; the online Question Bank owns it now.
s = re.sub(r'<div class="notice">Question bank imported:.*?</div>', '', s, count=1, flags=re.S)
s = s.replace("Question bank imported: Science → Physics → Light.", "")

practice_markup = "<div class=\"notice\" id=\"chapterNotice\">Select a chapter folder.</div>\n <div id=\"practicePanel\" class=\"hidden\" style=\"margin-top:14px\">\n  <div class=\"section-title\">PRACTICE MODE</div>\n  <div class=\"row\"><span class=\"small\" id=\"practiceProgress\"></span><span class=\"chip\">No Timer • No Marks</span></div>\n  <div class=\"qbox\"><h3 id=\"practiceQuestion\"></h3><div id=\"practiceOptions\"></div></div>\n  <div class=\"row\" style=\"margin-top:12px\"><button class=\"back\" onclick=\"practicePrevious()\">Previous</button><button class=\"primary\" onclick=\"practiceNext()\">Next Question</button></div>\n </div>"
if 'id="practicePanel"' not in s:
    s = s.replace("<div class=\"notice\" id=\"chapterNotice\">Select a chapter folder.</div>", practice_markup, 1)

# Expand available practice durations without changing the existing timer engine.
s = s.replace(
    "const durations={10:15,20:25,75:60,100:90};",
    "const durations={10:15,20:25,75:60,100:90,120:90,150:120};"
)

# Direct exam -> subject navigation. Full Mock Test appears as a separate folder.
subject_map = {
    "ALP": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Basic Science & Engineering", "General Awareness", "ITI Trade (ALP CBT-2 Part B)"],
    "Technician": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Computer", "Economy", "General Awareness", "Basic Science & Engineering"],
    "NTPC G": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Computer", "Economy", "Current Affairs", "General Awareness"],
    "NTPC UG": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Computer", "Economy", "Current Affairs", "General Awareness"],
    "Group D": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Static GK", "Economy", "General Awareness & Current Affairs"],
    "JE": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Computer", "Economy", "Environment", "Technical Subject"],
    "RPF": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Economy", "General Awareness"],
    "RPF Constable": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Economy", "General Awareness"],
    "RPF SI": ["Mathematics", "GI / Reasoning", "Physics", "Chemistry", "Biology", "Polity", "History", "Geography", "Static GK", "Economy", "General Awareness"]
}
subject_js = repr(subject_map).replace("'", '"')
script = r"""
const rrbSubjectMap = __SUBJECT_MAP__;
const rrbFullMockPatterns = {
 'ALP':[
  {stage:'CBT-1',label:'CBT-1 Full Mock',marks:75,minutes:60},
  {stage:'CBT-2 Part A',label:'CBT-2 Part A Full Mock',marks:100,minutes:90},
  {stage:'CBT-2 Part B',label:'CBT-2 Part B • ITI Trade only',marks:75,minutes:60}
 ],
 'Technician':[
  {stage:'Grade I Signal CBT',label:'Grade I Signal Full Mock',marks:100,minutes:90},
  {stage:'Grade III CBT',label:'Grade III Full Mock',marks:100,minutes:90}
 ],
 'NTPC G':[
  {stage:'CBT-1',label:'CBT-1 Full Mock',marks:100,minutes:90},
  {stage:'CBT-2',label:'CBT-2 Full Mock',marks:120,minutes:90}
 ],
 'NTPC UG':[
  {stage:'CBT-1',label:'CBT-1 Full Mock',marks:100,minutes:90},
  {stage:'CBT-2',label:'CBT-2 Full Mock',marks:120,minutes:90}
 ],
 'Group D':[{stage:'CBT',label:'CBT Full Mock',marks:100,minutes:90}],
 'JE':[
  {stage:'CBT-1',label:'CBT-1 Full Mock',marks:100,minutes:90},
  {stage:'CBT-2',label:'CBT-2 Full Mock',marks:150,minutes:120}
 ],
 'RPF':[
  {stage:'CBT',label:'RPF CBT Practice • 10 Marks',marks:10,minutes:15},
  {stage:'CBT',label:'RPF CBT Practice • 20 Marks',marks:20,minutes:25},
  {stage:'CBT',label:'RPF CBT Practice • 75 Marks',marks:75,minutes:60},
  {stage:'CBT',label:'RPF CBT Practice • 100 Marks',marks:100,minutes:90}
 ],
 'RPF Constable':[{stage:'CBT',label:'Constable CBT Full Mock',marks:120,minutes:90}],
 'RPF SI':[{stage:'CBT',label:'Sub-Inspector CBT Full Mock',marks:120,minutes:90}]
};
function rrbFolderForExam(){
 return currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam;
}

let practiceQuestions=[],practiceIndex=0,practiceAnswers={};
function startPracticeMode(){
 practiceQuestions=getPool();practiceIndex=0;practiceAnswers={};
 if(!practiceQuestions.length){alert('এই অধ্যায়ে এখনো কোনো প্রশ্ন যোগ করা হয়নি।');return;}
 document.getElementById('practicePanel').classList.remove('hidden');
 renderPracticeQuestion();
}
function renderPracticeQuestion(){
 const q=practiceQuestions[practiceIndex];if(!q)return;
 document.getElementById('practiceProgress').textContent='Question '+(practiceIndex+1)+' of '+practiceQuestions.length+' • No Timer • No Marks';
 document.getElementById('practiceQuestion').textContent=q.question||'';
 const selected=practiceAnswers[q.id]||'';
 const wrap=document.getElementById('practiceOptions');wrap.innerHTML='';
 ['A','B','C','D'].forEach(k=>{
  const b=document.createElement('button');
  const cls=selected?(k===q.answer?' correct':(k===selected?' wrong':'')):'';
  b.className='option'+cls;b.style.display='block';b.style.width='100%';b.style.textAlign='left';b.style.margin='8px 0';
  b.textContent=k+'. '+((q.options&&q.options[k])||'');
  b.addEventListener('click',()=>choosePracticeAnswer(k));wrap.appendChild(b);
 });
}
function choosePracticeAnswer(key){
 const q=practiceQuestions[practiceIndex];if(!q||practiceAnswers[q.id])return;
 practiceAnswers[q.id]=key;renderPracticeQuestion();
}
function practicePrevious(){if(practiceIndex>0){practiceIndex--;renderPracticeQuestion();}}
function practiceNext(){
 if(practiceIndex<practiceQuestions.length-1){practiceIndex++;renderPracticeQuestion();}
 else{document.getElementById('practiceProgress').textContent='Practice complete • '+practiceQuestions.length+' questions viewed • No marks';}
}
function openExam(name){
 currentExam=name;currentStage='';currentSubject='';currentChapter='';
 hideAll();document.getElementById('examPage').classList.remove('hidden');
 document.getElementById('examTitle').textContent=name;
 const subjects=rrbSubjectMap[name]||[];
 const availableSubjects=subjects.map(subject=>{
  currentSubject=subject;currentChapter='';currentStage='';
  return {name:subject,count:getPool().length};
 }).filter(item=>item.count>0);
 currentSubject='';currentChapter='';currentStage='';
 document.getElementById('subjectGrid').innerHTML=availableSubjects.map((item,i)=>
  '<button class="subject" onclick="openSubject('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Subject '+(i+1)+' • '+item.count+' Questions → Chapters</small></button>'
 ).join('');
 if(!availableSubjects.length) document.getElementById('subjectGrid').innerHTML='<div class="notice">এই পরীক্ষার জন্য এখনো কোনো প্রশ্ন অনলাইনে পাওয়া যায়নি। Sync সম্পূর্ণ হলে Subject Folder এখানে দেখা যাবে।</div>';
 document.getElementById('fullTests').innerHTML=
  '<button class="subject" onclick="openFullMockFolder()"><b>📝 Full Mock Test</b><small>All syllabus subjects together → Select exam pattern</small></button>';
}
function openFullMockFolder(){
 currentSubject='';currentChapter='';
 const box=document.getElementById('fullTests');
 const patterns=rrbFullMockPatterns[currentExam]||[];
 box.innerHTML='<button class="back" onclick="openExam(currentExam)">← Back to subjects</button>'+
  '<p class="small">Choose the official exam stage and full-test length. Questions will be mixed from all subjects in this exam syllabus.</p>'+
  patterns.map(p=>'<button class="test" onclick="startFullMock('+JSON.stringify(p.stage)+','+p.marks+','+p.minutes+')"><b>'+p.label+'</b><span>'+p.marks+' Questions • '+p.minutes+' Minutes</span></button>').join('');
}
function startFullMock(stage,marks,minutes){
 currentStage=stage;currentSubject='';currentChapter='';
 startTest(marks,'full',minutes);
}
function backExam(){openExam(currentExam);}
function openStage(stageId){currentStage=stageId;openExam(currentExam);}
function openSubject(s){
 currentSubject=s;currentChapter='';currentStage='';
 hideAll();document.getElementById('subjectPage').classList.remove('hidden');
 const practicePanel=document.getElementById('practicePanel');if(practicePanel)practicePanel.classList.add('hidden');
 document.getElementById('subjectTitle').textContent=currentExam+' • '+s;
 const subjectQuestions=getPool();
 const chapters=[...new Set(subjectQuestions.map(q=>String(q.chapter||'').trim()).filter(Boolean))];
 document.getElementById('chapterGrid').innerHTML=chapters.map((c,i)=>
  '<button class="subject" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+c+'</b><small>Chapter '+(i+1)+' → Mock Tests</small></button>'
 ).join('');
 document.getElementById('subjectTests').innerHTML='';
 document.getElementById('chapterNotice').textContent=chapters.length?'Select a chapter folder first.':'No chapter content is online for this subject yet. New chapters appear automatically after online sync.';
}
function selectChapter(c){
 currentChapter=c;currentStage='';
 const pool=getPool();
 const tests=document.getElementById('subjectTests');
 const notice=document.getElementById('chapterNotice');
 const panel=document.getElementById('practicePanel');
 if(panel)panel.classList.add('hidden');
 if(!pool.length){
  tests.innerHTML='';
  notice.textContent='এই অধ্যায়ে এখনো কোনো প্রশ্ন যোগ করা হয়নি। প্রশ্ন যুক্ত হলে Practice Mode ও Mock Test চালু হবে।';
  return;
 }
 tests.innerHTML='<button class="test" onclick="startPracticeMode()"><b>Practice Mode</b><span>No Timer • No Marks • One question at a time</span></button>'+
  [10,20,75,100,120].map(m=>
   '<button class="test" onclick="startTest('+m+',\'chapter\')"><b>'+m+' Marks</b><span>'+durationLabel(m)+' • Chapter Mock Test</span></button>'
  ).join('');
 notice.textContent=pool.length+' matching questions available for '+currentExam+' → '+currentSubject+' → '+c+'. Practice has no timer or marks.';
}
function durationLabel(m){
 return ({10:'15 Minutes',20:'25 Minutes',75:'60 Minutes',100:'90 Minutes',120:'90 Minutes',150:'120 Minutes'})[m]||'Timed Mock Test';
}
function getPool(){
 const folder=rrbFolderForExam();
 return questionBank.filter(q=>{
  if(q.reviewRequired)return false;
  const folders=Array.isArray(q.folders)?q.folders:[];
  if(!folders.includes(folder))return false;
  const source=String(q.exam||'');
  if(currentExam==='RPF Constable' && !/RPF\s+Constable/i.test(source))return false;
  if(currentExam==='RPF SI' && !/RPF\s+SI/i.test(source))return false;
  if(currentExam==='NTPC G' && /NTPC\s+UG/i.test(source))return false;
  if(currentExam==='NTPC UG' && /NTPC\s+GRADUATE/i.test(source))return false;
  if(currentStage && String(q.stage||'')!==String(currentStage))return false;
  if(currentSubject && String(q.subject||'').toLowerCase()!==String(currentSubject).toLowerCase())return false;
  if(currentChapter && String(q.chapter||'').toLowerCase()!==String(currentChapter).toLowerCase())return false;
  return true;
 });
}
function startTest(m,kind,minutesOverride){
 if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
 if(kind==='full'){currentSubject='';currentChapter='';}
 const pool=getPool();
 if(kind==='full'){
  const expectedSubjects=rrbSubjectMap[currentExam]||[];
  const availableSubjects=new Set(pool.map(q=>String(q.subject||'')));
  const missingSubjects=expectedSubjects.filter(subject=>!availableSubjects.has(subject));
  if(missingSubjects.length){
   alert('Full Mock Test will be enabled after questions for all subject folders are added and verified.');
   return;
  }
 }
 if(pool.length<m){
  alert('এই নির্বাচিত টেস্টের জন্য '+m+'টি প্রশ্ন দরকার। বর্তমানে পাওয়া গেছে '+pool.length+'টি। প্রশ্ন যোগ হলে এই টেস্ট চালু হবে।');
  return;
 }
 // Fisher-Yates shuffle: every mock gets a fresh randomized question order.
 const shuffled=[...pool];
 for(let i=shuffled.length-1;i>0;i--){
  const j=Math.floor(Math.random()*(i+1));
  [shuffled[i],shuffled[j]]=[shuffled[j],shuffled[i]];
 }
 testQuestions=shuffled.slice(0,m);
 // Prevent two consecutive tests in this app session from using the exact same sequence.
 const orderKey=testQuestions.map(q=>String(q.id??q.question??'')).join('|');
 if(window.__rrbLastTestOrder===orderKey && testQuestions.length>1){
  testQuestions.push(testQuestions.shift());
 }
 window.__rrbLastTestOrder=testQuestions.map(q=>String(q.id??q.question??'')).join('|');
 answers={};questionIndex=0;currentTestMarks=m;
 remaining=(Number(minutesOverride)||({10:15,20:25,75:60,100:90,120:90,150:120}[m]||90))*60;
 hideAll();document.getElementById('testPage').classList.remove('hidden');
 document.getElementById('testTitle').textContent=kind==='full'?
  currentExam+' • '+currentStage+' • Full Mock Test':
  currentExam+' • '+currentSubject+' • '+currentChapter+' Mock Test';
 document.getElementById('testMarks').textContent=m+' Marks';
 document.getElementById('testCount').textContent=m+' Questions';
 renderQuestion();updateTimer();stopTimer();
 timerId=setInterval(()=>{remaining--;updateTimer();if(remaining<=0)submitTest(true)},1000);
}
"""
script = script.replace("__SUBJECT_MAP__", subject_js)

# The function replacement below extracts individual functions only. Insert
# the subject/full-mock configuration declarations separately so the final
# HTML never references undefined maps or folder helpers.
if "const rrbSubjectMap" not in s:
    declarations = script[:script.index("function openExam(")]
    s = s.replace("function openExam(", declarations + "\nfunction openExam(", 1)
# Replace only named function declarations, retaining all unrelated profile, timer,
# results, notifications, and navigation features.
def replace_function(src, name, new_text):
    start = src.rfind("function " + name + "(")
    if start < 0:
        raise SystemExit("Missing function " + name)
    next_match = re.search(r"\nfunction\s+[A-Za-z_$][\w$]*\s*\(", src[start+1:])
    end = start+1+next_match.start() if next_match else src.find("</script>", start)
    if end < 0: raise SystemExit("Could not locate end of " + name)
    return src[:start] + new_text.rstrip() + "\n" + src[end:]

# Remove the prior stage-first routing; direct subject navigation is the new requested flow.
for name in ["openExam","openStage","backExam","openSubject","selectChapter","durationLabel","getPool","startTest"]:
    if name == "openExam": new = script[script.index("function openExam("):script.index("function openFullMockFolder(")]
    elif name == "openStage": new = script[script.index("function openStage("):script.index("function openSubject(")]
    elif name == "backExam": new = script[script.index("function backExam("):script.index("function openStage(")]
    elif name == "openSubject": new = script[script.index("function openSubject("):script.index("function selectChapter(")]
    elif name == "selectChapter": new = script[script.index("function selectChapter("):script.index("function durationLabel(")]
    elif name == "durationLabel": new = script[script.index("function durationLabel("):script.index("function getPool(")]
    elif name == "getPool": new = script[script.index("function getPool("):script.index("function startTest(")]
    else: new = script[script.index("function startTest("):]
    s = replace_function(s, name, new)

# Insert Full Mock folder handlers immediately before the openSubject function.
if "function openFullMockFolder()" not in s:
    pos=s.find("function openSubject(")
    if pos<0: raise SystemExit("Could not locate openSubject for full mock folder insertion")
    extra=script[script.index("function openFullMockFolder("):script.index("function backExam(")]
    s=s[:pos]+extra+s[pos:]

# The old stage page is retained but never shown in the new direct flow.
s=s.replace("function backStage(){openExam(currentExam)}","function backStage(){openExam(currentExam)}")
s=s.replace("function backExam(){backStage()}","function backExam(){openExam(currentExam)}")

# Keep the subject folder's Physics/Light chapter absent from the packaged APK.
s=s.replace("const chapterBank={'Physics':['Light'],", "const chapterBank={'Physics':[],")
s=s.replace("const chapterBank={\"Physics\":[\"Light\"],", "const chapterBank={\"Physics\":[],")
s=s.replace("renderExams();", "renderExams();\nupdateStudentGreeting();", 1) if "function updateStudentGreeting()" in s else s

# The source PDF is not used by the app at runtime; keep it out of the APK.
pdf = Path("app/src/main/assets/SOURCE_PDF.pdf")
if pdf.exists():
    pdf.unlink()
# Refresh an open chapter list immediately when new online content arrives.
s = s.replace(
    "if(typeof renderNotifications==='function')renderNotifications();\\n return true;",
    "if(typeof renderNotifications==='function')renderNotifications();\\n if(currentSubject && document.getElementById('subjectPage') && !document.getElementById('subjectPage').classList.contains('hidden')) openSubject(currentSubject);\\n return true;"
)
p.write_text(s, encoding="utf-8")
print("Added direct Exam → Subject → Chapter → 10/20/75/100/120 tests and separate syllabus-based Full Mock folder; moved Physics/Light out of APK.")
