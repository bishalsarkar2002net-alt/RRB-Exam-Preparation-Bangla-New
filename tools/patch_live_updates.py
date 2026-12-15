from pathlib import Path

root = Path(".")
html = root / "app/src/main/assets/index.html"
s = html.read_text(encoding="utf-8")

# Keep the existing exam mock-test system exactly as it is. Add only a Current Affairs reading folder and its own mock tests.
home_marker = '<div class="grid" id="examGrid"></div>'
cards = """
 <div class="section-title">CURRENT AFFAIRS</div>
 <div class="grid">
  <button class="subject" onclick="openDailyAffairs()"><b>📅 Daily Current Affairs</b><small>Date-wise reading, answers and explanations</small></button>
 </div>
 <p class="small" id="liveUpdateStatus">Connecting to online updates…</p>
"""
if 'id="dailyAffairsPage"' not in s:
    s = s.replace(home_marker, home_marker + cards + """
<section id="dailyAffairsPage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button></div>
 <h2>Daily Current Affairs</h2>
 <div class="row" style="margin:12px 0"><b>Current Affairs Mock Test</b></div>
 <div id="currentAffairsMockButtons"></div>
 <p class="small">Choose a date below to read daily questions and explanations.</p>
 <div class="subject-list" id="dailyAffairsDates"></div>
 <div id="dailyAffairsItems"></div>
</section>
""")
else:
    # Remove the previously-added extra Online Mock Tests card and any duplicate online-mock page.
    s = s.replace('''  <button class="subject" onclick="openOnlineMocks()"><b>📝 Online Mock Tests</b><small>New exam-wise question sets added online</small></button>
''','')
    s = s.replace('''<section id="onlineMocksPage" class="hidden">
 <div class="row"><button class="back" onclick="goHome()">← Home</button></div>
 <h2>Online Mock Tests</h2><p class="small">Choose an exam. New online questions are added to its regular mock-test question pool.</p>
 <div class="subject-list" id="onlineMockExams"></div>
 <p class="small" id="onlineMockInfo"></p>
</section>
''','')
    s = s.replace('<div class="row"><button class="back" onclick="goHome()">← Home</button></div>\n <h2>Daily Current Affairs</h2><p class="small">Choose a date to read that day\'s current affairs.</p>',
'''<div class="row"><button class="back" onclick="goHome()">← Home</button></div>
 <h2>Daily Current Affairs</h2>
 <div class="row" style="margin:12px 0"><b>Current Affairs Mock Test</b></div>
 <div id="currentAffairsMockButtons"></div>
 <p class="small">Choose a date below to read daily questions and explanations.</p>''')

# Ensure hideAll includes the Current Affairs reading page and does not depend on a redundant mock page.
s=s.replace("'profilePage','dailyAffairsPage','onlineMocksPage'","'profilePage','dailyAffairsPage'")
s=s.replace("'profilePage','dailyAffairsPage'","'profilePage','dailyAffairsPage'")

sync_js = r"""
const LIVE_CONTENT_URL='https://raw.githubusercontent.com/bishalsarkar2002net-alt/RRB-Exam-Preparation-Bangla-New/main/data/live_content.json';
let liveContentData={version:0,questions:[],currentAffairs:[]};
function safeLiveText(v){return String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function openDailyAffairs(){
 hideAll();document.getElementById('dailyAffairsPage').classList.remove('hidden');
 const dates=[...new Set((liveContentData.currentAffairs||[]).map(x=>x.date).filter(Boolean))].sort().reverse();
 const box=document.getElementById('dailyAffairsDates');
 box.innerHTML=dates.length?dates.map(d=>'<button class="subject" onclick="showAffairsDate(\''+d+'\')">'+safeLiveText(d)+'<small>Open daily current affairs →</small></button>').join(''):'<div class="notice">No current affairs published yet. Connect to the internet to check for updates.</div>';
 if(dates.length)showAffairsDate(dates[0]);
 const mockBox=document.getElementById('currentAffairsMockButtons');
 if(mockBox)mockBox.innerHTML=[10,20,75,100].map(m=>'<button class="test" onclick="startCurrentAffairsTest('+m+')"><b>'+m+' Marks</b><span>Current Affairs Mock Test</span></button>').join('');
}
function showAffairsDate(date){
 const items=(liveContentData.currentAffairs||[]).filter(x=>x.date===date);
 document.getElementById('dailyAffairsItems').innerHTML='<h3>'+safeLiveText(date)+'</h3>'+items.map(x=>'<div class="notice"><b>'+safeLiveText(x.topic||'Current Affairs')+'</b><p>'+safeLiveText(x.question||x.title||x.content||'')+'</p>'+(x.options?'<p>'+Object.entries(x.options).map(([k,v])=>safeLiveText(k)+'. '+safeLiveText(v)).join('<br>')+'</p>':'')+(x.answer?'<p class="correct">Answer: '+safeLiveText(x.answer)+'</p>':'')+(x.explanation?'<p>'+safeLiveText(x.explanation)+'</p>':'')+'</div>').join('');
}
function startCurrentAffairsTest(m){
 currentExam='Current Affairs';currentSubject='Daily Current Affairs';currentChapter='';
 startTest(m,'full');
}
function applyLiveContent(data){
 if(!data||!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))return;
 liveContentData=data;
 if(typeof questionBank!=='undefined'&&Array.isArray(questionBank)){
  const seen=new Set(questionBank.map(q=>String(q.id)));
  const add=(q,id,folders)=>{
   if(!q||!q.question||!q.options||q.answer===undefined||seen.has(String(id)))return;
   questionBank.push({...q,id,folders,exam:q.exam||'Daily Current Affairs',source:q.source||'Online daily update'});
   seen.add(String(id));
  };
  data.questions.forEach((q,i)=>{
   const id='live-'+String(q.id||((data.version||'v')+'-'+i));
   add(q,id,Array.isArray(q.folders)?q.folders:(q.exam?[q.exam]:[]));
  });
  data.currentAffairs.forEach((q,i)=>{
   if(q.options&&q.answer!==undefined)add(q,'ca-'+String(q.id||((q.date||'date')+'-'+i)),['Current Affairs']);
  });
 }
 const status=document.getElementById('liveUpdateStatus');
 if(status)status.textContent='Online updates synced • '+data.questions.length+' exam mock questions • '+data.currentAffairs.length+' daily affairs entries';
}
async function syncLiveContent(){
 const status=document.getElementById('liveUpdateStatus');
 try{
  if(!navigator.onLine)throw new Error('Offline');
  const response=await fetch(LIVE_CONTENT_URL+'?t='+Date.now(),{cache:'no-store'});
  if(!response.ok)throw new Error('Server response '+response.status);
  const data=await response.json();
  if(!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))throw new Error('Invalid online content format');
  applyLiveContent(data);localStorage.setItem('rrb_live_content_cache',JSON.stringify(data));
 }catch(err){
  try{const cached=JSON.parse(localStorage.getItem('rrb_live_content_cache')||'null');if(cached)applyLiveContent(cached);}catch(ignore){}
  if(status)status.textContent=localStorage.getItem('rrb_live_content_cache')?'Offline • Showing previously downloaded content':'No internet • Existing mock tests remain available';
 }
}
"""
if 'function startCurrentAffairsTest(' not in s:
    s=s.replace('</script>',sync_js+'\nsyncLiveContent();\n</script>')
html.write_text(s,encoding="utf-8")

manifest=root/'app/src/main/AndroidManifest.xml'
m=manifest.read_text(encoding='utf-8')
if 'android.permission.INTERNET' not in m:
    m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">','<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.INTERNET" />')
manifest.write_text(m,encoding='utf-8')

java=root/'app/src/main/java/com/rrbexam/bangla/MainActivity.java'
if java.exists():
    j=java.read_text(encoding='utf-8')
    if 'setAllowUniversalAccessFromFileURLs' not in j and 'settings.setAllowContentAccess(true);' in j:
        j=j.replace('settings.setAllowContentAccess(true);','settings.setAllowContentAccess(true);\n        settings.setAllowUniversalAccessFromFileURLs(true);')
    java.write_text(j,encoding='utf-8')
print('Preserved existing exam mock tests; added a dedicated Current Affairs mock test and date-wise reading folder.')
