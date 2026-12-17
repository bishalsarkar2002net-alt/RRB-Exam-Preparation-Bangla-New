from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Make the local bank mutable so the downloaded question set can be merged.
if "const questionBank = [" in s:
    s = s.replace("const questionBank = [", "let questionBank = [", 1)
if "let questionBank = [" not in s:
    raise SystemExit("Question bank declaration not found")

# Preserve the original local bank and merge server entries by their stable IDs.
s=s.replace("let liveSyncBusy=false;", "let liveSyncBusy=false;"+chr(10)+"let localQuestionBankSnapshot=null;", 1)
apply_patch = """function applyLiveContent(data){
 if(!data||!Array.isArray(data.questions)||!Array.isArray(data.currentAffairs))return false;
 liveContentData={version:Number(data.version)||0,updatedAt:data.updatedAt||'',questions:data.questions,currentAffairs:data.currentAffairs,notifications:Array.isArray(data.notifications)?data.notifications:[]};
 if(typeof questionBank!=='undefined'&&Array.isArray(questionBank)){
  if(!localQuestionBankSnapshot)localQuestionBankSnapshot=questionBank.map(q=>({...q}));
  questionBank=localQuestionBankSnapshot.map(q=>({...q}));
  const add=(q,id,defaultFolders)=>{
   if(!q||!q.question||!q.options||q.answer===undefined)return;
   const folders=Array.isArray(q.folders)&&q.folders.length?q.folders:(q.exam?[q.exam]:defaultFolders);
   const normalizedQuestion=String(q.question).trim().replace(/\\s+/g,' ');
   const duplicate=questionBank.some(existing=>
    String(existing.question||'').trim().replace(/\\s+/g,' ')===normalizedQuestion &&
    String(existing.answer||'')===String(q.answer||'') &&
    JSON.stringify(existing.options||{})===JSON.stringify(q.options||{})
   );
   if(duplicate)return;
   // Keep online IDs in a separate namespace: they must never overwrite
   // the bundled PDF question IDs with the same numeric value.
   const prefix=defaultFolders.includes('Current Affairs')?'ca-':'live-';
   const incomingId=prefix+String(q.id!==undefined&&q.id!==null?q.id:id);
   const item={...q,id:incomingId,folders,exam:q.exam||folders[0]||'Online Questions',source:q.source||'Online Question Bank'};
   const index=questionBank.findIndex(existing=>String(existing.id)===String(incomingId));
   if(index>=0)questionBank[index]={...questionBank[index],...item,id:incomingId};
   else questionBank.push(item);
  };
  data.questions.forEach((q,i)=>add(q,'live-'+String((data.version||'v')+'-'+i),[]));
  data.currentAffairs.forEach((q,i)=>{if(q.options&&q.answer!==undefined)add(q,'ca-'+String(q.id||((q.date||'date')+'-'+i)),['Current Affairs']);});
 }
 setLiveStatus('New questions ready • '+data.questions.length+' online exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));
 if(typeof renderNotifications==='function')renderNotifications();
 return true;
}"""
a=s.find("function applyLiveContent(data){")
b=s.find("async function syncLiveContent()",a)
if a<0 or b<0:
    raise SystemExit("Could not safely locate applyLiveContent() in the generated app")
s=s[:a]+apply_patch+chr(10)+s[b:]

# Replace the question-pool function as a whole. This prevents one subject's
# questions from leaking into another subject or chapter's mock test.
a = s.find("function getPool(){")
b = s.find(chr(10) + "function startTest(", a)
if a < 0 or b < 0:
    raise SystemExit("Could not safely locate getPool()")
pool = """function getPool(){
 const folder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;
 return questionBank.filter(q=>{
  if(q.reviewRequired) return false;
  const folders=Array.isArray(q.folders)?q.folders:[];
  if(!folders.includes(folder)) return false;
  const placements=Array.isArray(q.placements)?q.placements:[];
  if(currentExam!=='Current Affairs' && placements.length){
   const matching=placements.some(p=>p.exam===folder&&(!currentSubject||String(p.subject||'').toLowerCase()===String(currentSubject).toLowerCase())&&(!currentChapter||String(p.chapter||'').toLowerCase()===String(currentChapter).toLowerCase()));
   if(!matching)return false;
  } else {
   if(currentExam!=='Current Affairs' && currentSubject && String(q.subject||'').toLowerCase()!==String(currentSubject).toLowerCase()) return false;
   if(currentExam!=='Current Affairs' && currentChapter && String(q.chapter||'').toLowerCase()!==String(currentChapter).toLowerCase()) return false;
  }
  if(currentStage && q.stage && String(q.stage).toLowerCase()!==String(currentStage).toLowerCase()) return false;
  return true;
 });
}"""
s = s[:a] + pool + s[b:]

# Current Affairs tests use the Current Affairs folder, not Physics/Light.
s = s.replace(
    "function startCurrentAffairsTest(m){currentExam='Current Affairs';currentSubject='Daily Current Affairs';currentChapter='';startTest(m,'full')}",
    "function startCurrentAffairsTest(m){currentExam='Current Affairs';currentStage='';currentSubject='';currentChapter='';startTest(m,'full')}"
)
s = s.replace(
    "if(kind==='full' && currentSubject==='') {currentSubject='Physics';currentChapter='Light'}",
    "if(kind==='full' && currentSubject==='' && currentExam!=='Current Affairs') {currentSubject='Physics';currentChapter='Light'}"
)

# Add chapters from the online bank to the subject's chapter list.
old = "let chapters=chapterBank[s]||[];"
new = """let chapters=[...(chapterBank[s]||[])];
 const liveFolder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;\n const liveChapters=[...new Set(questionBank.flatMap(q=>{
  const placed=Array.isArray(q.placements)?q.placements.filter(p=>p.exam===liveFolder&&String(p.subject||'').toLowerCase()===String(s).toLowerCase()).map(p=>p.chapter):[];
  const legacy=(q.folders||[]).includes(liveFolder)&&String(q.subject||'').toLowerCase()===String(s).toLowerCase()&&q.chapter?[q.chapter]:[];
  return [...placed,...legacy].filter(Boolean).map(String);
 }))];
 liveChapters.forEach(c=>{if(!chapters.includes(c))chapters.push(c)});"""
if old in s:
    s = s.replace(old, new, 1)
elif "const liveChapters=" not in s:
    raise SystemExit("Could not find openSubject chapter list")

s = s.replace(
    "setLiveStatus('Online updates synced • '+data.questions.length+' exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));",
    "setLiveStatus('New questions ready • '+data.questions.length+' online exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));"
)
p.write_text(s, encoding="utf-8")

# Android WebView requires INTERNET permission and cross-origin access from file://.
manifest = Path("app/src/main/AndroidManifest.xml")
m = manifest.read_text(encoding="utf-8")
if "android.permission.INTERNET" not in m:
    m = m.replace(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">' + chr(10) + '    <uses-permission android:name="android.permission.INTERNET" />',
        1
    )
manifest.write_text(m, encoding="utf-8")

java = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j = java.read_text(encoding="utf-8")
if "setAllowUniversalAccessFromFileURLs" not in j:
    j = j.replace(
        "settings.setAllowContentAccess(true);",
        "settings.setAllowContentAccess(true);" + chr(10) + "        settings.setAllowUniversalAccessFromFileURLs(true);",
        1
    )
java.write_text(j, encoding="utf-8")

print("Live question sync, offline cache, exam/subject/chapter filtering and Current Affairs test pool are ready.")
