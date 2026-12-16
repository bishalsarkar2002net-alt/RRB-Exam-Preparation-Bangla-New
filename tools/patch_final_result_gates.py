from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

pattern = re.compile(r"document\.getElementById\('reviewList'\)\.innerHTML=testQuestions\.map\(\(q,i\)=>.*?\.join\(''\);", re.S)
replacement = r"""document.getElementById('reviewList').innerHTML=testQuestions.map((q,i)=>{
 const selected=answers[q.id]||'';
 const state=!selected?'skipped':selected===q.answer?'correct':'wrong';
 const explanation=q.explanation?'<div class="small"><b>Explanation:</b> '+safeLiveText(q.explanation)+'</div>':'';
 return '<div class="review"><b>Q'+(i+1)+'.</b> '+q.question+'<div class="'+state+'">Your answer: '+(selected||'Not attempted')+' • Correct answer: '+q.answer+'</div><div class="small">'+safeLiveText(q.exam||'')+'</div>'+explanation+'</div>';
}).join('');"""
s, n = pattern.subn(replacement, s, count=1)
if n != 1:
    raise SystemExit("Could not safely update result review and explanations")

style = r"""
<style id="rrb-result-review-states">
.review .correct{color:#15803d!important;font-weight:700}
.review .wrong{color:#b91c1c!important;font-weight:700}
.review .skipped{color:#64748b!important;font-weight:700}
html[data-rrb-theme="dark"] .review .correct{color:#4ade80!important}
html[data-rrb-theme="dark"] .review .wrong{color:#fca5a5!important}
html[data-rrb-theme="dark"] .review .skipped{color:#cbd5e1!important}
</style>
"""
if 'id="rrb-result-review-states"' not in s:
    s=s.replace("</head>",style+"\n</head>",1)

gate = r"""
<script id="rrb-current-affairs-question-gate">
(function(){
 const oldShowAffairsDate=window.showAffairsDate;
 window.showAffairsDate=function(date){
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;
  if(typeof oldShowAffairsDate==='function')return oldShowAffairsDate(date);
 };
})();
</script>
"""
if 'id="rrb-current-affairs-question-gate"' not in s:
    s=s.replace("</body>",gate+"\n</body>",1)

p.write_text(s,encoding="utf-8")
print("Added skipped-answer styling and per-question explanations; gated Current Affairs question text behind student login.")
