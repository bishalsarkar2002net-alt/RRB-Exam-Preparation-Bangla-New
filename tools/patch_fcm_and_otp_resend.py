from pathlib import Path

main=Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j=main.read_text(encoding="utf-8")
if "public void resendOtp(String phone)" not in j:
    method=r"""
        @JavascriptInterface
        public void resendOtp(String phone) {
            runOnUiThread(() -> {
                try {
                    if (resendToken == null) {
                        callJs("window.rrbAccountError('Resend OTP is not available yet. Please restart verification.');");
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
    main.write_text(j,encoding="utf-8")
print("Added OTP resend only; no Firebase Messaging or push notification service.")
