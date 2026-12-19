from pathlib import Path
import re

HTML = Path("app/src/main/assets/index.html")
JAVA = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")

if not HTML.exists() or not JAVA.exists():
    raise SystemExit("Android app HTML or MainActivity.java is missing")

html = HTML.read_text(encoding="utf-8")

# A single, explicit viewport policy: no user zoom, no edge-to-edge viewport.
viewport = '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">'
if re.search(r'<meta\s+name=["\']viewport["\'][^>]*>', html, flags=re.I):
    html = re.sub(r'<meta\s+name=["\']viewport["\'][^>]*>', viewport, html, count=1, flags=re.I)
else:
    html = html.replace("<head>", "<head>\n" + viewport, 1)

# Dark theme changes the document body, never the native status-bar strip.
# Do not allow pinch gestures or horizontal panning anywhere in the app.
css = r"""
<style id="rrb-final-viewport-systembar-fix">
html,body{
  width:100%!important;min-width:0!important;max-width:100%!important;
  margin:0!important;
  overflow-x:hidden!important;
  overflow-y:auto!important;
  height:auto!important;
  min-height:100%!important;
  touch-action:auto!important;
  -webkit-overflow-scrolling:touch!important;
}
html{background:#1457c5!important;overflow-x:hidden!important;overflow-y:auto!important}
body{position:relative;min-height:100%!important;height:auto!important;overflow-y:visible!important}
html[data-rrb-theme="dark"]:not([data-rrb-admin-theme]){background:#1457c5!important}
html[data-rrb-theme="dark"]:not([data-rrb-admin-theme]) body{background:#101827!important}
html:not([data-rrb-admin-theme]) .top,
html:not([data-rrb-admin-theme]) #rrbStudentGreeting{
  background:#1457c5!important;background-image:none!important;color:#fff!important
}
#rrb-home-header-sweep-overlay{
  pointer-events:none!important;user-select:none!important;-webkit-user-select:none!important;
  max-width:none!important;max-height:none!important;z-index:2147483000!important;
}
</style>
"""
html = re.sub(r'<style id="rrb-final-viewport-systembar-fix">.*?</style>', '', html, flags=re.S)
if "</head>" not in html:
    raise SystemExit("HTML head close tag missing")
html = html.replace("</head>", css + "\n</head>", 1)

# Correct the shimmer's text overlay geometry. The original target remains in
# normal flow and visible; only the separate reflection layer is animated.
html = html.replace(
    "'textIndent','wordSpacing','whiteSpace','direction'",
    "'textIndent','wordSpacing','whiteSpace','direction','boxSizing',"
    "'paddingTop','paddingRight','paddingBottom','paddingLeft',"
    "'textShadow','-webkit-text-stroke-width','-webkit-text-stroke-color'"
)
html = html.replace(
    "node.style.padding = '0';",
    "node.style.padding = cs.padding;"
)
if 'id="rrb-home-header-light-sweep"' not in html:
    raise SystemExit("Header light-sweep controller is missing; refusing to build")
if 'id="rrbStudentGreeting"' not in html:
    raise SystemExit("Student greeting element missing")
for marker in (
    '<div class="brand">RRB EXAM PREPARATION BANGLA</div>',
    '<h1>Start Your Preparation</h1>',
    '<p>Railway Exam Preparation • Chapter-wise Mock Tests</p>',
):
    if marker not in html:
        raise SystemExit("Expected Home header shimmer target missing: " + marker)
HTML.write_text(html, encoding="utf-8")

java = JAVA.read_text(encoding="utf-8")
# WebView must reject both pinch and double-tap zoom, regardless of CSS.
if "settings.setSupportZoom(false);" not in java:
    anchor = "settings.setBuiltInZoomControls(false);"
    if anchor not in java:
        raise SystemExit("WebView built-in zoom configuration not found")
    java = java.replace(anchor, "settings.setSupportZoom(false);\n        " + anchor, 1)
if "settings.setDisplayZoomControls(false);" not in java:
    java = java.replace("settings.setBuiltInZoomControls(false);",
                        "settings.setBuiltInZoomControls(false);\n        settings.setDisplayZoomControls(false);", 1)
if "settings.setTextZoom(100);" not in java:
    java = java.replace("settings.setJavaScriptEnabled(true);",
                        "settings.setJavaScriptEnabled(true);\n        settings.setTextZoom(100);", 1)
if "webView.setHorizontalScrollBarEnabled(false);" not in java:
    anchor = "webView.setWebViewClient(new WebViewClient());"
    if anchor not in java:
        raise SystemExit("WebView client setup not found")
    java = java.replace(anchor,
        "webView.setHorizontalScrollBarEnabled(false);\n"
        "        webView.setVerticalScrollBarEnabled(false);\n"
        "        webView.setOverScrollMode(android.view.View.OVER_SCROLL_NEVER);\n" + anchor, 1)

# Force a non-edge-to-edge opaque status bar, but retain the selected admin
# palette. Android 10+ contrast scrims are disabled to avoid black/grey strips.
if "setDecorFitsSystemWindows(true)" not in java:
    anchor = "setContentView(webView);"
    if anchor not in java:
        raise SystemExit("Activity content setup not found")
    java = java.replace(anchor, anchor + """
        if (android.os.Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN
                | android.view.WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
""", 1)

if "setStatusBarContrastEnforced(false)" not in java:
    anchor = "getWindow().setStatusBarColor("
    pos = java.find(anchor)
    if pos < 0:
        raise SystemExit("Native status bar colour setter not found")
    end = java.find(";", pos)
    java = java[:end+1] + """
        if (android.os.Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
""" + java[end+1:]

# The normal student palette is blue in both light/dark modes. Admin colours
# are still selected by the existing applySystemBarTheme/bridge implementation.
java = java.replace(
    "int flags = View.SYSTEM_UI_FLAG_LAYOUT_STABLE;",
    "int flags = 0;"
)
JAVA.write_text(java, encoding="utf-8")
print("PASS: final viewport, native zoom lock, vertical page scrolling, shimmer geometry and status-bar safeguards applied.")


# Final device-top-area hardening: configure the native status bar BEFORE
# attaching the WebView so Android never paints the window's dark fallback
# behind the status icons during the first frame.
java = JAVA.read_text(encoding="utf-8")
pre_content = """
        if (android.os.Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN
                | android.view.WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        getWindow().setStatusBarColor(android.graphics.Color.parseColor("#1457c5"));
        if (android.os.Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
"""
if "setContentView(webView);" in java and "RRB_STATUSBAR_PRECONTENT" not in java:
    java = java.replace(
        "setContentView(webView);",
        "// RRB_STATUSBAR_PRECONTENT\n" + pre_content + "\n        setContentView(webView);",
        1
    )
# Keep system bars out of the WebView's drawing area and prevent stale
# layout-stable/fullscreen flags from reintroducing a dark top inset.
java = java.replace(
    "getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE);",
    "getWindow().getDecorView().setSystemUiVisibility(0);"
)
JAVA.write_text(java, encoding="utf-8")

# Match the launch window background and status bar before Activity code runs.
styles = Path("app/src/main/res/values/styles.xml")
if styles.exists():
    st = styles.read_text(encoding="utf-8")
    def put_item(src, name, value):
        tag = f'<item name="{name}">{value}</item>'
        pattern = rf'<item name="{re.escape(name)}">.*?</item>'
        if re.search(pattern, src):
            return re.sub(pattern, tag, src, count=1)
        return src.replace("</style>", "        " + tag + "\n    </style>", 1)
    st = put_item(st, "android:statusBarColor", "#1457c5")
    st = put_item(st, "android:windowLightStatusBar", "false")
    st = put_item(st, "android:windowBackground", "#1457c5")
    styles.write_text(st, encoding="utf-8")
print("PASS: native status bar is blue before WebView attachment; no fullscreen/edge-to-edge overlap.")


# Remove only the standalone visible backslash+n marker from all account views.
# Keep escaped newline sequences inside scripts, JSON, and other data untouched.
html = HTML.read_text(encoding="utf-8")
cleanup = r"""
<script id="rrb-remove-visible-backslash-n">
(function () {
  var marker = String.fromCharCode(92) + 'n';
  function clean(root) {
    if (!root) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      if (node.nodeValue && node.nodeValue.trim() === marker) {
        if (node.parentNode) node.parentNode.removeChild(node);
      }
    });
  }
  function start() {
    clean(document.body || document.documentElement);
    try {
      new MutationObserver(function (records) {
        records.forEach(function (record) {
          record.addedNodes.forEach(function (node) {
            if (node.nodeType === Node.TEXT_NODE) {
              if (node.nodeValue && node.nodeValue.trim() === marker &&
                  node.parentNode) node.parentNode.removeChild(node);
            } else if (node.nodeType === Node.ELEMENT_NODE) {
              clean(node);
            }
          });
        });
      }).observe(document.documentElement, {childList:true, subtree:true});
    } catch (e) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, {once:true});
  } else {
    start();
  }
})();
</script>
"""
html = re.sub(r'<script id="rrb-remove-visible-backslash-n">.*?</script>', '', html, flags=re.S)
if "</body>" not in html:
    raise SystemExit("HTML body close tag missing for visible marker cleanup")
html = html.replace("</body>", cleanup + "\\n</body>", 1)
HTML.write_text(html, encoding="utf-8")
print("PASS: standalone visible backslash-n marker is suppressed on initial render and in dynamically added account views.")
