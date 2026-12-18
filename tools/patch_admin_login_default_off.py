from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")

# The admin theme switch must always start OFF when the authenticated role
# is hydrated after login/app startup. Admins can explicitly turn it ON.
old = "const saved=savedTheme();\n  setTheme(saved,false);"
new = "setTheme('',false);"
count = h.count(old)
if count != 1:
    raise SystemExit(f"Expected one saved admin-theme restore block, found {count}")
h = h.replace(old, new, 1)

# Remove the now-unused saved-theme reader so no automatic restoration path remains.
h, n = re.subn(
    r"\n function savedTheme\(\)\{.*?\n \}",
    "",
    h,
    count=1,
    flags=re.S
)
if n != 1:
    raise SystemExit(f"Expected one savedTheme() helper, removed {n}")

p.write_text(h, encoding="utf-8")
print("Admin Mode now defaults OFF after login/role hydration; manual switch activation remains available.")
