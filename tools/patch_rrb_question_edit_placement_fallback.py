from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
old="  editing=q;placements=(q.placements||[]).map(p=>({...p}));$('admQuestionId').value=q.id;$('admQuestionText').value=q.question||'';"
new="  editing=q;placements=(q.placements||[]).map(p=>({...p}));if(!placements.length){const exams=Array.isArray(q.folders)&&q.folders.length?q.folders:[q.exam||''];const subject=q.subject||(typeof currentSubject!=='undefined'&&currentSubject)||'Physics';const chapter=q.chapter||(typeof currentChapter!=='undefined'&&currentChapter)||'Light';placements=exams.filter(Boolean).map(exam=>({exam,subject,chapter}));} $('admQuestionId').value=q.id;$('admQuestionText').value=q.question||'';"
if new not in s:
    if old not in s: raise SystemExit("Could not locate question editor placement initializer")
    s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
print("PASS: bundled questions without explicit placements now open in the editor with their existing exam/subject/chapter paths.")
