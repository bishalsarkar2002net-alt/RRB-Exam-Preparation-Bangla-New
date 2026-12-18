from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-sub-admin-visibility-fix"'
if marker in s:
    raise SystemExit("Sub Admin visibility fix already applied")

css = r"""
<style id="rrb-sub-admin-visibility-fix">
#rrbStudentGreeting { overflow: visible !important; }
#rrbMainAdminSubButton {
  display: flex !important;
  position: absolute !important;
  right: 0 !important;
  top: calc(50% + 8mm + 18px) !important;
  z-index: 2147483001 !important;
  opacity: 1 !important;
  visibility: visible !important;
  filter: none !important;
  -webkit-filter: none !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  transform: none !important;
  color: #fff !important;
  background: #173b2b !important;
  border: 1px solid #a9d8bd !important;
  text-shadow: none !important;
  box-shadow: 0 2px 8px #0006 !important;
  white-space: nowrap !important;
  pointer-events: auto !important;
}
#rrbMainAdminSubButton span { color: #fff !important; opacity: 1 !important; filter: none !important; }
html[data-rrb-admin-theme="main"] #rrbMainAdminSubButton,
html[data-rrb-admin-theme="sub"] #rrbMainAdminSubButton {
  display: flex !important;
}
</style>
"""
if s.count("</head>") != 1:
    raise SystemExit("Expected exactly one </head> while fixing Sub Admin visibility")
s = s.replace("</head>", css + "\\n</head>", 1)
p.write_text(s, encoding="utf-8")
print("Made Sub Admin control fully visible, crisp, and tappable below the Admin Switch.")
