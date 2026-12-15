RRB EXAM PREPARATION BANGLA — নতুন Android Project

এই ZIP-এর ভিতরে সম্পূর্ণ GitHub Actions build project রাখা আছে।

গুরুত্বপূর্ণ:
1) ZIP extract করলে RRB_Exam_Preparation_Bangla_Android_Project নামে একটি folder পাবেন।
2) GitHub repository-তে ওই folder-এর ভিতরের সব file ও folder upload করবেন; বাইরের folder-টি আলাদা করে upload করবেন না।
3) Upload করার পর Actions tab খুলে “Build RRB Exam Preparation Bangla APK” workflow চালান (push হলে নিজে থেকেও build হবে)।
4) সবুজ tick-সহ সফল run খুলে Artifacts থেকে RRB-Exam-Preparation-Bangla-APK download করুন।
5) APK install করার আগে ফোনে আগের RRB app uninstall করুন।

এই workflow APK-এর ভিতরে com.rrbexam.bangla.MainActivity class আছে কি না আলাদা করে পরীক্ষা করে।

অ্যাপের বিভাগ: ALP, Technician, NTPC G, NTPC UG, Group D, RPF.
Mock test-এর সময়সীমা/নম্বরের বিকল্প: 10, 20, 75, 100 marks (অ্যাপের বর্তমান HTML-এ নির্ধারিত সময় অনুযায়ী)।
প্রশ্ন ও অপশন: বাংলা।

নোট: এটি source project ZIP, সরাসরি install করার APK নয়। APK GitHub Actions থেকে তৈরি হবে।
