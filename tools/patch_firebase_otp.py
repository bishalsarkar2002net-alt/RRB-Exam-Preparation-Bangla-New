from pathlib import Path
import re

main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
if not main.exists():
    raise SystemExit("MainActivity.java not found")
java = main.read_text(encoding="utf-8")

imports = """
import android.webkit.JavascriptInterface;
import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.auth.FirebaseUser;
import com.google.firebase.auth.PhoneAuthCredential;
import com.google.firebase.auth.PhoneAuthOptions;
import com.google.firebase.auth.PhoneAuthProvider;
import com.google.firebase.auth.UserProfileChangeRequest;
import org.json.JSONObject;
import java.util.concurrent.TimeUnit;
"""
if "import com.google.firebase.auth.FirebaseAuth;" not in java:
    java = java.replace("import android.webkit.WebViewClient;", "import android.webkit.WebViewClient;\n" + imports, 1)

if "private FirebaseAuth firebaseAuth;" not in java:
    java = java.replace("private WebView webView;", """private WebView webView;
    private FirebaseAuth firebaseAuth;
    private String verificationId;
    private PhoneAuthProvider.ForceResendingToken resendToken;""", 1)

if "webView.addJavascriptInterface(new FirebaseBridge()" not in java:
    java = java.replace("webView.setWebViewClient(new WebViewClient());", """firebaseAuth = FirebaseAuth.getInstance();
        webView.addJavascriptInterface(new FirebaseBridge(), "RRBAuth");
        webView.setWebViewClient(new WebViewClient());""", 1)

bridge = r'''
    private void callJs(String script) {
        runOnUiThread(() -> {
            if (webView != null) webView.evaluateJavascript(script, null);
        });
    }

    private class FirebaseBridge {
        @JavascriptInterface
        public String getCurrentUserInfo() {
            JSONObject result = new JSONObject();
            FirebaseUser user = firebaseAuth.getCurrentUser();
            if (user != null) {
                try {
                    result.put("uid", user.getUid());
                    result.put("phone", user.getPhoneNumber() == null ? "" : user.getPhoneNumber());
                    result.put("name", user.getDisplayName() == null ? "" : user.getDisplayName());
                } catch (Exception ignored) { }
            }
            return result.toString();
        }

        @JavascriptInterface
        public void sendOtp(String phone) {
            // JavaScriptInterface methods run on a WebView worker thread.
            // Firebase PhoneAuth must be initiated on the Android UI thread.
            runOnUiThread(() -> {
              try {
            String normalized = phone == null ? "" : phone.trim().replace(" ", "").replace("-", "");
            if (normalized.matches("^[6-9][0-9]{9}$")) normalized = "+91" + normalized;
            if (!normalized.matches("^\\+[1-9][0-9]{7,14}$")) {
                callJs("window.rrbOtpError('Enter a valid phone number with country code.');");
                return;
            }
            PhoneAuthOptions options = PhoneAuthOptions.newBuilder(firebaseAuth)
                .setPhoneNumber(normalized)
                .setTimeout(60L, TimeUnit.SECONDS)
                .setActivity(MainActivity.this)
                .setCallbacks(new PhoneAuthProvider.OnVerificationStateChangedCallbacks() {
                    @Override
                    public void onVerificationCompleted(PhoneAuthCredential credential) {
                        signInWithPhoneCredential(credential);
                    }

                    @Override
                    public void onVerificationFailed(com.google.firebase.FirebaseException e) {
                        String message = e.getLocalizedMessage() == null ? "Phone verification failed." : e.getLocalizedMessage();
                        callJs("window.rrbOtpError(" + JSONObject.quote(message) + ");");
                    }

                    @Override
                    public void onCodeSent(String id, PhoneAuthProvider.ForceResendingToken token) {
                        verificationId = id;
                        resendToken = token;
                        callJs("window.rrbOtpSent();");
                    }
                })
                .build();
            PhoneAuthProvider.verifyPhoneNumber(options);
              } catch (Exception e) {
                  String message = e.getLocalizedMessage() == null ? "Could not start OTP verification." : e.getLocalizedMessage();
                  callJs("window.rrbOtpError(" + JSONObject.quote(message) + ");");
              }
            });
        }

        @JavascriptInterface
        public void verifyOtp(String code) {
            runOnUiThread(() -> {
              try {
            if (verificationId == null || code == null || !code.trim().matches("[0-9]{6}")) {
                callJs("window.rrbOtpError('Enter the 6-digit OTP sent to your phone.');");
                return;
            }
            PhoneAuthCredential credential = PhoneAuthProvider.getCredential(verificationId, code.trim());
            signInWithPhoneCredential(credential);
              } catch (Exception e) {
                  String message = e.getLocalizedMessage() == null ? "Could not verify OTP." : e.getLocalizedMessage();
                  callJs("window.rrbOtpError(" + JSONObject.quote(message) + ");");
              }
            });
        }

        private void signInWithPhoneCredential(PhoneAuthCredential credential) {
            firebaseAuth.signInWithCredential(credential)
                .addOnCompleteListener(task -> {
                    if (task.isSuccessful() && firebaseAuth.getCurrentUser() != null) {
                        FirebaseUser user = firebaseAuth.getCurrentUser();
                        String phone = user.getPhoneNumber() == null ? "" : user.getPhoneNumber();
                        String name = user.getDisplayName() == null ? "" : user.getDisplayName();
                        callJs("window.rrbAuthSuccess(" + JSONObject.quote(phone) + "," + JSONObject.quote(name) + ");");
                    } else {
                        String message = task.getException() == null ? "OTP verification failed." : task.getException().getLocalizedMessage();
                        callJs("window.rrbOtpError(" + JSONObject.quote(message == null ? "OTP verification failed." : message) + ");");
                    }
                });
        }

        @JavascriptInterface
        public void saveProfile(String name) {
            runOnUiThread(() -> {
              try {
            FirebaseUser user = firebaseAuth.getCurrentUser();
            String cleanName = name == null ? "" : name.trim();
            if (user == null || cleanName.length() < 2) {
                callJs("window.rrbOtpError('Enter your full name to complete your profile.');");
                return;
            }
            UserProfileChangeRequest request = new UserProfileChangeRequest.Builder()
                .setDisplayName(cleanName)
                .build();
            user.updateProfile(request).addOnCompleteListener(task -> {
                if (task.isSuccessful()) {
                    callJs("window.rrbProfileSaved(" + JSONObject.quote(cleanName) + ");");
                } else {
                    String message = task.getException() == null ? "Could not save profile." : task.getException().getLocalizedMessage();
                    callJs("window.rrbOtpError(" + JSONObject.quote(message == null ? "Could not save profile." : message) + ");");
                }
            });
              } catch (Exception e) {
                  String message = e.getLocalizedMessage() == null ? "Could not save profile." : e.getLocalizedMessage();
                  callJs("window.rrbOtpError(" + JSONObject.quote(message) + ");");
              }
            });
        }

        @JavascriptInterface
        public void logout() {
            runOnUiThread(() -> {
                firebaseAuth.signOut();
                callJs("window.rrbLoggedOut();");
            });
        }
    }
'''
if "private class FirebaseBridge" not in java:
    pos = java.rfind("}")
    if pos < 0:
        raise SystemExit("Could not locate MainActivity class end")
    java = java[:pos] + bridge + "\n" + java[pos:]
main.write_text(java, encoding="utf-8")

manifest = Path("app/src/main/AndroidManifest.xml")
if manifest.exists():
    m = manifest.read_text(encoding="utf-8")
    if "android.permission.INTERNET" not in m:
        m = m.replace("<application", '<uses-permission android:name="android.permission.INTERNET" />\n    <application', 1)
        manifest.write_text(m, encoding="utf-8")

html = Path("app/src/main/assets/index.html")
if not html.exists():
    raise SystemExit("index.html not found")
s = html.read_text(encoding="utf-8")

profile = '''<section id="profilePage" class="hidden">
  <div class="row"><button class="back" onclick="goHome()">← Home</button><span class="chip">Student Profile</span></div>
  <h2>Student Account</h2>
  <div class="notice" id="rrbProfileDetails">Your verified student account.</div>
  <button class="primary" onclick="rrbLogout()">Logout</button>
</section>'''
s, n = re.subn(r'<section\s+id="profilePage"[^>]*>.*?</section>', profile, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not safely replace the existing profile page")

style = r'''
<style id="rrb-firebase-auth-style">
#rrbAuthGate{position:fixed;inset:0;z-index:99999;background:#f4f7fb;display:flex;align-items:center;justify-content:center;padding:18px;overflow:auto}
#rrbAuthCard{width:100%;max-width:440px;background:#fff;border-radius:20px;padding:24px;box-shadow:0 12px 40px rgba(20,40,80,.14)}
#rrbAuthCard h2{margin:0 0 8px;color:#14213d}
#rrbAuthCard p{color:#596579;line-height:1.55}
#rrbAuthCard .field{width:100%;box-sizing:border-box;margin:8px 0;padding:14px;border:1px solid #cbd5e1;border-radius:10px;font-size:16px}
#rrbAuthCard button{width:100%;margin-top:10px}
#rrbAuthMessage{min-height:24px;color:#b42318;font-size:14px;margin-top:10px;line-height:1.45}
#rrbProfileFields{display:none}
#rrbStudentGreeting{margin:8px 0 16px;padding:13px 15px;border-radius:12px;background:#eaf2ff;color:#173b70;font-weight:700}
</style>
'''
if 'id="rrb-firebase-auth-style"' not in s:
    s = s.replace("</head>", style + "\n</head>", 1)

if 'id="rrbStudentGreeting"' not in s:
    s, n = re.subn(r'(<main\b[^>]*>)', r'\1\n<div id="rrbStudentGreeting" class="hidden">Hello!</div>', s, count=1, flags=re.I)
    if n != 1:
        raise SystemExit("Could not locate main app container for student greeting")

auth_ui = r'''
<div id="rrbAuthGate">
  <div id="rrbAuthCard">
    <h2>RRB EXAM PREPARATION BANGLA</h2>
    <p id="rrbAuthIntro">Student login / registration. Verify your mobile number with OTP to continue.</p>
    <div id="rrbPhoneFields">
      <input class="field" id="rrbPhone" type="tel" inputmode="tel" autocomplete="tel" placeholder="Mobile number (10 digits)">
      <button class="primary" id="rrbSendOtpButton" onclick="rrbSendOtp()">Send OTP</button>
    </div>
    <div id="rrbOtpFields" style="display:none">
      <input class="field" id="rrbOtp" type="number" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="Enter 6-digit OTP">
      <button class="primary" onclick="rrbVerifyOtp()">Verify OTP</button>
    </div>
    <div id="rrbProfileFields">
      <p>Mobile verified. Complete your profile once.</p>
      <input class="field" id="rrbNewName" autocomplete="name" placeholder="Full name">
      <input class="field" id="rrbNewEmail" type="email" autocomplete="email" placeholder="Gmail (optional)">
      <textarea class="field" id="rrbNewAddress" rows="2" placeholder="Address (optional)"></textarea>
      <button class="primary" onclick="rrbSaveProfile()">Save Profile & Continue</button>
    </div>
    <div id="rrbAuthMessage"></div>
  </div>
</div>
'''
if 'id="rrbAuthGate"' not in s:
    s = s.replace("</main>", auth_ui + "\n</main>", 1)

auth_js = r'''
<script id="rrb-firebase-auth-script">
(function(){
  var student = null;
  var authReady = false;
  function el(id){ return document.getElementById(id); }
  function message(text){ var box=el('rrbAuthMessage'); if(box) box.textContent=text||''; }
  function showProfileCompletion(){
    el('rrbPhoneFields').style.display='none';
    el('rrbOtpFields').style.display='none';
    el('rrbProfileFields').style.display='block';
    el('rrbAuthIntro').textContent='Mobile number verified. Create your student profile to continue.';
  }
  function complete(name, phone){
    student={name:name||'Student',phone:phone||'',uid:(student&&student.uid)||''};
    authReady=true;
    try{
      localStorage.setItem('rrb_student_name',student.name);
      localStorage.setItem('rrb_student_phone',student.phone);
      if(el('rrbNewEmail')&&el('rrbNewEmail').value) localStorage.setItem('rrb_student_email',el('rrbNewEmail').value.trim());
      if(el('rrbNewAddress')&&el('rrbNewAddress').value) localStorage.setItem('rrb_student_address',el('rrbNewAddress').value.trim());
    }catch(e){}
    el('rrbAuthGate').style.display='none';
    var greeting=el('rrbStudentGreeting');
    if(greeting){greeting.textContent='Hello! '+student.name;greeting.classList.remove('hidden');}
    var details=el('rrbProfileDetails');
    if(details){
      details.textContent='Name: '+student.name+' | Mobile: '+student.phone+
        (localStorage.getItem('rrb_student_email')?' | Gmail: '+localStorage.getItem('rrb_student_email'):'')+
        (localStorage.getItem('rrb_student_address')?' | Address: '+localStorage.getItem('rrb_student_address'):'');
    }
  }
  window.rrbOtpError=function(text){message(text||'Something went wrong. Please try again.');};
  window.rrbOtpSent=function(){el('rrbOtpFields').style.display='block';message('OTP sent. Check your SMS inbox.');};
  window.rrbAuthSuccess=function(phone,name){
    student={phone:phone||'',name:name||'',uid:''};
    if(name){complete(name,phone);}
    else{showProfileCompletion();}
  };
  window.rrbProfileSaved=function(name){complete(name,student&&student.phone);};
  window.rrbLoggedOut=function(){
    student=null;authReady=false;
    try{localStorage.removeItem('rrb_student_name');localStorage.removeItem('rrb_student_phone');}catch(e){}
    el('rrbAuthGate').style.display='flex';
    el('rrbPhoneFields').style.display='block';
    el('rrbOtpFields').style.display='none';
    el('rrbProfileFields').style.display='none';
    el('rrbPhone').value='';
    message('You have been logged out.');
  };
  window.rrbSendOtp=function(){
    var phone=(el('rrbPhone').value||'').trim();
    if(!/^(?:\+?[0-9][0-9\s-]{7,15})$/.test(phone)){message('Enter a valid mobile number.');return;}
    message('Sending OTP…');
    if(window.RRBAuth) RRBAuth.sendOtp(phone);
    else message('Secure phone login is unavailable. Please reopen the app with internet access.');
  };
  window.rrbVerifyOtp=function(){
    var code=(el('rrbOtp').value||'').trim();
    if(!/^[0-9]{6}$/.test(code)){message('Enter the 6-digit OTP.');return;}
    message('Verifying OTP…');
    if(window.RRBAuth) RRBAuth.verifyOtp(code);
  };
  window.rrbSaveProfile=function(){
    var name=(el('rrbNewName').value||'').trim();
    if(name.length<2){message('Please enter your full name.');return;}
    message('Saving your profile…');
    if(window.RRBAuth) RRBAuth.saveProfile(name);
  };
  window.rrbLogout=function(){if(window.RRBAuth) RRBAuth.logout();};
  window.requireStudentAccount=function(){
    if(authReady&&student&&student.name) return true;
    el('rrbAuthGate').style.display='flex';
    return false;
  };
  window.showProfile=function(){
    if(!window.requireStudentAccount()) return;
    if(typeof hideAll==='function') hideAll();
    el('profilePage').classList.remove('hidden');
  };
  function init(){
    try{
      if(!window.RRBAuth){message('Secure phone login is not available.');return;}
      var info=JSON.parse(RRBAuth.getCurrentUserInfo()||'{}');
      if(info.phone){student={phone:info.phone,name:info.name||'',uid:info.uid||''};}
      if(student&&student.name){complete(student.name,student.phone);}
      else if(student){showProfileCompletion();}
      else{authReady=false;el('rrbAuthGate').style.display='flex';}
    }catch(e){message('Could not check your sign-in status. Please restart the app.');}
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
</script>
'''
if 'id="rrb-firebase-auth-script"' not in s:
    s = s.replace("</body>", auth_js + "\n</body>", 1)

# The old quality-gate account check was device-local. Replace it with the
# verified Firebase session check supplied by the native bridge.
if "function requireStudentAccount()" in s:
    s = re.sub(r'function requireStudentAccount\(\)\s*\{.*?\n\}', "function requireStudentAccount(){ return window.requireStudentAccount ? window.requireStudentAccount() : false; }", s, count=1, flags=re.S)

html.write_text(s, encoding="utf-8")
print("Integrated native Firebase Phone OTP bridge, persistent Firebase profile name, account gate, and Hello! greeting.")
