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
        getWindow().getDecorView().setSystemUiVisibility(0);
        applySystemBarTheme(false);
"""
    java = java.replace(marker, marker + setup, 1)

if "class SystemBarsBridge" not in java:
    bridge = """
    private void applySystemBarTheme(boolean dark) {
        // Keep the Android status bar identical to the blue Home greeting/header
        // in both app themes. Only the navigation bar follows the dark palette.
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN
                | WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        getWindow().setStatusBarColor(Color.parseColor("#1457c5"));
        getWindow().setNavigationBarColor(Color.parseColor(dark ? "#101827" : "#ffffff"));
        // White status icons on blue; navigation icons adapt to the nav-bar color.
        int flags = dark ? 0 : View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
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
                // Re-apply after WebView/theme transitions that may briefly reset
                // Android's native status-bar surface.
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

main.write_text(java, encoding="utf-8")

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

css = r"""
<style id="rrb-android-system-bars-css">
/* The greeting must remain in normal document flow, never cover Android's system bars. */
#rrbStudentGreeting {
  position: relative !important;
  inset: auto !important;
  top: auto !important;
  z-index: 1 !important;
  width: 100%;
  max-width: 100%;
  /* Greeting sits directly above the hero header; no white margins/gaps. */
  margin: 0 !important;
  box-sizing: border-box !important;
  display: block !important;
  width: 100% !important;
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
  /* Keep greeting below the Android status icons and above the app title. */
  padding: calc(12px + 10mm) 0 14px !important;
  min-height: 0 !important;
  height: auto !important;
}
#rrbStudentGreeting::before,
#rrbStudentGreeting::after {
  content: none !important;
  display: none !important;
}
/* Keep the hero header the exact same blue as the greeting and Android status bar. */
.top {
  background: #1457c5 !important;
  background-image: none !important;
  border-radius: 0 0 25px 25px !important;
}
</style>
"""
if 'id="rrb-android-system-bars-css"' not in s:
    s = s.replace("</head>", css + "\n</head>", 1)

script = r"""
<script id="rrb-android-system-bars-sync">
(function () {
  function syncSystemBars() {
    var root = document.documentElement;
    var theme = root.getAttribute('data-rrb-theme') || 'light';
    // Admin colour themes own their system-bar palette; ordinary Light/Dark
    // mode always keeps the status bar the same blue as the Home header.
    if (root.hasAttribute('data-rrb-admin-theme')) return;
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', '#1457c5');
    function apply() {
      try {
        if (window.RRBSystemBars && typeof window.RRBSystemBars.setTheme === 'function') {
          window.RRBSystemBars.setTheme(theme);
        }
      } catch (e) {}
    }
    apply();
    if (window.requestAnimationFrame) window.requestAnimationFrame(apply);
    setTimeout(apply, 180);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', syncSystemBars);
  } else {
    syncSystemBars();
  }
  try {
    new MutationObserver(syncSystemBars).observe(document.documentElement, {
      attributes: true, attributeFilter: ['data-rrb-theme', 'data-rrb-admin-theme']
    });
  } catch (e) {}
  window.addEventListener('pageshow', syncSystemBars);
})();
</script>
"""
if 'id="rrb-android-system-bars-sync"' not in s:
    s = s.replace("</body>", script + "\n</body>", 1)

html.write_text(s, encoding="utf-8")
