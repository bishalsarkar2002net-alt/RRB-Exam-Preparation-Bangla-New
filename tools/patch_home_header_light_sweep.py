from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

style = r"""
<style id="rrb-home-header-light-sweep-css">
/* The original header text stays untouched. A second text layer carries the
   moving reflective beam, so white-on-white text-fill cannot hide the effect. */
.rrb-home-header-light-sweep {
  position: relative !important;
  isolation: isolate !important;
}
.rrb-home-header-light-sweep[data-rrb-sweep-key="greeting"],
.rrb-home-header-light-sweep[data-rrb-sweep-key="brand"] {
  display: inline-block !important;
  width: max-content !important;
  max-width: 100% !important;
}
.rrb-home-header-light-sweep::after {
  content: attr(data-rrb-sweep-text);
  position: absolute;
  z-index: 2;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
  pointer-events: none;
  font: inherit;
  font-weight: inherit;
  letter-spacing: inherit;
  line-height: inherit;
  text-align: inherit;
  white-space: inherit;
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
  background-image: linear-gradient(105deg,
    transparent 0%, transparent 36%,
    rgba(55,164,255,0) 42%,
    rgba(91,197,255,.98) 47%,
    #ffffff 50%,
    rgba(91,197,255,.98) 53%,
    rgba(55,164,255,0) 59%,
    transparent 65%, transparent 100%);
  background-repeat: no-repeat;
  background-size: 260% 100%;
  background-position: 100% 50%;
  -webkit-background-clip: text;
  background-clip: text;
  animation: rrbHomeHeaderLightSweep 2.2s linear 1 both !important;
}
/* The brand is a short inline header line. Center its reflection layer in
   that exact line box to prevent the sweep from drifting above the lettering. */
.rrb-home-header-light-sweep[data-rrb-sweep-key="brand"]::after {
  display: flex !important;
  align-items: center !important;
  justify-content: flex-start !important;
  white-space: nowrap !important;
  top: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  left: 0 !important;
  height: 100% !important;
  line-height: normal !important;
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

  function homeElement() { return document.getElementById('home'); }
  function isElementVisible(el) {
    if (!el || !el.isConnected) return false;
    for (var node = el; node && node.nodeType === 1; node = node.parentElement) {
      var cs = window.getComputedStyle ? window.getComputedStyle(node) : null;
      if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse')) return false;
      if (node.hidden || (node.classList && node.classList.contains('hidden'))) return false;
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
    if (key === 'brand') return document.querySelector('.top .brand');
    if (key === 'title') return document.querySelector('.top h1');
    if (key === 'subtitle') return document.querySelector('.top p');
    return null;
  }
  function clearActive() {
    if (activeTarget) {
      activeTarget.classList.remove('rrb-home-header-light-sweep');
      activeTarget.removeAttribute('data-rrb-sweep-text');
      activeTarget.removeAttribute('data-rrb-sweep-key');
    }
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
      if (retryCount <= 24) {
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
    target.setAttribute('data-rrb-sweep-text', normalized(target.textContent));
    target.setAttribute('data-rrb-sweep-key', step.key);
    target.classList.remove('rrb-home-header-light-sweep');
    void target.offsetWidth;
    var begin = function () {
      if (token !== generation || !isHomeVisible() || activeTarget !== target) return;
      target.classList.add('rrb-home-header-light-sweep');
      timer = setTimeout(function () {
        if (token !== generation) return;
        clearActive();
        stepIndex = (stepIndex + 1) % steps.length;
        timer = setTimeout(function () { runStep(token); }, step.wait);
      }, 2250);
    };
    if (window.requestAnimationFrame) window.requestAnimationFrame(begin);
    else setTimeout(begin, 16);
  }
  function startCycle() {
    stop();
    if (!isHomeVisible()) return;
    stepIndex = 0;
    var token = generation;
    timer = setTimeout(function () { runStep(token); }, 220);
  }
  function scheduleRestart() {
    if (restartTimer !== null) clearTimeout(restartTimer);
    restartTimer = setTimeout(function () {
      restartTimer = null;
      if (isHomeVisible()) startCycle();
      else stop();
    }, 140);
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
  var home = homeElement();
  if (home && window.MutationObserver) {
    var homeObserver = new MutationObserver(function () {
      if (isHomeVisible()) scheduleRestart();
      else stop();
    });
    homeObserver.observe(home, { attributes: true, attributeFilter: ['class', 'style', 'hidden'] });
  }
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
