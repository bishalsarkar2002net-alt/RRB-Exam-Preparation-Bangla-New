from pathlib import Path

p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")

if 'id="rrb-notification-admin-mode-gate"' in h:
    raise SystemExit("Notification Admin Mode gate already applied")

js = r"""
<script id="rrb-notification-admin-mode-gate">
(function(){
  'use strict';
  const $ = id => document.getElementById(id);
  const role = () => window.rrbQuestionAdminState || {};
  const isAdmin = () => role().admin === true;
  const adminModeOn = () => {
    const sw = $('rrbAdminThemeSwitch');
    return isAdmin() && !!sw && sw.getAttribute('aria-checked') === 'true';
  };

  function syncPostAccess(){
    const page = $('notificationsPage');
    const existing = $('rrbAdminPostButton');
    if(!page) return;
    if(!adminModeOn()){
      if(existing) existing.remove();
      const modal = $('rrbAdminPostModal');
      if(modal) modal.style.display = 'none';
      page.querySelectorAll('.rrb-admin-notice button').forEach(b => b.style.display = 'none');
      return;
    }
    let button = $('rrbAdminPostButton');
    if(!button){
      button = document.createElement('button');
      button.id = 'rrbAdminPostButton';
      button.className = 'rrb-admin-post';
      button.type = 'button';
      button.textContent = '＋ Post Notification';
      button.addEventListener('click', function(){
        if(adminModeOn() && typeof window.rrbOpenAdminPost === 'function')
          window.rrbOpenAdminPost();
      });
      const heading = page.querySelector('h2');
      if(heading) heading.insertAdjacentElement('afterend', button);
      else page.prepend(button);
    }
    page.querySelectorAll('.rrb-admin-notice button').forEach(b => b.style.display = '');
  }

  const oldOpen = window.rrbOpenAdminPost;
  window.rrbOpenAdminPost = function(){
    if(!adminModeOn()) return;
    if(oldOpen) return oldOpen.apply(this, arguments);
  };
  const oldSubmit = window.rrbSubmitAdminPost;
  window.rrbSubmitAdminPost = function(){
    if(!adminModeOn()) return;
    if(oldSubmit) return oldSubmit.apply(this, arguments);
  };
  const oldEdit = window.rrbEditAdminNotice;
  window.rrbEditAdminNotice = function(id){
    if(!adminModeOn()) return;
    if(oldEdit) return oldEdit.apply(this, arguments);
  };
  const oldDelete = window.rrbDeleteAdminNotice;
  window.rrbDeleteAdminNotice = function(id){
    if(!adminModeOn()) return;
    if(oldDelete) return oldDelete.apply(this, arguments);
  };

  const oldRender = window.renderNotifications;
  window.renderNotifications = function(){
    if(oldRender) oldRender.apply(this, arguments);
    syncPostAccess();
  };
  const oldShow = window.showNotifications;
  window.showNotifications = function(){
    if(oldShow) oldShow.apply(this, arguments);
    syncPostAccess();
  };
  const oldState = window.onQuestionAdminState;
  window.onQuestionAdminState = function(v){
    if(oldState) oldState.apply(this, arguments);
    syncPostAccess();
  };

  const observer = new MutationObserver(syncPostAccess);
  function init(){
    const sw = $('rrbAdminThemeSwitch');
    if(sw) observer.observe(sw, {attributes:true, attributeFilter:['aria-checked','style']});
    if($('notificationsPage')) observer.observe($('notificationsPage'), {childList:true, subtree:true});
    syncPostAccess();
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  setTimeout(init, 250);
  setTimeout(syncPostAccess, 700);
})();
</script>
"""
h = h.replace("</body>", js + "\n</body>", 1)
p.write_text(h, encoding="utf-8")
print("Notification posting, editing and deletion now require Admin Mode ON; students and Admin Mode OFF accounts are read-only.")
