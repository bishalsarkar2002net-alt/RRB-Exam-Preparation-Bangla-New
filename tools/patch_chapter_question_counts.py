from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

needle = """  document.getElementById('chapterGrid').innerHTML=chapters.map((c,i)=>
  '<button class="subject" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+c+'</b><small>Chapter '+(i+1)+' → Mock Tests</small></button>'
 ).join('');"""

replacement = """  document.getElementById('chapterGrid').innerHTML=chapters.map((c,i)=>{
  const count=rrbChapterQuestionCount(s,c);
  return '<button class="subject" onclick="selectChapter('+JSON.stringify(c)+')"><b>📁 '+c+'</b><small>Chapter '+(i+1)+' • '+count+' Questions</small></button>';
 }).join('');"""

if needle not in s:
    raise SystemExit("Could not locate the chapter folder rendering block; refusing an unsafe partial patch.")

helper = r"""
function rrbChapterQuestionCount(subject,chapter){
 const folder=rrbFolderForExam();
 return questionBank.filter(q=>{
  if(q.reviewRequired)return false;
  const folders=Array.isArray(q.folders)?q.folders:[];
  if(!folders.includes(folder))return false;
  if(String(q.subject||'').toLowerCase()!==String(subject).toLowerCase())return false;
  if(String(q.chapter||'').toLowerCase()!==String(chapter).toLowerCase())return false;
  const source=String(q.exam||'');
  if(currentExam==='RPF Constable' && !/RPF\s+Constable/i.test(source))return false;
  if(currentExam==='RPF SI' && !/RPF\s+SI/i.test(source))return false;
  if(currentExam==='NTPC G' && /NTPC\s+UG/i.test(source))return false;
  if(currentExam==='NTPC UG' && /NTPC\s+GRADUATE/i.test(source))return false;
  return true;
 }).length;
}
"""

if "function rrbChapterQuestionCount(" not in s:
    anchor = "function openSubject(s){"
    if anchor not in s:
        raise SystemExit("Could not locate openSubject function.")
    s=s.replace(anchor,helper+"\n"+anchor,1)

s=s.replace(needle,replacement,1)
p.write_text(s,encoding="utf-8")
print("PASS: chapter folders display live per-exam question counts from questionBank.")
