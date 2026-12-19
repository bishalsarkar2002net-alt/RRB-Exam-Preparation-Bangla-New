from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

style = r"""
<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  display: inline-block !important;
  color: inherit !important;
  -webkit-text-fill-color: transparent !important;
  /* Keep the original text colour, but add a cool-white highlight band.
     A pure-white band on white header text is invisible; the pale-cyan edge
     makes the white sweep perceptible without changing the text layout. */
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 39%,
    rgba(205,242,255,.98) 46%,
    #ffffff 50%,
    rgba(205,242,255,.98) 54%,
    currentColor 61%, currentColor 100%) !important;
  background-repeat: no-repeat !important;
  background-size: 260% 100% !important;
  background-position: 100% 50% !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  will-change: background-position;
  animation: rrbHomeHeaderLightSweep 2.4s linear 1 both !important;
}
@keyframes rrbHomeHeaderLightSweep {
  from { background-position: 100% 50%; }
  to   { background-position: 0% 50%; }
}
</style>
"""

script = r"""
<script id="rrb-home-header-light-sweep">
(function () {
  'use strict';
  if (window.__rrbHeaderSweepController) {
    try { window.__rrbHeaderSweepController.stop(); } catch (e) {}
  }
  var steps = [
    { key: 'greeting', wait: 350 },
    { key: 'brand', wait: 350 },
    { key: 'title', wait: 350 },
    { key: 'subtitle', wait: 15000 }
  ];
  var stepIndex = 0, timer = null, activeTarget = null;
  var generation = 0, retryCount = 0, restartTimer = null;
  var sweepDuration = 2450;

  function homeElement() { return document.getElementById('home'); }
  function isElementVisible(el) {
    if (!el || !el.isConnected) return false;
    for (var node = el; node && node.nodeType === 1; node = node.parentElement) {
      var cs = window.getComputedStyle ? window.getComputedStyle(node) : null;
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse')) return false;
      if (node.hidden) return false;
    }
    return !!(el.getClientRects && el.getClientRects().length);
  }
  function isHomeVisible() { return isElementVisible(homeElement()); }
  function normalized(value) {
    return String(value || '').replace(/\s+/g, ' ').replace(/\u00a0/g, ' ').trim();
  }
  function findTarget(key) {
    var greeting, label;
    if (key === 'greeting') {
      greeting = document.getElementById('rrbStudentGreeting');
      if (!greeting || !isElementVisible(greeting)) return null;
      label = document.getElementById('rrbStudentGreetingText');
      return label && label.parentNode === greeting ? label : greeting;
    }
    if (key === 'brand') return document.querySelector('#home .top .brand, .top .brand');
    if (key === 'title') return document.querySelector('#home .top h1, .top h1');
    if (key === 'subtitle') return document.querySelector('#home .top p, .top p');
    return null;
  }
  function clearActive() {
    if (activeTarget) activeTarget.classList.remove('rrb-home-header-light-sweep');
    activeTarget = null;
  }
  function clearTimer() {
    if (timer !== null) { clearTimeout(timer); timer = null; }
  }
  function stop() {
    generation++;
    clearTimer();
    clearActive();
    retryCount = 0;
    if (restartTimer !== null) { clearTimeout(restartTimer); restartTimer = null; }
  }
  function runStep(token) {
    if (token !== generation) return;
    if (!isHomeVisible()) { stop(); return; }
    clearActive();
    var step = steps[stepIndex];
    var target = findTarget(step.key);
    if (!target || !normalized(target.textContent)) {
      retryCount++;
      if (retryCount <= 20) {
        timer = setTimeout(function () { runStep(token); }, 250);
      } else {
        retryCount = 0;
        stepIndex = (stepIndex + 1) % steps.length;
        timer = setTimeout(function () { runStep(token); }, 250);
      }
      return;
    }
    retryCount = 0;
    activeTarget = target;
    target.classList.remove('rrb-home-header-light-sweep');
    var begin = function () {
      if (token !== generation || !isHomeVisible() || activeTarget !== target) return;
      target.classList.add('rrb-home-header-light-sweep');
      timer = setTimeout(function () {
        if (token !== generation) return;
        clearActive();
        stepIndex = (stepIndex + 1) % steps.length;
        timer = setTimeout(function () { runStep(token); }, step.wait);
      }, sweepDuration);
    };
    if (window.requestAnimationFrame) window.requestAnimationFrame(begin);
    else setTimeout(begin, 16);
  }
  function startCycle() {
    stop();
    if (!isHomeVisible()) return;
    stepIndex = 0;
    var token = generation;
    timer = setTimeout(function () { runStep(token); }, 180);
  }
  function scheduleRestart() {
    if (restartTimer !== null) clearTimeout(restartTimer);
    restartTimer = setTimeout(function () {
      restartTimer = null;
      if (isHomeVisible()) startCycle();
      else stop();
    }, 120);
  }

  window.__rrbHeaderSweepController = { start: startCycle, stop: stop };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', scheduleRestart, { once: true });
  } else {
    scheduleRestart();
  }
  window.addEventListener('pageshow', scheduleRestart);
  window.addEventListener('focus', scheduleRestart);
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') scheduleRestart();
    else stop();
  });
  ['goHome', 'showHome', 'showPage', 'navigateToHome'].forEach(function (name) {
    var fn = window[name];
    if (typeof fn !== 'function' || fn.__rrbSweepWrapped) return;
    var wrapped = function () {
      var result = fn.apply(this, arguments);
      scheduleRestart();
      return result;
    };
    wrapped.__rrbSweepWrapped = true;
    window[name] = wrapped;
  });
  document.addEventListener('rrb:home-shown', scheduleRestart);
})();
</script>
"""

if "</head>" not in s or "</body>" not in s:
    raise SystemExit("Required HTML closing tag missing; refusing unsafe insertion")

# Remove any previous copy of this feature, then install exactly one clean copy.
import re
s = re.sub(r'<style id="rrb-home-header-light-sweep-css">.*?</style>', '', s, flags=re.S)
s = re.sub(r'<script id="rrb-home-header-light-sweep">.*?</script>', '', s, flags=re.S)
s = s.replace("</head>", style + "\n</head>", 1)
s = s.replace("</body>", script + "\n</body>", 1)

for marker in (
    'id="rrbStudentGreeting"',
    '<header class="top">',
    '<div class="brand">RRB EXAM PREPARATION BANGLA</div>',
    '<h1>Start Your Preparation</h1>',
    '<p>Railway Exam Preparation • Chapter-wise Mock Tests</p>',
):
    if marker not in s:
        raise SystemExit("Header shimmer target missing from HTML: " + marker)

p.write_text(s, encoding="utf-8")
print("Installed Home header sweep: greeting, brand, title, subtitle; 15-second pause before repeating.")
