from pathlib import Path
import re

main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
java = main.read_text(encoding="utf-8")

# Include the signed-in Firebase email in the session snapshot for app restart.
old = 'result.put("name", user.getDisplayName() == null ? "" : user.getDisplayName());'
new = old + '\n                    result.put("email", user.getEmail() == null ? "" : user.getEmail());'
if old in java and 'result.put("email", user.getEmail()' not in java:
    java = java.replace(old, new, 1)

methods = r"""
        @JavascriptInterface
        public void createStudentAccountWithGmail(String name, String phone, String gmail, String password) {
            runOnUiThread(() -> {
                try {
                    String cleanName = name == null ? "" : name.trim();
                    String cleanPhone = phone == null ? "" : phone.trim().replaceAll("[^0-9]", "");
                    String cleanEmail = gmail == null ? "" : gmail.trim().toLowerCase();
                    if (cleanName.length() < 2 || !cleanEmail.matches("^[a-z0-9._%+-]+@gmail\\.com$") || password == null || password.length() < 6) {
                        callJs("window.rrbAccountError('Enter your name, a valid Gmail address, mobile number, and a password of at least 6 characters.');");
                        return;
                    }
                    if (!cleanPhone.matches("^[6-9][0-9]{9}$")) {
                        callJs("window.rrbAccountError('Enter a valid 10-digit Indian mobile number.');");
                        return;
                    }
                    firebaseAuth.createUserWithEmailAndPassword(cleanEmail, password).addOnCompleteListener(task -> {
                        if (!task.isSuccessful() || task.getResult() == null || task.getResult().getUser() == null) {
                            String m = task.getException() == null ? "Account creation failed." : task.getException().getLocalizedMessage();
                            callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Account creation failed." : m) + ");");
                            return;
                        }
                        FirebaseUser user = task.getResult().getUser();
                        Map<String,Object> profile = new HashMap<>();
                        profile.put("name", cleanName);
                        profile.put("phone", "+91" + cleanPhone);
                        profile.put("gmail", cleanEmail);
                        profile.put("createdAt", FieldValue.serverTimestamp());
                        user.updateProfile(new UserProfileChangeRequest.Builder().setDisplayName(cleanName).build())
                            .addOnCompleteListener(profileUpdate -> firestore.collection("students").document(user.getUid()).set(profile)
                                .addOnSuccessListener(v -> callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(cleanName) + "," + JSONObject.quote("+91" + cleanPhone) + ");"))
                                .addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Account was created, but profile saving failed: " + (e.getLocalizedMessage() == null ? "unknown error" : e.getLocalizedMessage())) + ");")));
                    });
                } catch (Exception e) {
                    String m = e.getLocalizedMessage() == null ? "Account creation failed." : e.getLocalizedMessage();
                    callJs("window.rrbAccountError(" + JSONObject.quote(m) + ");");
                }
            });
        }

        @JavascriptInterface
        public void loginWithGmail(String gmail, String password) {
            runOnUiThread(() -> {
                try {
                    String cleanEmail = gmail == null ? "" : gmail.trim().toLowerCase();
                    firebaseAuth.signInWithEmailAndPassword(cleanEmail, password).addOnCompleteListener(task -> {
                        if (!task.isSuccessful() || firebaseAuth.getCurrentUser() == null) {
                            String m = task.getException() == null ? "Login failed. Check Gmail and password." : task.getException().getLocalizedMessage();
                            callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Login failed." : m) + ");");
                            return;
                        }
                        FirebaseUser user = firebaseAuth.getCurrentUser();
                        firestore.collection("students").document(user.getUid()).get()
                            .addOnSuccessListener(doc -> {
                                String name = doc.getString("name");
                                String phone = doc.getString("phone");
                                if (name == null || name.trim().isEmpty()) name = user.getDisplayName() == null ? "Student" : user.getDisplayName();
                                if (phone == null) phone = "";
                                callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(name) + "," + JSONObject.quote(phone) + ");");
                            })
                            .addOnFailureListener(e -> callJs("window.rrbAccountError(" + JSONObject.quote("Could not load student profile: " + (e.getLocalizedMessage() == null ? "unknown error" : e.getLocalizedMessage())) + ");"));
                    });
                } catch (Exception e) {
                    String m = e.getLocalizedMessage() == null ? "Login failed." : e.getLocalizedMessage();
                    callJs("window.rrbAccountError(" + JSONObject.quote(m) + ");");
                }
            });
        }

        @JavascriptInterface
        public void sendGmailPasswordReset(String gmail) {
            runOnUiThread(() -> {
                try {
                    String cleanEmail = gmail == null ? "" : gmail.trim().toLowerCase();
                    if (!cleanEmail.matches("^[a-z0-9._%+-]+@gmail\\.com$")) {
                        callJs("window.rrbAccountError('Enter the Gmail address registered with your account.');");
                        return;
                    }
                    firebaseAuth.sendPasswordResetEmail(cleanEmail).addOnCompleteListener(task -> {
                        if (task.isSuccessful()) {
                            callJs("window.rrbPasswordResetEmailSent();");
                        } else {
                            String m = task.getException() == null ? "Could not send password reset email." : task.getException().getLocalizedMessage();
                            callJs("window.rrbAccountError(" + JSONObject.quote(m == null ? "Could not send password reset email." : m) + ");");
                        }
                    });
                } catch (Exception e) {
                    String m = e.getLocalizedMessage() == null ? "Could not send password reset email." : e.getLocalizedMessage();
                    callJs("window.rrbAccountError(" + JSONObject.quote(m) + ");");
                }
            });
        }
"""
if "public void createStudentAccountWithGmail(" not in java:
    start = java.find("private class FirebaseBridge")
    opening = java.find("{", start)
    if start < 0 or opening < 0:
        raise SystemExit("FirebaseBridge class not found")
    depth = 0
    close = -1
    in_string = False
    escaped = False
    for i in range(opening, len(java)):
        c = java[i]
        if in_string:
            if escaped: escaped = False
            elif c == "\\": escaped = True
            elif c == '"': in_string = False
            continue
        if c == '"': in_string = True
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                close = i
                break
    if close < 0: raise SystemExit("FirebaseBridge closing brace not found")
    java = java[:close] + methods + java[close:]
main.write_text(java, encoding="utf-8")

html_path = Path("app/src/main/assets/index.html")
html = html_path.read_text(encoding="utf-8")

modal = r"""
<div id="rrbAccountAccessBar" style="position:fixed;bottom:64px;left:12px;right:12px;z-index:9000;background:var(--card,#fff);border:1px solid var(--border,#d7deea);border-radius:14px;padding:10px;display:flex;gap:8px;box-shadow:0 5px 22px #0002">
 <button onclick="rrbOpenAuth('signup')">Create Account</button><button onclick="rrbOpenAuth('login')">Login</button>
</div>
<div id="rrbAccountModal" style="display:none;position:fixed;inset:0;z-index:99999;background:#0008;overflow:auto;padding:18px;box-sizing:border-box">
 <div style="max-width:440px;margin:8vh auto;background:var(--card,#fff);color:var(--text,#182235);border-radius:18px;padding:20px">
  <button style="float:right" onclick="rrbCloseAuth()">✕</button><h2 id="rrbAccountTitle">Student Account</h2>
  <div id="rrbAccountSignupStep">
   <input class="field" id="rrbAccountName" autocomplete="name" placeholder="Student Name">
   <input class="field" id="rrbAccountPhone" type="tel" inputmode="numeric" autocomplete="tel" placeholder="Mobile Number (10 digits)">
   <input class="field" id="rrbAccountGmail" type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" placeholder="Gmail (example@gmail.com)">
   <input class="field" id="rrbAccountPassword" type="password" autocomplete="new-password" placeholder="Password (minimum 6 characters)">
   <button class="primary" onclick="rrbCreateAccount()">Create Account</button>
  </div>
  <div id="rrbAccountLoginStep" style="display:none">
   <input class="field" id="rrbLoginGmail" type="email" autocomplete="username" autocapitalize="none" placeholder="Registered Gmail">
   <input class="field" id="rrbLoginPassword" type="password" autocomplete="current-password" placeholder="Password">
   <button class="primary" onclick="rrbLogin()">Login</button>
   <button type="button" onclick="rrbOpenAuth('forgot')">Forgot Password?</button>
  </div>
  <div id="rrbAccountForgotStep" style="display:none">
   <p>Enter the Gmail address registered with your account. A password reset link will be sent to that email.</p>
   <input class="field" id="rrbForgotGmail" type="email" autocomplete="email" autocapitalize="none" placeholder="Registered Gmail">
   <button class="primary" onclick="rrbForgotReset()">Send Password Reset Link</button>
  </div>
  <p id="rrbAccountMessage" role="status" aria-live="polite"></p>
 </div>
</div>
"""
start = html.find('<div id="rrbAccountAccessBar"')
script_start = html.find('<script id="rrb-account-flow-v2">')
if start < 0 or script_start < 0:
    raise SystemExit("Expected account modal or account flow script was not found.")
html = html[:start] + modal + "\n" + html[script_start:]
script = r"""
<script id="rrb-account-flow-v2">
(function(){
 var currentName='', currentPhone='', currentEmail='';
 function el(id){return document.getElementById(id);}
 function msg(t){if(el('rrbAccountMessage'))el('rrbAccountMessage').textContent=t||'';}
 function show(which){
  ['rrbAccountSignupStep','rrbAccountLoginStep','rrbAccountForgotStep'].forEach(function(id){
   el(id).style.display=id===which?'block':'none';
  });
 }
 window.rrbOpenAuth=function(which){
  el('rrbAccountModal').style.display='block';
  el('rrbAccountTitle').textContent=which==='signup'?'Create Student Account':which==='forgot'?'Forgot Password':'Student Login';
  msg('');
  show(which==='signup'?'rrbAccountSignupStep':which==='forgot'?'rrbAccountForgotStep':'rrbAccountLoginStep');
 };
 window.rrbCloseAuth=function(){el('rrbAccountModal').style.display='none';};
 window.rrbCreateAccount=function(){
  var name=(el('rrbAccountName').value||'').trim();
  var phone=(el('rrbAccountPhone').value||'').replace(/[^0-9]/g,'');
  var gmail=(el('rrbAccountGmail').value||'').trim().toLowerCase();
  var password=el('rrbAccountPassword').value||'';
  if(name.length<2){msg('Enter your student name.');return;}
  if(!/^[6-9][0-9]{9}$/.test(phone)){msg('Enter a valid 10-digit Indian mobile number.');return;}
  if(!/^[a-z0-9._%+-]+@gmail\.com$/.test(gmail)){msg('Enter a valid Gmail address.');return;}
  if(password.length<6){msg('Password must contain at least 6 characters.');return;}
  msg('Creating your account…');
  RRBAuth.createStudentAccountWithGmail(name,phone,gmail,password);
 };
 window.rrbLogin=function(){
  var gmail=(el('rrbLoginGmail').value||'').trim().toLowerCase();
  var password=el('rrbLoginPassword').value||'';
  if(!/^[a-z0-9._%+-]+@gmail\.com$/.test(gmail)||!password){msg('Enter your registered Gmail and password.');return;}
  msg('Signing in…');
  RRBAuth.loginWithGmail(gmail,password);
 };
 window.rrbForgotReset=function(){
  var gmail=(el('rrbForgotGmail').value||'').trim().toLowerCase();
  if(!/^[a-z0-9._%+-]+@gmail\.com$/.test(gmail)){msg('Enter the Gmail address registered with your account.');return;}
  msg('Sending password reset link…');
  RRBAuth.sendGmailPasswordReset(gmail);
 };
 window.rrbPasswordResetEmailSent=function(){
  msg('If an account exists for this Gmail, Firebase has sent a password reset link. Please check Inbox and Spam.');
 };
 window.rrbAccountLoggedIn=function(name,phone){
  currentName=name||'Student';currentPhone=phone||'';currentEmail='';
  try{localStorage.setItem('rrb_student_name',currentName);localStorage.setItem('rrb_student_phone',currentPhone);}catch(e){}
  var greeting=el('rrbStudentGreeting');
  if(greeting){if(window.rrbSetHeaderGreeting)window.rrbSetHeaderGreeting('Hello! '+currentName);else greeting.textContent='Hello! '+currentName;greeting.classList.remove('hidden');}
  el('rrbAccountAccessBar').style.display='none';window.rrbCloseAuth();
  if(typeof goHome==='function')goHome();
 };
 window.rrbAccountError=function(t){msg(t||'Something went wrong. Please try again.');};
 window.rrbOtpError=window.rrbAccountError;
 window.rrbLoggedOut=function(){
  currentName='';currentPhone='';currentEmail='';
  try{['rrb_student_name','rrb_student_phone'].forEach(function(k){localStorage.removeItem(k);});}catch(e){}
  var greeting=el('rrbStudentGreeting');if(greeting){if(window.rrbSetHeaderGreeting)window.rrbSetHeaderGreeting('Hello!');else greeting.textContent='Hello!';greeting.classList.add('hidden');}
  el('rrbAccountAccessBar').style.display='flex';window.rrbOpenAuth('login');
 };
 window.rrbLogout=function(){RRBAuth.logout();};
 window.requireStudentAccount=function(){
  if(currentName)return true;
  window.rrbOpenAuth('login');return false;
 };
 window.showProfile=function(){
  if(!window.requireStudentAccount())return;
  if(typeof hideAll==='function')hideAll();
  el('profilePage').classList.remove('hidden');
 };
 function init(){
  try{
   var u=JSON.parse(RRBAuth.getCurrentUserInfo()||'{}');
   if(u.email){
    currentName=u.name||'Student';currentPhone=u.phone||'';
    var greeting=el('rrbStudentGreeting');
    if(greeting){if(window.rrbSetHeaderGreeting)window.rrbSetHeaderGreeting('Hello! '+currentName);else greeting.textContent='Hello! '+currentName;greeting.classList.remove('hidden');}
    el('rrbAccountAccessBar').style.display='none';
   }
  }catch(e){}
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
html, replaced = re.subn(r'<script id="rrb-account-flow-v2">.*?</script>', lambda _match: script, html, count=1, flags=re.S)
if replaced != 1:
    raise SystemExit("Could not replace the existing account flow script exactly once.")
html_path.write_text(html, encoding="utf-8")

# Hard fail the release if any SMS OTP controls survive in the student account UI.
modal_start = html.find('<div id="rrbAccountAccessBar"')
flow_start = html.find('<script id="rrb-account-flow-v2">', modal_start)
if modal_start < 0 or flow_start < 0:
    raise SystemExit("No-OTP account UI markers are missing")
account_markup = html[modal_start:flow_start]
for forbidden in ("Send OTP", "Verify OTP", "Resend OTP", "rrbAccountSendOtp", "rrbAccountVerifyOtp", "rrbAccountResendOtp", "rrbForgotSendOtp", "rrbForgotVerifyOtp", "rrbForgotResendOtp", "rrbAccountOtpStep", "rrbSignupSendOtp", "sendSignupOtp", "rrbResendOtp", "rrbOtpCountdown", "OTP পাঠানো হচ্ছে", "OTP না এলে"):
    if forbidden in html:
        raise SystemExit("NO-OTP VALIDATION FAILED: " + forbidden)
for required in ("createStudentAccountWithGmail", "loginWithGmail", "sendGmailPasswordReset", "Send Password Reset Link"):
    if required not in html:
        raise SystemExit("Gmail authentication validation failed: " + required)
print("NO-OTP VALIDATION PASSED: entire app HTML has no SMS OTP signup/login controls; Gmail/password signup, Gmail/password login, and Gmail reset-link are present.")
print("Replaced visible OTP account screens with Gmail/password signup, login, and Firebase Gmail password-reset flow.")



# Remove the obsolete native SMS-OTP implementation as well as its UI.
java = main.read_text(encoding="utf-8")
def remove_java_void_method(source, method_name):
    pattern = re.compile(r"(?m)^\s*(?:@JavascriptInterface\s*)?(?:public|private)\s+void\s+" + re.escape(method_name) + r"\s*\([^)]*\)\s*\{")
    match = pattern.search(source)
    if not match:
        return source
    opening = source.find("{", match.start())
    depth = 0
    in_string = False
    escaped = False
    for index in range(opening, len(source)):
        char = source[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[:match.start()] + source[index + 1:]
    raise SystemExit("Could not safely remove obsolete OTP method: " + method_name)

for obsolete in ("sendOtp", "resendOtp", "verifyOtp", "signInWithPhoneCredential"):
    java = remove_java_void_method(java, obsolete)
java = re.sub(r"(?m)^\s*private\s+String\s+verificationId;\s*\n", "", java)
java = re.sub(r"(?m)^\s*private\s+PhoneAuthProvider\.ForceResendingToken\s+resendToken;\s*\n", "", java)
for obsolete_import in (
    "import com.google.firebase.auth.PhoneAuthCredential;\n",
    "import com.google.firebase.auth.PhoneAuthOptions;\n",
    "import com.google.firebase.auth.PhoneAuthProvider;\n",
):
    java = java.replace(obsolete_import, "")
if re.search(r"PhoneAuth|sendOtp\(|resendOtp\(|verifyOtp\(", java):
    raise SystemExit("NO-OTP VALIDATION FAILED: obsolete native SMS-OTP code remains.")
main.write_text(java, encoding="utf-8")
print("NO-OTP NATIVE VALIDATION PASSED: obsolete SMS-OTP methods, fields and imports removed; Gmail/password auth remains.")
