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
