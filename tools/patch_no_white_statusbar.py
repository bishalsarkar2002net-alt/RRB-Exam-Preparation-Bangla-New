from pathlib import Path

main = Path("app/src/main/java/com/rrbexam/bangla/MainActivity.java")
java = main.read_text(encoding="utf-8")

# Android 10+ may apply contrast scrims; disable them so the status bar keeps
# the exact account-theme colour instead of appearing white/grey.
anchor = 'getWindow().setStatusBarColor(Color.parseColor("#1457c5"));'
if anchor in java and "setStatusBarContrastEnforced(false)" not in java:
    java = java.replace(anchor, anchor + '''
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
        getWindow().getDecorView().setSystemUiVisibility(0);''', 1)

# Keep the native status bar opaque and edge-to-edge fitting disabled where supported.
if "setDecorFitsSystemWindows(true)" not in java:
    marker = "setContentView(webView);"
    if marker in java:
        java = java.replace(marker, marker + '''
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(true);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().setStatusBarColor(Color.parseColor("#1457c5"));
        getWindow().getDecorView().setSystemUiVisibility(0);''', 1)

# Admin mode's status bar colour must remain opaque too.
admin_anchor = 'getWindow().setStatusBarColor(status);'
if admin_anchor in java and "setStatusBarContrastEnforced(false);" not in java[java.find(admin_anchor):java.find(admin_anchor)+400]:
    java = java.replace(admin_anchor, admin_anchor + '''
                if (Build.VERSION.SDK_INT >= 29) getWindow().setStatusBarContrastEnforced(false);
                getWindow().getDecorView().setSystemUiVisibility(0);''', 1)

main.write_text(java, encoding="utf-8")

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")
css = r"""
<style id="rrb-no-white-top-header-fix">
html,body{margin:0!important;padding-top:0!important}
html{background:#1457c5!important}
body{background:#1457c5!important}
.app{margin-top:0!important}
#rrbStudentGreeting{margin-top:0!important;border-top:0!important}
html[data-rrb-admin-theme="main"]{background:#c99a18!important}
html[data-rrb-admin-theme="main"] body{background:#c99a18!important}
html[data-rrb-admin-theme="sub"]{background:#241116!important}
html[data-rrb-admin-theme="sub"] body{background:#241116!important}
html[data-rrb-theme="dark"]:not([data-rrb-admin-theme]){background:#1457c5!important}
</style>
"""
if 'id="rrb-no-white-top-header-fix"' not in s:
    s = s.replace("</head>", css + "\n</head>", 1)
html.write_text(s, encoding="utf-8")
print("Enforced opaque blue/gold/dark-red Android status bar and removed white top gap.")
