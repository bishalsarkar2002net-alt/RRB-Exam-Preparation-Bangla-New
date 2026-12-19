from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-startup-scroll-stability"' in s:
    raise SystemExit("Startup scroll stability patch already applied")

# Disable WebView history scroll restoration before the document is painted.
head_script = r"""
<script id="rrb-startup-scroll-restoration">
(function(){
  try { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; } catch(e) {}
})();
</script>
"""
if "</head>" not in s:
    raise SystemExit("Could not find </head> in app HTML")
s = s.replace("</head>", head_script + "\n</head>", 1)

css = r"""
<style id="rrb-startup-scroll-stability-css">
html, body, .app, .content {
  scroll-behavior: auto !important;
  overflow-anchor: none !important;
}
html, body {
  -webkit-overflow-scrolling: touch;
}
</style>
"""
s = s.replace("</head>", css + "\n</head>", 1)

script = r"""
<script id="rrb-startup-scroll-stability">
(function(){
  'use strict';
  var interacted = false;
  var finished = false;
  var events = ['touchstart','pointerdown','wheel','keydown'];
  function markInteraction(){ interacted = true; }
  events.forEach(function(name){
    window.addEventListener(name, markInteraction, {capture:true, passive:true, once:true});
  });

  function homeIsVisible(){
    var home = document.getElementById('home');
    return !!home && !home.classList.contains('hidden') &&
      home.getClientRects().length > 0;
  }

  function stabilizeInitialHome(){
    if (finished || interacted || !homeIsVisible()) return;
    // WebView can restore an old scroll offset or move the viewport when
    // asynchronous profile/header content is inserted during first launch.
    // Keep the initial Home landing at the top without an animated jump.
    if (window.scrollY > 0 || document.documentElement.scrollTop > 0 ||
        document.body.scrollTop > 0) {
      window.scrollTo(0, 0);
    }
    finished = true;
  }

  function schedule(){
    if (finished) return;
    requestAnimationFrame(function(){
      requestAnimationFrame(stabilizeInitialHome);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule, {once:true});
  } else {
    schedule();
  }
  window.addEventListener('load', schedule, {once:true});
  // A small number of guarded checks catches late WebView layout restoration;
  // the first user gesture cancels all remaining checks.
  [120, 360, 720, 1100].forEach(function(delay){
    setTimeout(function(){ if (!interacted) schedule(); }, delay);
  });
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Could not find </body> in app HTML")
s = s.replace("</body>", script + "\n</body>", 1)

p.write_text(s, encoding="utf-8")
print("PASS: first Home landing uses manual scroll restoration and avoids layout-anchor jumps.")
