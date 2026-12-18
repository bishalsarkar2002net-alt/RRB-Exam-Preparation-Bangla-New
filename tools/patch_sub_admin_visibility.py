from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-sub-admin-visibility-fix"'
if marker in s:
    raise SystemExit("Sub Admin visibility fix already applied")

# Keep the original Admin Switch/Sub Admin anchors and role-controlled display.
# Explicitly restore text rendering so no inherited text effect can blur the label.
style = """
<style id="rrb-sub-admin-visibility-fix">
#rrbMainAdminSubButton {
  -webkit-text-fill-color: #ffffff !important;
  color: #ffffff !important;
  filter: none !important;
  -webkit-filter: none !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  opacity: 1 !important;
}
#rrbMainAdminSubButton span {
  -webkit-text-fill-color: #ffffff !important;
  color: #ffffff !important;
  opacity: 1 !important;
  filter: none !important;
}
</style>
"""

if "</head>" not in s:
    raise SystemExit("HTML head closing tag not found; refusing unsafe insertion")
s = s.replace("</head>", style + "\n</head>", 1)
p.write_text(s, encoding="utf-8")
print("Preserved the original Sub Admin position and role-based visibility; restored crisp text rendering.")
