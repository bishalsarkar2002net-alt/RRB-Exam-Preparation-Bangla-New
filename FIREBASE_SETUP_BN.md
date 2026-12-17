# Firebase সেটআপ — RRB EXAM PREPARATION BANGLA

এই অ্যাপ Firebase Authentication (Gmail/Email + Password login) এবং Cloud Firestore (student profile, verified admin roles, shared question bank ও exam/subject/chapter folders) ব্যবহার করে। Push notification / Firebase Cloud Messaging ব্যবহার করা হয় না।

## 1. Authentication চালু করুন
Firebase Console → Authentication → Sign-in method:
- Email/Password: Enable (বর্তমান account flow-এ এটিই ব্যবহার হয়)
- Phone OTP: বর্তমান login flow-এ প্রয়োজন নেই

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


## 5. Admin Question Management (নতুন)

- Super Admin Gmail: `bishalsarkar2002.net@gmail.com`
- এই Gmail দিয়ে Firebase Email/Password account-এ লগইন করুন এবং Gmail-এ পাঠানো verification link খুলে email verify করুন।
- অ্যাপের Home page-এ **Admin Question Management** দেখা যাবে। Verification বাকি থাকলে **Send Verification Email** চাপুন, Gmail-এর link খুলে ফিরে এসে **Check Verification** চাপুন।
- Super Admin-এর Admin Management থেকে অন্য Gmail-কে Question Admin হিসেবে যোগ/বাদ দেওয়া যাবে।
- আমন্ত্রিত Admin-কে নিজের Gmail দিয়ে Firebase-এ account তৈরি/লগইন করে email verify করতে হবে। তারপর শুধু Question Management ব্যবহার করতে পারবে।
- Question Admin অন্য Admin যোগ/বাদ দিতে পারবে না। Firestore Rules-এ এই নিষেধাজ্ঞা server-side প্রয়োগ করা হয়েছে।

### Firestore Rules প্রকাশ করা বাধ্যতামূলক

এই repository-র `firestore.rules` ফাইল Firebase Console → Firestore Database → Rules-এ সম্পূর্ণ কপি করে **Publish** করুন, অথবা Firebase CLI দিয়ে:
```bash
firebase deploy --only firestore:rules --project rrb-exam-preparation-bangla
```

Rules প্রকাশ না হওয়া পর্যন্ত Admin/Question Bank-এর online save ও permission control কাজ করবে না। Rules পরিবর্তন করলে আগের Student profile permissions-ও একই ফাইলে রাখা আছে; আলাদা করে পুরোনো Rules মুছে ফেলবেন না।

### Question Bank data model

- `admins/{gmail}`: Super Admin ছাড়া কেউ তৈরি/পরিবর্তন/মুছতে পারবে না।
- `questionBank/{questionId}`: প্রশ্ন, A-D অপশন, সঠিক উত্তর, ব্যাখ্যা, Exam/Subject/Chapter placements এবং publish status।
- `questionFolders/{folderId}`: Exam → Subject → Chapter folder metadata।
- Students কেবল `published == true` প্রশ্ন পড়তে পারবে; verified admins question bank পরিচালনা করতে পারবে।

### শুধু ফোন দিয়ে Browser Admin Panel প্রকাশ (প্রথম পদ্ধতি: GitHub Pages)

1. Chrome-এ GitHub খুলে repository-তে যান।
2. **Settings → Pages → Build and deployment → Source** থেকে **GitHub Actions** নির্বাচন করে Save করুন। ফোনে Settings মেনু না দেখালে Chrome-এর ⋮ থেকে **Desktop site** চালু করুন।
3. Repository-র **Actions → Deploy Question Admin Web Panel → Run workflow → Run workflow** চাপুন।
4. Run সফল হলে workflow-এর **deploy** job এবং `github-pages` environment-এ প্রকাশিত URL দেখা যাবে। ওই URL ফোনের Chrome-এ খুললেই Admin Web Panel।
5. একই verified Gmail/password দিয়ে লগইন করুন।

এই workflow আর Pages site নিজে তৈরি করার চেষ্টা করে না। তাই GitHub App integration-এর `Resource not accessible by integration` অনুমতি-সমস্যা এড়াতে Pages-কে repository owner-কে একবার Settings থেকে চালু করতে হবে।

### বিকল্প: GitHub Pages ছাড়াই Firebase Hosting-এ ফোন থেকে প্রকাশ

Firebase Hosting একই Firebase project-এ Admin Panel প্রকাশ করবে। একবার শুধু ফোন থেকে GitHub secret যোগ করতে হবে:

1. Firebase Console খুলুন: https://console.firebase.google.com/project/rrb-exam-preparation-bangla/overview
2. Project settings → Service accounts → Generate new private key থেকে JSON key তৈরি করুন। JSON ফাইলটি নিরাপদে রাখুন; কারও সঙ্গে শেয়ার করবেন না এবং repository-তে আপলোড করবেন না।
3. GitHub repository → Settings → Secrets and variables → Actions → New repository secret খুলুন।
4. Secret name দিন **FIREBASE_SERVICE_ACCOUNT_RRB_EXAM_PREPARATION_BANGLA** এবং Secret value-তে JSON ফাইলের সম্পূর্ণ content বসিয়ে Save করুন।
5. GitHub repository → Actions → **Deploy Admin Panel to Firebase Hosting** → Run workflow চালান।
6. সফল হলে workflow log-এ Firebase Hosting URL দেখাবে। ফোনের Chrome-এ URL খুলে Admin Gmail দিয়ে লগইন করুন।

Firebase Hosting workflow `admin/` ফোল্ডার প্রকাশ করবে; Android APK build বা signing key পরিবর্তন করবে না। Firestore Rules প্রকাশ করা আলাদা কাজ—এই Hosting deployment Rules deploy করে না। Rules publish না থাকলে online question/admin permission operation কাজ নাও করতে পারে।
