from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Apply the saved theme before the browser's first paint. The DOMContentLoaded
# handler below remains responsible for the toggle button and normal updates.
bootstrap = r"""
<script id="rrb-theme-prepaint-bootstrap">
(function(){
  try {
    var saved = localStorage.getItem('rrb_app_theme') === 'dark' ? 'dark' : 'light';
    var root = document.documentElement;
    root.setAttribute('data-rrb-theme', saved);
    root.style.colorScheme = saved;
  } catch (e) {
    document.documentElement.setAttribute('data-rrb-theme', 'light');
    document.documentElement.style.colorScheme = 'light';
  }
})();
</script>
"""
if 'id="rrb-theme-prepaint-bootstrap"' not in s:
    if "<head>" not in s:
        raise SystemExit("Could not find <head> in app HTML")
    s = s.replace("<head>", "<head>\n" + bootstrap, 1)

style = r"""
<style id="rrb-theme-style">
:root{color-scheme:light}
html[data-rrb-theme="dark"]{color-scheme:dark}
html[data-rrb-theme="dark"] body{
 background:#101827!important;color:#e5edf8!important
}
html[data-rrb-theme="dark"] body *{
 border-color:#34445c
}
html[data-rrb-theme="dark"] body main,
html[data-rrb-theme="dark"] body section,
html[data-rrb-theme="dark"] .card,
html[data-rrb-theme="dark"] .panel,
html[data-rrb-theme="dark"] .notice,
html[data-rrb-theme="dark"] .qbox,
html[data-rrb-theme="dark"] .subject,
html[data-rrb-theme="dark"] .test,
html[data-rrb-theme="dark"] .option,
html[data-rrb-theme="dark"] .modal,
html[data-rrb-theme="dark"] .result-card,
html[data-rrb-theme="dark"] .stat,
html[data-rrb-theme="dark"] .box{
 background-color:#1b293b!important;color:#e5edf8!important;
 box-shadow:0 5px 18px rgba(0,0,0,.22)!important
}
html[data-rrb-theme="dark"] h1,
html[data-rrb-theme="dark"] h2,
html[data-rrb-theme="dark"] h3,
html[data-rrb-theme="dark"] h4,
html[data-rrb-theme="dark"] p,
html[data-rrb-theme="dark"] label,
html[data-rrb-theme="dark"] small,
html[data-rrb-theme="dark"] span,
html[data-rrb-theme="dark"] b,
html[data-rrb-theme="dark"] strong,
html[data-rrb-theme="dark"] li{
 color:#e5edf8
}
html[data-rrb-theme="dark"] input,
html[data-rrb-theme="dark"] textarea,
html[data-rrb-theme="dark"] select{
 background:#111d2d!important;color:#f3f7fc!important;border:1px solid #52647e!important
}
html[data-rrb-theme="dark"] button:not(.primary):not(.theme-toggle){
 background-color:#263750!important;color:#edf4ff!important;border-color:#52647e!important
}
html[data-rrb-theme="dark"] .tabbar,
html[data-rrb-theme="dark"] nav{
 background:#172438!important;color:#edf4ff!important;border-color:#34445c!important
}
html[data-rrb-theme="dark"] .chip,
html[data-rrb-theme="dark"] .small{
 color:#c4d2e5!important
}
html[data-rrb-theme="dark"] .primary{
 background:#2563eb!important;color:#fff!important;border-color:#2563eb!important
}
html[data-rrb-theme="dark"] .hidden{display:none!important}
#rrbThemeToggle{
 position:fixed;right:14px;bottom:86px;z-index:99990;
 border:1px solid #64748b;border-radius:999px;padding:10px 14px;
 background:#172438;color:#fff;font-size:13px;font-weight:700;
 box-shadow:0 4px 16px rgba(0,0,0,.25);cursor:pointer
}
html[data-rrb-theme="light"] #rrbThemeToggle{
 background:#fff;color:#172438;border-color:#cbd5e1
}
</style>
"""
if 'id="rrb-theme-style"' not in s:
    if "</head>" not in s:
        raise SystemExit("Could not find </head> in app HTML")
    s = s.replace("</head>", style + "\n</head>", 1)

script = r"""
<script id="rrb-theme-script">
(function(){
  var KEY='rrb_app_theme';
  function getTheme(){
    try{return localStorage.getItem(KEY)==='dark'?'dark':'light';}
    catch(e){return 'light';}
  }
  function applyTheme(theme){
    theme=theme==='dark'?'dark':'light';
    document.documentElement.setAttribute('data-rrb-theme',theme);
    document.documentElement.style.colorScheme=theme;
    var button=document.getElementById('rrbThemeToggle');
    if(button){
      button.textContent=theme==='dark'?'☀️ Light Mode':'🌙 Dark Mode';
      button.setAttribute('aria-label',theme==='dark'?'Switch to light theme':'Switch to dark theme');
    }
    try{localStorage.setItem(KEY,theme);}catch(e){}
  }
  function toggleTheme(){
    applyTheme(getTheme()==='dark'?'light':'dark');
  }
  window.rrbSetTheme=applyTheme;
  window.rrbToggleTheme=toggleTheme;
  document.addEventListener('DOMContentLoaded',function(){
    if(!document.getElementById('rrbThemeToggle')){
      var button=document.createElement('button');
      button.id='rrbThemeToggle';
      button.type='button';
      button.className='theme-toggle';
      button.onclick=toggleTheme;
      button.textContent='🌙 Dark Mode';
      button.title='Change app appearance';
      document.body.appendChild(button);
    }
    applyTheme(getTheme());
  });
})();
</script>
"""
if 'id="rrb-theme-script"' not in s:
    if "</body>" not in s:
        raise SystemExit("Could not find </body> in app HTML")
    s = s.replace("</body>", script + "\n</body>", 1)

p.write_text(s, encoding="utf-8")
print("Dark/Light theme toggle added with persistent preference.")
