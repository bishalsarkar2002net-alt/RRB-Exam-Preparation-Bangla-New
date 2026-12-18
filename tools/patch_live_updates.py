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

# Move the reading page outside the Home section; nested pages cannot be shown after Home is hidden.
daily_start = s.find('<section id="dailyAffairsPage" class="hidden">')
if daily_start >= 0:
    daily_end = s.find('</section>', daily_start) + len('</section>')
    daily_page = s[daily_start:daily_end]
    s = s[:daily_start] + s[daily_end:]
    home_boundary = "</section>\n<section id=\"examPage\""
    if home_boundary in s:
        s = s.replace(home_boundary, "</section>\n" + daily_page + "\n<section id=\"examPage\"", 1)

# Keep the student greeting and local profile name functional.
s = s.replace('<div class="welcome"><h2>Select an Exam</h2><span class="chip">Free Demo</span></div>',
'''<div class="welcome"><h2 id="welcomeName">Hello! Student</h2><span class="chip">Free Demo</span></div>''')
s = s.replace('<input class="field" placeholder="Full Name">','<input class="field" id="studentFullName" placeholder="Full Name" autocomplete="name">')
s = s.replace("<button class=\"primary\" onclick=\"alert('Online account registration is not enabled in this demo.')\">Create Account</button>",
              '<button class="primary" onclick="saveStudentAccount()">Save Account</button>')
s = s.replace("function showProfile(){hideAll();document.getElementById('profilePage').classList.remove('hidden')}",
'''function showProfile(){hideAll();document.getElementById('profilePage').classList.remove('hidden');document.getElementById('studentFullName').value=localStorage.getItem('rrb_student_name')||'';}''')

sync_js = r"""
const LIVE_CONTENT_URL='https://raw.githubusercontent.com/bishalsarkar2002net-alt/RRB-Exam-Preparation-Bangla-New/fix/profile-practice-notifications-bundle/data/live_content.json';
let liveContentData={version:0,updatedAt:'',questions:[],currentAffairs:[],notifications:[]};
let liveSyncBusy=false;
function safeLiveText(v){return String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function setLiveStatus(message){const el=document.getElementById('liveUpdateStatus');if(el)el.textContent=message;}
function readLiveCache(){try{const c=JSON.parse(localStorage.getItem('rrb_live_content_cache')||'null');if(c&&Array.isArray(c.questions)&&Array.isArray(c.currentAffairs)){applyLiveContent(c);return true;}}catch(e){}return false;}
function openDailyAffairs(){
 hideAll();document.getElementById('dailyAffairsPage').classList.remove('hidden');
 const dates=[...new Set((liveContentData.currentAffairs||[]).map(x=>x.date).filter(Boolean))].sort().reverse();
 const box=document.getElementById('dailyAffairsDates');
 box.innerHTML=dates.length?dates.map(d=>'<button class="subject" onclick="showAffairsDate(\''+safeLiveText(d)+'\')">'+safeLiveText(d)+'<small>Open daily current affairs →</small></button>').join(''):'<div class="notice">No current affairs published yet. Connect to the internet to check for updates.</div>';
 if(dates.length)showAffairsDate(dates[0]);
 const mockBox=document.getElementById('currentAffairsMockButtons');
 if(mockBox)mockBox.innerHTML='<button class="test" onclick="startCurrentAffairsTest(20)"><b>20 Marks</b><span>Current Affairs Mock Test</span></button>';
}
function showAffairsDate(date){
 const items=(liveContentData.currentAffairs||[]).filter(x=>x.date===date);
 document.getElementById('dailyAffairsItems').innerHTML='<h3>'+safeLiveText(date)+'</h3>'+items.map(x=>'<div class="notice"><b>'+safeLiveText(x.topic||'Current Affairs')+'</b><p>'+safeLiveText(x.question||x.title||x.content||'')+'</p>'+(x.options?'<p>'+Object.entries(x.options).map(([k,v])=>safeLiveText(k)+'. '+safeLiveText(v)).join('<br>')+'</p>':'')+(x.answer?'<p class="correct">Answer: '+safeLiveText(x.answer)+'</p>':'')+(x.explanation?'<p>'+safeLiveText(x.explanation)+'</p>':'')+'</div>').join('');
}
function startCurrentAffairsTest(m){currentExam='Current Affairs';currentSubject='Daily Current Affairs';currentChapter='';startTest(m,'full');}
function applyLiveContent(data){
 if(!data||!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))return false;
 liveContentData={version:Number(data.version)||0,updatedAt:data.updatedAt||'',questions:data.questions,currentAffairs:data.currentAffairs,notifications:Array.isArray(data.notifications)?data.notifications:[]};
 if(typeof questionBank!=='undefined'&&Array.isArray(questionBank)){
  questionBank=questionBank.filter(q=>!String(q.id||'').startsWith('live-')&&!String(q.id||'').startsWith('ca-'));
  const add=(q,id,defaultFolders)=>{
   if(!q||!q.question||!q.options||q.answer===undefined)return;
   const folders=Array.isArray(q.folders)&&q.folders.length?q.folders:(q.exam?[q.exam]:defaultFolders);
   questionBank.push({...q,id,folders,exam:q.exam||folders[0]||'Online Questions',source:q.source||'Online Question Bank'});
  };
  data.questions.forEach((q,i)=>add(q,'live-'+String(q.id||((data.version||'v')+'-'+i)),[]));
  data.currentAffairs.forEach((q,i)=>{if(q.options&&q.answer!==undefined)add(q,'ca-'+String(q.id||((q.date||'date')+'-'+i)),['Current Affairs']);});
 }
 setLiveStatus('Online updates synced • '+data.questions.length+' exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));
 if(typeof renderNotifications==='function')renderNotifications();
 return true;
}
async function syncLiveContent(){
 if(liveSyncBusy)return;
 if(!navigator.onLine){setLiveStatus('Offline • Showing saved online questions');return;}
 liveSyncBusy=true;setLiveStatus('Checking online questions…');
 let timer;
 try{
  const controller=new AbortController();timer=setTimeout(()=>controller.abort(),12000);
  const response=await fetch(LIVE_CONTENT_URL+'?t='+Date.now(),{cache:'no-store',signal:controller.signal});
  clearTimeout(timer);
  if(!response.ok)throw new Error('HTTP '+response.status);
  const data=await response.json();
  if(!Number.isFinite(Number(data.version))||!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))throw new Error('Invalid online question bank');
  if(applyLiveContent(data))localStorage.setItem('rrb_live_content_cache',JSON.stringify(data));
 }catch(err){
  if(timer)clearTimeout(timer);
  const cached=readLiveCache();
  setLiveStatus(cached?'Internet unavailable • Showing saved questions':'Could not connect • Check internet; offline questions remain available');
 }finally{liveSyncBusy=false;}
}
window.addEventListener('online',syncLiveContent);
window.addEventListener('offline',()=>setLiveStatus('Offline • Showing saved online questions'));
setInterval(syncLiveContent,300000);
readLiveCache();
syncLiveContent();
"""
if 'function startCurrentAffairsTest(' not in s:
    s=s.replace('</script>',sync_js+'\nsyncLiveContent();\n</script>')
# Add Notifications and My Tests bottom navigation pages.
old_nav = """<nav class="tabbar"><button onclick="goHome()"><b>⌂</b>Home</button><button onclick="showProfile()"><b>♙</b>Profile</button><button onclick="alert('PDF question import is managed in the project update.')"><b>▤</b>Resources</button></nav>"""
new_nav = """<nav class="tabbar"><button onclick="goHome()"><b>⌂</b>Home</button><button onclick="showNotifications()"><b>♢</b>Notifications <span id="notificationCount" class="chip" style="padding:2px 6px">0</span></button><button onclick="showMyTests()"><b>▤</b>My Tests</button><button onclick="showProfile()"><b>♙</b>Profile</button></nav>"""
new_pages = """<section id="notificationsPage" class="hidden"><div class="row"><button class="back" onclick="goHome()">← Home</button></div><h2>Notifications</h2><p class="small">New questions, mock tests, chapters and daily current affairs.</p><div id="notificationsList" class="subject-list"></div></section><section id="myTestsPage" class="hidden"><div class="row"><button class="back" onclick="goHome()">← Home</button></div><h2>My Tests</h2><p class="small">Your completed tests and scores saved on this device.</p><div class="result-grid" id="myTestSummary"></div><div class="row"><b>Test History</b><button class="secondary" onclick="clearMyTests()">Clear History</button></div><div id="myTestHistory" class="subject-list"></div></section>"""
if old_nav in s and 'id="notificationsPage"' not in s: s = s.replace(old_nav, new_pages + new_nav)
s = s.replace("['home','examPage','subjectPage','testPage','resultPage','profilePage']", "['home','examPage','subjectPage','testPage','resultPage','profilePage','dailyAffairsPage','notificationsPage','myTestsPage']")
s = s.replace("attempt={score,total,correct,wrong,unattempted,when:Date.now(),exam:currentExam};", "attempt={score,total,correct,wrong,unattempted,when:Date.now(),exam:currentExam,subject:currentSubject,chapter:currentChapter,marks:currentTestMarks};")
extra_js = "\nfunction showNotifications(){hideAll();document.getElementById('notificationsPage').classList.remove('hidden');renderNotifications();}\nfunction renderNotifications(){\n const items=[...(liveContentData.notifications||[]),...(liveContentData.questions||[]).map((q,i)=>({...q,id:q.id||'q'+i,type:'New Question'})),...(liveContentData.currentAffairs||[]).map((q,i)=>({...q,id:q.id||'ca'+i,type:'Current Affairs'}))];\n const list=document.getElementById('notificationsList'),count=document.getElementById('notificationCount');\n if(count)count.textContent=items.length;\n if(list)list.innerHTML=items.length?items.slice().reverse().map(n=>'<div class=\"notice\"><div class=\"row\"><b>'+safeLiveText(n.title||n.topic||n.type||'New update')+'</b><span class=\"chip\">'+safeLiveText(n.type||'Update')+'</span></div><p>'+safeLiveText(n.description||n.question||n.content||'New content added')+'</p><small>'+safeLiveText(n.date||n.publishedAt||liveContentData.updatedAt||'Recently')+'</small></div>').join(''):'<div class=\"notice\">No updates yet. New questions and current affairs will appear here.</div>';\n}\nfunction showMyTests(){hideAll();document.getElementById('myTestsPage').classList.remove('hidden');renderMyTests();}\nfunction renderMyTests(){\n const a=JSON.parse(localStorage.getItem('rrb_attempts')||'[]').slice().reverse(),sum=document.getElementById('myTestSummary'),list=document.getElementById('myTestHistory');\n const avg=a.length?a.reduce((v,x)=>v+(Number(x.score)||0),0)/a.length:0,best=a.length?Math.max(...a.map(x=>Number(x.score)||0)):0;\n sum.innerHTML=[['Tests Taken',a.length],['Average Score',avg.toFixed(2)],['Best Score',best.toFixed(2)],['Latest',a.length?new Date(a[0].when).toLocaleDateString():'—']].map(x=>'<div class=\"metric\"><span>'+x[0]+'</span><b>'+x[1]+'</b></div>').join('');\n list.innerHTML=a.length?a.map(x=>'<div class=\"notice\"><div class=\"row\"><b>'+safeLiveText(x.exam||'Mock Test')+'</b><span class=\"chip\">'+Number(x.score||0).toFixed(2)+' / '+Number(x.total||0)+'</span></div><p>'+safeLiveText(x.subject||'')+(x.chapter?' • '+safeLiveText(x.chapter):'')+'</p><p>Correct: '+(x.correct||0)+' • Wrong: '+(x.wrong||0)+' • Unattempted: '+(x.unattempted||0)+'</p><small>'+new Date(x.when).toLocaleString()+'</small></div>').join(''):'<div class=\"notice\">No tests completed yet. Submit a mock test to see your result history here.</div>';\n}\nfunction clearMyTests(){if(confirm('Clear saved test history on this device?')){localStorage.removeItem('rrb_attempts');renderMyTests();}}\n"
extra_js += r"""
function updateStudentGreeting(){const n=(localStorage.getItem('rrb_student_name')||'').trim();const h=document.getElementById('welcomeName');if(h)h.textContent='Hello! '+(n?n.split(/\s+/)[0]:'Student');}
function saveStudentAccount(){const n=document.getElementById('studentFullName').value.trim();if(!n){alert('Please enter your full name.');return;}localStorage.setItem('rrb_student_name',n);updateStudentGreeting();goHome();}
"""
s = s.replace('</script>', extra_js + '\nupdateStudentGreeting();\n</script>')
s = s.replace("if(status)status.textContent='Online updates synced • '+data.questions.length+' exam mock questions • '+data.currentAffairs.length+' daily affairs entries';", "if(status)status.textContent='Online updates synced • '+data.questions.length+' exam mock questions • '+data.currentAffairs.length+' daily affairs entries';\n if(typeof renderNotifications==='function')renderNotifications();")
# Fix navigation: hide every top-level and injected page before showing the selected page.
s=s.replace(
    "function hideAll(){['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage'].forEach(id=>document.getElementById(id).classList.add('hidden'))}",
    "function hideAll(){['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage','dailyAffairsPage','notificationsPage','myTestsPage'].forEach(id=>{const el=document.getElementById(id);if(el)el.classList.add('hidden')})}"
)
s=s.replace(
    "function hideAll(){['home','examPage','subjectPage','testPage','resultPage','profilePage'].forEach(id=>document.getElementById(id).classList.add('hidden'))}",
    "function hideAll(){['home','examPage','stagePage','subjectPage','testPage','resultPage','profilePage','dailyAffairsPage','notificationsPage','myTestsPage'].forEach(id=>{const el=document.getElementById(id);if(el)el.classList.add('hidden')})}"
)

# Requested UI cleanup: Current Affairs has only a 20-mark test; hide demo/import status cards.
s=s.replace('<span class="chip">Free Demo</span>','')
s=s.replace('Free Demo','')
def remove_notice_container(html, phrase):
    import re
    pos=html.lower().find(phrase.lower())
    if pos < 0: return html
    opens=list(re.finditer(r'<(div|p|section|article|aside)\b[^>]*>',html[:pos],re.I))
    if not opens: return html.replace(phrase,'')
    tag=opens[-1].group(1)
    token=re.compile(r'<(/?)'+re.escape(tag)+r'\b[^>]*>',re.I)
    depth=0
    for match in token.finditer(html,opens[-1].start()):
        if match.group(1):
            depth-=1
            if depth==0:
                return html[:opens[-1].start()]+html[match.end():]
        elif not match.group(0).endswith('/>'):
            depth+=1
    return html.replace(phrase,'')
for phrase in ('Question Bank imported:', 'Question Bank imported'):
    s=remove_notice_container(s,phrase)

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
print('Added Notifications and My Tests; existing exam mock tests preserved.')
