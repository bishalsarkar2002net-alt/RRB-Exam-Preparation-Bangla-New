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

reasons = {
    378: "PDF page 32 answer-key/source inconsistency: +1 magnification with a spherical mirror is not consistent with the listed virtual, same-size image description."
}
for qid, reason in reasons.items():
    q = next((x for x in bank if int(x.get("id", -1)) == qid), None)
    if q is None:
        raise SystemExit(f"Q{qid} missing")
    q["reviewRequired"] = True
    q["reviewReason"] = reason
    q["pyqVerified"] = False
q290 = next(q for q in bank if int(q["id"]) == 290)
q290.pop("reviewRequired", None)
q290.pop("reviewReason", None)
q290["pyqVerified"] = True

s = s[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + s[start + end:]
p.write_text(s, encoding="utf-8")
print("Flagged Q290 and Q378 for source/answer review; these two are retained in the bank but excluded from practice/mock pools.")
