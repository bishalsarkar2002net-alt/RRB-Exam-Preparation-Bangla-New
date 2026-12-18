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
        getWindow().setStatusBarColor(Color.parseColor(dark ? "#101827" : "#1457c5"));
        getWindow().setNavigationBarColor(Color.parseColor(dark ? "#101827" : "#ffffff"));
        int flags = dark ? 0 : View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        getWindow().getDecorView().setSystemUiVisibility(flags);
    }

    private class SystemBarsBridge {
        @android.webkit.JavascriptInterface
        public void setTheme(String theme) {
            runOnUiThread(() -> applySystemBarTheme("dark".equalsIgnoreCase(theme)));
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
  margin: 8px 0 12px !important;
  box-sizing: border-box !important;
  display: block !important;
  background: transparent !important;
  background-color: transparent !important;
  border: 0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  outline: 0 !important;
  padding: 0 !important;
  min-height: 0 !important;
  height: auto !important;
}
#rrbStudentGreeting::before,
#rrbStudentGreeting::after {
  content: none !important;
  display: none !important;
}
</style>
"""
if 'id="rrb-android-system-bars-css"' not in s:
    s = s.replace("</head>", css + "\n</head>", 1)

script = r"""
<script id="rrb-android-system-bars-sync">
(function () {
  function syncSystemBars() {
    var theme = document.documentElement.getAttribute('data-rrb-theme') || 'light';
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
})();
</script>
"""
if 'id="rrb-android-system-bars-sync"' not in s:
    s = s.replace("</body>", script + "\n</body>", 1)

html.write_text(s, encoding="utf-8")

# Move the greeting out of its white strip and into the blue home hero.
# The source HTML renders this greeting dynamically after student login, so
# locate it by its visible text rather than relying on a brittle source ID.
greeting_fix = r"""
<style id="rrb-greeting-blue-header-css">
.rrb-greeting-on-blue {
  color: #ffffff !important;
  background: transparent !important;
  background-color: transparent !important;
  border: 0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  outline: 0 !important;
  padding: 4px 8px 10px !important;
  margin: 0 auto 8px !important;
  width: 100% !important;
  box-sizing: border-box !important;
  text-align: center !important;
  position: relative !important;
  z-index: 2 !important;
  display: block !important;
  font-weight: 700 !important;
}
.rrb-greeting-on-blue * {
  color: #ffffff !important;
  background: transparent !important;
  background-color: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
}
</style>
<script id="rrb-greeting-blue-header-fix">
(function () {
  function colorIsBlue(el) {
    var cs = getComputedStyle(el);
    var bg = cs.backgroundColor || '';
    var m = bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
    if (m) {
      var r=+m[1], g=+m[2], b=+m[3];
      if (b > 90 && b > r * 1.18 && b > g * 1.04) return true;
    }
    var image = cs.backgroundImage || '';
    return /gradient/i.test(image) && /#0?[0-9a-f]{2,6}/i.test(image);
  }
  function fixGreeting() {
    var all = Array.prototype.slice.call(document.querySelectorAll('body *'));
    var candidates = all.filter(function(el) {
      if (!el.children.length && !el.textContent.trim()) return false;
      var t = (el.innerText || el.textContent || '').replace(/\s+/g,' ').trim();
      return /^Hello!\s*/i.test(t) && t.length < 100;
    }).sort(function(a,b) {
      return (a.innerText || a.textContent || '').length -
             (b.innerText || b.textContent || '').length;
    });
    if (!candidates.length) return;
    var greeting = candidates[0];
    var blue = null, node = greeting;
    while (node && node !== document.body) {
      if (node !== greeting && colorIsBlue(node)) { blue = node; break; }
      node = node.parentElement;
    }
    if (!blue) {
      blue = all.filter(function(el) {
        var rect=el.getBoundingClientRect();
        return rect.height >= 100 && rect.top < 320 && colorIsBlue(el);
      }).sort(function(a,b) {
        return a.getBoundingClientRect().height - b.getBoundingClientRect().height;
      })[0] || null;
    }
    if (blue && !blue.contains(greeting)) {
      blue.insertBefore(greeting, blue.firstChild);
    }
    greeting.classList.add('rrb-greeting-on-blue');
    greeting.style.setProperty('color','#ffffff','important');
    greeting.style.setProperty('background','transparent','important');
    greeting.style.setProperty('border','0','important');
    greeting.style.setProperty('box-shadow','none','important');
    var p = greeting.parentElement;
    if (p && p !== blue && p.children.length === 1 &&
        !(p.innerText || '').trim() && p.parentElement) p.remove();
  }
  function start() {
    fixGreeting();
    try {
      new MutationObserver(fixGreeting).observe(document.body, {
        childList:true, subtree:true, characterData:true
      });
    } catch(e) {}
  }
  if (document.readyState === 'loading')
    document.addEventListener('DOMContentLoaded', start);
  else start();
  setTimeout(fixGreeting, 500);
  setTimeout(fixGreeting, 1500);
})();
</script>
"""
if 'id="rrb-greeting-blue-header-fix"' not in s:
    s = s.replace("</body>", greeting_fix + "\\n</body>", 1)
    html.write_text(s, encoding="utf-8")

print("Greeting moved into the blue header with white text; white greeting strip removed.")
