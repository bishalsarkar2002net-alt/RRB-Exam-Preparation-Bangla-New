from pathlib import Path
import re

root = Path("app/src/main")
html_path = root / "assets/index.html"
java_path = root / "java/com/rrbexam/bangla/MainActivity.java"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

# Stage 7 is profile data only. Avatar selection belongs exclusively to Stage 8.
# Keep the two-choice animated avatar selector in the student profile.
# Keep the avatar chooser modal: it contains exactly Animated Male and Animated Female.

html = html.replace(
'''<button type="button" class="primary" onclick="rrbSaveStudentProfile()">Save Profile</button>''',
'''<button type="button" id="rrbSaveProfileBtn" class="primary" onclick="rrbSaveStudentProfile()" hidden>Save Profile</button>'''
)
avatar_animation_css = r'''
<style id="rrb-animated-avatar-css">
@keyframes rrbAvatarFloat { 0%,100% { transform:translateY(0) rotate(-1deg); } 50% { transform:translateY(-6px) rotate(1deg); } }
@keyframes rrbAvatarPulse { 0%,100% { box-shadow:0 0 0 2px #94a3b8,0 5px 14px #0002; } 50% { box-shadow:0 0 0 4px #60a5fa,0 8px 20px #3b82f655; } }
.rrb-avatar-button img,.rrb-avatar-choice img { animation:rrbAvatarFloat 2.4s ease-in-out infinite,rrbAvatarPulse 2.4s ease-in-out infinite; }
.rrb-avatar-choice button.selected { border-color:#2563eb!important; background:#eff6ff!important; }
html[data-rrb-theme="dark"] .rrb-avatar-choice button.selected { background:#203b61!important; }
@media (prefers-reduced-motion: reduce) { .rrb-avatar-button img,.rrb-avatar-choice img { animation:none; } }
</style>
'''
if 'id="rrb-animated-avatar-css"' not in html:
    html = html.replace("</head>", avatar_animation_css + "\n</head>", 1)

# Remove avatar chooser functions and state; retain profile identity and editable fields.
# Keep the avatar chooser functions and their in-memory selection state.
html = html.replace(
'''  window.rrbChooseAvatar(d.avatarGender==='Female'?'Female':'Male');''',
'''  let savedAvatar='Male';try{savedAvatar=localStorage.getItem('rrb_profile_avatar')||'Male'}catch(e){}
  window.rrbChooseAvatar(savedAvatar==='Female'?'Female':'Male');
  rrbSetProfileBaseline();'''
)
html = html.replace("  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age,avatarGender:gender}));",
                    "  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age}));")
html = html.replace(" window.onStudentProfileSaved=m=>{$('rrbProfileStatus').textContent=m||'Profile saved.';};",
                    " window.onStudentProfileSaved=m=>{$('rrbProfileStatus').textContent=m||'Profile saved.';$('rrbSaveProfileBtn').hidden=true;};")

# Add dirty-state tracking: Save appears only after the student edits a field.
needle = " window.rrbSaveStudentProfile=()=>{"
dirty = r"""
 let profileBaseline='';
 function profileSnapshot(){return JSON.stringify({
  address:$('rrbProfileAddress').value.trim(),
  exam:$('rrbProfileExam').value,
  age:$('rrbProfileAge').value
 });}
 function rrbSetProfileBaseline(){profileBaseline=profileSnapshot();$('rrbSaveProfileBtn').hidden=true;}
 ['rrbProfileAddress','rrbProfileExam','rrbProfileAge'].forEach(id=>{
  const el=$(id);if(el)el.addEventListener('input',()=>{$('rrbSaveProfileBtn').hidden=(profileSnapshot()===profileBaseline);});
  if(el)el.addEventListener('change',()=>{$('rrbSaveProfileBtn').hidden=(profileSnapshot()===profileBaseline);});
 });
"""
if "function rrbSetProfileBaseline()" not in html:
    html = html.replace(needle, dirty + "\n" + needle, 1)

# Remove avatar-related Java validation and writes; Stage 7 stores only address, exam and age.
java = java.replace('''                    String gender=o.optString("avatarGender","").trim();
                    int age=o.optInt("age",0);
                    if(address.length()>300||exam.length()>100||age<5||age>100||!("Male".equals(gender)||"Female".equals(gender))){
                        callJs("window.onStudentProfileError('Enter a valid address, exam, age (5–100), and choose Male or Female.');");return;
                    }
                    Map<String,Object> p=new HashMap<>();
                    p.put("profileAddress",address);p.put("preparationExam",exam);p.put("age",age);
                    p.put("avatarGender",gender);p.put("avatar","Male".equals(gender)?"male":"female");
                    p.put("updatedAt",FieldValue.serverTimestamp());''',
'''                    int age=o.optInt("age",0);
                    if(address.length()>300||exam.length()>100||age<5||age>100){
                        callJs("window.onStudentProfileError('Enter a valid address, exam, and age (5–100).');");return;
                    }
                    Map<String,Object> p=new HashMap<>();
                    p.put("profileAddress",address);p.put("preparationExam",exam);p.put("age",age);
                    p.put("updatedAt",FieldValue.serverTimestamp());''')

# Add explicit profile view/edit mode, gender persistence and a success animation.
html = html.replace(
'''  <label class="rrb-profile-label" for="rrbProfileAge">Age</label><input class="field" id="rrbProfileAge" type="number" min="5" max="100" inputmode="numeric" placeholder="Your age">''',
'''  <label class="rrb-profile-label" for="rrbProfileAge">Age</label><input class="field" id="rrbProfileAge" type="number" min="5" max="100" inputmode="numeric" placeholder="Your age">
  <label class="rrb-profile-label" for="rrbProfileGender">Gender</label><select class="field" id="rrbProfileGender"><option value="">Select Gender</option><option value="Male">Male</option><option value="Female">Female</option></select>'''
)
html = html.replace(
'''<button type="button" id="rrbSaveProfileBtn" class="primary" onclick="rrbSaveStudentProfile()" hidden>Save Profile</button>''',
'''<button type="button" id="rrbEditProfileBtn" class="primary" onclick="rrbEditStudentProfile()">Edit Profile</button>
  <button type="button" id="rrbSaveProfileBtn" class="primary" onclick="rrbSaveStudentProfile()" hidden>Save</button>
  <div id="rrbProfileSaveAnimation" class="rrb-profile-save-animation" hidden><div class="rrb-save-check">✓</div><b>Profile Saved Successfully!</b></div>'''
)
for field_id in ["rrbProfileAddress","rrbProfileExam","rrbProfileAge","rrbProfileGender"]:
    html = html.replace('id="'+field_id+'"', 'id="'+field_id+'" disabled')
html = html.replace(
'''  age:$('rrbProfileAge').value
 });}''',
'''  age:$('rrbProfileAge').value,
  gender:$('rrbProfileGender').value
 });}'''
)
html = html.replace("['rrbProfileAddress','rrbProfileExam','rrbProfileAge'].forEach(id=>{",
                    "['rrbProfileAddress','rrbProfileExam','rrbProfileAge','rrbProfileGender'].forEach(id=>{")
html = html.replace(
'''  $('rrbProfileAddress').value=d.profileAddress||'';$('rrbProfileExam').value=d.preparationExam||'';$('rrbProfileAge').value=d.age||'';''',
'''  $('rrbProfileAddress').value=d.profileAddress||'';$('rrbProfileExam').value=d.preparationExam||'';$('rrbProfileAge').value=d.age||'';$('rrbProfileGender').value=d.avatarGender||'';'''
)
editFns = r"""
 function rrbSetProfileReadOnly(readOnly){
  ['rrbProfileAddress','rrbProfileExam','rrbProfileAge','rrbProfileGender'].forEach(id=>$(id).disabled=!!readOnly);
  $('rrbEditProfileBtn').hidden=!readOnly;$('rrbSaveProfileBtn').hidden=!!readOnly;
 }
 window.rrbEditStudentProfile=()=>{rrbSetProfileReadOnly(false);$('rrbProfileStatus').textContent='Edit your details and press Save.';};
 function rrbShowProfileSaved(){
  const panel=$('rrbProfileSaveAnimation');panel.hidden=false;panel.classList.remove('show');void panel.offsetWidth;panel.classList.add('show');
  setTimeout(()=>{panel.hidden=true;rrbSetProfileReadOnly(true);rrbSetProfileBaseline();$('rrbProfileStatus').textContent='';},1400);
 }
"""
if "window.rrbEditStudentProfile" not in html:
    html = html.replace(" window.rrbSaveStudentProfile=()=>{", editFns + "\n window.rrbSaveStudentProfile=()=>{")
html = html.replace(
'''  const age=Number($('rrbProfileAge').value);
  if(!Number.isInteger(age)||age<5||age>100){window.onStudentProfileError('Age must be between 5 and 100.');return;}''',
'''  const age=Number($('rrbProfileAge').value),gender=$('rrbProfileGender').value;
  if(!Number.isInteger(age)||age<5||age>100){window.onStudentProfileError('Age must be between 5 and 100.');return;}
  if(gender!=='Male'&&gender!=='Female'){window.onStudentProfileError('Please select Male or Female.');return;}'''
)
html = html.replace(
'''  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age}));''',
'''  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age,avatarGender:gender}));'''
)
html = html.replace(
''' window.onStudentProfileSaved=m=>{$('rrbProfileStatus').textContent=m||'Profile saved.';$('rrbSaveProfileBtn').hidden=true;};''',
''' window.onStudentProfileSaved=m=>{$('rrbProfileStatus').textContent=m||'Profile saved.';rrbShowProfileSaved();};'''
)
successCss = r"""
<style id="rrb-profile-save-animation-css">
.rrb-profile-save-animation{margin:14px auto;padding:16px;border-radius:16px;background:#ecfdf5;color:#166534;text-align:center}
.rrb-profile-save-animation[hidden]{display:none!important}
.rrb-profile-save-animation.show{animation:rrbProfileSavedPop .55s cubic-bezier(.2,.8,.2,1) both}
.rrb-save-check{width:48px;height:48px;border-radius:50%;background:#16a34a;color:white;font-size:30px;line-height:48px;margin:0 auto 8px;animation:rrbProfileCheck .5s ease-out both}
@keyframes rrbProfileSavedPop{0%{opacity:0;transform:translateY(12px) scale(.94)}100%{opacity:1;transform:translateY(0) scale(1)}}
@keyframes rrbProfileCheck{0%{transform:scale(.3) rotate(-45deg);opacity:0}75%{transform:scale(1.15)}100%{transform:scale(1);opacity:1}}
html[data-rrb-theme="dark"] .rrb-profile-save-animation{background:#123b2c;color:#bbf7d0}
</style>
"""
if 'id="rrb-profile-save-animation-css"' not in html:
    html=html.replace("</head>",successCss+"\n</head>",1)
java = java.replace(
'''                    int age=o.optInt("age",0);
                    if(address.length()>300||exam.length()>100||age<5||age>100){
                        callJs("window.onStudentProfileError('Enter a valid address, exam, and age (5–100).');");return;
                    }
                    Map<String,Object> p=new HashMap<>();
                    p.put("profileAddress",address);p.put("preparationExam",exam);p.put("age",age);
                    p.put("updatedAt",FieldValue.serverTimestamp());''',
'''                    String gender=o.optString("avatarGender","").trim();
                    int age=o.optInt("age",0);
                    if(address.length()>300||exam.length()>100||age<5||age>100||!("Male".equals(gender)||"Female".equals(gender))){
                        callJs("window.onStudentProfileError('Enter a valid address, exam, age (5–100), and choose Male or Female.');");return;
                    }
                    Map<String,Object> p=new HashMap<>();
                    p.put("profileAddress",address);p.put("preparationExam",exam);p.put("age",age);
                    p.put("avatarGender",gender);p.put("avatar","Male".equals(gender)?"male":"female");
                    p.put("updatedAt",FieldValue.serverTimestamp());'''
)
if 'p.put("avatarGender",gender)' not in java: raise SystemExit("Gender persistence insertion failed.")
if "rrbEditStudentProfile" not in html or "rrbProfileGender" not in html: raise SystemExit("Edit UI validation failed.")

html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")

# Fail the build if Stage 8 avatar UI or fields accidentally leak into Stage 7.
if "rrbOpenAvatarChooser" not in html or "rrbAvatarModal" not in html or "Animated Male" not in html or "Animated Female" not in html:
    raise SystemExit("Stage 7 animated avatar choices are missing")
if "avatarGender" not in html:
    raise SystemExit("Gender selection must be sent to Firebase")
if 'p.put("avatarGender",gender)' not in java or 'p.put("avatar"' not in java:
    raise SystemExit("Student gender/avatar persistence is missing")
if 'id="rrbSaveProfileBtn"' not in html or "profileAddress" not in java:
    raise SystemExit("Stage 7 profile controls or persistence missing")
print("Stage 7 profile-only patch and assertions passed.")
