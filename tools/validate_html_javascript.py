from pathlib import Path
import re
import subprocess
import tempfile

html_path = Path("app/src/main/assets/index.html")
html = html_path.read_text(encoding="utf-8")

required = [
    'id="home"', 'id="examPage"', 'id="subjectPage"', 'id="testPage"',
    'id="resultPage"', 'id="profilePage"', 'id="rrbAccountModal"',
    'id="rrbAccountAccessBar"', 'id="notificationsPage"', 'id="questionPalette"',
    'id="practicePanel"', 'id="practiceQuestion"', 'id="practiceOptions"',
    'function startPracticeMode()', 'function practiceNext()', 'function practicePrevious()',
    'onclick="startPracticeMode()"', 'No Timer • No Marks',
]
missing = [item for item in required if item not in html]
required_symbols = ["const rrbSubjectMap", "const rrbFullMockPatterns", "function rrbFolderForExam", "Full Mock Test will be enabled after questions for all subject folders are added and verified."]
missing_symbols = [item for item in required_symbols if item not in html]
if missing_symbols:
    raise SystemExit("Missing exam navigation configuration: " + ", ".join(missing_symbols))
# Syllabus-folder regression checks requested by the user.
if '"ALP":' not in html or '"Technician":' not in html:
    raise SystemExit("Missing ALP/Technician syllabus mapping")
if re.search(r'"ALP":\s*\[[^\]]*Economy', html):
    raise SystemExit("ALP must not contain an Economy subject folder")
tech = re.search(r'"Technician":\s*\[([^\]]*)\]', html)
if not tech or '"Computer"' not in tech.group(1) or '"Computer Basics"' in tech.group(1):
    raise SystemExit("Technician must have one Computer folder and no duplicate Computer Basics folder")
if "if(q.reviewRequired)return false;" not in html:
    raise SystemExit("Source-conflict questions must be excluded from all practice/mock pools")
if "const duplicate=questionBank.some" not in html or "const incomingId=prefix+" not in html:
    raise SystemExit("Online question sync must deduplicate content and namespace online IDs")
# Final wrapper functions are applied by patch_release_18_features.py after the base functions.
# Check the final entry points so wrapper layers cannot bypass the account gate.
final_gates = {
    "Subject folder": "window.openSubject=function(subject){\n  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;",
    "Full Mock folder": "window.openFullMockFolder=function(){\n  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;",
    "Chapter folder": "window.selectChapter=function(chapter){\n  if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;",
    "Chapter Practice Mode": "window.startPracticeMode=function(){if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;",
}
for label, marker in final_gates.items():
    if marker not in html:
        raise SystemExit("Student access gate missing from final " + label)

if missing:
    raise SystemExit("Missing required UI elements: " + ", ".join(missing))

scripts = re.findall(r"<script\b([^>]*)>(.*?)</script\s*>", html, flags=re.I | re.S)
checked = 0
with tempfile.TemporaryDirectory(prefix="rrb-js-check-") as tmp:
    for index, (attrs, body) in enumerate(scripts, 1):
        if re.search(r"\bsrc\s*=", attrs, flags=re.I) or not body.strip():
            continue
        path = Path(tmp) / f"inline-{index}.js"
        path.write_text(body, encoding="utf-8")
        result = subprocess.run(
            ["node", "--check", str(path)],
            text=True, capture_output=True
        )
        if result.returncode:
            raise SystemExit(
                f"JavaScript syntax error in inline script {index}:\n"
                + result.stderr.strip()
            )
        checked += 1

print(f"PASS: required UI elements present; {checked} inline JavaScript blocks passed Node syntax checks.")
