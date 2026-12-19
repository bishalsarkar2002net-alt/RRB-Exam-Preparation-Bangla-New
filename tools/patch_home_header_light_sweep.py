from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Replace this feature as a unit so stale/broken copies cannot survive a rebuild.
s = re.sub(r'<style id="rrb-home-header-light-sweep-css">.*?</style>', '', s, flags=re.S)
s = re.sub(r'<script id="rrb-home-header-light-sweep">.*?</script>', '', s, flags=re.S)

style = r"""
<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  display: inline-block !important;
  color: inherit !important;
  -webkit-text-fill-color: transparent !important;
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 37%,
    rgba(255,255,255,.08) 43%,
    rgba(255,255,255,.98) 50%,
    rgba(255,255,255,.08) 57%,
    currentColor 63%, currentColor 100%) !important;
  background-repeat: no-repeat !important;
  background-size: 300% 100% !important;
  background-position: 100% 50% !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  animation: rrbHomeHeaderLightSweep 2.8s linear 1 both !important;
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
  var stepIndex = 0;
  var timer = null;
  var activeTarget = null;
  var generation = 0;
  var retryCount = 0;
  var sweepDuration = 2900;

  function homeElement() { return document.getElementById('home'); }
  function isHomeVisible() {
    var home = homeElement();
    if (!home || home.classList.contains('hidden')) return false;
    var style = window.getComputedStyle ? window.getComputedStyle(home) : null;
    return !style || (style.display !== 'none' && style.visibility !== 'hidden');
  }
  function normalized(value) {
    return String(value || '').replace(/\s+/g, ' ').replace(/\u00a0/g, ' ').trim().toLowerCase();
  }
  function findTarget(key) {
    var greeting, label, candidates, i;
    if (key === 'greeting') {
      greeting = document.getElementById('rrbStudentGreeting');
      if (!greeting || greeting.classList.contains('hidden')) return null;
      label = document.getElementById('rrbStudentGreetingText');
      return label && label.parentNode === greeting ? label : greeting;
    }
    if (key === 'brand') return document.querySelector('.top .brand');
    if (key === 'title') return document.querySelector('.top h1');
    if (key === 'subtitle') return document.querySelector('.top p');
    return null;
  }
  function clearActive() {
    if (activeTarget) activeTarget.classList.remove('rrb-home-header-light-sweep');
    activeTarget = null;
  }
  function clearTimer() {
    if (timer !== null) {
      clearTimeout(timer);
      timer = null;
    }
  }
  function stop() {
    generation++;
    clearTimer();
    clearActive();
    retryCount = 0;
  }
  function runStep(token) {
    if (token !== generation) return;
    if (!isHomeVisible()) {
      stop();
      return;
    }
    clearActive();
    var step = steps[stepIndex];
    var target = findTarget(step.key);
    if (!target || !normalized(target.textContent)) {
      retryCount++;
      if (retryCount <= 60) {
        timer = setTimeout(function () { runStep(token); }, 300);
      } else {
        retryCount = 0;
        stepIndex = (stepIndex + 1) % steps.length;
        timer = setTimeout(function () { runStep(token); }, 300);
      }
      return;
    }
    retryCount = 0;
    activeTarget = target;
    target.classList.remove('rrb-home-header-light-sweep');
    void target.offsetWidth;
    target.classList.add('rrb-home-header-light-sweep');
    timer = setTimeout(function () {
      if (token !== generation) return;
      clearActive();
      stepIndex = (stepIndex + 1) % steps.length;
      timer = setTimeout(function () { runStep(token); }, step.wait);
    }, sweepDuration);
  }
  function startCycle() {
    stop();
    if (!isHomeVisible()) return;
    stepIndex = 0;
    var token = generation;
    timer = setTimeout(function () { runStep(token); }, 250);
  }
  function onHomeVisibilityChange() {
    if (isHomeVisible()) startCycle();
    else stop();
  }

  window.__rrbHeaderSweepController = { start: startCycle, stop: stop };

  // Start from Greeting on every initial page load / WebView refresh.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', startCycle, { once: true });
  } else {
    startCycle();
  }
  window.addEventListener('pageshow', startCycle);

  // Explicitly restart when the app navigates back to Home without reloading.
  var originalGoHome = window.goHome;
  if (typeof originalGoHome === 'function' && !originalGoHome.__rrbSweepWrapped) {
    var wrappedGoHome = function () {
      var result = originalGoHome.apply(this, arguments);
      setTimeout(startCycle, 100);
      return result;
    };
    wrappedGoHome.__rrbSweepWrapped = true;
    window.goHome = wrappedGoHome;
  }

  // Watch only Home visibility; do not observe the whole DOM or our own shimmer changes.
  var home = homeElement();
  if (home && window.MutationObserver) {
    try {
      new MutationObserver(onHomeVisibilityChange).observe(home, {
        attributes: true,
        attributeFilter: ['class', 'style']
      });
    } catch (e) {}
  }
})();
</script>
"""

if "</head>" not in s:
    raise SystemExit("HTML head closing tag not found; refusing unsafe insertion")
if "</body>" not in s:
    raise SystemExit("HTML body closing tag not found; refusing unsafe insertion")

s = s.replace("</head>", style + chr(10) + "</head>", 1)
s = s.replace("</body>", script + chr(10) + "</body>", 1)

# Fail the build if the source markup needed by the animation has changed.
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
print("Installed reliable Home-entry header sweep: Greeting, brand, title, subtitle; 15-second pause before repeating.")
