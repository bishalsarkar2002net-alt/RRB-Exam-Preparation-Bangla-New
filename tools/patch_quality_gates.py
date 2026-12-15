from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# The existing imported bank came from the Light PYQ PDF. Until each item is
# re-verified against a clean source, keep this bank in Physics -> Light only.
marker = "\nconst exams="
if marker in s and "RRB_QUALITY_TAGGED_LEGACY_BANK" not in s:
    s = s.replace(marker, """
// RRB_QUALITY_TAGGED_LEGACY_BANK
questionBank.forEach(q => {
  if (!q.subject) q.subject = (q.folders || []).includes('Current Affairs') ? 'Daily Current Affairs' : 'Physics';
  if (!q.chapter) q.chapter = (q.folders || []).includes('Current Affairs') ? 'Daily Current Affairs' : 'Light';
});
""" + marker, 1)

# Remove all demo labels and replace the profile's fake-demo wording.
s = s.replace('<span class="chip">Demo Profile</span>', '')
s = s.replace('Account registration will be connected in a later version.', 'Create your student account before starting any mock test.')
s = s.replace('Free Demo', '')
s = s.replace('Demo Profile', '')

# Add stable identifiers to the registration fields.
s = s.replace(
    '<input class="field" id="studentFullName" placeholder="Full Name" autocomplete="name"><input class="field" placeholder="Phone Number"><input class="field" placeholder="Gmail"><textarea class="field" rows="3" placeholder="Address"></textarea>',
    '<input class="field" id="studentFullName" placeholder="Full Name" autocomplete="name"><input class="field" id="studentPhone" type="tel" placeholder="Phone Number"><input class="field" id="studentEmail" type="email" placeholder="Gmail"><textarea class="field" id="studentAddress" rows="3" placeholder="Address"></textarea>'
)

# Subject/chapter-aware question pool. Legacy imported questions are Physics/Light only.
old_pool = "function getPool(){let folder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;return questionBank.filter(q=>q.folders.includes(folder))}"
new_pool = """function getPool(){
 let folder=currentExam==='RPF Constable'||currentExam==='RPF SI'?'RPF':currentExam==='JE'?'JE':currentExam;
 return questionBank.filter(q=>{
   const folders=Array.isArray(q.folders)?q.folders:[];
   if(!folders.includes(folder)) return false;
   if(currentSubject && String(q.subject||'').toLowerCase()!==String(currentSubject).toLowerCase()) return false;
   if(currentChapter && String(q.chapter||'').toLowerCase()!==String(currentChapter).toLowerCase()) return false;
   if(currentStage && q.stage && String(q.stage).toLowerCase()!==String(currentStage).toLowerCase()) return false;
   return true;
 });
}"""
if old_pool in s:
    s = s.replace(old_pool, new_pool, 1)
elif "function getPool(){" not in s:
    raise SystemExit("Could not locate getPool() to patch safely")

# Show mock buttons only when the selected chapter has matching questions.
old_chapter = "function selectChapter(c){currentChapter=c;document.getElementById('subjectTests').innerHTML=[10,20,75,100].map(m=>`<button class=\"test\" onclick=\"startTest(${m},'chapter')\"><b>${m} Marks</b><span>${durationLabel(m)} • Mock Test</span></button>`).join('');let n=getPool().length;document.getElementById('chapterNotice').textContent=`${n} source questions are currently available for ${currentExam} → ${currentSubject} → ${c}. Tests use only questions tagged for this exam in the PDF.`}"
new_chapter = """function selectChapter(c){
 currentChapter=c;
 const pool=getPool();
 const tests=document.getElementById('subjectTests');
 const notice=document.getElementById('chapterNotice');
 if(!pool.length){
   tests.innerHTML='';
   notice.textContent='Empty — no verified questions are available for this subject and chapter yet.';
   return;
 }
 tests.innerHTML=[10,20,75,100].map(m=>`<button class="test" onclick="startTest(${m},'chapter')"><b>${m} Marks</b><span>${durationLabel(m)} • Mock Test</span></button>`).join('');
 notice.textContent=pool.length+' matching questions are available for '+currentExam+' → '+currentSubject+' → '+c+'.';
}"""
if old_chapter in s:
    s = s.replace(old_chapter, new_chapter, 1)
else:
    # Replace a previous variant by locating the function boundary.
    a=s.find("function selectChapter(c){")
    b=s.find("\nfunction durationLabel", a)
    if a>=0 and b>a:
        s=s[:a]+new_chapter+s[b:]
    else:
        raise SystemExit("Could not safely locate selectChapter()")

# Prevent any test from starting without a locally created student account.
s = s.replace(
    "function startTest(m,kind){\n let pool=getPool();",
    "function startTest(m,kind){\n if(!requireStudentAccount()) return;\n let pool=getPool();",
    1
)

# Add account creation validation and gate. This is device-local registration;
# no remote authentication server exists in this project.
account_js = r"""
function requireStudentAccount(){
 const saved=localStorage.getItem('rrb_student_account');
 if(saved){try{const a=JSON.parse(saved);if(a&&a.name&&a.phone&&a.email)return true;}catch(e){}}
 alert('Please create your student account before starting a mock test.');
 showProfile();
 return false;
}
function saveStudentAccount(){
 const name=(document.getElementById('studentFullName')?.value||'').trim();
 const phone=(document.getElementById('studentPhone')?.value||'').trim();
 const email=(document.getElementById('studentEmail')?.value||'').trim();
 const address=(document.getElementById('studentAddress')?.value||'').trim();
 if(!name||!phone||!email){alert('Please enter your full name, phone number and Gmail address.');return;}
 if(!/^[0-9+() -]{8,18}$/.test(phone)){alert('Please enter a valid phone number.');return;}
 if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){alert('Please enter a valid Gmail/email address.');return;}
 const account={name,phone,email,address,createdAt:Date.now()};
 localStorage.setItem('rrb_student_account',JSON.stringify(account));
 localStorage.setItem('rrb_student_name',name);
 updateStudentGreeting();
 alert('Student account created on this device. You can now start mock tests.');
 goHome();
}
function showProfile(){
 hideAll();
 document.getElementById('profilePage').classList.remove('hidden');
 let a={};try{a=JSON.parse(localStorage.getItem('rrb_student_account')||'{}')}catch(e){}
 document.getElementById('studentFullName').value=a.name||localStorage.getItem('rrb_student_name')||'';
 document.getElementById('studentPhone').value=a.phone||'';
 document.getElementById('studentEmail').value=a.email||'';
 document.getElementById('studentAddress').value=a.address||'';
}
"""
if "function requireStudentAccount()" not in s:
    s=s.replace("</script>", account_js+"\n</script>")
else:
    # replace any earlier account helper block with the updated one
    s=s.replace("</script>", account_js+"\n</script>")

p.write_text(s, encoding="utf-8")
print("Applied account gate, demo-label cleanup, and subject/chapter-specific empty-state logic.")
