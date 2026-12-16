from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# The online sync merges questions into the local bank. It must be mutable.
n = 1 if "const questionBank = [" in s else 0
if n:
    s = s.replace("const questionBank = [", "let questionBank = [", 1)
if n == 0 and "let questionBank = [" not in s:
    raise SystemExit("Could not find questionBank declaration")

# Current Affairs questions are tagged to their own folder, not to a school subject.
s = s.replace(
    "function startCurrentAffairsTest(m){currentExam='Current Affairs';currentSubject='Daily Current Affairs';currentChapter='';startTest(m,'full')}",
    "function startCurrentAffairsTest(m){currentExam='Current Affairs';currentStage='';currentSubject='';currentChapter='';startTest(m,'full')}"
)

# Apply exam, stage, subject and chapter filters to every question pool.
pool_patch = """function getPool(){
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
a=s.find("function getPool(){")
b=s.find("\\nfunction startTest(",a)
if a<0 or b<0:
    raise SystemExit("Could not safely locate getPool()")
s=s[:a]+pool_patch+s[b:]
s=s.replace("if(kind==='full' && currentSubject==='') {currentSubject='Physics';currentChapter='Light'}",
            "if(kind==='full' && currentSubject==='' && currentExam!=='Current Affairs') {currentSubject='Physics';currentChapter='Light'}")

# Add chapter folders supplied by online questions to the existing chapter list.
old = "let chapters=chapterBank[s]||[];"
new = """let chapters=[...(chapterBank[s]||[])];
 const liveChapters=[...new Set(questionBank.filter(q=>(q.folders||[]).includes(currentExam)&&String(q.subject||'').toLowerCase()===String(s).toLowerCase()&&q.chapter).map(q=>String(q.chapter)))];
 liveChapters.forEach(c=>{if(!chapters.includes(c))chapters.push(c)});"""
if old in s:
    s=s.replace(old,new,1)
elif "const liveChapters=" not in s:
    raise SystemExit("Could not find openSubject chapter list")

# Make the online update status explicitly describe the seamless background sync.
s=s.replace(
    "setLiveStatus('Online updates synced • '+data.questions.length+' exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));",
    "setLiveStatus('New questions ready • '+data.questions.length+' online exam questions • '+data.currentAffairs.length+' current affairs • Version '+(data.version||1));"
)

# Ensure the initial sync is triggered once after the DOM and all handlers exist.
# The sync function itself guards concurrent requests.
if "syncLiveContent();" not in s:
    s=s.replace("</script>", "\nsyncLiveContent();\n</script>", 1)

p.write_text(s,encoding="utf-8")

# Ensure INTERNET permission and file-origin fetch permission for the local Android WebView.
manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
if "android.permission.INTERNET" not in m:
    m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'+chr(10)+'    <uses-permission android:name="android.permission.INTERNET" />',1)
manifest.write_text(m,encoding="utf-8")

java=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j=java.read_text(encoding="utf-8")
if "setAllowUniversalAccessFromFileURLs" not in j:
    j=j.replace("settings.setAllowContentAccess(true);",
                "settings.setAllowContentAccess(true);"+chr(10)+"        settings.setAllowUniversalAccessFromFileURLs(true);",1)
java.write_text(j,encoding="utf-8")

print("Enabled mutable online question merge, automatic live chapters, Current Affairs mock pool, and Android internet access.")
