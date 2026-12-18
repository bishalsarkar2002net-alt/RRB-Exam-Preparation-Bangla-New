from pathlib import Path

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")
if 'id="rrb-profile-gender-role-final-fix"' in h:
    raise SystemExit("Profile gender/role fix already applied")

css = r"""
<style id="rrb-profile-gender-role-final-fix-css">
#rrbProfileAdminMenu{display:none!important}
/* The Admin Mode switch belongs on Home only, never on the Profile tab. */
html[data-rrb-profile-active="1"] #rrbAdminThemeSwitch,
html[data-rrb-profile-active="1"] #rrbMainAdminSubButton{display:none!important}
</style>
"""
js = r"""
<script id="rrb-profile-gender-role-final-fix">
(function(){
  'use strict';
  const $ = id => document.getElementById(id);
  const role = () => window.rrbQuestionAdminState || {};
  const isAdmin = () => role().admin === true;
  const adminModeOn = () => {
    const sw = $('rrbAdminThemeSwitch');
    return isAdmin() && !!sw && sw.getAttribute('aria-checked') === 'true';
  };

  // Remove the Main Admin three-dot menu, including if older profile code recreates it.
  function removeOwnerMenu(){
    const menu = $('rrbProfileAdminMenu');
    if(menu) menu.remove();
  }

  // The role chip is visible for students, and for admins only while Admin Mode is ON.
  function syncProfileRole(){
    const page = $('profilePage');
    if(!page) return;
    const active = !page.classList.contains('hidden') && page.style.display !== 'none';
    if(active) document.documentElement.setAttribute('data-rrb-profile-active','1');
    else document.documentElement.removeAttribute('data-rrb-profile-active');
    const row = page.querySelector('.row');
    if(!row) return;
    const chips = row.querySelectorAll('.chip');
    let chip = chips.length ? chips[0] : null;
    if(!chip){
      chip = document.createElement('span');
      chip.className = 'chip';
      row.appendChild(chip);
    }
    if(!isAdmin()){
      chip.textContent = 'Student Profile';
      chip.style.display = 'inline-flex';
    }else if(adminModeOn()){
      chip.textContent = 'Admin Profile';
      chip.style.display = 'inline-flex';
    }else{
      chip.style.display = 'none';
    }
    removeOwnerMenu();
  }

  // Firestore profile data is authoritative per signed-in account. Do not use
  // the device-global avatar preference, which can leak the previous account's gender.
  const previousProfileLoaded = window.onStudentProfileLoaded;
  window.onStudentProfileLoaded = function(data){
    if(previousProfileLoaded) previousProfileLoaded.apply(this, arguments);
    let d = data;
    if(typeof d === 'string'){ try{ d = JSON.parse(d); }catch(e){ d = {}; } }
    d = d || {};
    const raw = String(d.avatarGender || d.gender || d.profileGender || '').trim().toLowerCase();
    const gender = raw === 'female' || raw === 'f' ? 'Female' :
                   raw === 'male' || raw === 'm' ? 'Male' : '';
    if(gender){
      const field = $('rrbProfileGender');
      if(field) field.value = gender;
      if(typeof window.rrbChooseAvatar === 'function') window.rrbChooseAvatar(gender);
    }
    syncProfileRole();
  };

  // Keep the avatar in sync immediately when Gender is changed in Edit Profile.
  document.addEventListener('change', function(e){
    if(e.target && e.target.id === 'rrbProfileGender'){
      const v = e.target.value;
      if((v === 'Male' || v === 'Female') && typeof window.rrbChooseAvatar === 'function')
        window.rrbChooseAvatar(v);
    }
  });

  const previousAdminState = window.onQuestionAdminState;
  window.onQuestionAdminState = function(v){
    if(previousAdminState) previousAdminState.apply(this, arguments);
    syncProfileRole();
  };

  const previousShowProfile = window.showProfile;
  window.showProfile = function(){
    const result = previousShowProfile ? previousShowProfile.apply(this, arguments) : undefined;
    syncProfileRole();
    return result;
  };

  // Watch the switch's state and account-role changes without changing its behavior.
  const observer = new MutationObserver(syncProfileRole);
  function observeSwitch(){
    const sw = $('rrbAdminThemeSwitch');
    if(sw) observer.observe(sw, {attributes:true, attributeFilter:['aria-checked','style']});
    observer.observe(document.documentElement, {attributes:true, attributeFilter:['data-rrb-admin-theme']});
    const page = $('profilePage');
    if(page) observer.observe(page, {attributes:true, attributeFilter:['class','style']});
    removeOwnerMenu();
    syncProfileRole();
  }

  const oldLogin = window.rrbAccountLoggedIn;
  if(oldLogin) window.rrbAccountLoggedIn = function(){
    const result = oldLogin.apply(this, arguments);
    setTimeout(function(){
      removeOwnerMenu();
      syncProfileRole();
      try{ if(window.RRBAuth && typeof window.RRBAuth.getStudentProfile === 'function') window.RRBAuth.getStudentProfile(); }catch(e){}
    }, 80);
    return result;
  };

  const oldLogout = window.rrbLoggedOut;
  if(oldLogout) window.rrbLoggedOut = function(){
    if(oldLogout) oldLogout.apply(this, arguments);
    setTimeout(syncProfileRole, 0);
  };

  if(document.readyState === 'loading'){
    document.addEventListener('DOMContentLoaded', observeSwitch);
  }else{
    observeSwitch();
  }
  setTimeout(observeSwitch, 250);
})();
</script>
"""
h = h.replace("</head>", css + "\n</head>", 1)
h = h.replace("</body>", js + "\n</body>", 1)
p.write_text(h, encoding="utf-8")
print("Applied per-account gender avatar and Admin Profile visibility fixes.")
