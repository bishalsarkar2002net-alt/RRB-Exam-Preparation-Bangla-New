from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if 'id="stagePage"' not in s:
    marker='<section id="subjectPage" class="hidden">'
    stage='''<section id="stagePage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Back</button><span class="chip">Exam Stage</span></div>
 <h2 id="stageExamTitle"></h2><p class="small">Select the correct CBT / test stage for this examination.</p>
 <div class="subject-list" id="stageGrid"></div>
</section>
'''
    s=s.replace(marker,stage+marker)
s=s.replace("['home','examPage','subjectPage','testPage','resultPage','profilePage']","['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage']")
s=s.replace("let currentExam='',currentSubject='',currentChapter='',testQuestions=[]","let currentExam='',currentStage='',currentSubject='',currentChapter='',testQuestions=[]")
needle="function openExam(name){"
start=s.index(needle)
end=s.index("\nfunction openSubject(s)",start)
replacement="""const stageConfig={
'ALP':[
 {id:'CBT-1',label:'CBT-1',detail:'75 Questions • 60 Minutes',subjects:['Mathematics','Physics','Chemistry','Biology','GI / Reasoning']},
 {id:'CBT-2 Part A',label:'CBT-2 • Part A',detail:'100 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','Basic Science & Engineering','General Awareness']},
 {id:'CBT-2 Part B',label:'CBT-2 • Part B (ITI Trade)',detail:'75 Questions • 60 Minutes',subjects:['ITI Trade (ALP only)']},
 {id:'CBAT',label:'CBAT (Aptitude)',detail:'Separate aptitude practice',subjects:['Aptitude Practice']}
],
'Technician':[
 {id:'Grade I Signal CBT',label:'Technician Grade I Signal • CBT',detail:'Single CBT stage',subjects:['Mathematics','GI / Reasoning','Basic Science & Engineering','Computer Basics','General Awareness']},
 {id:'Grade III CBT',label:'Technician Grade III • CBT',detail:'Single CBT stage',subjects:['Mathematics','GI / Reasoning','General Science','General Awareness']}
],
'NTPC G':[
 {id:'CBT-1',label:'CBT-1',detail:'100 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','General Awareness']},
 {id:'CBT-2',label:'CBT-2',detail:'120 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','General Awareness']},
 {id:'CBAT / Typing',label:'CBAT / Typing Skill Test',detail:'Post-dependent skill practice',subjects:['CBAT Aptitude','Typing Practice']}
],
'NTPC UG':[
 {id:'CBT-1',label:'CBT-1',detail:'100 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','General Awareness']},
 {id:'CBT-2',label:'CBT-2',detail:'120 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','General Awareness']},
 {id:'Typing',label:'Typing Skill Test',detail:'Post-dependent skill practice',subjects:['Typing Practice']}
],
'Group D':[
 {id:'CBT',label:'CBT',detail:'100 Questions • 90 Minutes',subjects:['Mathematics','General Science','GI / Reasoning','General Awareness & Current Affairs']},
 {id:'PET',label:'PET Practice',detail:'Physical Efficiency Test preparation',subjects:['PET Practice']}
],
'JE':[
 {id:'CBT-1',label:'CBT-1',detail:'100 Questions • 90 Minutes',subjects:['Mathematics','GI / Reasoning','General Awareness','General Science']},
 {id:'CBT-2',label:'CBT-2',detail:'150 Questions • 120 Minutes',subjects:['General Awareness','Physics & Chemistry','Basics of Computers','Environment','Technical Subject']}
],
'RPF Constable':[
 {id:'CBT',label:'Constable • CBT',detail:'120 Questions • 90 Minutes',subjects:['Basic Arithmetic','General Intelligence & Reasoning','General Awareness']},
 {id:'PET / PMT',label:'PET / PMT Practice',detail:'Physical measurement & efficiency practice',subjects:['PET / PMT Practice']}
],
'RPF SI':[
 {id:'CBT',label:'Sub-Inspector • CBT',detail:'120 Questions • 90 Minutes',subjects:['Basic Arithmetic','General Intelligence & Reasoning','General Awareness']},
 {id:'PET / PMT',label:'PET / PMT Practice',detail:'Physical measurement & efficiency practice',subjects:['PET / PMT Practice']}
]};
function openExam(name){
 currentExam=name;hideAll();
 document.getElementById('stagePage').classList.remove('hidden');
 document.getElementById('stageExamTitle').textContent=name+' • Exam Stages';
 const stages=stageConfig[name]||[];
 document.getElementById('stageGrid').innerHTML=stages.map(st=>`<button class="subject" onclick="openStage('${st.id}')"><b>${st.label}</b><small>${st.detail} → Open subjects</small></button>`).join('');
}
function openStage(stageId){
 currentStage=stageId;hideAll();document.getElementById('examPage').classList.remove('hidden');
 const st=(stageConfig[currentExam]||[]).find(x=>x.id===stageId);
 document.getElementById('examTitle').textContent=currentExam+' • '+(st?st.label:stageId);
 document.getElementById('subjectGrid').innerHTML=(st?st.subjects:[]).map(s=>`<button class="subject" onclick="openSubject('${s.replace(/'/g,"\\'")}')">${s}<small>Chapter-wise →</small></button>`).join('');
 document.getElementById('fullTests').innerHTML='<div class="notice">Official pattern: '+(st?st.detail:'See notification')+'. Full-length mock is held back until enough stage-verified questions are available. Short practice tests will be enabled as verified question sets are added.</div>';
}
function backStage(){openExam(currentExam)}
function backExam(){backStage()}
"""
s=s[:start]+replacement+s[end:]
# make ALP CBT-1 exclude static GK, remove non-ALP ITI/technical subjects from legacy subject menus
s=s.replace("'ALP':['Mathematics','Physics','Chemistry','Biology','GI / Reasoning','Static GK','Current Affairs']","'ALP':['Mathematics','Physics','Chemistry','Biology','GI / Reasoning']")
# Include new exam cards while preserving legacy question-folder IDs for existing content
s=s.replace("const exams=[['ALP','🚆'],['Technician','🛠️'],['NTPC G','🚉'],['NTPC UG','🚆'],['Group D','🛤️'],['RPF','🛡️']];",
"const exams=[['ALP','🚆'],['Technician','🛠️'],['NTPC G','🚉'],['NTPC UG','🚆'],['Group D','🛤️'],['JE','⚙️'],['RPF','🛡️']];")
# route old question folders for JE/RPF split without falsely merging SI/Constable labels
s=s.replace("function getPool(){return questionBank.filter(q=>q.folders.includes(currentExam))}",
"function getPool(){let folder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;return questionBank.filter(q=>q.folders.includes(folder))}")
p.write_text(s,encoding="utf-8")
print("Patched exam stage navigation in",p)


# Student account name: save the full name locally and greet with first name on Home.
s=s.replace('<div class="welcome"><h2>Select an Exam</h2><span class="chip">Free Demo</span></div>',
'''<div class="welcome"><h2 id="welcomeName">Hello! Student</h2><span class="chip">Free Demo</span></div>
 <p class="small" id="welcomeSub">Welcome to your preparation dashboard.</p>''')
s=s.replace('<input class="field" placeholder="Full Name">','<input class="field" id="studentFullName" placeholder="Full Name" autocomplete="name">')
s=s.replace('<button class="primary" onclick="alert(\'Online account registration is not enabled in this demo.\')">Create Account</button>',
'''<button class="primary" onclick="saveStudentAccount()">Save Account</button>''')
s=s.replace('function showProfile(){hideAll();document.getElementById(\'profilePage\').classList.remove(\'hidden\')}',
'''function showProfile(){
 hideAll();document.getElementById('profilePage').classList.remove('hidden');
 const saved=localStorage.getItem('rrb_student_name')||'';
 document.getElementById('studentFullName').value=saved;
}
function saveStudentAccount(){
 const fullName=document.getElementById('studentFullName').value.trim();
 if(!fullName){alert('Please enter your full name.');return;}
 localStorage.setItem('rrb_student_name',fullName);
 updateStudentGreeting();
 goHome();
}
function updateStudentGreeting(){
 const fullName=(localStorage.getItem('rrb_student_name')||'').trim();
 const firstName=fullName?fullName.split(/\s+/)[0]:'Student';
 const heading=document.getElementById('welcomeName');
 if(heading) heading.textContent='Hello! '+firstName;
}
''')
s=s.replace('renderExams();','renderExams();\nupdateStudentGreeting();')
