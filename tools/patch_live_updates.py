from pathlib import Path

# Add live content sync to the WebView app. The JSON feed is hosted in this public repo.
root = Path(".")
html = root / "app/src/main/assets/index.html"
s = html.read_text(encoding="utf-8")

home_marker = '<div class="grid" id="examGrid"></div>'
if 'id="liveUpdateStatus"' not in s:
    s = s.replace(home_marker, home_marker + '''
 <div class="row" style="margin-top:16px"><b>ONLINE UPDATES</b><button class="secondary" onclick="syncLiveContent(true)">Refresh Questions</button></div>
 <p class="small" id="liveUpdateStatus">Checking for new questions…</p>
 <div id="liveCurrentAffairs"></div>''')

sync_js = r"""
const LIVE_CONTENT_URL='https://raw.githubusercontent.com/bishalsarkar2002net-alt/RRB-Exam-Preparation-Bangla-New/main/data/live_content.json';
function renderLiveCurrentAffairs(items){
 const box=document.getElementById('liveCurrentAffairs'); if(!box)return;
 if(!items||!items.length){box.innerHTML='';return;}
 box.innerHTML='<div class="section-title">LATEST CURRENT AFFAIRS</div>'+items.slice(0,10).map((x,i)=>'<div class="notice"><b>'+(x.date||'')+' • '+(x.topic||'Current Affairs')+'</b><p>'+((x.question||x.title||'').replace(/</g,'&lt;'))+'</p>'+(x.answer?'<p class="correct">Answer: '+String(x.answer).replace(/</g,'&lt;')+'</p>':'')+(x.explanation?'<p>'+String(x.explanation).replace(/</g,'&lt;')+'</p>':'')+'</div>').join('');
}
function applyLiveContent(data){
 if(!data||!Array.isArray(data.questions))return;
 const seen=new Set(questionBank.map(q=>String(q.id)));
 data.questions.forEach((q,i)=>{
   if(!q||!q.question||!q.options||!q.answer)return;
   const id='live-'+String(q.id||((data.version||'v')+'-'+i));
   if(seen.has(id))return;
   const folders=Array.isArray(q.folders)?q.folders:(q.exam?[q.exam]:[]);
   questionBank.push({...q,id,folders});
   seen.add(id);
 });
 renderLiveCurrentAffairs(data.currentAffairs||[]);
}
async function syncLiveContent(showMessage=false){
 const status=document.getElementById('liveUpdateStatus');
 try{
   if(!navigator.onLine)throw new Error('Offline');
   const response=await fetch(LIVE_CONTENT_URL+'?t='+Date.now(),{cache:'no-store'});
   if(!response.ok)throw new Error('Server response '+response.status);
   const data=await response.json();
   if(!Array.isArray(data.questions))throw new Error('Invalid update file');
   applyLiveContent(data);
   localStorage.setItem('rrb_live_content_cache',JSON.stringify(data));
   localStorage.setItem('rrb_live_content_version',String(data.version||''));
   if(status)status.textContent='Updated • '+data.questions.length+' online questions • Version '+(data.version||1);
 }catch(err){
   try{
     const cached=JSON.parse(localStorage.getItem('rrb_live_content_cache')||'null');
     if(cached)applyLiveContent(cached);
   }catch(ignore){}
   if(status)status.textContent=localStorage.getItem('rrb_live_content_cache')?'Offline • Showing saved online questions':'No internet update available. Existing questions are still available.';
 }
}
"""
if 'function syncLiveContent(' not in s:
    s = s.replace('</script>', sync_js + '\nrenderLiveCurrentAffairs([]);\nsyncLiveContent(false);\n</script>')

html.write_text(s, encoding="utf-8")

manifest = root / "app/src/main/AndroidManifest.xml"
m = manifest.read_text(encoding="utf-8")
if 'android.permission.INTERNET' not in m:
    m = m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">', '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.INTERNET" />')
manifest.write_text(m, encoding="utf-8")

java = root / "app/src/main/java/com/rrbexam/bangla/MainActivity.java"
if java.exists():
    j = java.read_text(encoding="utf-8")
    if 'setAllowUniversalAccessFromFileURLs' not in j:
        j = j.replace('settings.setAllowContentAccess(true);', 'settings.setAllowContentAccess(true);\n        settings.setAllowUniversalAccessFromFileURLs(true);')
    java.write_text(j, encoding="utf-8")
print("Live online question and current-affairs sync added.")
