from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
marker='id="rrb-fullmock-ratio-availability"'
if marker in s:
    a=s.index('<script id="'+marker+'">')
    b=s.index('</script>',a)+len('</script>')
    s=s[:a]+s[b:]
js=r"""
<script id="rrb-fullmock-ratio-availability">
(function(){
 'use strict';
 function norm(v){return String(v||'').toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]/g,'');}
 var configs={
 'ALP':[
  {stage:'CBT-1',label:'CBT-1',marks:75,minutes:60,b:[['math',20],['reasoning',25],['science',20],['ga',10]]},
  {stage:'CBT-2 Part A',label:'CBT-2 • Part A',marks:100,minutes:90,b:[['math',25],['reasoning',25],['science',40],['ga',10]]}
 ],
 'Technician':[
  {stage:'Grade III CBT',label:'Grade III CBT',marks:100,minutes:90,b:[['math',25],['reasoning',25],['science',40],['ga',10]]},
  {stage:'Grade I Signal CBT',label:'Grade I Signal CBT',marks:100,minutes:90,b:[['math',30],['reasoning',25],['science',25],['ga',20]]}
 ],
 'NTPC G':[
  {stage:'CBT-1',label:'CBT-1',marks:100,minutes:90,b:[['ga',40],['math',30],['reasoning',30]]},
  {stage:'CBT-2',label:'CBT-2',marks:120,minutes:90,b:[['ga',50],['math',35],['reasoning',35]]}
 ],
 'NTPC UG':[
  {stage:'CBT-1',label:'CBT-1',marks:100,minutes:90,b:[['ga',40],['math',30],['reasoning',30]]},
  {stage:'CBT-2',label:'CBT-2',marks:120,minutes:90,b:[['ga',50],['math',35],['reasoning',35]]}
 ],
 'Group D':[
  {stage:'CBT',label:'CBT',marks:100,minutes:90,b:[['science',25],['math',25],['reasoning',30],['ga',20]]}
 ],
 'JE':[
  {stage:'CBT-1',label:'CBT-1',marks:100,minutes:90,b:[['math',30],['reasoning',25],['ga',15],['science',30]]},
  {stage:'CBT-2',label:'CBT-2',marks:150,minutes:120,b:[['ga',15],['physicschemistry',15],['computer',10],['environment',10],['technical',100]]}
 ],
 'RPF':[
  {stage:'CBT',label:'RPF CBT',marks:120,minutes:90,b:[['math',35],['reasoning',35],['ga',50]]}
 ],
 'RPF Constable':[
  {stage:'CBT',label:'Constable CBT',marks:120,minutes:90,b:[['math',35],['reasoning',35],['ga',50]]}
 ],
 'RPF SI':[
  {stage:'CBT',label:'Sub-Inspector CBT',marks:120,minutes:90,b:[['math',35],['reasoning',35],['ga',50]]}
 ]};
 var aliases={
 math:['mathematics','math','arithmetic','basicarithmetic','basicmaths'],
 reasoning:['gireasoning','generalintelligencereasoning','generalintelligenceandreasoning','reasoning','mentalability'],
 science:['generalscience','basicscienceengineering','physics','chemistry','biology','science'],
 ga:['generalawareness','generalknowledge','generalawarenessandcurrentaffairs','staticgk','currentaffairs','history','geography','polity','economy'],
 physicschemistry:['physicschemistry','physics','chemistry'],
 computer:['computer','computerbasics','basicsofcomputers'],
 environment:['environment','environmentalscience'],
 technical:['technicalsubject','technicalfundamentals','engineering']
 };
 var labels={math:'Mathematics / Basic Arithmetic',reasoning:'GI & Reasoning',science:'General Science / Basic Science',ga:'General Awareness',physicschemistry:'Physics & Chemistry',computer:'Computer',environment:'Environment',technical:'Technical Subject'};
 function matches(q,bucket,exam){
  var vals=[q.subject].concat((Array.isArray(q.placements)?q.placements:[]).filter(function(p){return p&&(p.exam===exam||(exam==='RPF'&&(p.exam==='RPF Constable'||p.exam==='RPF SI')));}).map(function(p){return p.subject;})).filter(Boolean).map(norm);
  return vals.some(function(v){return (aliases[bucket]||[norm(bucket)]).indexOf(v)>=0;});
 }
 function getRows(exam){
  var saveE=currentExam,saveS=currentSubject,saveC=currentChapter,saveT=currentStage,rows=[];
  try{currentExam=exam;currentSubject='';currentChapter='';currentStage='';rows=(window.getPool?window.getPool():[]).slice();}
  finally{currentExam=saveE;currentSubject=saveS;currentChapter=saveC;currentStage=saveT;}
  return rows;
 }
 function render(){
  var full=document.getElementById('fullTests'),exam=currentExam,defs=configs[exam]||[];
  if(!full||!window.rrbFullMockSelectionOpen)return;
  var rows=getRows(exam);
  var html='<button class="test" onclick="closeFullMockSelection()"><b>← Back to Subject Folders</b></button><h3>Full Mock Test • Question Availability</h3>';
  defs.forEach(function(p){
   var lines=[],ready=true;
   p.b.forEach(function(pair){
    var n=rows.filter(function(q){return matches(q,pair[0],exam);}).length;
    var ok=n>=pair[1];if(!ok)ready=false;
    lines.push('<div style="display:flex;justify-content:space-between;gap:8px;padding:3px 0"><span>'+labels[pair[0]]+'</span><b style="color:'+(ok?'#16a34a':'#dc2626')+'">'+n+' / '+pair[1]+' '+(ok?'✓':'• আরও '+(pair[1]-n)+'টি দরকার')+'</b></div>');
   });
   html+='<div class="card" style="padding:12px;margin:10px 0;border-radius:14px"><b>'+p.label+' • '+p.marks+' Marks</b>'+
    '<div class="small" style="margin:5px 0 8px">প্রশ্নের রেশিও অনুযায়ী বিষয়ভিত্তিক অবস্থা</div>'+lines.join('')+
    (ready?'<button class="test" onclick="startFullMock('+JSON.stringify(p.stage)+','+p.marks+','+p.minutes+')"><b>Start Full Mock Test</b><span>সব বিষয়ের প্রয়োজনীয় প্রশ্ন পাওয়া গেছে</span></button>':'<div class="notice" style="margin-top:8px">এখনো চালু হয়নি — প্রয়োজনীয় প্রশ্ন যোগ হলেই Full Mock Test চালু হবে।</div>')+
    '</div>';
  });
  if(!defs.length)html+='<div class="notice">এই Exam-এর Full Mock Ratio কনফিগার করা নেই।</div>';
  full.innerHTML=html;
 }
 var old=window.openFullMockSelection;
 window.openFullMockSelection=function(){if(old)old.apply(this,arguments);render();};
 window.rrbRefreshFullMockAvailability=render;
 window.addEventListener('rrb-question-bank-updated',render);
 window.addEventListener('rrb-questions-updated',render);
 window.addEventListener('rrb-folder-data-updated',render);
})();
</script>
"""
if "</body>" not in s: raise SystemExit("Missing body")
s=s.replace("</body>",js+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("PASS: Full Mock screen now reports per-subject ratio counts and only exposes Start when every ratio is satisfied.")
