from pathlib import Path
import re

main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
java = main.read_text(encoding="utf-8")

# Google Sign-In native Android/Firebase integration.
imports = """
import android.content.Intent;
import com.google.android.gms.auth.api.signin.GoogleSignIn;
import com.google.android.gms.auth.api.signin.GoogleSignInAccount;
import com.google.android.gms.auth.api.signin.GoogleSignInClient;
import com.google.android.gms.auth.api.signin.GoogleSignInOptions;
import com.google.android.gms.common.api.ApiException;
import com.google.firebase.auth.AuthCredential;
import com.google.firebase.auth.GoogleAuthProvider;
"""
for line in imports.strip().splitlines():
    if line not in java:
        java = java.replace("public class MainActivity", line + "\n\npublic class MainActivity", 1)

if "private GoogleSignInClient googleSignInClient;" not in java:
    anchor = "private FirebaseAuth firebaseAuth;"
    if anchor not in java:
        raise SystemExit("FirebaseAuth field not found; Google Sign-In cannot be attached safely.")
    java = java.replace(anchor, anchor + "\n    private GoogleSignInClient googleSignInClient;", 1)

if "GOOGLE_SIGN_IN_REQUEST_CODE" not in java:
    anchor = "public class MainActivity extends Activity {"
    if anchor not in java:
        raise SystemExit("MainActivity class declaration not found.")
    java = java.replace(anchor, anchor + "\n    private static final int GOOGLE_SIGN_IN_REQUEST_CODE = 9201;", 1)

init_anchor = "firebaseAuth = FirebaseAuth.getInstance();"
init_code = """
        GoogleSignInOptions googleOptions = new GoogleSignInOptions.Builder(GoogleSignInOptions.DEFAULT_SIGN_IN)
            .requestIdToken(getString(R.string.default_web_client_id))
            .requestEmail()
            .build();
        googleSignInClient = GoogleSignIn.getClient(this, googleOptions);
"""
if "GoogleSignIn.getClient(this, googleOptions)" not in java:
    if init_anchor not in java:
        raise SystemExit("FirebaseAuth initialization not found.")
    java = java.replace(init_anchor, init_anchor + "\n" + init_code, 1)

bridge_method = r'''
        @JavascriptInterface
        public void beginGoogleSignIn() {
            runOnUiThread(() -> {
                try {
                    if (googleSignInClient == null) {
                        callJs("window.rrbAccountError('Google Sign-In is not ready. Please restart the app.');");
                        return;
                    }
                    Intent signInIntent = googleSignInClient.getSignInIntent();
                    startActivityForResult(signInIntent, GOOGLE_SIGN_IN_REQUEST_CODE);
                } catch (Exception e) {
                    String message = e.getLocalizedMessage() == null ? "Could not open Google Account Picker." : e.getLocalizedMessage();
                    callJs("window.rrbAccountError(" + JSONObject.quote(message) + ");");
                }
            });
        }
'''
if "public void beginGoogleSignIn()" not in java:
    start = java.find("private class FirebaseBridge")
    opening = java.find("{", start)
    if start < 0 or opening < 0:
        raise SystemExit("FirebaseBridge class not found.")
    depth = 0
    close = -1
    in_string = False
    escaped = False
    for i in range(opening, len(java)):
        c = java[i]
        if in_string:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == '"':
                in_string = False
            continue
        if c == '"':
            in_string = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                close = i
                break
    if close < 0:
        raise SystemExit("FirebaseBridge closing brace not found.")
    java = java[:close] + bridge_method + java[close:]

activity_helper = r'''
    private void handleGoogleSignInResult(Intent data) {
        try {
            GoogleSignInAccount account = GoogleSignIn.getSignedInAccountFromIntent(data).getResult(ApiException.class);
            if (account == null || account.getIdToken() == null || account.getIdToken().isEmpty()) {
                callJs("window.rrbAccountError('Google did not return an ID token. Check Firebase OAuth configuration.');");
                return;
            }
            AuthCredential credential = GoogleAuthProvider.getCredential(account.getIdToken(), null);
            firebaseAuth.signInWithCredential(credential).addOnCompleteListener(this, authTask -> {
                if (!authTask.isSuccessful() || firebaseAuth.getCurrentUser() == null) {
                    String message = authTask.getException() == null ? "Google sign-in failed." : authTask.getException().getLocalizedMessage();
                    callJs("window.rrbAccountError(" + JSONObject.quote(message == null ? "Google sign-in failed." : message) + ");");
                    return;
                }
                FirebaseUser user = firebaseAuth.getCurrentUser();
                String email = account.getEmail() == null ? user.getEmail() : account.getEmail();
                if (email == null || email.trim().isEmpty()) {
                    callJs("window.rrbAccountError('Google account did not provide an email address.');");
                    return;
                }
                String displayName = account.getDisplayName();
                if (displayName == null || displayName.trim().isEmpty()) displayName = "Student";
                final String studentName = displayName.trim();
                final String studentEmail = email.trim().toLowerCase();
                final String uid = user.getUid();
                firestore.collection("students").document(uid).get()
                    .addOnSuccessListener(doc -> {
                        if (doc.exists()) {
                            String savedName = doc.getString("name");
                            String savedPhone = doc.getString("phone");
                            if (savedName == null || savedName.trim().isEmpty()) savedName = studentName;
                            if (savedPhone == null) savedPhone = "";
                            callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(savedName) + "," + JSONObject.quote(savedPhone) + ");");
                            return;
                        }
                        Map<String,Object> profile = new HashMap<>();
                        profile.put("name", studentName);
                        profile.put("phone", "");
                        profile.put("gmail", studentEmail);
                        profile.put("createdAt", FieldValue.serverTimestamp());
                        firestore.collection("students").document(uid).set(profile)
                            .addOnSuccessListener(v -> callJs("window.rrbAccountLoggedIn(" + JSONObject.quote(studentName) + ",'');"))
                            .addOnFailureListener(e -> {
                                String message = e.getLocalizedMessage() == null ? "Could not save the new student profile." : e.getLocalizedMessage();
                                callJs("window.rrbAccountError(" + JSONObject.quote(message) + ");");
                            });
                    })
                    .addOnFailureListener(e -> {
                        String message = e.getLocalizedMessage() == null ? "Could not load student profile." : e.getLocalizedMessage();
                        callJs("window.rrbAccountError(" + JSONObject.quote(message) + ");");
                    });
            });
        } catch (ApiException e) {
            String message = e.getStatusCode() == 12501 ? "Google sign-in was cancelled." :
                (e.getLocalizedMessage() == null ? "Google sign-in failed." : e.getLocalizedMessage());
            callJs("window.rrbAccountError(" + JSONObject.quote(message) + ");");
        } catch (Exception e) {
            String message = e.getLocalizedMessage() == null ? "Google sign-in failed." : e.getLocalizedMessage();
            callJs("window.rrbAccountError(" + JSONObject.quote(message) + ");");
        }
    }
'''
if "private void handleGoogleSignInResult(Intent data)" not in java:
    anchor = "    @Override\n    @SuppressWarnings(\"deprecation\")\n    public void onBackPressed()"
    if anchor not in java:
        raise SystemExit("onBackPressed insertion anchor not found.")
    java = java.replace(anchor, activity_helper + "\n" + anchor, 1)

# Reuse the existing onActivityResult method installed by the admin PDF picker.
if not re.search(r'protected void onActivityResult\(int requestCode,\s*int resultCode,\s*(?:android\.content\.)?Intent data\)', java):
    raise SystemExit("Existing onActivityResult method not found; refusing to add a duplicate.")
if "handleGoogleSignInResult(data)" not in java:
    super_call = "super.onActivityResult(requestCode, resultCode, data);"
    if super_call not in java:
        raise SystemExit("Existing onActivityResult super call not found.")
    java = java.replace(
        super_call,
        super_call + "\n        if (requestCode == GOOGLE_SIGN_IN_REQUEST_CODE) { handleGoogleSignInResult(data); return; }",
        1
    )

if "private FirebaseFirestore firestore;" not in java:
    raise SystemExit("Firestore field missing after existing account-flow patch.")
if "import com.google.firebase.firestore.FirebaseFirestore;" not in java:
    raise SystemExit("Firestore import missing after existing account-flow patch.")
if "import com.google.firebase.auth.FirebaseUser;" not in java or "import org.json.JSONObject;" not in java:
    raise SystemExit("Existing Firebase user/JSON imports missing.")

main.write_text(java, encoding="utf-8")

# Add the Google Identity SDK required by the native Account Picker.
gradle = Path("app/build.gradle")
g = gradle.read_text(encoding="utf-8")
if "play-services-auth" not in g:
    marker = "dependencies {"
    i = g.find(marker)
    if i < 0:
        raise SystemExit("app/build.gradle dependencies block missing.")
    g = g[:i + len(marker)] + "\n    implementation 'com.google.android.gms:play-services-auth:21.4.0'\n" + g[i + len(marker):]
    gradle.write_text(g, encoding="utf-8")

# Add a Google sign-in button to the existing account modal without replacing Gmail/password flows.
html_path = Path("app/src/main/assets/index.html")
html = html_path.read_text(encoding="utf-8")
if "rrbGoogleSignInButton" not in html:
    title = '<h2 id="rrbAccountTitle">Student Account</h2>'
    if title not in html:
        raise SystemExit("Existing student account modal title not found.")
    google_button = title + r'''
  <button type="button" id="rrbGoogleSignInButton" class="primary" style="width:100%;margin:10px 0" onclick="rrbGoogleSignIn()">Continue with Google</button>
  <div style="text-align:center;opacity:.7;margin:4px 0 12px">or use Gmail and password</div>'''
    html = html.replace(title, google_button, 1)

js_marker = "window.rrbOpenAuth=function(which){"
if "window.rrbGoogleSignIn=function()" not in html:
    if js_marker not in html:
        raise SystemExit("Existing account-flow JavaScript entry point not found.")
    html = html.replace(js_marker,
        "window.rrbGoogleSignIn=function(){msg('Opening Google account picker…');RRBAuth.beginGoogleSignIn();};\n " + js_marker, 1)

for required in ("rrbGoogleSignInButton", "window.rrbGoogleSignIn", "Continue with Google"):
    if required not in html:
        raise SystemExit("Google sign-in UI validation failed: " + required)
if "public void beginGoogleSignIn()" not in java or "GoogleAuthProvider.getCredential" not in java:
    raise SystemExit("Google native authentication validation failed.")

html_path.write_text(html, encoding="utf-8")
print("Google Sign-In patch validation passed: native Account Picker, Firebase Google credential, Firestore student profile, and UI button are present.")
