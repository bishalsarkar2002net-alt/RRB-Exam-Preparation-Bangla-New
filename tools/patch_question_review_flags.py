from pathlib import Path
import json

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = "const questionBank = "
i = s.find(marker)
if i < 0:
    marker = "let questionBank = "
    i = s.find(marker)
if i < 0:
    raise SystemExit("questionBank declaration not found")
start = i + len(marker)
bank, end = json.JSONDecoder().raw_decode(s[start:])

q378 = next((x for x in bank if int(x.get("id", -1)) == 378), None)
if q378 is None:
    raise SystemExit("Q378 missing")
# The user directly confirmed the exact question text and answer D.
q378["question"] = "যদি একটি গোলীয় দর্পণ দ্বারা +1 বিবর্ধনের প্রতিবিম্ব গঠিত হয়, তবে নিচের কোন বিবৃতিটি সত্য?"
q378["options"] = {
    "A": "প্রতিবিম্বটি অসদ এবং বস্তুর অর্ধেক আকারের।",
    "B": "প্রতিবিম্বটি সদ এবং বস্তুর সমান আকারের।",
    "C": "প্রতিবিম্বটি সদ এবং বস্তুর দ্বিগুণ আকারের।",
    "D": "প্রতিবিম্বটি অসদ এবং বস্তুর সমান আকারের।"
}
q378["answer"] = "D"
q378["exam"] = "RRB JE CBT-I 2024 17 Dec 2024 Shift 1"
q378["folders"] = ["JE"]
q378["subject"] = "Physics"
q378["chapter"] = "Light"
q378["stage"] = "CBT-1"
q378["userConfirmed"] = True
q378["pyqVerified"] = False
q378.pop("reviewRequired", None)
q378.pop("reviewReason", None)
q290 = next(q for q in bank if int(q["id"]) == 290)
q290.pop("reviewRequired", None)
q290.pop("reviewReason", None)
q290["pyqVerified"] = True

s = s[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + s[start + end:]
p.write_text(s, encoding="utf-8")
print("Q378 user-confirmed: exact question, options, RRB JE source tag and answer D updated; it is active in practice/mock pools while PDF-only verification remains separately recorded.")
