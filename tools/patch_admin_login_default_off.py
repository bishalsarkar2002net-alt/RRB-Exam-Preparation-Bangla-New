from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")

# Admin Mode starts OFF on the first role hydration after login. During the
# same authenticated session, partial role refreshes (e.g. when switching
# tabs) must not discard the verified role or the manually enabled mode.
old_decl = "let role={owner:false,admin:false,email:''},busy=false;"
new_decl = "let role={owner:false,admin:false,email:''},busy=false,hydratedIdentity='';"
if h.count(old_decl) != 1:
    raise SystemExit(f"Expected one Admin theme role declaration, found {h.count(old_decl)}")
h = h.replace(old_decl, new_decl, 1)

old_apply = "function apply(v){\n  role=v||{owner:false,admin:false,email:''};ensure();"
new_apply = """function apply(v){
  const previousTheme=theme();
  const incoming=v||{owner:false,admin:false,email:''};
  const sameSessionRole=!!role.admin&&!!incoming.admin&&role.owner===!!incoming.owner
    &&(!String(incoming.email||'').trim()||!String(role.email||'').trim()
       ||String(incoming.email).trim().toLowerCase()===String(role.email).trim().toLowerCase());
  // Some tab-triggered refreshes return a partial role without email/verified.
  // Merge only same-role refreshes; a different account or role starts clean.
  role=sameSessionRole?Object.assign({},role,incoming):incoming;
  if(sameSessionRole&&!String(role.email||'').trim())role.email=String(incoming.email||'').trim()||'';
  ensure();"""
if h.count(old_apply) != 1:
    raise SystemExit(f"Expected one Admin role apply() function, found {h.count(old_apply)}")
h = h.replace(old_apply, new_apply, 1)

old = "const saved=savedTheme();\n  setTheme(saved,false);"
new = """const identity=String(role.email||'').trim().toLowerCase()+'|'+(role.owner?'main':'sub');
  const keep=!!String(role.email||'').trim()&&hydratedIdentity===identity
    &&((previousTheme==='main'&&role.owner)||(previousTheme==='sub'&&!role.owner));
  hydratedIdentity=identity;
  setTheme(keep?previousTheme:'',false);"""
if h.count(old) != 1:
    raise SystemExit(f"Expected one saved Admin theme restore block, found {h.count(old)}")
h = h.replace(old, new, 1)

h, n = re.subn(r"\n function savedTheme\(\)\{.*?\n \}", "", h, count=1, flags=re.S)
if n != 1:
    raise SystemExit(f"Expected one savedTheme() helper, removed {n}")

p.write_text(h, encoding="utf-8")
print("Admin Mode defaults OFF on new login and remains fully active through same-session partial role refreshes.")
