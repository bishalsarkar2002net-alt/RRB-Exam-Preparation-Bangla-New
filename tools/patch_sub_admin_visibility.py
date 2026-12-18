from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-sub-admin-visibility-fix"'
if marker in s:
    raise SystemExit("Sub Admin visibility fix already applied")

style = """
<style id="rrb-sub-admin-visibility-fix">
/* Keep the original compact Human/Sub Admin shortcut anchored below Admin Switch. */
#rrbMainAdminSubButton {
  /* Keep visibility controlled by syncSubAdminButton() and verified Admin role. */
  position: absolute !important;
  right: 0 !important;
  top: calc(50% + 8mm + 17px) !important;
  z-index: 21 !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 3px !important;
  min-height: 18px !important;
  padding: 1px 5px !important;
  border: 1px solid #ffffffa8 !important;
  border-radius: 9px !important;
  background: #173b2b !important;
  color: #ffffff !important;
  font-size: 9px !important;
  font-weight: 700 !important;
  line-height: 1 !important;
  white-space: nowrap !important;
  cursor: pointer !important;
  filter: none !important;
  -webkit-filter: none !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  text-shadow: none !important;
  box-shadow: 0 1px 5px #0015 !important;
  pointer-events: auto !important;
}
#rrbMainAdminSubButton span {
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
print("Restored the compact Sub Admin shortcut to its original absolute position directly below Admin Switch.")
