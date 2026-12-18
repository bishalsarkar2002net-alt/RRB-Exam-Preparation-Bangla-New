from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")

# The admin theme switch must always start OFF when the authenticated role
# is hydrated after login/app startup. Admins can explicitly turn it ON.
# Keep the required OFF-by-default behavior on first role hydration after
# login, but preserve a manually enabled mode during same-session tab changes.
old_decl = "let role={owner:false,admin:false,email:''},busy=false;"
new_decl = "let role={owner:false,admin:false,email:''},busy=false,hydratedIdentity='';"
if h.count(old_decl) != 1:
    raise SystemExit(f"Expected one Admin theme role declaration, found {h.count(old_decl)}")
h = h.replace(old_decl, new_decl, 1)

old_apply = "function apply(v){\n  role=v||{owner:false,admin:false,email:''};ensure();"
new_apply = "function apply(v){\n  const previousTheme=theme();\n  role=v||{owner:false,admin:false,email:''};ensure();"
if h.count(old_apply) != 1:
    raise SystemExit(f"Expected one Admin role apply() function, found {h.count(old_apply)}")
h = h.replace(old_apply, new_apply, 1)

old = "const saved=savedTheme();\n  setTheme(saved,false);"
new = """const identity=String(role.email||'').trim().toLowerCase()+'|'+(role.owner?'main':'sub');
  const keep=!!String(role.email||'').trim() && hydratedIdentity===identity
    && ((previousTheme==='main'&&role.owner)||(previousTheme==='sub'&&!role.owner));
  hydratedIdentity=identity;
  setTheme(keep?previousTheme:'',false);"""
count = h.count(old)
if count != 1:
    raise SystemExit(f"Expected one saved Admin theme restore block, found {count}")
h = h.replace(old, new, 1)

# Remove the saved-theme reader: a new login still starts OFF.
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
