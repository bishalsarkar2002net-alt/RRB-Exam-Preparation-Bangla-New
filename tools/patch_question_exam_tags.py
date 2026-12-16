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
    # Assign only where the source label explicitly identifies RRB JE.
    if re.search(r"\bRRB\s+JE\b", exam, re.I):
        q["folders"] = ["JE"]
        q["subject"] = q.get("subject") or "Physics"
        q["chapter"] = q.get("chapter") or "Light"
        q["stage"] = "CBT-2" if re.search(r"CBT\s*[- ]?II|CBT\s*[- ]?2", exam, re.I) else "CBT-1"
        assigned += 1


# Add explicit stage tags to all source-labeled questions. Trade content is
# isolated to ALP CBT-2 Part B and never assigned to Technician.
for q in bank:
    exam = str(q.get("exam") or "").strip()
    folders = q.get("folders") or []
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

# Mark only the first ten PDF pages (Q1-Q122) as visually reviewed.
# Remaining items stay explicitly unverified until their PDF pages are checked.
for q in bank:
    q["pyqVerified"] = int(q.get("id") or 0) <= 122 and int(q.get("id") or 0) != 17

html = html[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + html[start + end:]
path.write_text(html, encoding="utf-8")
print(f"Assigned {assigned} explicitly tagged RRB JE questions to JE; cleaned {cleaned_options} answer-key artifacts from options; stage tags normalized; ambiguous source labels remain unassigned.")
