from pathlib import Path
import os
import re

p = Path("app/build.gradle")
s = p.read_text(encoding="utf-8")
version_code = 1714
version_name = "1.0.714"

s, n1 = re.subn(r"versionCode\s+\d+", f"versionCode {version_code}", s, count=1)
if n1 != 1:
    raise SystemExit("Could not find a single versionCode in app/build.gradle")
s, n2 = re.subn(r"versionName\s+['\"][^'\"]+['\"]", f"versionName '{version_name}'", s, count=1)
if n2 != 1:
    raise SystemExit("Could not find a single versionName in app/build.gradle")
p.write_text(s, encoding="utf-8")
print(f"Package version set to versionCode={version_code}, versionName={version_name}.")
