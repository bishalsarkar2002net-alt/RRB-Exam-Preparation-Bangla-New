from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

css_id = "rrb-admin-switch-refresh-sync-css"
if f'id="{css_id}"' not in s:
    css = """
<style id="rrb-admin-switch-refresh-sync-css">
/* Restoring the saved switch state on page load/refresh must snap to position,
   while a real user tap keeps the normal animated transition. */
#rrbAdminThemeSwitch.rrb-switch-state-sync .rrb-switch-knob {
  transition: none !important;
}
</style>
"""
    if s.count("</head>") != 1:
        raise SystemExit("Expected exactly one </head> while adding switch sync CSS")
    s = s.replace("</head>", css + "\\n</head>", 1)

old = "nativeTheme(t||'blue');if(b)b.setAttribute('aria-checked',t?'true':'false');syncSubAdminButton();"
new = """nativeTheme(t||'blue');
  if(b){
   if(!animate)b.classList.add('rrb-switch-state-sync');
   b.setAttribute('aria-checked',t?'true':'false');
   if(!animate)requestAnimationFrame(()=>requestAnimationFrame(()=>b.classList.remove('rrb-switch-state-sync')));
  }
  syncSubAdminButton();"""
if s.count(old) != 1:
    raise SystemExit(f"Expected exactly one Admin Switch state-sync sequence, found {s.count(old)}")
s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("Fixed Admin Switch refresh: restore saved ON/OFF position without replaying the knob transition; user-triggered animation remains enabled.")

# Rebuild trigger: ensure the latest workflow invokes this refresh-state correction.
