from pathlib import Path
import re

main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
java = main.read_text(encoding="utf-8")

for imp in ["import android.graphics.Color;","import android.view.View;","import android.view.WindowManager;","import android.os.Build;"]:
    if imp not in java:
        java = java.replace("import android.app.Activity;", "import android.app.Activity;\n"+imp, 1)

if "new SystemBarsBridge()" not in java:
    marker = 'webView.setWebViewClient(new WebViewClient());'
    if marker not in java:
        raise SystemExit("Could not locate WebView setup")
    java = java.replace(marker, marker + '\n        webView.addJavascriptInterface(new SystemBarsBridge(), "RRBSystemBars");', 1)

# Track the selected app theme natively and reassert the status-bar surface
# whenever Android resumes/focuses the Activity (theme transitions can reset it).
if "private boolean rrbDarkTheme = false;" not in java:
    java = java.replace("private WebView webView;", "private WebView webView;\n    private boolean rrbDarkTheme = false;\n    private String rrbAdminTheme = \"\";", 1)

if "setDecorFitsSystemWindows(true)" not in java:
    marker = "setContentView(webView);"
    setup = """
        // Keep Android's status/notification bar outside the WebView content area.
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN
                | WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        applySystemBarTheme(false);
"""
    java = java.replace(marker, marker + setup, 1)

if "private void applySystemBarTheme(boolean dark)" not in java:
    bridge = """
    private void applySystemBarTheme(boolean dark) {
        rrbDarkTheme = dark;
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN
                | WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        // Status bar must stay blue in both app themes; keep icons white.
        int statusColor = "main".equalsIgnoreCase(rrbAdminTheme)
                ? Color.parseColor("#081b12")
                : "sub".equalsIgnoreCase(rrbAdminTheme)
                    ? Color.parseColor("#241116")
                    : Color.parseColor("#1457c5");
        getWindow().setStatusBarColor(statusColor);
        getWindow().setNavigationBarColor(Color.parseColor(dark ? "#101827" : "#ffffff"));
        int flags = View.SYSTEM_UI_FLAG_LAYOUT_STABLE;
        if (!dark) flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        getWindow().getDecorView().setSystemUiVisibility(flags);
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
    }

    private class SystemBarsBridge {
        @android.webkit.JavascriptInterface
        public void setTheme(String theme) {
            final boolean dark = "dark".equalsIgnoreCase(theme);
            runOnUiThread(() -> {
                applySystemBarTheme(dark);
                getWindow().getDecorView().postDelayed(() -> applySystemBarTheme(dark), 120);
                getWindow().getDecorView().postDelayed(() -> applySystemBarTheme(dark), 420);
            });
        }
    }

"""
    marker = "    @Override\n    @SuppressWarnings(\"deprecation\")"
    if marker not in java:
        raise SystemExit("Could not locate MainActivity method boundary")
    java = java.replace(marker, bridge + marker, 1)

if "protected void onResume()" not in java:
    marker = "    @Override\n    @SuppressWarnings(\"deprecation\")"
    lifecycle = """
    @Override
    protected void onResume() {
        super.onResume();
        applySystemBarTheme(rrbDarkTheme);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) applySystemBarTheme(rrbDarkTheme);
    }

"""
    java = java.replace(marker, lifecycle + marker, 1)

main.write_text(java, encoding="utf-8")

# Keep the launch theme's native system bar blue even before WebView JavaScript starts.
styles = Path("app/src/main/res/values/styles.xml")
if styles.exists():
    st = styles.read_text(encoding="utf-8")
    status_item = '<item name="android:statusBarColor">#1457c5</item>'
    if "android:statusBarColor" in st:
        st = re.sub(r'<item name="android:statusBarColor">.*?</item>', status_item, st)
    else:
        st = st.replace("</style>", "        " + status_item + "\n    </style>", 1)
    if "android:windowLightStatusBar" not in st:
        st = st.replace("</style>", '        <item name="android:windowLightStatusBar">false</item>\n    </style>', 1)
    else:
        st = re.sub(r'<item name="android:windowLightStatusBar">.*?</item>',
                    '<item name="android:windowLightStatusBar">false</item>', st)
    styles.write_text(st, encoding="utf-8")

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

css = r"""
<style id="rrb-android-system-bars-css">
#rrbStudentGreeting {
  position: relative !important;
  inset: auto !important;
  top: auto !important;
  z-index: 1 !important;
  width: 100% !important;
  max-width: 100% !important;
  margin: 0 !important;
  box-sizing: border-box !important;
  display: block !important;
  text-align: center !important;
  font-size: 18px !important;
  font-weight: 700 !important;
  line-height: 1.35 !important;
  background: #1457c5 !important;
  background-color: #1457c5 !important;
  color: #ffffff !important;
  border: 0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  outline: 0 !important;
  padding: calc(12px + 10mm) 0 14px !important;
  min-height: 0 !important;
  height: auto !important;
}
#rrbStudentGreeting::before,
#rrbStudentGreeting::after {
  content: none !important;
  display: none !important;
}
.top {
  background: #1457c5 !important;
  background-image: none !important;
  border-radius: 0 0 25px 25px !important;
}
</style>
"""
s = re.sub(r'<style id="rrb-android-system-bars-css">.*?</style>', '', s, flags=re.S)
s = s.replace("</head>", css + "\n</head>", 1)

script = r"""
<script id="rrb-android-system-bars-sync">
(function () {
  function syncSystemBars() {
    var root = document.documentElement;
    var theme = root.getAttribute('data-rrb-theme') || 'light';
    if (root.hasAttribute('data-rrb-admin-theme')) return;
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', '#1457c5');
    try {
      if (window.RRBSystemBars && typeof window.RRBSystemBars.setTheme === 'function') {
        window.RRBSystemBars.setTheme(theme);
      }
    } catch (e) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', syncSystemBars);
  } else {
    syncSystemBars();
  }
  try {
    new MutationObserver(syncSystemBars).observe(document.documentElement, {
      attributes: true, attributeFilter: ['data-rrb-theme']
    });
  } catch (e) {}
  window.addEventListener('pageshow', syncSystemBars);
  window.addEventListener('focus', syncSystemBars);
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') syncSystemBars();
  });
})();
</script>
"""
s = re.sub(r'<script id="rrb-android-system-bars-sync">.*?</script>', '', s, flags=re.S)
s = s.replace("</body>", script + "\n</body>", 1)

html.write_text(s, encoding="utf-8")
print("Pinned native status bar to blue across app themes and Activity resume/focus; theme-aware navigation bar retained.")
