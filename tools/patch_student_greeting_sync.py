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

  // Keep the greeting text in its own span. Admin/Sub Admin controls are
  // siblings inside the same header container and must never be overwritten.
  function setHeaderGreeting(text){
    var greeting = document.getElementById('rrbStudentGreeting');
    if (!greeting) return;
    // The base markup may mark the greeting hidden for a signed-in session.
    // Always reveal only the greeting container before syncing its text; this
    // leaves Admin/Sub Admin sibling controls and their visibility untouched.
    greeting.classList.remove('hidden');
    greeting.removeAttribute('hidden');
    greeting.style.removeProperty('display');
    var label = document.getElementById('rrbStudentGreetingText');
    if (!label || label.parentNode !== greeting) {
      label = document.createElement('span');
      label.id = 'rrbStudentGreetingText';
      var oldText = '';
      Array.prototype.slice.call(greeting.childNodes).forEach(function(node){
        if (node.nodeType === 3) {
          oldText += node.nodeValue || '';
          greeting.removeChild(node);
        }
      });
      greeting.insertBefore(label, greeting.firstChild);
      if (oldText.trim()) label.textContent = oldText.trim();
    }
    label.textContent = String(text || '');
  }
  window.rrbSetHeaderGreeting = setHeaderGreeting;

  function native(){ return window.RRBAuth || null; }
  function syncGreeting(name){
    var value = String(name || '').trim();
    if (!value) return;
    try { localStorage.setItem('rrb_student_name', value); } catch(e) {}
    setHeaderGreeting('Hello! ' + value);
    var welcome = document.getElementById('welcomeName');
    if (welcome) welcome.textContent = 'Hello! ' + value;
  }

  function restoreGreeting(){
    var greeting = document.getElementById('rrbStudentGreeting');
    if (!greeting) return;
    var cached = '';
    try { cached = String(localStorage.getItem('rrb_student_name') || '').trim(); } catch(e) {}
    if (cached) syncGreeting(cached);
    else {
      setHeaderGreeting('Hello! Student Name');
      greeting.classList.remove('hidden');
    }
  }
  restoreGreeting();

  var previousProfileLoaded = window.onStudentProfileLoaded;
  window.onStudentProfileLoaded = function(data){
    if (previousProfileLoaded) previousProfileLoaded.apply(this, arguments);
    try {
      if (typeof data === 'string') data = JSON.parse(data);
      if (data && data.name) syncGreeting(data.name);
    } catch(e) {}
  };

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

  var loginHooked = false;
  function hookAccountLogin(){
    if (loginHooked || typeof window.rrbAccountLoggedIn !== 'function') return;
    var previousLogin = window.rrbAccountLoggedIn;
    window.rrbAccountLoggedIn = function(name, phone){
      var result = previousLogin.apply(this, arguments);
      if (name) syncGreeting(name);
      var api = native();
      if (api && typeof api.getStudentProfile === 'function') {
        lastFetchAt = 0;
        try { api.getStudentProfile(); } catch(e) {}
      }
      return result;
    };
    loginHooked = true;
  }
  hookAccountLogin();
  document.addEventListener('DOMContentLoaded', function(){
    hookAccountLogin();
    restoreGreeting();
    setTimeout(refreshProfile, 500);
  });
  if (document.readyState !== 'loading') setTimeout(refreshProfile, 500);
})();
</script>
"""
s = s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
print("Greeting now updates to the full active account name without replacing header controls.")
