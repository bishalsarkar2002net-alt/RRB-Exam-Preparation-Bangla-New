from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

style_id = 'id="rrb-home-header-light-sweep-css"'
script_id = 'id="rrb-home-header-light-sweep"'
if style_id in s or script_id in s:
    raise SystemExit("Home header sequential light-sweep already applied")

style = r"""
<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 38%,
    rgba(255,255,255,.10) 43%,
    rgba(255,255,255,.72) 49%,
    rgba(255,255,255,.10) 54%,
    currentColor 61%, currentColor 100%) !important;
  background-size: 260% 100% !important;
  background-position: 100% 50% !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  animation: rrbHomeHeaderLightSweep 4.8s ease-in-out 1 both !important;
}
@keyframes rrbHomeHeaderLightSweep {
  0% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
@media (prefers-reduced-motion: reduce) {
  .rrb-home-header-light-sweep {
    animation: none !important;
    background-image: none !important;
    -webkit-text-fill-color: currentColor !important;
  }
}
</style>
"""

script = r"""
<script id="rrb-home-header-light-sweep">
(function () {
  'use strict';
  var phrases = [
    { id: 'greeting', waitAfter: 15000 },
    { text: 'RRB EXAM PREPARATION BANGLA', waitAfter: 0 },
    { text: 'Start Your Preparation', waitAfter: 0 },
    { text: 'Railway Exam Preparation • Chapter-wise Mock Tests', waitAfter: 15000 }
  ];
  var index = 0, running = false, sweepMs = 4900, attempts = 0;
  function norm(value) { return String(value || '').replace(/\\s+/g, ' ').trim().toLowerCase(); }
  function findPhrase(item) {
    var nodes, i, el, wanted;
    if (item.id === 'greeting') {
      var direct = document.getElementById('rrbStudentGreetingText') ||
                   document.getElementById('rrbStudentGreeting');
      if (direct && norm(direct.textContent).indexOf('hello!') === 0) return direct;
      // The greeting can be rendered with a different wrapper/ID on some sessions.
      nodes = document.querySelectorAll('h1,h2,h3,h4,h5,p,span,div,strong,b');
      for (i = 0; i < nodes.length; i++) {
        el = nodes[i];
        if (norm(el.textContent).indexOf('hello!') !== 0) continue;
        var childMatch = false;
        for (var k = 0; k < el.children.length; k++) {
          if (norm(el.children[k].textContent).indexOf('hello!') === 0) { childMatch = true; break; }
        }
        if (!childMatch) return el;
      }
      return null;
    }
    wanted = norm(item.text);
    nodes = document.querySelectorAll('h1,h2,h3,h4,h5,p,span,div,strong,b');
    for (i = 0; i < nodes.length; i++) {
      el = nodes[i];
      if (el.children.length > 2) continue;
      if (norm(el.textContent) === wanted) return el;
    }
    return null;
  }
  function clearSweep() {
    var active = document.querySelectorAll('.rrb-home-header-light-sweep');
    for (var i = 0; i < active.length; i++) active[i].classList.remove('rrb-home-header-light-sweep');
  }
  function runNext() {
    if (running) return;
    running = true;
    var item = phrases[index];
    clearSweep();
    var target = findPhrase(item);
    if (!target) {
      running = false;
      attempts++;
      if (attempts < 45) setTimeout(runNext, 900);
      else { index = (index + 1) % phrases.length; attempts = 0; setTimeout(runNext, 1200); }
      return;
    }
    attempts = 0;
    void target.offsetWidth;
    target.classList.add('rrb-home-header-light-sweep');
    setTimeout(function () {
      target.classList.remove('rrb-home-header-light-sweep');
      index = (index + 1) % phrases.length;
      running = false;
      setTimeout(runNext, item.waitAfter || 350);
    }, sweepMs);
  }
  function start() { if (!running) runNext(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
  // Keep the cycle alive when login/profile loading rebuilds header nodes.
  try {
    new MutationObserver(function () {
      if (!running) setTimeout(start, 100);
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  } catch (e) {}
  window.addEventListener('pageshow', function () { if (!running) start(); });
})();
</script>
"""

if "</head>" not in s:
    raise SystemExit("HTML head closing tag not found; refusing unsafe insertion")
s = s.replace("</head>", style + "\n</head>", 1)
if "</body>" not in s:
    raise SystemExit("HTML body closing tag not found; refusing unsafe insertion")
s = s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Applied sequential one-at-a-time header shimmer with 15-second pauses after greeting and subtitle.")
