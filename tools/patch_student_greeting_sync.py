from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if 'id="rrb-student-greeting-live-sync"' in s:
    raise SystemExit("Student greeting live-sync already applied")

script = r"""
<script id="rrb-student-greeting-live-sync">
(function(){
  'use strict';
  var lastFetchAt = 0;
  function native(){ return window.RRBAuth || null; }
  function syncGreeting(name){
    var value = String(name || '').trim();
    if (!value) return;
    try { localStorage.setItem('rrb_student_name', value); } catch(e) {}
    var first = value.split(/\s+/)[0];
    var greeting = document.getElementById('rrbStudentGreeting');
    if (greeting) {
      greeting.textContent = 'Hello! ' + first;
      greeting.classList.remove('hidden');
    }
    var welcome = document.getElementById('welcomeName');
    if (welcome) welcome.textContent = 'Hello! ' + first;
  }

  // Firebase profile is the source of truth; update the Home greeting whenever
  // the profile is loaded (including after Home pull-to-refresh).
  var previousProfileLoaded = window.onStudentProfileLoaded;
  window.onStudentProfileLoaded = function(data){
    if (previousProfileLoaded) previousProfileLoaded.apply(this, arguments);
    try {
      if (typeof data === 'string') data = JSON.parse(data);
      if (data && data.name) syncGreeting(data.name);
    } catch(e) {}
  };

  // Keep the greeting correct when the app returns from the background,
  // without requiring the user to force-close and relaunch the app.
  function refreshProfile(){
    if (document.visibilityState === 'hidden') return;
    var now = Date.now();
    if (now - lastFetchAt < 1800) return;
    var api = native();
    if (!api || typeof api.getStudentProfile !== 'function') return;
    try {
      if (typeof api.getCurrentUserInfo === 'function') {
        var info = JSON.parse(api.getCurrentUserInfo() || '{}');
        if (!info || !info.email) return;
        if (info.name) syncGreeting(info.name);
      }
      lastFetchAt = now;
      api.getStudentProfile();
    } catch(e) {}
  }

  document.addEventListener('visibilitychange', function(){
    if (document.visibilityState === 'visible') refreshProfile();
  });
  window.addEventListener('pageshow', refreshProfile);
  window.addEventListener('focus', refreshProfile);

  // Refresh once after the WebView has finished restoring its initial page.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function(){ setTimeout(refreshProfile, 500); });
  } else {
    setTimeout(refreshProfile, 500);
  }
})();
</script>
"""
s = s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Added Firebase-backed Home greeting sync for refresh and app resume.")
