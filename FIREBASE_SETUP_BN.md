# Firebase সেটআপ — RRB EXAM PREPARATION BANGLA

এই অ্যাপ Firebase Authentication (Phone OTP + password login) এবং Cloud Firestore (শুধু student profile ও password-reset cooldown) ব্যবহার করে। Push notification / Firebase Cloud Messaging ব্যবহার করা হয় না।

## 1. Authentication চালু করুন
Firebase Console → Authentication → Sign-in method:
- Phone: Enable
- Email/Password: Enable

অ্যাপ Gmail-কে profile তথ্য হিসেবে রাখে; password Firebase Authentication-এ থাকে। Password Firestore-এ লেখা হয় না।

## 2. Firestore Rules প্রকাশ করুন
Firebase Console → Firestore Database → Rules খুলে এই repository-র `firestore.rules` ফাইলের সম্পূর্ণ বিষয়বস্তু বসিয়ে **Publish** করুন।

Rules-এর উদ্দেশ্য:
- প্রতিটি student শুধু নিজের `students/{uid}` profile পড়তে পারবে।
- profile শুধু authenticated owner তৈরি করতে পারবে।
- password-reset timestamp ছাড়া profile update করা যাবে না।
- password reset ৩০ দিনের আগে আবার করা যাবে না।

## 3. Android signing fingerprints
চূড়ান্ত APK-র স্থায়ী signing key ঠিক হওয়ার পরে সেই key-এর SHA-1 ও SHA-256 Firebase Console → Project settings → Your apps → Android app → SHA certificate fingerprints-এ যোগ করতে হবে। Debug APK-র অস্থায়ী fingerprint ব্যবহার করে final release যাচাই করবেন না।

## 4. Firestore rules deploy configuration
Repository-তে `firebase.json` এবং `.firebaserc` রাখা হয়েছে। Firebase CLI-তে project-এ sign in করে repository root থেকে:
```bash
firebase deploy --only firestore:rules --project rrb-exam-preparation-bangla
```

**গুরুত্বপূর্ণ:** signing keystore ও password কখনো GitHub repository-তে commit করবেন না। GitHub Actions secrets ব্যবহার করুন।
