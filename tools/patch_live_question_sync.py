from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Make the local bank mutable so the downloaded question set can be merged.
if "const questionBank = [" in s:
    s = s.replace("const questionBank = [", "let questionBank = [", 1)
if "let questionBank = [" not in s:
    raise SystemExit("Question bank declaration not found")

# Replace the question-pool function as a whole. This prevents one subject's
# questions from leaking into another subject or chapter's mock test.
a = s.find("function getPool(){")
b = s.find(chr(10) + "function startTest(", a)
if a < 0 or b < 0:
    raise SystemExit("Could not safely locate getPool()")
pool = """function getPool(){
 const folder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;
 return questionBank.filter(q=>{
  const folders=Array.isArray(q.folders)?q.folders:[];
  if(!folders.includes(folder)) return false;
  if(currentExam!=='Current Affairs' && currentSubject && String(q.subject||'').toLowerCase()!==String(currentSubject).toLowerCase()) return false;
  if(currentExam!=='Current Affairs' && currentChapter && String(q.chapter||'').toLowerCase()!==String(currentChapter).toLowerCase()) return false;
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
 const liveChapters=[...new Set(questionBank.filter(q=>(q.folders||[]).includes(currentExam)&&String(q.subject||'').toLowerCase()===String(s).toLowerCase()&&q.chapter).map(q=>String(q.chapter)))];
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
