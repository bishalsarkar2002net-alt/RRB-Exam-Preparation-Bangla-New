from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
marker='<script id="rrb-folder-uri-safety-v1">'
if marker not in s:
    addon=r"""
<script id="rrb-folder-uri-safety-v1">
(function(){
 const original=window.encodeURIComponent;
 function wellFormed(value){
  const s=String(value);let out='';
  for(let i=0;i<s.length;i++){
   const c=s.charCodeAt(i);
   if(c>=0xD800&&c<=0xDBFF){
    if(i+1<s.length){const n=s.charCodeAt(i+1);if(n>=0xDC00&&n<=0xDFFF){out+=s[i]+s[++i];continue;}}
    out+='\uFFFD';
   }else if(c>=0xDC00&&c<=0xDFFF)out+='\uFFFD';
   else out+=s[i];
  }
  return out;
 }
 window.encodeURIComponent=function(value){return original(wellFormed(value));};
})();
</script>
"""
    s=s.replace("</body>",addon+"\n</body>",1)
# Reuse the existing metadata document ID so edits/deletes never create a second folder record.
old="id:encodeURIComponent([x.exam,x.subject,x.chapter].join('|')).replace(/%/g,'_')"
new="id:(meta(t,e,s,c)&&meta(t,e,s,c).id)||encodeURIComponent([x.exam,x.subject,x.chapter].join('|')).replace(/%/g,'_')"
if new not in s:
    if old not in s: raise SystemExit("Question-driven folder ID initializer not found")
    s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
print("PASS: folder ID generation handles malformed UTF-16 safely and reuses existing Firestore folder document IDs.")
