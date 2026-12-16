from pathlib import Path
import re

# Firebase Cloud Messaging receiver + all-students topic subscription.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
if "firebase-messaging" not in g:
    marker="dependencies {"
    i=g.find(marker)
    if i<0: raise SystemExit("dependencies block missing")
    g=g[:i+len(marker)]+"\n    implementation 'com.google.firebase:firebase-messaging'\n"+g[i+len(marker):]
    gradle.write_text(g,encoding="utf-8")

main=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j=main.read_text(encoding="utf-8")
if "FirebaseMessaging.getInstance().subscribeToTopic" not in j:
    # Subscribe after FirebaseAuth initialization, which is added by patch_firebase_otp.py.
    j=j.replace("firebaseAuth = FirebaseAuth.getInstance();",
                "firebaseAuth = FirebaseAuth.getInstance();\n        com.google.firebase.messaging.FirebaseMessaging.getInstance().subscribeToTopic(\"all_students\");",1)
# Add resend bridge method; it uses the saved Firebase resending token.
if "public void resendOtp(String phone)" not in j:
    method=r"""
        @JavascriptInterface
        public void resendOtp(String phone) {
            runOnUiThread(() -> {
                try {
                    if (resendToken == null) {
                        callJs("window.rrbAccountError('Resend OTP is not available yet. Please wait or restart verification.');");
                        return;
                    }
                    String normalized = phone == null ? "" : phone.trim().replace(" ", "").replace("-", "");
                    if (normalized.matches("^[6-9][0-9]{9}$")) normalized = "+91" + normalized;
                    PhoneAuthOptions options = PhoneAuthOptions.newBuilder(firebaseAuth)
                        .setPhoneNumber(normalized)
                        .setTimeout(60L, TimeUnit.SECONDS)
                        .setActivity(MainActivity.this)
                        .setForceResendingToken(resendToken)
                        .setCallbacks(new PhoneAuthProvider.OnVerificationStateChangedCallbacks() {
                            @Override public void onVerificationCompleted(PhoneAuthCredential credential) { signInWithPhoneCredential(credential); }
                            @Override public void onVerificationFailed(com.google.firebase.FirebaseException e) {
                                String m=e.getLocalizedMessage()==null?"Could not resend OTP.":e.getLocalizedMessage();
                                callJs("window.rrbAccountError("+JSONObject.quote(m)+");");
                            }
                            @Override public void onCodeSent(String id, PhoneAuthProvider.ForceResendingToken token) {
                                verificationId=id; resendToken=token; callJs("window.rrbOtpSent();");
                            }
                        }).build();
                    PhoneAuthProvider.verifyPhoneNumber(options);
                } catch(Exception e) {
                    String m=e.getLocalizedMessage()==null?"Could not resend OTP.":e.getLocalizedMessage();
                    callJs("window.rrbAccountError("+JSONObject.quote(m)+");");
                }
            });
        }
"""
    pos=j.find("        @JavascriptInterface\n        public void verifyOtp(")
    if pos<0: raise SystemExit("verifyOtp insertion point missing")
    j=j[:pos]+method+"\n"+j[pos:]
# Android 13+ requires runtime notification permission.
if "POST_NOTIFICATIONS" not in j:
    j=j.replace("super.onCreate(savedInstanceState);",
        """super.onCreate(savedInstanceState);
        if (android.os.Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 701);
        }""",1)
main.write_text(j,encoding="utf-8")

manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
if "android.permission.POST_NOTIFICATIONS" not in m:
    m=m.replace("<application", '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />\\n    <application',1)
    manifest.write_text(m,encoding="utf-8")
if "RRBMessagingService" not in m:
    service=r'''
        <service
            android:name=".RRBMessagingService"
            android:exported="false">
            <intent-filter>
                <action android:name="com.google.firebase.MESSAGING_EVENT" />
            </intent-filter>
        </service>
'''
    m=m.replace("</application>",service+"\n    </application>",1)
    manifest.write_text(m,encoding="utf-8")

service=Path("app/src/main/java/com/rrbexam/bangla/RRBMessagingService.java")
if not service.exists():
    service.write_text(r'''package com.rrbexam.bangla;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Intent;
import android.os.Build;
import androidx.core.app.NotificationCompat;
import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

public class RRBMessagingService extends FirebaseMessagingService {
    private static final String CHANNEL = "rrb_updates";
    @Override public void onMessageReceived(RemoteMessage message) {
        String title = message.getNotification()!=null && message.getNotification().getTitle()!=null
            ? message.getNotification().getTitle() : message.getData().get("title");
        String body = message.getNotification()!=null && message.getNotification().getBody()!=null
            ? message.getNotification().getBody() : message.getData().get("body");
        if (title == null || title.trim().isEmpty()) title = "💥🔥 NEW UPDATE!";
        if (body == null || body.trim().isEmpty()) body = "নতুন প্রশ্ন বা Mock Test যোগ হয়েছে। এখনই দেখে নিন!";
        NotificationManager manager=(NotificationManager)getSystemService(NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) manager.createNotificationChannel(
            new NotificationChannel(CHANNEL,"RRB App Updates",NotificationManager.IMPORTANCE_HIGH));
        Intent launch=getPackageManager().getLaunchIntentForPackage(getPackageName());
        PendingIntent pi=PendingIntent.getActivity(this,0,launch,
            PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT>=23?PendingIntent.FLAG_IMMUTABLE:0));
        NotificationCompat.Builder b=new NotificationCompat.Builder(this,CHANNEL)
            .setSmallIcon(getApplicationInfo().icon)
            .setContentTitle(title).setContentText(body).setStyle(new NotificationCompat.BigTextStyle().bigText(body))
            .setPriority(NotificationCompat.PRIORITY_HIGH).setAutoCancel(true).setContentIntent(pi);
        manager.notify((int)System.currentTimeMillis(),b.build());
    }
}
''',encoding="utf-8")

print("Added FCM topic subscription, push notification receiver, and OTP resend bridge.")
