from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

css_id = "rrb-admin-switch-refresh-sync-css"
if f'id="{css_id}"' not in s:
    css = """
<style id="rrb-admin-switch-refresh-sync-css">
/* Restore saved state without replaying the knob transition on page load. */
#rrbAdminThemeSwitch.rrb-switch-state-sync .rrb-switch-knob {
  transition: none !important;
}
</style>
"""
    if s.count("</head>") != 1:
        raise SystemExit("Expected exactly one </head> while adding switch sync CSS")
    s = s.replace("</head>", css + "\\n</head>", 1)

old_key = "const root=document.documentElement, key=e=>'rrb_admin_theme_'+String(e||'').toLowerCase();"
new_key = """const root=document.documentElement, key=e=>'rrb_admin_theme_'+String(e||'').trim().toLowerCase();
 function savedTheme(){
  try{
   const account=role.email?localStorage.getItem(key(role.email))||'':'';
   const fallback=localStorage.getItem('rrb_admin_theme_last_'+(role.owner?'main':'sub'))||'';
   const value=account||fallback;
   if(value==='main'&&role.owner)return 'main';
   if(value==='sub'&&!role.owner)return 'sub';
  }catch(e){}
  return '';
 }"""
if s.count(old_key) != 1:
    raise SystemExit(f"Expected one admin theme storage key declaration, found {s.count(old_key)}")
s = s.replace(old_key, new_key, 1)

old_store = "try{if(role.email)localStorage.setItem(key(role.email),t);}catch(e){}"
new_store = """if(animate&&t){
   try{
    if(role.email)localStorage.setItem(key(role.email),t);
    localStorage.setItem('rrb_admin_theme_last_'+(role.owner?'main':'sub'),t);
   }catch(e){}
  }"""
if s.count(old_store) != 1:
    raise SystemExit(f"Expected one theme persistence write, found {s.count(old_store)}")
s = s.replace(old_store, new_store, 1)

old_restore = "let saved='';try{saved=localStorage.getItem(key(role.email))||'';}catch(e){}\n  setTheme(saved==='main'&&role.owner?'main':saved==='sub'&&!role.owner?'sub':'',false);"
new_restore = "const saved=savedTheme();\n  setTheme(saved,false);"
if s.count(old_restore) != 1:
    raise SystemExit(f"Expected one saved-theme restore sequence, found {s.count(old_restore)}")
s = s.replace(old_restore, new_restore, 1)

# Make the restored aria state deterministic and prevent any transition during hydration.
old_sync = """if(b){
   if(!animate)b.classList.add('rrb-switch-state-sync');
   b.setAttribute('aria-checked',t?'true':'false');
   if(!animate)requestAnimationFrame(()=>requestAnimationFrame(()=>b.classList.remove('rrb-switch-state-sync')));
  }"""
new_sync = """if(b){
   if(!animate)b.classList.add('rrb-switch-state-sync');
   b.setAttribute('aria-checked',t?'true':'false');
   if(!animate)requestAnimationFrame(()=>requestAnimationFrame(()=>b.classList.remove('rrb-switch-state-sync')));
  }"""
if s.count(old_sync) != 1:
    raise SystemExit("Expected exactly one switch aria-state synchronization block")

p.write_text(s, encoding="utf-8")
print("Fixed Admin Switch refresh persistence: restore the saved theme using normalized account email plus a role-scoped fallback; page hydration no longer overwrites saved state, and user taps retain animation.")
