from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-sub-admin-visibility-fix"'
if marker in s:
    raise SystemExit("Sub Admin visibility fix already applied")

style = """
<style id="rrb-sub-admin-visibility-fix">
/* Improve legibility and hit-target without overriding auth-controlled display state. */
#rrbMainAdminSubButton {
  filter: none !important;
  opacity: 1 !important;
  visibility: visible;
  pointer-events: auto !important;
  -webkit-filter: none !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  color: #f7f9fc !important;
  text-shadow: none !important;
  position: relative;
  z-index: 5;
  min-height: 42px;
  cursor: pointer;
}
#rrbMainAdminSubButton * {
  filter: none !important;
  opacity: 1 !important;
  -webkit-filter: none !important;
  color: inherit;
}
</style>
"""

if "</head>" not in s:
    raise SystemExit("HTML head closing tag not found; refusing unsafe insertion")
s = s.replace("</head>", style + "\n</head>", 1)
p.write_text(s, encoding="utf-8")
print("Improved Sub Admin button visibility and tap target without overriding its display/auth state.")
