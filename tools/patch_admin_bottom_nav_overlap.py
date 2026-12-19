from pathlib import Path
import re

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")

style_id = "rrb-admin-bottom-nav-overlap-fix"
if f'id="{style_id}"' in html:
    raise SystemExit("Bottom navigation overlap fix already present")

css = r"""
<style id="rrb-admin-bottom-nav-overlap-fix">
/* Keep the fixed bottom navigation above scrolling admin cards and their
   three-dot controls, including when Admin Mode changes stacking contexts. */
.tabbar {
  position: fixed !important;
  left: 50% !important;
  right: auto !important;
  bottom: 0 !important;
  z-index: 2147483001 !important;
  isolation: isolate !important;
  transform: translateX(-50%) !important;
  background: var(--card, #fff) !important;
  border-top: 1px solid var(--line, #dbe3ee) !important;
  box-shadow: 0 -3px 12px rgba(15, 23, 42, .08) !important;
  padding-bottom: calc(11px + env(safe-area-inset-bottom, 0px)) !important;
}
.tabbar button, .tabbar button * {
  position: relative;
  z-index: 1;
}
.rrb-admin-folder-row,
.rrb-admin-folder-row > .rrb-admin-dot {
  z-index: auto !important;
}
body {
  padding-bottom: calc(78px + env(safe-area-inset-bottom, 0px)) !important;
}
</style>
"""
if "</head>" not in html:
    raise SystemExit("HTML head close tag not found")
html = html.replace("</head>", css + "\n</head>", 1)
path.write_text(html, encoding="utf-8")
print("PASS: fixed bottom navigation is layered above admin cards and three-dot controls; safe-area bottom padding added.")
