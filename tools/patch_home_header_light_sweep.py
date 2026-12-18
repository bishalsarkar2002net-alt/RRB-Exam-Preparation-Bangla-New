from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-home-header-light-sweep"'
if marker in s:
    raise SystemExit("Home header light-sweep already applied")

style = r"""
<style id="rrb-home-header-light-sweep-css">
.rrb-home-header-light-sweep {
  background-image: linear-gradient(105deg,
    currentColor 0%, currentColor 38%,
    rgba(255,255,255,.10) 43%,
    rgba(255,255,255,.58) 49%,
    rgba(255,255,255,.10) 54%,
    currentColor 61%, currentColor 100%);
  background-size: 260% 100%;
  background-position: 100% 50%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: rrbHomeHeaderLightSweep 4.8s ease-in-out infinite;
  animation-delay: 0s;
  animation-play-state: running;
}
@keyframes rrbHomeHeaderLightSweep {
  0%, 12% { background-position: 100% 50%; }
  68%, 100% { background-position: 0% 50%; }
}
@media (prefers-reduced-motion: reduce) {
  .rrb-home-header-light-sweep {
    animation: none !important;
    background-image: none !important;
    -webkit-text-fill-color: currentColor;
  }
}
</style>
"""

script = r"""
<script id="rrb-home-header-light-sweep">
(function () {
  'use strict';
  var labels = [
    'RRB EXAM PREPARATION BANGLA',
    'Start Your Preparation',
    'Railway Exam Preparation • Chapter-wise Mock Tests'
  ];
  function normalized(el) {
    return String(el && el.textContent || '').replace(/\s+/g, ' ').trim().toLowerCase();
  }
  function apply() {
    // Animate only the dedicated greeting text, never its header/control wrapper.
    var greetingText = document.getElementById('rrbStudentGreetingText');
    if (greetingText) greetingText.classList.add('rrb-home-header-light-sweep');

    labels.forEach(function (label) {
      var wanted = label.toLowerCase();
      var nodes = document.querySelectorAll('h1,h2,h3,h4,p,span,div');
      for (var i = 0; i < nodes.length; i++) {
        var el = nodes[i];
        if (el.children.length > 2) continue;
        if (normalized(el) === wanted) {
          el.classList.add('rrb-home-header-light-sweep');
          break;
        }
      }
    });
  }
  apply();
  if (window.MutationObserver && document.documentElement) {
    var queued = false;
    var observer = new MutationObserver(function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () {
        queued = false;
        apply();
      });
    });
    observer.observe(document.documentElement, { childList: true, subtree: true, characterData: true });
  }
  document.addEventListener('DOMContentLoaded', apply);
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
print("Applied the white left-to-right shimmer only to greeting/title text, not the header container or controls.")
