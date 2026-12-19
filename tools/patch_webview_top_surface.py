from pathlib import Path
import re

JAVA = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
HTML = Path("app/src/main/assets/index.html")
if not JAVA.exists() or not HTML.exists():
    raise SystemExit("Android WebView source is missing")

java = JAVA.read_text(encoding="utf-8")
# Give the native window and WebView the same opaque blue surface before the
# WebView is attached, so any top inset/first-frame gap cannot reveal black.
anchor = "setContentView(webView);"
if anchor not in java:
    raise SystemExit("Could not locate WebView content attachment")
if "RRB_WEBVIEW_TOP_SURFACE_FIX" not in java:
    setup = """
        // RRB_WEBVIEW_TOP_SURFACE_FIX
        getWindow().getDecorView().setBackgroundColor(android.graphics.Color.parseColor("#1457c5"));
        webView.setBackgroundColor(android.graphics.Color.parseColor("#1457c5"));
        webView.setLayerType(android.view.View.LAYER_TYPE_HARDWARE, null);
"""
    java = java.replace(anchor, setup + "\n        " + anchor, 1)
JAVA.write_text(java, encoding="utf-8")

html = HTML.read_text(encoding="utf-8")
css = r"""
<style id="rrb-webview-top-surface-fix">
html, body {
  margin-top: 0 !important;
  padding-top: 0 !important;
  background-color: #1457c5 !important;
}
html:not([data-rrb-admin-theme]),
html:not([data-rrb-admin-theme]) body {
  background-color: #1457c5 !important;
}
html:not([data-rrb-admin-theme]) .top,
html:not([data-rrb-admin-theme]) #rrbStudentGreeting {
  background-color: #1457c5 !important;
  background-image: none !important;
}
</style>
"""
html = re.sub(r'<style id="rrb-webview-top-surface-fix">.*?</style>', '', html, flags=re.S)
if "</head>" not in html:
    raise SystemExit("HTML head close tag missing")
html = html.replace("</head>", css + "\n</head>", 1)
HTML.write_text(html, encoding="utf-8")
print("PASS: native window, WebView surface, and student top inset share the opaque blue surface.")
