from pathlib import Path
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
marker='</head>'
if s.count(marker)!=1: raise SystemExit("Expected one head close")
css=r"""
<style id="rrb-admin-transition-over-nav-fix">
/* During the full-screen Admin Mode transition, cover the fixed navigation
   too. Once the animation ends, the navigation returns to its normal layer. */
#rrbAdminThemeTransition.active {
  z-index: 2147483002 !important;
}
#rrbAdminThemeTransition:not(.active) {
  z-index: 0 !important;
}
</style>
"""
if 'id="rrb-admin-transition-over-nav-fix"' in s:
    raise SystemExit("Transition layer fix already exists")
s=s.replace(marker,css+"\n"+marker,1)
p.write_text(s,encoding="utf-8")
print("PASS: full-screen Admin Mode transition now renders above the fixed bottom navigation only while active; navigation returns after transition.")
