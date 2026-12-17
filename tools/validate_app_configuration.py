from pathlib import Path
import re

root = Path(".")
gradle = (root / "app/build.gradle").read_text(encoding="utf-8")
manifest = (root / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
java = (root / "app/src/main/java/com/rrbexam/bangla/MainActivity.java").read_text(encoding="utf-8")
html = (root / "app/src/main/assets/index.html").read_text(encoding="utf-8")

checks = {
    "stable package ID": "applicationId 'com.rrbexam.bangla'" in gradle,
    "version code is set": re.search(r"versionCode\s+\d+", gradle) is not None,
    "Firebase Auth dependency": "firebase-auth" in gradle,
    "Firestore dependency": "firebase-firestore" in gradle,
    "Android internet permission": "android.permission.INTERNET" in manifest,
    "Firebase phone OTP bridge": "public void sendOtp(String phone)" in java,
    "Firebase OTP resend bridge": "public void resendOtp(String phone)" in java,
    "Firebase password login bridge": "public void loginWithPassword(String phone, String password)" in java,
    "Firebase account creation bridge": "public void createStudentAccount(" in java,
    "Firebase logout bridge": "public void logout()" in java,
    "local-only notification expiry": "const TTL=30*60*1000" in html and "kind:permanent?'question':'update'" in html and "questions.slice().reverse()" in html,
    "single RPF folder": re.search(r"\[\s*['\"]RPF['\"]\s*,", html) is not None,
    "mock-test account gate": "if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;" in html,
    "result explanation support": "Explanation:</b>" in html,
    "dark/light theme": "rrb-theme-script" in html,
    "Firestore rules": (root / "firestore.rules").exists(),
    "Firebase rules deployment config": (root / "firebase.json").exists(),
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("App configuration validation failed.")

if re.search(r'<input\b[^>]*type=["\']file["\']', html, re.I):
    raise SystemExit("Unexpected file upload input found in the app.")
if re.search(r'firebase-messaging|FirebaseMessaging|FirebaseMessagingService', gradle + java, re.I):
    raise SystemExit("Cloud push messaging was added, but this project requires local-only notifications.")
print("PASS: no file upload control and no cloud push messaging dependency.")
