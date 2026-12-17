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

topics = {
    2: ("Physics", "Friction and Lubrication"),
    17: ("Physics", "Electricity"),
    41: ("Physics", "Electricity"),
    72: ("Physics", "Sound and Waves"),
    98: ("Biology", "Human Body"),
    100: ("Biology", "Plant Physiology"),
    119: ("Physics", "Electricity"),
    196: ("Physics", "Atomic Physics"),
    198: ("Chemistry", "Chemical Reactions"),
    236: ("Physics", "Physical Quantities"),
    238: ("Physics", "Electricity")
}
for qid, (subject, chapter) in topics.items():
    q = next((x for x in bank if int(x.get("id", -1)) == qid), None)
    if q is None:
        raise SystemExit(f"Q{qid} missing")
    q["subject"], q["chapter"] = subject, chapter

s = s[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + s[start + end:]
p.write_text(s, encoding="utf-8")
print("Classified 11 non-Light questions under their actual Physics, Chemistry and Biology chapters.")
