from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# The old live-count observer and the Admin stability observer could repeatedly
# overwrite the same <small> label with different placement-aware counts.
# Remove the old observer and replace it with one non-observing refresh pass.
start_tag = '<script id="rrb-live-chapter-question-counts">'
if start_tag in s:
    start = s.index(start_tag)
    end = s.index("</script>", start) + len("</script>")
    s = s[:start] + s[end:]

script = r"""
<script id="rrb-live-chapter-question-counts">
(function(){
 function norm(v){return String(v||'').toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]/g,'');}
 function folder(e){return (e==='RPF Constable'||e==='RPF SI')?'RPF':e;}
 function placements(q){return Array.isArray(q&&q.placements)?q.placements:[];}
 function examOK(q,e){
  if(!q||q.reviewRequired||q.published===false)return false;
  var f=folder(e),ps=placements(q);
  var ok=ps.some(function(p){return p&&(p.exam===f||p.exam===e);})||
    (Array.isArray(q.folders)&&q.folders.includes(f));
  if(!ok)return false;
  if(e==='NTPC G'&&/NTPC\s+UG/i.test(q.exam||''))return false;
  if(e==='NTPC UG'&&/NTPC\s+GRADUATE|NTPC\s+G\b/i.test(q.exam||''))return false;
  return true;
 }
 function hasSubject(q,e,s){
  return norm(q.subject)===norm(s)||placements(q).some(function(p){
   return p&&(p.exam===folder(e)||p.exam===e)&&norm(p.subject)===norm(s);
  });
 }
 function count(e,s,c){
  return (Array.isArray(questionBank)?questionBank:[]).filter(function(q){
   if(!examOK(q,e)||!hasSubject(q,e,s))return false;
   return (norm(q.chapter)===norm(c)&&(!q.subject||norm(q.subject)===norm(s)))||
    placements(q).some(function(p){
     return p&&(p.exam===folder(e)||p.exam===e)&&norm(p.subject)===norm(s)&&norm(p.chapter)===norm(c);
    });
  }).length;
 }
 function refresh(){
  var grid=document.getElementById('chapterGrid');
  if(!grid)return;
  var e=currentExam||'',s=currentSubject||'';
  Array.from(grid.querySelectorAll('button.subject')).forEach(function(button,index){
   var b=button.querySelector('b'),small=button.querySelector('small');
   var chapter=b?b.textContent.replace(/^[📁📂]\s*/,'').trim():'';
   if(!chapter||!small)return;
   var label='Chapter '+(index+1)+' • '+count(e,s,chapter)+' Questions';
   if(small.textContent!==label)small.textContent=label;
  });
 }
 function install(){
  if(typeof window.openSubject==='function'&&!window.openSubject.__rrbCountWrapped){
   var old=window.openSubject;
   var wrapped=function(subject){
    var result=old.apply(this,arguments);
    refresh();
    return result;
   };
   wrapped.__rrbCountWrapped=true;
   window.openSubject=wrapped;
  }
  refresh();
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install,{once:true});
 else install();
 window.addEventListener('rrb-question-bank-updated',refresh);
 window.rrbRefreshChapterQuestionCounts=refresh;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Missing closing body tag")
s=s.replace("</body>",script+"\n</body>",1)
p.write_text(s,encoding="utf-8")
assert 'id="rrb-live-chapter-question-counts"' in p.read_text(encoding="utf-8")
print("PASS: chapter counts use the same placement-aware filter as folder stability; removed competing MutationObserver refresh loop.")
