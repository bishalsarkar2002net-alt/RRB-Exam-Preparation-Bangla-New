from pathlib import Path

HTML = Path("app/src/main/assets/index.html")
if not HTML.exists():
    raise SystemExit("App HTML is missing")

html = HTML.read_text(encoding="utf-8")
if 'id="rrb-global-dark-contrast"' in html:
    raise SystemExit("Global dark contrast patch already installed")

patch = r"""
<style id="rrb-global-dark-contrast">
html[data-rrb-theme="dark"] body {
  color-scheme: dark !important;
}
html[data-rrb-theme="dark"] input::placeholder,
html[data-rrb-theme="dark"] textarea::placeholder {
  color: #aebbd0 !important;
  opacity: 1 !important;
}
html[data-rrb-theme="dark"] input:disabled,
html[data-rrb-theme="dark"] textarea:disabled,
html[data-rrb-theme="dark"] select:disabled {
  color: #cbd5e1 !important;
  opacity: 1 !important;
}
html[data-rrb-theme="dark"] [data-rrb-contrast-fixed="1"]::placeholder {
  color: #aebbd0 !important;
}
html[data-rrb-theme="dark"] [data-rrb-contrast-fixed="1"] {
  text-shadow: none;
}
</style>
<script id="rrb-global-dark-contrast">
(function () {
  'use strict';
  var root = document.documentElement;
  var running = false;
  var scheduled = false;
  var observer = null;

  function rgb(value) {
    var m = String(value || '').match(/rgba?\(\s*([\d.]+)[, ]+\s*([\d.]+)[, ]+\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)/i);
    if (!m) return null;
    return {r:+m[1], g:+m[2], b:+m[3], a:m[4] === undefined ? 1 : +m[4]};
  }
  function luminance(c) {
    function channel(v) {
      v = v / 255;
      return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    }
    return 0.2126 * channel(c.r) + 0.7152 * channel(c.g) + 0.0722 * channel(c.b);
  }
  function effectiveBackground(el) {
    var node = el;
    while (node && node.nodeType === 1) {
      var c = rgb(getComputedStyle(node).backgroundColor);
      if (c && c.a >= 0.96) return c;
      node = node.parentElement;
    }
    return {r:16, g:24, b:39, a:1};
  }
  function setColor(el, color) {
    if (el.style.getPropertyValue('color') !== color ||
        el.style.getPropertyPriority('color') !== 'important') {
      el.style.setProperty('color', color, 'important');
    }
    el.setAttribute('data-rrb-contrast-fixed', '1');
  }
  function clearColor(el) {
    if (el.getAttribute('data-rrb-contrast-fixed') === '1') {
      el.style.removeProperty('color');
      el.removeAttribute('data-rrb-contrast-fixed');
    }
  }
  function paint() {
    scheduled = false;
    if (running || !document.body) return;
    running = true;
    var dark = root.getAttribute('data-rrb-theme') === 'dark';
    var nodes = document.body.querySelectorAll('*');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.tagName === 'SCRIPT' || el.tagName === 'STYLE' ||
          el.tagName === 'SVG' || el.tagName === 'PATH' ||
          el.tagName === 'IMG' || el.tagName === 'VIDEO' ||
          el.tagName === 'CANVAS') continue;
      if (!dark) {
        clearColor(el);
        continue;
      }
      var bg = effectiveBackground(el);
      var light = luminance(bg);
      // Select near-white text on dark surfaces and near-black text on
      // white/light surfaces. Mid-tone surfaces use the higher-contrast side.
      setColor(el, light > 0.48 ? '#111827' : '#f8fafc');
    }
    running = false;
  }
  function schedule() {
    if (scheduled) return;
    scheduled = true;
    Promise.resolve().then(paint);
  }
  function start() {
    schedule();
    if (observer) observer.disconnect();
    observer = new MutationObserver(function (records) {
      // Ignore our own contrast marker/style updates; respond to real UI changes.
      var relevant = records.some(function (r) {
        return !(r.type === 'attributes' &&
          (r.attributeName === 'data-rrb-contrast-fixed' ||
           (r.attributeName === 'style' && r.target.getAttribute('data-rrb-contrast-fixed') === '1')));
      });
      if (relevant) schedule();
    });
    observer.observe(document.body, {
      subtree:true, childList:true, attributes:true,
      attributeFilter:['class','style','hidden','open','data-rrb-theme']
    });
    new MutationObserver(schedule).observe(root, {
      attributes:true, attributeFilter:['data-rrb-theme','class']
    });
    document.addEventListener('DOMContentLoaded', schedule);
    window.addEventListener('pageshow', schedule);
    window.addEventListener('rrb-theme-changed', schedule);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, {once:true});
  } else {
    start();
  }
})();
</script>
"""
if "</body>" not in html:
    raise SystemExit("App HTML body close tag is missing")
html = html.replace("</body>", patch + "\n</body>", 1)
HTML.write_text(html, encoding="utf-8")
print("PASS: global dark-theme text contrast installed for app pages, controls, cards and dynamically-created popups.")
