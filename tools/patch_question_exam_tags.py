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
for q in bank:
    exam = str(q.get("exam") or "").strip()
    if q.get("folders"):
        continue
    # Assign only where the source label explicitly identifies RRB JE.
    if re.search(r"\\bRRB\\s+JE\\b", exam, re.I):
        q["folders"] = ["JE"]
        q["subject"] = q.get("subject") or "Physics"
        q["chapter"] = q.get("chapter") or "Light"
        q["stage"] = "CBT-2" if re.search(r"CBT\\s*[- ]?II|CBT\\s*[- ]?2", exam, re.I) else "CBT-1"
        assigned += 1

html = html[:start] + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + html[start + end:]
path.write_text(html, encoding="utf-8")
print(f"Assigned {assigned} explicitly tagged RRB JE questions to JE; ambiguous source labels remain unassigned.")
