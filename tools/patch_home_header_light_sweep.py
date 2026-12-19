from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Replace this feature as a unit so stale/broken copies cannot survive a rebuild.
s = re.sub(r'<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  display: inline-block !important;
  color: inherit !important;
  -webkit-text-fill-color: transparent !important;
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 38%,
    rgba(255,255,255,.12) 44%,
    rgba(255,255,255,1) 50%,
    rgba(255,255,255,.12) 56%,
    currentColor 62%, currentColor 100%) !important;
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
</style>', '', s, flags=re.S)
s = re.sub(r'<script id="rrb-home-header-light-sweep">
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

    // Restart on the next paint instead of forcing a synchronous layout reflow.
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

  // Restart when the app returns Home, without a document-wide MutationObserver.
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
</script>', '', s, flags=re.S)

style = r"""
<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  display: inline-block !important;
  color: inherit !important;
  -webkit-text-fill-color: transparent !important;
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 38%,
    rgba(255,255,255,.16) 45%,
    rgba(255,255,255,1) 50%,
    rgba(255,255,255,.16) 55%,
    currentColor 62%, currentColor 100%) !important;
  background-repeat: no-repeat !important;
  background-size: 200% 100% !important;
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
  var stepIndex = 0, timer = null, activeTarget = null;
  var generation = 0, retryCount = 0, restartTimer = null;
  var sweepDuration = 2900, lastHomeNode = null;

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
  }
  function runStep(token) {
    if (token !== generation) return;
    if (!isHomeVisible()) { stop(); return; }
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
    timer = setTimeout(function () { runStep(token); }, 180);
  }
  function scheduleRestart() {
    if (restartTimer !== null) clearTimeout(restartTimer);
    restartTimer = setTimeout(function () {
      restartTimer = null;
      var current = homeElement();
      if (current !== lastHomeNode) lastHomeNode = current;
      if (isHomeVisible()) startCycle();
      else stop();
    }, 120);
  }

  window.__rrbHeaderSweepController = { start: startCycle, stop: stop };
  lastHomeNode = homeElement();

  // Run after the WebView has finished parsing and after the Home screen is shown.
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

  // Hook common app navigation functions; MutationObserver below is the fallback.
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

  // Observe Home and its ancestors only. Ignore mutations inside the animated text,
  // so adding/removing the shimmer class can never restart its own animation.
  if (window.MutationObserver && document.documentElement) {
    try {
      new MutationObserver(function (records) {
        var home = homeElement(), relevant = !home || home !== lastHomeNode;
        if (!relevant) {
          for (var i = 0; i < records.length; i++) {
            var target = records[i].target;
            if (target === home || (target.nodeType === 1 && target.contains && target.contains(home))) {
              relevant = true; break;
            }
            if (records[i].type === 'childList' && target.nodeType === 1 &&
                (target === document.body || (target.contains && target.contains(home)))) {
              relevant = true; break;
            }
          }
        }
        if (relevant) scheduleRestart();
      }).observe(document.documentElement, {
        subtree: true, childList: true, attributes: true,
        attributeFilter: ['class', 'style', 'hidden']
      });
    } catch (e) {}
  }

  // If the app exposes a Home navigation event, support it without requiring reload.
  document.addEventListener('rrb:home-shown', scheduleRestart);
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
