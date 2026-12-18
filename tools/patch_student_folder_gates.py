from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

targets = {
    "openSubject": r"function\\s+openSubject\\s*\\(\\s*s\\s*\\)\\s*\\{",
    "openFullMockFolder": r"function\\s+openFullMockFolder\\s*\\(\\s*\\)\\s*\\{",
    "selectChapter": r"function\\s+selectChapter\\s*\\(\\s*c\\s*\\)\\s*\\{",
    "startPracticeMode": r"function\\s+startPracticeMode\\s*\\(\\s*\\)\\s*\\{",
}
guard = "\\n if(typeof window.requireStudentAccount==='function'&&!window.requireStudentAccount())return;"
for name, pattern in targets.items():
    match = re.search(pattern, s)
    if not match:
        raise SystemExit("Could not find " + name + " for student-access gating")
    following = s[match.end():match.end()+180]
    if "window.requireStudentAccount" not in following:
        s = s[:match.end()] + guard + s[match.end():]

# Ensure all requested entry points are gated before exposing folder/question content.
for name, pattern in targets.items():
    match = re.search(pattern, s)
    if not match or "window.requireStudentAccount" not in s[match.end():match.end()+180]:
        raise SystemExit("Student access gate missing from " + name)

p.write_text(s, encoding="utf-8")
print("PASS: Subject folder, Full Mock folder, Chapter folder, and Chapter Practice Mode require a signed-in student account.")
