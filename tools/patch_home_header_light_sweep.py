from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

style = r"""
<style id="rrb-home-header-light-sweep-css">
/* The original header nodes are never styled or reflowed by the sweep.
   A separate fixed overlay paints only the moving reflective text. */
#rrb-home-header-sweep-overlay {
  position: fixed !important;
  z-index: 2147483000 !important;
  display: block !important;
  box-sizing: border-box !important;
  margin: 0 !important;
  border: 0 !important;
  pointer-events: none !important;
  overflow: visible !important;
  color: transparent !important;
  -webkit-text-fill-color: transparent !important;
  background-image: linear-gradient(105deg,
    transparent 0%, transparent 36%,
    rgba(55,164,255,0) 42%,
    rgba(91,197,255,.98) 47%,
    #ffffff 50%,
    rgba(91,197,255,.98) 53%,
    rgba(55,164,255,0) 59%,
    transparent 65%, transparent 100%) !important;
  background-repeat: no-repeat !important;
  background-size: 260% 100% !important;
  background-position: 100% 50% !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  animation: rrbHomeHeaderLightSweep 2.2s linear 1 both !important;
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
  var steps = [
    { key: 'greeting', wait: 350 },
    { key: 'brand', wait: 350 },
    { key: 'title', wait: 350 },
    { key: 'subtitle', wait: 15000 }
  ];
  var stepIndex = 0, timer = null, overlay = null, activeKey = null;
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
  function clearOverlay() {
    if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
    overlay = null;
    activeKey = null;
  }
  function clearTimer() {
    if (timer !== null) { clearTimeout(timer); timer = null; }
  }
  function stop() {
    generation++;
    clearTimer();
    clearOverlay();
    retryCount = 0;
    if (restartTimer !== null) { clearTimeout(restartTimer); restartTimer = null; }
  }
  function createOverlay(target) {
    var rect = target.getBoundingClientRect();
    var cs = window.getComputedStyle(target);
    var node = document.createElement('div');
    node.id = 'rrb-home-header-sweep-overlay';
    node.textContent = normalized(target.textContent);
    node.setAttribute('aria-hidden', 'true');
    var props = [
      'fontFamily','fontSize','fontStyle','fontWeight','fontVariant',
      'letterSpacing','lineHeight','textAlign','textTransform',
      'textIndent','wordSpacing','whiteSpace','direction'
    ];
    props.forEach(function (name) { node.style[name] = cs[name]; });
    node.style.left = rect.left + 'px';
    node.style.top = rect.top + 'px';
    node.style.width = rect.width + 'px';
    node.style.height = rect.height + 'px';
    node.style.padding = '0';
    node.style.textAlign = cs.textAlign;
    document.body.appendChild(node);
    return node;
  }
  function runStep(token) {
    if (token !== generation) return;
    if (!isHomeVisible()) { stop(); return; }
    clearOverlay();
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
    overlay = createOverlay(target);
    activeKey = step.key;
    timer = setTimeout(function () {
      if (token !== generation) return;
      clearOverlay();
      stepIndex = (stepIndex + 1) % steps.length;
      timer = setTimeout(function () { runStep(token); }, step.wait);
    }, 2250);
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
  window.addEventListener('resize', function () {
    if (overlay) {
      var target = activeKey ? findTarget(activeKey) : null;
      if (target) {
        var rect = target.getBoundingClientRect();
        overlay.style.left = rect.left + 'px';
        overlay.style.top = rect.top + 'px';
        overlay.style.width = rect.width + 'px';
        overlay.style.height = rect.height + 'px';
      }
    }
  });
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
print("Installed non-layout Home header sweep overlay: greeting, brand, title, subtitle; 15-second pause before repeating.")
