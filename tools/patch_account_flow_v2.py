from pathlib import Path
import re

# Add Firebase Email/Password + Firestore account operations to the native bridge.
main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
java = main.read_text(encoding="utf-8")
imports = """
import com.google.firebase.auth.EmailAuthProvider;
import com.google.firebase.auth.AuthCredential;
import com.google.firebase.firestore.FirebaseFirestore;
import com.google.firebase.firestore.FieldValue;
import com.google.firebase.firestore.DocumentSnapshot;
import java.util.HashMap;
import java.util.Map;
"""
if "import com.google.firebase.firestore.FirebaseFirestore;" not in java:
    java = java.replace("import com.google.firebase.auth.FirebaseAuth;", "import com.google.firebase.auth.FirebaseAuth;\n" + imports, 1)
if "private FirebaseFirestore firestore;" not in java:
    java = java.replace("private FirebaseAuth firebaseAuth;", "private FirebaseAuth firebaseAuth;\n    private FirebaseFirestore firestore;", 1)
if "firestore = FirebaseFirestore.getInstance();" not in java:
    java = java.replace("firebaseAuth = FirebaseAuth.getInstance();", "firebaseAuth = FirebaseAuth.getInstance();\n        firestore = FirebaseFirestore.getInstance();", 1)

bridge_methods = r"""
        private String accountEmail(String phone) {
            String digits = phone == null ? "" : phone.replaceAll("[^0-9]", "");
            if (digits.startsWith("91") && digits.length() == 12) digits = digits.substring(2);
            return digits + "@rrbexam-preparation-bangla.invalid";
        }

        @JavascriptInterface
        public void loginWithPassword(String phone, String password) {
            runOnUiThread(() -> {
                try {
                    String email = accountEmail(phone);
                    firebaseAuth.signInWithEmailAndPassword(email, password).addOnCompleteListener(task -> {
                        if (!task.isSuccessful() || firebaseAuth.getCurrentUser() == null) {
                            String m = task.getException() == null ? "Login failed. Check phone number and password." : task.getException().getLocalizedMessage();
                            callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Login failed." : m) + ");");
                            return;
                        }
                        FirebaseUser u = firebaseAuth.getCurrentUser();
                        firestore.collection("students").document(u.getUid()).get().addOnSuccessListener(doc -> {
                            String name = doc.getString("name");
                            String savedPhone = doc.getString("phone");
                            callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(name == null ? "" : name) + "," + JSONObject.quote(savedPhone == null ? phone : savedPhone) + ");");
                        }).addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Could not load student profile: " + e.getLocalizedMessage()) + ");"));
                    });
                } catch (Exception e) {
                    callJs("window.rrbAccountError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Login failed." : e.getLocalizedMessage()) + ");");
                }
            });
        }

        @JavascriptInterface
        public void createStudentAccount(String name, String phone, String gmail, String password) {
            runOnUiThread(() -> {
                try {
                    FirebaseUser u = firebaseAuth.getCurrentUser();
                    if (u == null || u.getPhoneNumber() == null) {
                        callJs("window.rrbAccountError('Verify your mobile number with OTP first.');");
                        return;
                    }
                    String verifiedPhone = u.getPhoneNumber();
                    String email = accountEmail(verifiedPhone);
                    firestore.collection("students").document(u.getUid()).get().addOnSuccessListener(existing -> {
                        if (existing.exists()) {
                            callJs("window.rrbAccountError('An account already exists for this mobile number. Please log in.');");
                            firebaseAuth.signOut();
                            return;
                        }
                        AuthCredential credential = EmailAuthProvider.getCredential(email, password);
                        u.linkWithCredential(credential).addOnCompleteListener(link -> {
                            if (!link.isSuccessful()) {
                                String m = link.getException() == null ? "Could not create password login." : link.getException().getLocalizedMessage();
                                callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Account creation failed." : m) + ");");
                                return;
                            }
                            Map<String,Object> profile = new HashMap<>();
                            profile.put("name", name.trim());
                            profile.put("phone", verifiedPhone);
                            profile.put("gmail", gmail.trim());
                            profile.put("createdAt", FieldValue.serverTimestamp());
                            firestore.collection("students").document(u.getUid()).set(profile)
                                .addOnSuccessListener(v -> { u.updateProfile(new UserProfileChangeRequest.Builder().setDisplayName(name.trim()).build()); callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(name.trim()) + "," + JSONObject.quote(verifiedPhone) + ");"); })
                                .addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Account created but profile save failed: " + e.getLocalizedMessage()) + ");"));
                        });
                    }).addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Could not check existing account: " + e.getLocalizedMessage()) + ");"));
                } catch (Exception e) {
                    callJs("window.rrbAccountError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Account creation failed." : e.getLocalizedMessage()) + ");");
                }
            });
        }

        @JavascriptInterface
        public void resetStudentPassword(String phone, String newPassword) {
            runOnUiThread(() -> {
                try {
                    FirebaseUser u = firebaseAuth.getCurrentUser();
                    if (u == null || u.getPhoneNumber() == null) {
                        callJs("window.rrbAccountError('Verify the account mobile number with OTP first.');");
                        return;
                    }
                    String uid = u.getUid();
                    firestore.collection("students").document(uid).get().addOnSuccessListener(doc -> {
                        if (!doc.exists()) {
                            callJs("window.rrbAccountError('No student account found for this number.');");
                            return;
                        }
                        com.google.firebase.Timestamp lastReset = doc.getTimestamp("lastPasswordResetAt");
                        if (lastReset != null && lastReset.toDate().getTime() > System.currentTimeMillis() - TimeUnit.DAYS.toMillis(30)) {
                            callJs("window.rrbAccountError('Password reset is limited to once every 30 days.');");
                            return;
                        }
                        FirebaseUser current = firebaseAuth.getCurrentUser();
                        if (current == null) { callJs("window.rrbAccountError('Please verify OTP again.');"); return; }
                        current.updatePassword(newPassword).addOnCompleteListener(update -> {
                            if (!update.isSuccessful()) {
                                String m = update.getException() == null ? "Password update failed." : update.getException().getLocalizedMessage();
                                callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Password update failed." : m) + ");");
                                return;
                            }
                            firestore.collection("students").document(uid).update("lastPasswordResetAt", FieldValue.serverTimestamp())
                                .addOnSuccessListener(v -> callJs("window.rrbPasswordResetDone();"))
                                .addOnFailureListener(e -> callJs("window.rrbAccountError('Password changed, but the reset cooldown could not be recorded. Please contact support.');"));
                        });
                    }).addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Could not check password reset eligibility: " + e.getLocalizedMessage()) + ");"));
                } catch (Exception e) {
                    callJs("window.rrbAccountError(" + JSONObject.quote(e.getLocalizedMessage() == null ? "Password reset failed." : e.getLocalizedMessage()) + ");");
                }
            });
        }
"""
if "public void loginWithPassword(" not in java:
    # Locate the exact FirebaseBridge class boundary by matching braces.
    class_start = java.find("private class FirebaseBridge")
    class_open = java.find("{", class_start)
    if class_start < 0 or class_open < 0:
        raise SystemExit("FirebaseBridge declaration not found")
    depth = 0
    class_close = -1
    in_string = False
    escaped = False
    for i in range(class_open, len(java)):
        ch = java[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                class_close = i
                break
    if class_close < 0:
        raise SystemExit("Could not match FirebaseBridge class boundary")
    java = java[:class_close] + bridge_methods + java[class_close:]
main.write_text(java, encoding="utf-8")

# Add Firestore dependency to Gradle app module.
gradle = Path("app/build.gradle")
g = gradle.read_text(encoding="utf-8")
if "firebase-firestore" not in g:
    marker = "dependencies {"
    i = g.find(marker)
    if i < 0: raise SystemExit("app/build.gradle dependencies block missing")
    g = g[:i+len(marker)] + "\n    implementation 'com.google.firebase:firebase-firestore'\n" + g[i+len(marker):]
    gradle.write_text(g, encoding="utf-8")

# Replace the previous OTP-only account gate with the requested home-first account UI.
html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")
if 'id="rrbAuthGate"' in s:
    start = s.find('<div id="rrbAuthGate">')
    end = s.find('</main>', start)
    if start < 0 or end < 0:
        raise SystemExit("Could not safely locate previous auth overlay boundaries")
    s = s[:start] + s[end:]
# Remove the old auth script; keep the native RRBAuth bridge.
s = re.sub(r'<script id="rrb-firebase-auth-script">.*?</script>', '', s, count=1, flags=re.S)
if 'id="rrbAccountAccessBar"' not in s:
    bar = r"""
<div id="rrbAccountAccessBar" style="position:fixed;bottom:64px;left:12px;right:12px;z-index:9000;background:var(--card,#fff);border:1px solid var(--border,#d7deea);border-radius:14px;padding:10px;display:flex;gap:8px;box-shadow:0 5px 22px #0002">
 <button onclick="rrbOpenAuth('signup')">Create Account</button><button onclick="rrbOpenAuth('login')">Login</button>
</div>
<div id="rrbAccountModal" style="display:none;position:fixed;inset:0;z-index:99999;background:#0008;overflow:auto;padding:18px;box-sizing:border-box">
 <div style="max-width:440px;margin:8vh auto;background:var(--card,#fff);color:var(--text,#182235);border-radius:18px;padding:20px">
  <button style="float:right" onclick="rrbCloseAuth()">✕</button><h2 id="rrbAccountTitle">Student Account</h2>
  <div id="rrbAccountPhoneStep">
   <input class="field" id="rrbAccountPhone" type="tel" placeholder="Mobile number (10 digits)">
   <button class="primary" onclick="rrbAccountSendOtp()">Send OTP</button>
  </div>
  <div id="rrbAccountOtpStep" style="display:none">
   <input class="field" id="rrbAccountOtp" inputmode="numeric" maxlength="6" placeholder="6-digit OTP">
   <button class="primary" onclick="rrbAccountVerifyOtp()">Verify OTP</button>
   <button type="button" onclick="rrbAccountResendOtp()">Resend OTP</button>
  </div>
  <div id="rrbAccountSignupStep" style="display:none">
   <input class="field" id="rrbAccountName" placeholder="Full Name">
   <input class="field" id="rrbAccountGmail" type="text" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" placeholder="Gmail (example@gmail.com)">
   <input class="field" id="rrbAccountPassword" type="password" placeholder="Create Password (min 6 characters)">
   <button class="primary" onclick="rrbCreateAccount()">Create Account</button>
  </div>
  <div id="rrbAccountLoginStep" style="display:none">
   <input class="field" id="rrbLoginPhone" type="tel" placeholder="Mobile number">
   <input class="field" id="rrbLoginPassword" type="password" placeholder="Password">
   <button class="primary" onclick="rrbLogin()">Login</button>
   <button onclick="rrbOpenAuth('forgot')">Forgot Password?</button>
  </div>
  <div id="rrbAccountForgotStep" style="display:none">
   <input class="field" id="rrbForgotPhone" type="tel" placeholder="Registered mobile number">
   <button class="primary" onclick="rrbForgotSendOtp()">Send OTP</button>
   <input class="field" id="rrbForgotOtp" inputmode="numeric" maxlength="6" placeholder="6-digit OTP">
   <button class="primary" onclick="rrbForgotVerifyOtp()">Verify OTP</button>
   <button type="button" onclick="rrbForgotResendOtp()">Resend OTP</button>
   <input class="field" id="rrbForgotPassword" type="password" placeholder="New password (min 6 characters)">
   <button class="primary" onclick="rrbForgotReset()">Reset Password</button>
   <small>Password reset is allowed once in 30 days.</small>
  </div>
  <p id="rrbAccountMessage" role="status"></p>
 </div>
</div>
"""
    s=s.replace("</body>",bar+"\n</body>",1)

script = r"""
<script id="rrb-account-flow-v2">
(function(){
 var mode='signup', verifiedPhone='', verifiedReset=false, currentName='';
 function el(id){return document.getElementById(id);}
 function msg(t){if(el('rrbAccountMessage'))el('rrbAccountMessage').textContent=t||'';}
 function digits(p){return (p||'').replace(/[^0-9]/g,'');}
 function show(id){['rrbAccountPhoneStep','rrbAccountOtpStep','rrbAccountSignupStep','rrbAccountLoginStep','rrbAccountForgotStep'].forEach(function(x){el(x).style.display=x===id?'block':'none';});}
 window.rrbOpenAuth=function(which){
  mode=which;el('rrbAccountModal').style.display='block';
  el('rrbAccountTitle').textContent=which==='signup'?'Create Student Account':which==='login'?'Student Login':'Forgot Password';
  msg('');
  if(which==='login')show('rrbAccountLoginStep');
  else if(which==='forgot')show('rrbAccountForgotStep');
  else show('rrbAccountPhoneStep');
 };
 window.rrbCloseAuth=function(){el('rrbAccountModal').style.display='none';};
 window.rrbAccountSendOtp=function(){
  var p=digits(el('rrbAccountPhone').value);
  if(!/^[6-9][0-9]{9}$/.test(p)){msg('Enter a valid 10-digit Indian mobile number.');return;}
  verifiedPhone='+91'+p;msg('Sending OTP…');RRBAuth.sendOtp(verifiedPhone);
 };
 window.rrbForgotSendOtp=function(){
  var p=digits(el('rrbForgotPhone').value);
  if(!/^[6-9][0-9]{9}$/.test(p)){msg('Enter the registered 10-digit mobile number.');return;}
  verifiedPhone='+91'+p;msg('Sending OTP…');RRBAuth.sendOtp(verifiedPhone);
 };
 var resendAllowedAt=0;
 window.rrbOtpSent=function(){resendAllowedAt=Date.now()+30000;if(mode==='forgot'||mode==='forgot-verified')show('rrbAccountForgotStep');else show('rrbAccountOtpStep');msg('OTP sent. Enter the 6-digit code. You can request another OTP after 30 seconds.');};
 function resend(phone){if(Date.now()<resendAllowedAt){msg('Please wait before requesting another OTP.');return;}msg('Resending OTP…');RRBAuth.resendOtp(phone);}
 window.rrbAccountResendOtp=function(){resend(verifiedPhone);};
 window.rrbForgotResendOtp=function(){resend(verifiedPhone);};
 window.rrbAccountVerifyOtp=function(){
  var c=(el('rrbAccountOtp').value||'').trim();if(!/^[0-9]{6}$/.test(c)){msg('Enter the 6-digit OTP.');return;}
  msg('Verifying OTP…');RRBAuth.verifyOtp(c);
 };
 window.rrbForgotVerifyOtp=function(){
  var c=(el('rrbForgotOtp').value||'').trim();if(!/^[0-9]{6}$/.test(c)){msg('Enter the 6-digit OTP.');return;}
  mode='forgot-verified';window.__rrbAuthMode='forgot-verified';msg('Verifying OTP…');RRBAuth.verifyOtp(c);
 };
 window.rrbAuthSuccess=function(phone,name){
  verifiedPhone=phone||verifiedPhone;
  if(mode==='forgot-verified'){show('rrbAccountForgotStep');msg('OTP verified. Set your new password.');return;}
  if(mode==='signup'){show('rrbAccountSignupStep');msg('Phone verified. Complete your account details.');return;}
  msg('Phone verified.');
 };
 window.rrbCreateAccount=function(){
  var n=el('rrbAccountName').value.trim(),g=(el('rrbAccountGmail').value||'').replace(/[\u200B-\u200D\uFEFF]/g,'').replace(/\s+/g,'').toLowerCase(),p=el('rrbAccountPassword').value;
  if(n.length<2||!/^[a-z0-9](?:[a-z0-9._%+-]*[a-z0-9])?@(?:gmail|googlemail)\.com$/.test(g)||p.length<6){msg('সঠিক Gmail দিন (যেমন: example@gmail.com), নাম লিখুন এবং অন্তত ৬ অক্ষরের পাসওয়ার্ড দিন।');return;}
  el('rrbAccountGmail').value=g;
  msg('Creating secure account…');RRBAuth.createStudentAccount(n,verifiedPhone,g,p);
 };
 window.rrbLogin=function(){
  var p=digits(el('rrbLoginPhone').value),pw=el('rrbLoginPassword').value;
  if(!/^[6-9][0-9]{9}$/.test(p)||pw.length<6){msg('Enter your 10-digit phone number and password.');return;}
  msg('Signing in…');RRBAuth.loginWithPassword('+91'+p,pw);
 };
 window.rrbForgotReset=function(){
  var p=el('rrbForgotPassword').value;
  if(!verifiedPhone||!p||p.length<6){msg('Verify OTP first and enter a password of at least 6 characters.');return;}
  msg('Checking 30-day reset eligibility…');RRBAuth.resetStudentPassword(verifiedPhone,p);
 };
 window.rrbAccountLoggedIn=function(name,phone){
  currentName=name||'Student';
  try{localStorage.setItem('rrb_student_name',currentName);localStorage.setItem('rrb_student_phone',phone||'');}catch(e){}
  var greeting=document.getElementById('rrbStudentGreeting');
  if(greeting){greeting.textContent='Hello! '+currentName.split(/\s+/)[0];greeting.classList.remove('hidden');}
  el('rrbAccountAccessBar').style.display='none';window.rrbCloseAuth();
  if(typeof goHome==='function')goHome();
 };
 window.rrbAccountError=function(t){msg(t||'Something went wrong. Please try again.');};
 window.rrbOtpError=window.rrbAccountError;
 window.rrbLogout=function(){if(window.RRBAuth)RRBAuth.logout();};
 window.rrbPasswordResetDone=function(){msg('Password reset successful. You can now log in with your new password.');mode='login';setTimeout(function(){window.rrbOpenAuth('login');},900);};
 window.rrbLoggedOut=function(){currentName='';try{['rrb_student_name','rrb_student_phone','rrb_student_email','rrb_student_address'].forEach(function(k){localStorage.removeItem(k);});}catch(e){}var greeting=document.getElementById('rrbStudentGreeting');if(greeting){greeting.textContent='Hello!';greeting.classList.add('hidden');}el('rrbAccountAccessBar').style.display='flex';window.rrbOpenAuth('login');};
 window.requireStudentAccount=function(){
  if(currentName)return true;
  window.rrbOpenAuth('login');return false;
 };
 // Home remains browsable; test start handlers already call requireStudentAccount.
 function init(){
  try{
   var u=JSON.parse(RRBAuth.getCurrentUserInfo()||'{}');
   var cachedName='';try{cachedName=localStorage.getItem('rrb_student_name')||'';}catch(e){} if(u.phone && (u.name||cachedName)){currentName=u.name||cachedName;window.rrbAccountLoggedIn(currentName,u.phone);}
  }catch(e){}
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
if 'id="rrb-account-flow-v2"' not in s:
    s=s.replace("</body>",script+"\n</body>",1)
# Add logout entry to profile without replacing profile data.
s=s.replace('<button class="primary" onclick="rrbLogout()">Logout</button>','<button class="primary" onclick="rrbLogout()">Logout</button>') 
html.write_text(s,encoding="utf-8")
print("Added home-first signup/login/forgot-password UI and Firebase-backed account actions.")
