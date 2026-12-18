from pathlib import Path
import re

root=Path("app/src/main")
hp=root/"assets/index.html"
jp=root/"java/com/rrbexam/bangla/MainActivity.java"
h=hp.read_text(encoding="utf-8")
j=jp.read_text(encoding="utf-8")

# Offline illustrated profile avatars.
(root/"assets/male_avatar.svg").write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><clipPath id="c"><circle cx="128" cy="128" r="124"/></clipPath></defs><g clip-path="url(#c)"><rect width="256" height="256" fill="#49b9ef"/><circle cx="128" cy="112" r="78" fill="#f5c49a"/><path d="M43 112Q35 30 126 22Q215 20 218 104Q192 74 171 70Q126 99 72 73Z" fill="#20202b"/><path d="M72 111Q70 63 112 53Q159 38 193 74Q209 90 198 127Q186 84 159 76Q121 99 75 83Z" fill="#292733"/><ellipse cx="99" cy="119" rx="8" ry="11" fill="#29212a"/><ellipse cx="158" cy="119" rx="8" ry="11" fill="#29212a"/><path d="M112 151Q128 164 145 151" fill="none" stroke="#9c3f43" stroke-width="5" stroke-linecap="round"/><path d="M43 256Q48 185 93 177L128 198L164 177Q211 187 216 256" fill="#087f8c"/><path d="M92 178L128 208L164 178L153 256H103Z" fill="#0c9aa5"/></g><circle cx="128" cy="128" r="123" fill="none" stroke="#fff" stroke-width="7"/></svg>""",encoding="utf-8")
(root/"assets/female_avatar.svg").write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><defs><clipPath id="c"><circle cx="128" cy="128" r="124"/></clipPath></defs><g clip-path="url(#c)"><rect width="256" height="256" fill="#f18ab8"/><path d="M49 119Q35 24 129 18Q224 20 211 143L195 201L62 205Z" fill="#28212b"/><ellipse cx="128" cy="119" rx="72" ry="83" fill="#f5c49a"/><path d="M59 112Q53 45 122 36Q183 31 199 91Q165 67 142 66Q106 94 62 82Z" fill="#28212b"/><path d="M65 85Q42 142 70 191L49 212Q23 133 48 82Z" fill="#28212b"/><path d="M190 83Q222 147 189 202L209 215Q239 126 208 76Z" fill="#28212b"/><ellipse cx="101" cy="121" rx="8" ry="11" fill="#29212a"/><ellipse cx="156" cy="121" rx="8" ry="11" fill="#29212a"/><circle cx="50" cy="146" r="7" fill="#f7d46d"/><circle cx="206" cy="146" r="7" fill="#f7d46d"/><path d="M111 153Q128 166 146 153" fill="none" stroke="#b94762" stroke-width="5" stroke-linecap="round"/><path d="M38 256Q47 185 91 177L128 199L166 177Q211 188 220 256" fill="#f04c79"/><path d="M92 178L128 207L164 178L153 256H103Z" fill="#ff7899"/></g><circle cx="128" cy="128" r="123" fill="none" stroke="#fff" stroke-width="7"/></svg>""",encoding="utf-8")

def close_class(src, marker):
    a=src.find(marker); o=src.find("{",a)
    if a<0 or o<0: raise SystemExit("FirebaseBridge not found")
    d=0; instr=False; esc=False
    for i in range(o,len(src)):
        c=src[i]
        if instr:
            if esc: esc=False
            elif c=="\\": esc=True
            elif c=='"': instr=False
            continue
        if c=='"': instr=True
        elif c=="{": d+=1
        elif c=="}":
            d-=1
            if d==0:return i
    raise SystemExit("FirebaseBridge close brace not found")

if "public void getStudentProfile()" not in j:
    methods=r"""
        @JavascriptInterface
        public void getStudentProfile() {
            runOnUiThread(() -> {
                FirebaseUser u=firebaseAuth.getCurrentUser();
                if(u==null){callJs("window.onStudentProfileError('Please login first.');");return;}
                firestore.collection("students").document(u.getUid()).get()
                    .addOnSuccessListener(doc -> {
                        Map<String,Object> data=doc.exists()&&doc.getData()!=null?new HashMap<>(doc.getData()):new HashMap<>();
                        if(!data.containsKey("name"))data.put("name",u.getDisplayName()==null?"":u.getDisplayName());
                        if(!data.containsKey("phone"))data.put("phone","");
                        data.put("gmail",u.getEmail()==null?"":u.getEmail());
                        callJs("window.onStudentProfileLoaded("+new JSONObject(data).toString()+");");
                    })
                    .addOnFailureListener(e -> callJs("window.onStudentProfileError("+JSONObject.quote(e.getLocalizedMessage()==null?"Could not load profile.":e.getLocalizedMessage())+");"));
            });
        }
        @JavascriptInterface
        public void saveStudentProfile(String raw) {
            runOnUiThread(() -> {
                FirebaseUser u=firebaseAuth.getCurrentUser();
                if(u==null){callJs("window.onStudentProfileError('Please login first.');");return;}
                try {
                    JSONObject o=new JSONObject(raw==null?"{}":raw);
                    String address=o.optString("profileAddress","").trim();
                    String exam=o.optString("preparationExam","").trim();
                    String gender=o.optString("avatarGender","").trim();
                    int age=o.optInt("age",0);
                    if(address.length()>300||exam.length()>100||age<5||age>100||!("Male".equals(gender)||"Female".equals(gender))){
                        callJs("window.onStudentProfileError('Enter a valid address, exam, age (5–100), and choose Male or Female.');");return;
                    }
                    Map<String,Object> p=new HashMap<>();
                    p.put("profileAddress",address);p.put("preparationExam",exam);p.put("age",age);
                    p.put("avatarGender",gender);p.put("avatar","Male".equals(gender)?"male":"female");
                    p.put("updatedAt",FieldValue.serverTimestamp());
                    firestore.collection("students").document(u.getUid()).update(p)
                        .addOnSuccessListener(v->{callJs("window.onStudentProfileSaved('Profile updated successfully.');");getStudentProfile();})
                        .addOnFailureListener(e->callJs("window.onStudentProfileError("+JSONObject.quote(e.getLocalizedMessage()==null?"Could not save profile. Publish updated Firestore Rules and retry.":e.getLocalizedMessage())+");"));
                } catch(Exception e){callJs("window.onStudentProfileError("+JSONObject.quote(e.getMessage()==null?"Invalid profile information.":e.getMessage())+");");}
            });
        }
"""
    pos=close_class(j,"private class FirebaseBridge")
    j=j[:pos]+methods+j[pos:]
    jp.write_text(j,encoding="utf-8")

# Replace old demo profile with the real student profile.
markup=r"""
 <div class="row"><button class="back" onclick="goHome()">← Home</button><span class="chip">Student Profile</span></div>
 <div class="rrb-profile-card">
  <div class="rrb-profile-top">
   <button type="button" class="rrb-avatar-button" onclick="rrbOpenAvatarChooser()"><img id="rrbProfileAvatar" src="male_avatar.svg" alt="Profile avatar"><span>Change Profile Picture</span></button>
   <div class="rrb-profile-identity"><h2 id="rrbProfileName">Student</h2><p id="rrbProfilePhone">Login phone: —</p><p id="rrbProfileGmail">Login Gmail: —</p></div>
  </div>
  <h3>Personal Details</h3>
  <label class="rrb-profile-label" for="rrbProfileAddress">Address</label><textarea class="field" id="rrbProfileAddress" rows="2" maxlength="300" placeholder="Your address"></textarea>
  <label class="rrb-profile-label" for="rrbProfileExam">Preparing for Exam</label>
  <select class="field" id="rrbProfileExam"><option value="">Select Exam</option><option>RRB ALP</option><option>RRB Technician</option><option>RRB NTPC Graduate</option><option>RRB NTPC Undergraduate</option><option>RRB Group D</option><option>RPF</option><option>RRB JE</option><option>Other</option></select>
  <label class="rrb-profile-label" for="rrbProfileAge">Age</label><input class="field" id="rrbProfileAge" type="number" min="5" max="100" inputmode="numeric" placeholder="Your age">
  <button type="button" class="primary" onclick="rrbSaveStudentProfile()">Save Profile</button>\n  <button type="button" class="back" onclick="rrbLogout()">Logout</button><p id="rrbProfileStatus" class="small" role="status"></p>
 </div>
 <div id="rrbAvatarModal" style="display:none;position:fixed;inset:0;z-index:99998;background:#0009;padding:20px">
  <div style="max-width:380px;margin:15vh auto;background:var(--card,#fff);border-radius:18px;padding:18px"><h3>Choose Profile Picture</h3>
   <div class="rrb-avatar-choice"><button type="button" id="rrbMaleChoice" onclick="rrbChooseAvatar('Male')"><img src="male_avatar.svg" alt=""><span>Animated Male</span></button><button type="button" id="rrbFemaleChoice" onclick="rrbChooseAvatar('Female')"><img src="female_avatar.svg" alt=""><span>Animated Female</span></button></div>
   <button type="button" class="back" onclick="rrbCloseAvatarChooser()">Cancel</button>
  </div>
 </div>
"""
m=re.search(r'<section\s+id="profilePage"[^>]*>.*?</section>',h,re.S)
if not m: raise SystemExit("profilePage not found")
h=h[:m.start()]+'<section id="profilePage" class="hidden">\n'+markup+'\n</section>'+h[m.end():]

css=r"""
<style id="rrb-student-profile-css">
.rrb-profile-card{background:var(--card,#fff);border:1px solid var(--line,#dbe3ee);border-radius:18px;padding:16px;margin:12px 0}
.rrb-profile-top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:18px}
.rrb-avatar-button{width:116px;border:0;background:transparent;padding:0;display:flex;flex-direction:column;align-items:center;gap:5px;font-size:12px}
.rrb-avatar-button img{width:94px;height:94px;border-radius:50%;object-fit:cover;border:3px solid white;box-shadow:0 0 0 2px #94a3b8}
.rrb-profile-identity{min-width:0;flex:1}.rrb-profile-identity p{font-size:12px;overflow-wrap:anywhere;margin:4px 0;color:#64748b}
.rrb-profile-label{display:block;font-size:13px;font-weight:700;margin:12px 0 5px}
.rrb-avatar-choice{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0 16px}
.rrb-avatar-choice button{border:2px solid #d7dfeb;border-radius:14px;background:#fff;padding:8px;display:flex;flex-direction:column;align-items:center;gap:6px;font-weight:700}
.rrb-avatar-choice img{width:82px;height:82px;border-radius:50%;object-fit:cover}
html[data-rrb-theme="dark"] .rrb-profile-card{background:#1b293b;border-color:#34445c;color:#f8fafc}
html[data-rrb-theme="dark"] .rrb-profile-identity p{color:#cbd5e1}
html[data-rrb-theme="dark"] .rrb-avatar-choice button{background:#111d2d;color:#fff;border-color:#52647e}
.rrb-answer-correct,.option.correct,button.correct,.review .correct{background:#dcfce7!important;border:2px solid #16a34a!important;color:#14532d!important}
.rrb-answer-wrong,.option.wrong,button.wrong,.review .wrong{background:#fee2e2!important;border:2px solid #dc2626!important;color:#991b1b!important}
</style>
"""
if 'id="rrb-student-profile-css"' not in h:h=h.replace("</head>",css+"\n</head>",1)

js=r"""
<script id="rrb-student-profile-notification-feature">
(function(){
 const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const native=()=>window.RRBAuth||null;
 let gender='Male',activeQuestion=null,answered=false;
 window.rrbOpenAvatarChooser=()=>{if($('rrbAvatarModal'))$('rrbAvatarModal').style.display='block';};
 window.rrbCloseAvatarChooser=()=>{if($('rrbAvatarModal'))$('rrbAvatarModal').style.display='none';};
 window.rrbChooseAvatar=g=>{
  if(g!=='Male'&&g!=='Female')return;gender=g;
  try{localStorage.setItem('rrb_profile_avatar',g)}catch(e){}
  $('rrbProfileAvatar').src=g==='Male'?'male_avatar.svg':'female_avatar.svg';
  ['rrbMaleChoice','rrbFemaleChoice'].forEach(id=>$(id).classList.remove('selected'));
  $(g==='Male'?'rrbMaleChoice':'rrbFemaleChoice').classList.add('selected');window.rrbCloseAvatarChooser();
 };
 window.onStudentProfileLoaded=d=>{
  if(typeof d==='string'){try{d=JSON.parse(d)}catch(e){d={}}}d=d||{};
  $('rrbProfileName').textContent=d.name||'Student';$('rrbProfilePhone').textContent='Login phone: '+(d.phone||'—');$('rrbProfileGmail').textContent='Login Gmail: '+(d.gmail||'—');
  $('rrbProfileAddress').value=d.profileAddress||'';$('rrbProfileExam').value=d.preparationExam||'';$('rrbProfileAge').value=d.age||'';
  window.rrbChooseAvatar(d.avatarGender==='Female'?'Female':'Male');
 };
 window.onStudentProfileSaved=m=>{$('rrbProfileStatus').textContent=m||'Profile saved.';};
 window.onStudentProfileError=m=>{$('rrbProfileStatus').textContent=m||'Could not save profile.';};
 window.rrbSaveStudentProfile=()=>{
  const age=Number($('rrbProfileAge').value);
  if(!Number.isInteger(age)||age<5||age>100){window.onStudentProfileError('Age must be between 5 and 100.');return;}
  if(!native()||!native().saveStudentProfile){window.onStudentProfileError('Profile service unavailable.');return;}
  window.onStudentProfileError('Saving profile…');
  native().saveStudentProfile(JSON.stringify({profileAddress:$('rrbProfileAddress').value.trim(),preparationExam:$('rrbProfileExam').value,age:age,avatarGender:gender}));
 };
 function published(){
  let out=[],seen={};
  try{if(typeof questionBank!=='undefined'&&Array.isArray(questionBank))questionBank.forEach(q=>{
   if(!q||q.published===false||!q.options||!q.answer)return;let id=String(q.id);
   if(!(id.startsWith('q-')||(Array.isArray(q.placements)&&q.placements.length))||seen[id])return;seen[id]=1;out.push(q);
  })}catch(e){}
  const live=window.liveContentData&&Array.isArray(liveContentData.questions)?liveContentData.questions:[];
  live.forEach((q,i)=>{let id=String(q.id===undefined?'live-'+i:q.id);if(q.options&&q.answer&&!seen[id]){seen[id]=1;out.push(q)}});
  return out;
 }
 window.renderNotifications=()=>{
  const list=$('notificationsList');if(!list)return;
  const notices=window.liveContentData&&Array.isArray(liveContentData.notifications)?liveContentData.notifications:[];
  const qs=published();if($('notificationCount'))$('notificationCount').textContent=String(notices.length+qs.length);
  let cards=notices.map(n=>'<div class="notice"><b>'+esc(n.title||n.type||'New Update')+'</b><p>'+esc(n.description||'New content added')+'</p></div>');
  cards=cards.concat(qs.slice().reverse().map(q=>{
   let id=String(q.id),path=(q.placements||[]).map(p=>[p.exam,p.subject,p.chapter].filter(Boolean).join(' / ')).join(' • ');
   return '<button type="button" class="notice" style="width:100%;text-align:left;margin:7px 0" onclick="rrbOpenPublishedQuestion('+JSON.stringify(id)+')"><b>NEW QUESTION ADDED</b><p>'+esc(q.question||'প্রশ্নটি খুলতে চাপ দিন')+'</p><small>'+esc(path||q.exam||'Exam Question')+' • চারটি অপশন দেখতে টাচ করুন</small></button>';
  }));
  list.innerHTML=cards.length?cards.join(''):'<div class="notice">এখনো কোনো নতুন প্রশ্ন যোগ করা হয়নি।</div>';
 };
 function findQ(id){return published().find(q=>String(q.id)===String(id))||null;}
 window.rrbOpenPublishedQuestion=id=>{
  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount()){window.__rrbPendingPublishedQuestion=id;return;}
  activeQuestion=findQ(id);if(!activeQuestion){alert('প্রশ্নটি পাওয়া যাচ্ছে না। ইন্টারনেট চালু করে আবার চেষ্টা করুন।');return;}
  answered=false;if(typeof hideAll==='function')hideAll();$('singleQuestionPage').classList.remove('hidden');
  $('singleQuestionTitle').textContent='Question • No Timer';$('singleQuestionText').textContent=activeQuestion.question||'';
  $('singleQuestionFeedback').textContent='সঠিক উত্তর বেছে নিন। এখানে কোনো টাইমার নেই।';
  $('singleQuestionOptions').innerHTML=['A','B','C','D'].map(k=>'<button type="button" class="option" data-answer="'+k+'" style="display:block;width:100%;text-align:left;margin:8px 0" onclick="rrbAnswerPublishedQuestion('+JSON.stringify(k)+')"><b>'+k+'.</b> '+esc((activeQuestion.options||{})[k]||'')+'</button>').join('');
 };
 window.rrbAnswerPublishedQuestion=a=>{
  if(!activeQuestion||answered)return;answered=true;let correct=String(activeQuestion.answer||'').toUpperCase();
  ['A','B','C','D'].forEach(k=>{let b=document.querySelector('#singleQuestionOptions [data-answer="'+k+'"]');if(!b)return;if(k===correct)b.classList.add('rrb-answer-correct');if(k===a&&a!==correct)b.classList.add('rrb-answer-wrong');b.disabled=true;});
  $('singleQuestionFeedback').textContent=a===correct?'সঠিক উত্তর!':'ভুল উত্তর। সঠিক উত্তর: '+correct;
  $('singleQuestionFeedback').style.color=a===correct?'#15803d':'#dc2626';
 };
 function colorTest(){
  try{let q=testQuestions&&testQuestions[questionIndex],a=q&&answers&&answers[q.id];if(!q||!a)return;
   ['A','B','C','D'].forEach(k=>{let input=document.querySelector('#options input[value="'+k+'"]'),node=input&&input.closest('label');if(!node)return;if(k===String(q.answer).toUpperCase())node.classList.add('rrb-answer-correct');if(k===a&&a!==q.answer)node.classList.add('rrb-answer-wrong');});
  }catch(e){}
 }
 const oldRender=window.renderQuestion;if(oldRender)window.renderQuestion=function(){oldRender.apply(this,arguments);colorTest();};
 const oldChoose=window.chooseAnswer;if(oldChoose)window.chooseAnswer=function(){let r=oldChoose.apply(this,arguments);colorTest();return r;};
 const oldLogin=window.rrbAccountLoggedIn;
 if(oldLogin)window.rrbAccountLoggedIn=function(){oldLogin.apply(this,arguments);setTimeout(()=>{try{if(native()){native().getStudentProfile();native().loadQuestionBank();}}catch(e){}let id=window.__rrbPendingPublishedQuestion;if(id!=null){window.__rrbPendingPublishedQuestion=null;window.rrbOpenPublishedQuestion(id)}},450);};
 const oldProfile=window.showProfile;
 window.showProfile=function(){if(typeof requireStudentAccount==='function'&&!requireStudentAccount())return;if(oldProfile)oldProfile.apply(this,arguments);try{if(native())native().getStudentProfile()}catch(e){}};
 const oldNotices=window.showNotifications;
 if(oldNotices)window.showNotifications=function(){try{if(native())native().loadQuestionBank();}catch(e){}oldNotices.apply(this,arguments);window.renderNotifications();};
 function init(){try{if(native()&&native().getCurrentUserInfo){let u=JSON.parse(native().getCurrentUserInfo()||'{}');if(u.email){native().getStudentProfile();native().loadQuestionBank()}}}catch(e){}window.renderNotifications();}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
 // Student question data is fetched at login and when Notifications is opened;
 // do not repeatedly download the entire question bank in the background.
})();
</script>
"""
if 'id="rrb-student-profile-notification-feature"' not in h:h=h.replace("</body>",js+"\n</body>",1)
hp.write_text(h,encoding="utf-8")
print("Student profile, avatars, Firestore question notifications and answer colors installed.")
