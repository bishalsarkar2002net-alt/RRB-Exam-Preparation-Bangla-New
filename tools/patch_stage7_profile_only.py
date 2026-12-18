from pathlib import Path
import re

root = Path("app/src/main")
html_path = root / "assets/index.html"
java_path = root / "java/com/rrbexam/bangla/MainActivity.java"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

# Stage 7 includes static Male/Female avatar selection and Firebase persistence.
html = html.replace(
'''  <div class="rrb-profile-top">
   <div class="rrb-profile-identity"><h2 id="rrbProfileName">Student</h2><p id="rrbProfilePhone">Login phone: —</p><p id="rrbProfileGmail">Login Gmail: —</p></div>
  </div>''',
'''  <div class="rrb-profile-top">
   <button type="button" class="rrb-avatar-button" onclick="rrbOpenAvatarChooser()"><img id="rrbProfileAvatar" src="male_avatar.svg" alt="Profile avatar"><span>Change Avatar</span></button>
   <div class="rrb-profile-identity"><h2 id="rrbProfileName">Student</h2><p id="rrbProfilePhone">Login phone: —</p><p id="rrbProfileGmail">Login Gmail: —</p></div>
  </div>'''
)
html = html.replace(
'''  <h3>Personal Details</h3>''',
'''  <h3>Personal Details</h3>''',1)
avatar_start = html.find('<div id="rrbAvatarModal"')
if avatar_start >= 0:
    depth = 0
    avatar_end = None
    for token in re.finditer(r'</?div\b[^>]*>', html[avatar_start:]):
        if token.group(0).startswith('</div'):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            avatar_end = avatar_start + token.end()
            break
    if avatar_end is None:
        raise SystemExit("Could not safely remove Stage 8 avatar modal")
    html = html[:avatar_start] + html[avatar_end:]
html = html.replace(
'''<button type="button" class="primary" onclick="rrbSaveStudentProfile()">Save Profile</button>''',
'''<button type="button" id="rrbSaveProfileBtn" class="primary" onclick="rrbSaveStudentProfile()" hidden>Save Profile</button>'''
)
html = re.sub(r'\.rrb-avatar-button[^\n]*\n', '', html)
html = re.sub(r'\.rrb-avatar-choice[^\n]*\n', '', html)
html = re.sub(r'html\[data-rrb-theme="dark"\] \.rrb-avatar-choice[^\n]*\n', '', html)

# Reinsert static avatar chooser only inside the Profile section, after Stage 7 cleanup.
profile_match = re.search(r'(<section\\s+id="profilePage"[^>]*>.*?)(</section>)', html, re.S)
if not profile_match:
    raise SystemExit("profilePage not found for avatar chooser")
if 'id="rrbAvatarModal"' not in profile_match.group(1):
    modal = """<div id="rrbAvatarModal" class="rrb-avatar-modal" style="display:none"><div class="rrb-avatar-dialog"><h3>Choose Avatar</h3><div class="rrb-avatar-choice"><button type="button" id="rrbMaleChoice" onclick="rrbChooseAvatar('Male')"><img src="male_avatar.svg" alt=""><span>Male</span></button><button type="button" id="rrbFemaleChoice" onclick="rrbChooseAvatar('Female')"><img src="female_avatar.svg" alt=""><span>Female</span></button></div><button type="button" onclick="rrbCloseAvatarChooser()">Close</button></div></div>"""
    html = html[:profile_match.end(1)] + modal + html[profile_match.end(1):]

# Remove avatar chooser functions and state; retain profile identity and editable fields.
html = html.replace(" let gender='Male',activeQuestion=null,answered=false;", " let activeQuestion=null,answered=false;")
# Stage 7 static avatar chooser (animation is added by Stage 8).
if "window.rrbOpenAvatarChooser=" not in html:
    chooser = r"""
 window.rrbOpenAvatarChooser=()=>{$('rrbAvatarModal').style.display='block';};
 window.rrbCloseAvatarChooser=()=>{$('rrbAvatarModal').style.display='none';};
 window.rrbChooseAvatar=g=>{
  if(g!=='Male'&&g!=='Female')return;gender=g;
  $('rrbProfileAvatar').src=g==='Male'?'male_avatar.svg':'female_avatar.svg';
  window.rrbCloseAvatarChooser();
 };
"""
    marker = " window.onStudentProfileLoaded="
    html = html.replace(marker, chooser + "\\n" + marker, 1)
html = html.replace("  window.rrbChooseAvatar(d.avatarGender==='Female'?'Female':'Male');\n", "  rrbSetProfileBaseline();\n")
html = html.replace("  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age,avatarGender:gender}));",
                    "  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age,avatarGender:gender}));")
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

# Persist selected static avatar together with Stage 7 profile details.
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
html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")

# Fail the build if Stage 8 avatar UI or fields accidentally leak into Stage 7.
if "rrbOpenAvatarChooser" in html or "rrbAvatarModal" in html or "avatarGender" in html:
    raise SystemExit("Stage 8 avatar UI leaked into Stage 7 profile")
if "avatarGender" in java or 'p.put("avatar"' in java:
    raise SystemExit("Stage 8 avatar persistence leaked into Stage 7")
if 'id="rrbSaveProfileBtn"' not in html or "profileAddress" not in java:
    raise SystemExit("Stage 7 profile controls or persistence missing")
print("Stage 7 profile-only patch and assertions passed.")
