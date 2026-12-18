from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")

# The animated-theme patch now owns the session lifecycle. It starts OFF on
# every fresh login and preserves manual ON/OFF state during same-session tab
# refreshes. Do not rewrite that logic or reintroduce persistent storage here.
required = [
    "sessionReady=false,activeSessionEmail=''",
    "const newSession=!sessionReady",
    "setTheme('',false)",
]
missing = [token for token in required if token not in h]
if missing:
    raise SystemExit("Session-only Admin Mode lifecycle is incomplete: " + ", ".join(missing))
if "savedTheme()" in h or "localStorage.setItem(key(role.email),t)" in h:
    raise SystemExit("Persistent Admin Mode storage must not be present")

p.write_text(h, encoding="utf-8")
print("Admin Mode defaults OFF on new login and remains fully active through same-session partial role refreshes.")
