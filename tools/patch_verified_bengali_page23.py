from pathlib import Path
import json

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = "const questionBank = "
i = s.find(marker)
if i < 0:
    raise SystemExit("questionBank declaration not found")
start = i + len(marker)
bank, end = json.JSONDecoder().raw_decode(s[start:])

verified = {
261: ("নিচের কোনটি বস্তুর চেয়ে বড় অসদ প্রতিবিম্ব তৈরি করতে পারে?",
     {"A":"অবতল দর্পণ","B":"সমতল দর্পণ","C":"অবতল লেন্স","D":"উত্তল দর্পণ"},"A"),
262: ("একটি গোলীয় দর্পণের উন্মেষ (aperture) হলো:",
     {"A":"বস্তু এবং দর্পণের মধ্যে দূরত্ব","B":"দর্পণের প্রতিফলক তলের ব্যাস","C":"বক্রতা কেন্দ্র এবং ফোকাসের মধ্যে দূরত্ব","D":"প্রতিবিম্ব এবং দর্পণের মধ্যে দূরত্ব"},"B"),
263: ("একটি দর্পণ অবজেক্টিভ (mirror objective) যুক্ত টেলিস্কোপকে কী বলা হয়?",
     {"A":"প্রতিফলক টেলিস্কোপ","B":"দর্পণ টেলিস্কোপ","C":"প্রতিসারক টেলিস্কোপ","D":"অবজেক্টিভ টেলিস্কোপ"},"A"),
264: ("নিচের কোন ধরনের আলো টেলিভিশনের রিমোট কন্ট্রোল থেকে নিয়ন্ত্রিত যন্ত্রে সংকেত বহন করে?",
     {"A":"সমবর্তিত আলো (Polarised)","B":"এক্স-রশ্মি","C":"অতিবেগুনি আলো","D":"ইনফ্রারেড (অবলোহিত) আলো"},"D"),
265: ("টিভি রিমোটে কোন প্রযুক্তি ব্যবহার করা হয়?",
     {"A":"LCD","B":"ইনফ্রারেড রশ্মি","C":"অতিবেগুনি রশ্মি","D":"দৃশ্যমান আলো"},"B"),
266: ("প্রধান অক্ষের সমান্তরাল বেশ কয়েকটি আলোক রশ্মি যদি একটি উত্তল লেন্সের উপর পড়ে, তবে প্রতিসৃত রশ্মি সম্পর্কে নিচের কোন বিবৃতিটি সঠিক?",
     {"A":"তারা অসীমে মিলিত হয়","B":"তারা প্রধান ফোকাস থেকে অপসারিত হয়","C":"তারা লেন্সের বিপরীত দিকের একটি বিন্দুতে মিলিত হয়","D":"তারা কোনো বিচ্যুতি ছাড়াই চলে যায়"},"C"),
267: ("প্রতিসরণের সূত্র আপতন কোণের কোন সীমার জন্য বৈধ?",
     {"A":"i > 90°","B":"0° < i < 90°","C":"0° < i < 45°","D":"0° < i < 60°"},"B"),
272: ("বয়সের সঙ্গে উপযোজন ক্ষমতা দুর্বল হওয়ার কারণে চোখের কোন ত্রুটি প্রধানত ঘটে?",
     {"A":"অ্যাস্টিগম্যাটিজম","B":"হাইপারমেট্রোপিয়া","C":"মায়োপিয়া","D":"প্রেসবায়োপিয়া"},"D")
}
for qid, (question, options, answer) in verified.items():
    q = next((x for x in bank if int(x.get("id", -1)) == qid), None)
    if q is None:
        raise SystemExit(f"Q{qid} missing from source bank")
    q["question"] = question
    q["options"] = options
    q["answer"] = answer
    q["pyqVerified"] = True

s = s[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + s[start + end:]
p.write_text(s, encoding="utf-8")
print("Corrected and visually checked Bengali question/options/answer text for Q261-Q267 and Q272 against PDF page 23.")
