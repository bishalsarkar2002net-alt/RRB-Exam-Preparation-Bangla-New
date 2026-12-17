from pathlib import Path
import json
import re

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")
marker = "const questionBank = "
start = html.find(marker)
if start < 0:
    raise SystemExit("questionBank declaration not found")
start += len(marker)
bank, end = json.JSONDecoder().raw_decode(html[start:])

assigned = 0
cleaned_options = 0
for q in bank:
    exam = str(q.get("exam") or "").strip()
    for key, value in list((q.get("options") or {}).items()):
        cleaned = re.sub(r"\s*Ans\.\s*©?\s*$", "", str(value)).strip()
        if cleaned != value:
            q["options"][key] = cleaned
            cleaned_options += 1
    if q.get("folders"):
        continue
    if re.search(r"\bRRB\s+JE\b", exam, re.I):
        q["folders"] = ["JE"]
        q["subject"] = q.get("subject") or "Physics"
        q["chapter"] = q.get("chapter") or "Light"
        q["stage"] = "CBT-2" if re.search(r"CBT\s*[- ]?II|CBT\s*[- ]?2", exam, re.I) else "CBT-1"
        assigned += 1

# Apply the user's confirmed source tags to the eight disputed records.
by_id = {int(q.get("id") or 0): q for q in bank}
confirmed = {
    37: ("RRB TECHNICIAN G III", ["Technician"], "Grade III CBT"),
    138: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"], "Source Not Found"),
    201: ("RRB NTPC CBT 1", ["NTPC G", "NTPC UG"], "CBT-1"),
    257: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"], "Source Not Found"),
    296: ("RRB NTPC CBT 1", ["NTPC G", "NTPC UG"], "CBT-1"),
    312: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"], "Source Not Found"),
    353: ("RRB TECHNICIAN G III", ["Technician"], "Grade III CBT"),
    377: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"], "Source Not Found"),
}
for qid, (label, folders, stage) in confirmed.items():
    if qid not in by_id:
        raise SystemExit(f"Required question Q{qid} is missing")
    q = by_id[qid]
    q["exam"] = label
    q["folders"] = folders
    q["stage"] = stage
    q["subject"] = q.get("subject") or "Physics"
    q["chapter"] = q.get("chapter") or "Light"

# Add explicit stage tags to all source-labeled questions. Trade content is
# isolated to ALP CBT-2 Part B and never assigned to Technician.
for q in bank:
    exam = str(q.get("exam") or "").strip()
    folders = q.get("folders") or []
    if int(q.get("id") or 0) in confirmed:
        continue
    if "ALP" in folders:
        if re.search(r"Electronics\s+Mechanic", exam, re.I):
            q["stage"] = "CBT-2 Part B"
            q["subject"] = "ITI Trade (ALP CBT-2 Part B)"
            q["chapter"] = "Electronics Mechanic"
        elif re.search(r"CBT\s*[- ]?(?:I|1)\b", exam, re.I):
            q["stage"] = "CBT-1"
    elif "Technician" in folders:
        if re.search(r"Grade\s*I\b", exam, re.I):
            q["stage"] = "Grade I Signal CBT"
        elif re.search(r"Grade\s*III\b", exam, re.I):
            q["stage"] = "Grade III CBT"
    elif "Group D" in folders:
        q["stage"] = "CBT"
    elif "RPF" in folders:
        q["stage"] = "CBT"
    elif "JE" in folders:
        q["stage"] = "CBT-2" if re.search(r"CBT\s*[- ]?(?:II|2)\b", exam, re.I) else "CBT-1"
    elif "NTPC G" in folders or "NTPC UG" in folders:
        if re.search(r"CBT\s*[- ]?(?:II|2)\b", exam, re.I):
            q["stage"] = "CBT-2"
        elif re.search(r"CBT\s*[- ]?(?:I|1)\b|Tier\s*I\b", exam, re.I):
            q["stage"] = "CBT-1"

# This supplied source PDF is the Light PYQ bank. Every non-ITI record
# belongs in Physics > Light, including records whose OCR import omitted
# the subject/chapter fields. Preserve the one separately tagged ALP trade record.
for q in bank:
    is_iti_trade = "ITI Trade" in str(q.get("subject") or "") or "Electronics Mechanic" in str(q.get("chapter") or "")
    if not is_iti_trade:
        q["subject"] = "Physics"
        q["chapter"] = "Light"

# Mark only the first ten PDF pages (Q1-Q122) as visually reviewed.
# The page-specific verification scripts add further confirmed question ranges.
for q in bank:
    q["pyqVerified"] = int(q.get("id") or 0) <= 122

html = html[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + html[start + end:]
path.write_text(html, encoding="utf-8")
print(f"Assigned {assigned} explicitly tagged RRB JE questions to JE; applied 8 user-confirmed exam tags; cleaned {cleaned_options} answer-key artifacts; normalized stage tags.")
