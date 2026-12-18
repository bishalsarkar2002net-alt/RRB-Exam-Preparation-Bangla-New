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
new_rules = """html[data-rrb-admin-theme="main"]{--blue:#246b45;--blue2:#10291d}
html[data-rrb-admin-theme="main"] .top,html[data-rrb-admin-theme="main"] #rrbStudentGreeting{background:linear-gradient(118deg,#07140e 0%,#103b29 34%,#246b45 72%,#06110b 100%)!important;color:#e4f5e9!important;box-shadow:inset 0 -1px 0 #d8b65b80,0 4px 16px #1a1208a8}
html[data-rrb-admin-theme="main"] .primary,html[data-rrb-admin-theme="main"] .progress>div,html[data-rrb-admin-theme="main"] .tabbar b{background:linear-gradient(135deg,#10291d,#246b45 58%,#123b29)!important;color:#e9f8ed!important;border-color:#69b889!important;box-shadow:0 2px 8px #3a290d40}
html[data-rrb-admin-theme="main"] .test b,html[data-rrb-admin-theme="main"] .score,html[data-rrb-admin-theme="main"] .back,html[data-rrb-admin-theme="main"] .secondary{color:#246b45!important}
html[data-rrb-admin-theme="main"] .chip{background:linear-gradient(135deg,#10291d,#174a32)!important;color:#c8ead5!important;border:1px solid #a98432!important}
html[data-rrb-admin-theme="main"] .option.selected{border-color:#9a7119!important;background:#e8f5ec!important;box-shadow:inset 0 0 0 1px #6cab8655}
html[data-rrb-admin-theme="main"] .option input{accent-color:#9a7119!important}
html[data-rrb-admin-theme="main"] #rrbAdminThemeSwitch{background:linear-gradient(135deg,#081a12,#1e6843 58%,#0b2418)!important;border-color:#75c99a!important;box-shadow:0 0 9px #3ca86b66,inset 0 1px 3px #f6dc8a55!important}
html[data-rrb-admin-theme="main"] #rrbAdminThemeSwitch .rrb-switch-knob{background:linear-gradient(145deg,#d9f7e4,#4f9d70)!important;box-shadow:0 1px 6px #000b,0 0 5px #91e0b0!important}
html[data-rrb-admin-theme="main"] #rrbMainAdminSubButton{background:linear-gradient(135deg,#0a2117,#1b5b3b)!important;border-color:#65b487!important;color:#e0f4e7!important}"""
if h.count(old_rules) != 1:
    raise SystemExit(f"Expected one Main Admin theme block, found {h.count(old_rules)}")
h = h.replace(old_rules, new_rules, 1)

old_overlay = '#rrbAdminThemeTransition.main{color:#ffd75a;background:radial-gradient(circle,#3d2b08,#130f08 48%,#050505)}'
new_overlay = '#rrbAdminThemeTransition.main{color:#75d69a;background:radial-gradient(circle,#1d7048 0%,#0b2a1c 38%,#06140d 72%,#020805 100%)}'
if h.count(old_overlay) != 1:
    raise SystemExit("Expected one Main Admin transition overlay rule")
h = h.replace(old_overlay, new_overlay, 1)
hp.write_text(h, encoding="utf-8")

mp = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
j = mp.read_text(encoding="utf-8")
old_status = 'Color.parseColor("main".equalsIgnoreCase(theme) ? "#c99a18"'
new_status = 'Color.parseColor("main".equalsIgnoreCase(theme) ? "#081b12"'
if j.count(old_status) != 1:
    raise SystemExit("Expected one Main Admin status-bar color")
j = j.replace(old_status, new_status, 1)
mp.write_text(j, encoding="utf-8")
print("Applied royal dark-gold Main Admin palette; Sub Admin and Student themes unchanged.")
