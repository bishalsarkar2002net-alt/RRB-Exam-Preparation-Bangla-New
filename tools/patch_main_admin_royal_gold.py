from pathlib import Path

hp = Path("app/src/main/assets/index.html")
h = hp.read_text(encoding="utf-8")

old_rules = """html[data-rrb-admin-theme="main"]{--blue:#c99a18;--blue2:#fff3c4}
html[data-rrb-admin-theme="main"] .top,html[data-rrb-admin-theme="main"] #rrbStudentGreeting{background:linear-gradient(120deg,#9b7110,#e4bd45 52%,#b88712)!important;color:#fff!important}
html[data-rrb-admin-theme="main"] .primary,html[data-rrb-admin-theme="main"] .progress>div,html[data-rrb-admin-theme="main"] .tabbar b{background:#c99a18!important;color:#fff!important}
html[data-rrb-admin-theme="main"] .test b,html[data-rrb-admin-theme="main"] .score,html[data-rrb-admin-theme="main"] .back,html[data-rrb-admin-theme="main"] .secondary{color:#a87908!important}
html[data-rrb-admin-theme="main"] .chip{background:#fff3c4!important;color:#a87908!important}
html[data-rrb-admin-theme="main"] .option.selected{border-color:#c99a18!important;background:#fff9e7!important}
html[data-rrb-admin-theme="main"] .option input{accent-color:#c99a18!important}"""
new_rules = """html[data-rrb-admin-theme="main"]{--blue:#9a7119;--blue2:#35270d}
html[data-rrb-admin-theme="main"] .top,html[data-rrb-admin-theme="main"] #rrbStudentGreeting{background:linear-gradient(118deg,#17130a 0%,#3b2b0b 34%,#98701a 72%,#2a1e08 100%)!important;color:#fff4d5!important;box-shadow:inset 0 -1px 0 #d8b65b80,0 4px 16px #1a1208a8}
html[data-rrb-admin-theme="main"] .primary,html[data-rrb-admin-theme="main"] .progress>div,html[data-rrb-admin-theme="main"] .tabbar b{background:linear-gradient(135deg,#3c2b0b,#98701a 58%,#5b410e)!important;color:#fff1c5!important;border-color:#c8a34b!important;box-shadow:0 2px 8px #3a290d40}
html[data-rrb-admin-theme="main"] .test b,html[data-rrb-admin-theme="main"] .score,html[data-rrb-admin-theme="main"] .back,html[data-rrb-admin-theme="main"] .secondary{color:#9a7119!important}
html[data-rrb-admin-theme="main"] .chip{background:linear-gradient(135deg,#30230b,#5a4211)!important;color:#f5dfa0!important;border:1px solid #a98432!important}
html[data-rrb-admin-theme="main"] .option.selected{border-color:#9a7119!important;background:#f5ecd5!important;box-shadow:inset 0 0 0 1px #c5a14b55}
html[data-rrb-admin-theme="main"] .option input{accent-color:#9a7119!important}
html[data-rrb-admin-theme="main"] #rrbAdminThemeSwitch{background:linear-gradient(135deg,#211807,#806017 58%,#3a2909)!important;border-color:#d7b75d!important;box-shadow:0 0 9px #d1a83c66,inset 0 1px 3px #f6dc8a55!important}
html[data-rrb-admin-theme="main"] #rrbAdminThemeSwitch .rrb-switch-knob{background:linear-gradient(145deg,#fff1b9,#c49a39)!important;box-shadow:0 1px 6px #000b,0 0 5px #f5d77a!important}
html[data-rrb-admin-theme="main"] #rrbMainAdminSubButton{background:linear-gradient(135deg,#211807,#6d5014)!important;border-color:#c5a14b!important;color:#ffedbd!important}"""
if h.count(old_rules) != 1:
    raise SystemExit(f"Expected one Main Admin theme block, found {h.count(old_rules)}")
h = h.replace(old_rules, new_rules, 1)

old_overlay = '#rrbAdminThemeTransition.main{color:#ffd75a;background:radial-gradient(circle,#3d2b08,#130f08 48%,#050505)}'
new_overlay = '#rrbAdminThemeTransition.main{color:#f0c75e;background:radial-gradient(circle,#5a4212 0%,#211908 38%,#090806 72%,#030303 100%)}'
if h.count(old_overlay) != 1:
    raise SystemExit("Expected one Main Admin transition overlay rule")
h = h.replace(old_overlay, new_overlay, 1)
hp.write_text(h, encoding="utf-8")

mp = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j = mp.read_text(encoding="utf-8")
old_status = 'Color.parseColor("main".equalsIgnoreCase(theme) ? "#c99a18"'
new_status = 'Color.parseColor("main".equalsIgnoreCase(theme) ? "#241a08"'
if j.count(old_status) != 1:
    raise SystemExit("Expected one Main Admin status-bar color")
j = j.replace(old_status, new_status, 1)
mp.write_text(j, encoding="utf-8")
print("Applied royal dark-gold Main Admin palette; Sub Admin and Student themes unchanged.")
