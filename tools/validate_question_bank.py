from pathlib import Path
import json

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")
marker = "let questionBank = "
start = html.find(marker)
if start < 0:
    marker = "const questionBank = "
    start = html.find(marker)
if start < 0:
    raise SystemExit("FAIL: questionBank declaration missing")
start += len(marker)
bank, _ = json.JSONDecoder().raw_decode(html[start:])

errors = []
if len(bank) != 422:
    errors.append(f"expected 422 questions, found {len(bank)}")
ids = [str(q.get("id")) for q in bank]
by_id = {int(q.get("id") or 0): q for q in bank}
if len(set(ids)) != len(ids):
    errors.append("duplicate question IDs found")
light_questions = [q for q in bank if q.get("subject") == "Physics" and q.get("chapter") == "Light"]
trade_questions = [q for q in bank if "ITI Trade" in str(q.get("subject") or "")]
if len(light_questions) != 401:
    errors.append(f"expected 401 Physics > Light questions (excluding twenty correctly reclassified non-Light records and one ALP trade record), found {len(light_questions)}")
if len(trade_questions) != 1 or trade_questions[0].get("folders") != ["ALP"] or trade_questions[0].get("stage") != "CBT-2 Part B":
    errors.append("expected exactly one separately tagged ALP CBT-2 Part B trade question")
expected_subjects = {2: ("Physics", "Friction and Lubrication"), 17: ("Physics", "Electricity"), 41: ("Physics", "Electricity"), 72: ("Physics", "Sound and Waves"), 98: ("Biology", "Human Body"), 100: ("Biology", "Plant Physiology"), 119: ("Physics", "Electricity"), 147: ("Chemistry", "Stoichiometry"), 150: ("Biology", "Human Body"), 163: ("Biology", "Plant Physiology"), 196: ("Physics", "Atomic Physics"), 198: ("Chemistry", "Chemical Reactions"), 236: ("Physics", "Physical Quantities"), 238: ("Physics", "Electricity"), 307: ("Physics", "Gravitation and Tides"), 324: ("Biology", "Ecology"), 332: ("Chemistry", "Acids, Bases and Indicators"), 349: ("Physics", "Sound and Waves"), 372: ("Physics", "Electricity"), 378: ("Physics", "Light"), 398: ("Physics", "Electricity")}
for qid, expected in expected_subjects.items():
    q = by_id.get(qid)
    if not q or (q.get("subject"), q.get("chapter")) != expected:
        errors.append(f"Q{qid}: incorrect subject/chapter classification")
review_ids = {int(q.get("id")) for q in bank if q.get("reviewRequired")}
if review_ids:
    errors.append(f"unexpected questions still blocked for source review: {sorted(review_ids)}")
q378 = by_id.get(378)
if not q378 or q378.get("userConfirmed") is not True or q378.get("answer") != "D":
    errors.append("Q378: user-confirmed question/answer D is missing")
if q378 and q378.get("pyqVerified") is not False:
    errors.append("Q378: do not mislabel user confirmation as visual PDF verification")
for q in bank:
    qid = q.get("id")
    if not str(q.get("question", "")).strip():
        errors.append(f"Q{qid}: blank question")
    options = q.get("options")
    if not isinstance(options, dict) or set(options.keys()) != {"A", "B", "C", "D"}:
        errors.append(f"Q{qid}: options must contain A/B/C/D")
    if q.get("answer") not in {"A", "B", "C", "D"}:
        errors.append(f"Q{qid}: invalid answer key")
    if not str(q.get("exam", "")).strip():
        errors.append(f"Q{qid}: missing exam tag")
    folders = q.get("folders") or []
    if folders and not q.get("stage"):
        errors.append(f"Q{qid}: exam stage missing")
    if q.get("stage") == "CBT-2 Part B" and "ALP" not in folders:
        errors.append(f"Q{qid}: CBT-2 Part B content must be ALP-only")
    if "ITI Trade" in str(q.get("subject", "")) and (folders != ["ALP"] or q.get("stage") != "CBT-2 Part B"):
        errors.append(f"Q{qid}: ITI Trade must be ALP CBT-2 Part B only")
    if "Technician" in folders and q.get("stage") == "CBT-2 Part B":
        errors.append(f"Q{qid}: ITI trade content leaked into Technician")
    for key, value in (options or {}).items():
        if "Ans." in str(value) or "©" in str(value):
            errors.append(f"Q{qid}: answer-key artifact remains in option {key}")

for q in bank:
    is_iti = "ITI" in str(q.get("subject") or "").upper() or "TRADE" in str(q.get("subject") or "").upper()
    if is_iti and (q.get("folders") != ["ALP"] or q.get("stage") != "CBT-2 Part B"):
        errors.append(f"Q{q.get('id')}: ITI Trade must be only ALP CBT-2 Part B")
    if "Technician" in (q.get("folders") or []) and is_iti:
        errors.append(f"Q{q.get('id')}: ITI Trade question incorrectly placed in Technician")

# User-confirmed Exam Tag mapping for the eight disputed questions.
by_id = {int(q.get("id") or 0): q for q in bank}
expected_tags = {
    37: ("RRB TECHNICIAN G III", ["Technician"]),
    138: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"]),
    201: ("RRB NTPC CBT 1", ["NTPC G", "NTPC UG"]),
    257: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"]),
    296: ("RRB NTPC CBT 1", ["NTPC G", "NTPC UG"]),
    312: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"]),
    353: ("RRB TECHNICIAN G III", ["Technician"]),
    377: ("NOT FOUND", ["ALP", "Technician", "NTPC G", "NTPC UG", "Group D", "RPF", "JE"]),
    378: ("RRB JE CBT-I 2024 17 Dec 2024 Shift 1", ["JE"]),
}
for qid, (label, folders) in expected_tags.items():
    q = by_id.get(qid)
    if not q or q.get("exam") != label or q.get("folders") != folders:
        errors.append(f"Q{qid}: user-confirmed Exam Tag/folder mapping mismatch")

unassigned = [q.get("id") for q in bank if not q.get("folders")]
verified = [q.get("id") for q in bank if q.get("pyqVerified") is True]
user_confirmed = [q.get("id") for q in bank if q.get("userConfirmed") is True]
unverified = [q.get("id") for q in bank if q.get("pyqVerified") is not True and q.get("userConfirmed") is not True]
je = [q for q in bank if "JE" in (q.get("folders") or [])]
if len(je) < 86:
    errors.append(f"expected at least 86 explicitly tagged JE questions, found {len(je)}")
if len(unassigned) > 8:
    errors.append(f"expected at most 8 ambiguous source labels, found {len(unassigned)}")
if len(verified) != 421 or user_confirmed != [378] or unverified:
    errors.append(f"expected 421 PDF-verified and only Q378 user-confirmed; found {len(verified)} PDF-verified, user-confirmed {user_confirmed}, unresolved {unverified}")
print(f"Question bank: {len(bank)} records; {len(set(ids))} unique IDs; {len(je)} JE-tagged; {len(unassigned)} ambiguous/unassigned source labels; {len(verified)} PDF-verified; {len(user_confirmed)} user-confirmed; {len(unverified)} unresolved.")
if unassigned:
    print("Unassigned question IDs (not guessed): " + ", ".join(map(str, unassigned)))
if user_confirmed:
    print("User-confirmed questions (not labelled PDF-verified): " + ", ".join(map(str, user_confirmed)))
if unverified:
    print("Unresolved question IDs: " + ", ".join(map(str, unverified)))
if errors:
    raise SystemExit("Question bank validation failed:\\n" + "\\n".join(errors))
print("PASS: every record has question text, A-D options, a valid answer key, and an exam source label.")
