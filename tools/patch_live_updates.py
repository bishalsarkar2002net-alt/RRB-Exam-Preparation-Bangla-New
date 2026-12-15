from pathlib import Path

root = Path(".")
html = root / "app/src/main/assets/index.html"
s = html.read_text(encoding="utf-8")

# Dedicated date-wise Current Affairs and exam-wise Online Mock Test folders.
home_marker = '<div class="grid" id="examGrid"></div>'
cards = """
 <div class="section-title">DAILY STUDY</div>
 <div class="grid">
  <button class="subject" onclick="openDailyAffairs()"><b>📅 Daily Current Affairs</b><small>Date-wise daily reading and explanations</small></button>
  <button class="subject" onclick="openOnlineMocks()"><b>📝 Online Mock Tests</b><small>New exam-wise question sets added online</small></button>
 </div>
 <p class="small" id="liveUpdateStatus">Connecting to online question bank…</p>
"""
if 'id="dailyAffairsPage"' not in s:
    s = s.replace(home_marker, home_marker + cards + """
<section id="dailyAffairsPage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button></div>
 <h2>Daily Current Affairs</h2><p class="small">Choose a date to read that day's current affairs.</p>
 <div class="subject-list" id="dailyAffairsDates"></div>
 <div id="dailyAffairsItems"></div>
</section>
<section id="onlineMocksPage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button></div>
 <h2>Online Mock Tests</h2><p class="small">Choose an exam. New online questions are added to its regular mock-test question pool.</p>
 <div class="subject-list" id="onlineMockExams"></div>
 <p class="small" id="onlineMockInfo"></p>
</section>
""")

# Include new sections in the common page hide/show list.
s=s.replace("['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage']",
            "['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage','dailyAffairsPage','onlineMocksPage']")

sync_js = r"""
const LIVE_CONTENT_URL='https://raw.githubusercontent.com/bishalsarkar2002net-alt/RRB-Exam-Preparation-Bangla-New/main/data/live_content.json';
let liveContentData={version:0,questions:[],currentAffairs:[]};

function safeLiveText(v){return String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function openDailyAffairs(){
 hideAll();document.getElementById('dailyAffairsPage').classList.remove('hidden');
 const dates=[...new Set((liveContentData.currentAffairs||[]).map(x=>x.date).filter(Boolean))].sort().reverse();
 const box=document.getElementById('dailyAffairsDates');
 box.innerHTML=dates.length?dates.map(d=>'<button class="subject" onclick="showAffairsDate(\''+d+'\')">'+safeLiveText(d)+'<small>Open daily current affairs →</small></button>').join(''):'<div class="notice">No current affairs published yet. Connect to the internet to check for new content.</div>';
 if(dates.length)showAffairsDate(dates[0]);
}
function showAffairsDate(date){
 const items=(liveContentData.currentAffairs||[]).filter(x=>x.date===date);
 document.getElementById('dailyAffairsItems').innerHTML='<h3>'+safeLiveText(date)+'</h3>'+items.map(x=>'<div class="notice"><b>'+safeLiveText(x.topic||'Current Affairs')+'</b><p>'+safeLiveText(x.question||x.title||x.content||'')+'</p>'+(x.answer?'<p class="correct">Answer: '+safeLiveText(x.answer)+'</p>':'')+(x.explanation?'<p>'+safeLiveText(x.explanation)+'</p>':'')+'</div>').join('');
}
function openOnlineMocks(){
 hideAll();document.getElementById('onlineMocksPage').classList.remove('hidden');
 const exams=['ALP','Technician','Group D','NTPC G','NTPC UG','JE','RPF Constable','RPF SI'];
 document.getElementById('onlineMockExams').innerHTML=exams.map(e=>'<button class="subject" onclick="openOnlineMockExam(\''+e+'\')"><b>'+e+'</b><small>Open exam stages and mock tests →</small></button>').join('');
 document.getElementById('onlineMockInfo').textContent=(liveContentData.questions||[]).length+' online questions currently available. New questions sync automatically when the app opens.';
}
function openOnlineMockExam(exam){openExam(exam);}
function applyLiveContent(data){
 if(!data||!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))return;
 liveContentData=data;
 if(typeof questionBank!=='undefined'&&Array.isArray(questionBank)){
  const seen=new Set(questionBank.map(q=>String(q.id)));
  data.questions.forEach((q,i)=>{
   if(!q||!q.question||!Array.isArray(q.options)||q.answer===undefined)return;
   const id='live-'+String(q.id||((data.version||'v')+'-'+i));
   if(seen.has(id))return;
   const folders=Array.isArray(q.folders)?q.folders:(q.exam?[q.exam]:[]);
   questionBank.push({...q,id,folders,stage:q.stage||'',subject:q.subject||'',chapter:q.chapter||'',source:q.source||'Online daily update'});
   seen.add(id);
  });
 }
 const status=document.getElementById('liveUpdateStatus');
 if(status)status.textContent='Online content synced • '+data.questions.length+' mock questions • '+data.currentAffairs.length+' current affairs entries • Version '+(data.version||1);
}
async function syncLiveContent(){
 const status=document.getElementById('liveUpdateStatus');
 try{
  if(!navigator.onLine)throw new Error('Offline');
  const response=await fetch(LIVE_CONTENT_URL+'?t='+Date.now(),{cache:'no-store'});
  if(!response.ok)throw new Error('Server response '+response.status);
  const data=await response.json();
  if(!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))throw new Error('Invalid online content format');
  applyLiveContent(data);
  localStorage.setItem('rrb_live_content_cache',JSON.stringify(data));
 }catch(err){
  try{const cached=JSON.parse(localStorage.getItem('rrb_live_content_cache')||'null');if(cached)applyLiveContent(cached);}catch(ignore){}
  if(status)status.textContent=localStorage.getItem('rrb_live_content_cache')?'Offline • Showing previously downloaded online content':'No internet connection • Existing app questions remain available';
 }
}
"""
if 'function openDailyAffairs()' not in s:
    s=s.replace('</script>',sync_js+'\nsyncLiveContent();\n</script>')
html.write_text(s,encoding="utf-8")

manifest=root/'app/src/main/AndroidManifest.xml'
m=manifest.read_text(encoding='utf-8')
if 'android.permission.INTERNET' not in m:
    m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android>','<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.INTERNET" />')
manifest.write_text(m,encoding='utf-8')

java=root/'app/src/main/java/com/rrbexam/bangla/MainActivity.java'
if java.exists():
    j=java.read_text(encoding='utf-8')
    if 'setAllowUniversalAccessFromFileURLs' not in j and 'settings.setAllowContentAccess(true);' in j:
        j=j.replace('settings.setAllowContentAccess(true);','settings.setAllowContentAccess(true);\n        settings.setAllowUniversalAccessFromFileURLs(true);')
    java.write_text(j,encoding='utf-8')
print('Added separate date-wise Current Affairs and exam-wise Online Mock folders with automatic online sync.')
