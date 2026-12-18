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
    return isAdmin() && !!sw && sw.getAttribute('aria-checked') === 'true'
      && !!document.documentElement.getAttribute('data-rrb-admin-theme');
  };
  let actionId = '', actionMode = '';

  function ensureActionModal(){
    if($('rrbAdminNoticeActionModal')) return;
    const modal = document.createElement('div');
    modal.id = 'rrbAdminNoticeActionModal';
    modal.style.cssText = 'display:none;position:fixed;inset:0;z-index:100010;background:#0009;padding:18px;overflow:auto;align-items:center;justify-content:center';
    modal.innerHTML =
      '<div style="width:100%;max-width:460px;margin:auto;background:var(--card,#fff);color:var(--text,#172033);border-radius:16px;padding:17px;box-shadow:0 12px 40px #0005">' +
      '<b id="rrbAdminNoticeActionTitle">Edit Notification</b>' +
      '<textarea id="rrbAdminNoticeActionText" maxlength="500" style="display:block;width:100%;min-height:125px;box-sizing:border-box;margin:13px 0;padding:12px;border:1px solid var(--line,#cbd5e1);border-radius:10px;background:var(--bg,#fff);color:var(--text,#172033);font:inherit"></textarea>' +
      '<p id="rrbAdminNoticeActionStatus" role="status" style="font-size:13px"></p>' +
      '<div style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap">' +
      '<button id="rrbAdminNoticeActionCancel" type="button" class="back">Cancel</button>' +
      '<button id="rrbAdminNoticeActionSave" type="button" class="primary">Update</button>' +
      '<button id="rrbAdminNoticeActionDelete" type="button" class="adm-btn adm-danger">Delete Notification</button>' +
      '</div></div>';
    document.body.appendChild(modal);
    $('rrbAdminNoticeActionCancel').onclick = closeActionModal;
    $('rrbAdminNoticeActionSave').onclick = function(){
      if(!adminModeOn() || actionMode !== 'edit') return;
      const value = ($('rrbAdminNoticeActionText').value || '').trim();
      if(!value){ $('rrbAdminNoticeActionStatus').textContent = 'Notification text লিখুন।'; return; }
      if(!window.RRBAuth || typeof window.RRBAuth.editAdminNotification !== 'function'){
        $('rrbAdminNoticeActionStatus').textContent = 'Update service unavailable. App পুনরায় চালু করে চেষ্টা করুন।'; return;
      }
      $('rrbAdminNoticeActionStatus').textContent = 'Updating…';
      window.RRBAuth.editAdminNotification(actionId, value);
    };
    $('rrbAdminNoticeActionDelete').onclick = function(){
      if(!adminModeOn() || actionMode !== 'delete') return;
      if(!window.RRBAuth || typeof window.RRBAuth.deleteAdminNotification !== 'function'){
        $('rrbAdminNoticeActionStatus').textContent = 'Delete service unavailable. App পুনরায় চালু করে চেষ্টা করুন।'; return;
      }
      $('rrbAdminNoticeActionStatus').textContent = 'Deleting…';
      window.RRBAuth.deleteAdminNotification(actionId);
    };
  }
  function closeActionModal(){
    const modal = $('rrbAdminNoticeActionModal');
    if(modal) modal.style.display = 'none';
    actionId = ''; actionMode = '';
  }
  function cardFor(id){
    const cards = document.querySelectorAll('.rrb-admin-notice');
    for(const card of cards) if(String(card.getAttribute('data-notification-id') || '') === String(id)) return card;
    return null;
  }
  function tagNoticeCards(){
    document.querySelectorAll('.rrb-admin-notice').forEach(card => {
      if(card.getAttribute('data-notification-id')) return;
      const edit = card.querySelector('button[onclick^="rrbEditAdminNotice("]');
      if(!edit) return;
      const match = /^rrbEditAdminNotice\(([\s\S]*)\)$/.exec((edit.getAttribute('onclick') || '').trim());
      if(!match) return;
      try{ card.setAttribute('data-notification-id', String(JSON.parse(match[1]))); }catch(e){}
    });
  }
  function openEdit(id){
    if(!adminModeOn()) return;
    ensureActionModal();
    const card = cardFor(id);
    const title = card && card.querySelector('.row b');
    actionId = String(id); actionMode = 'edit';
    $('rrbAdminNoticeActionTitle').textContent = 'Edit Notification';
    $('rrbAdminNoticeActionText').style.display = 'block';
    $('rrbAdminNoticeActionText').value = title ? title.textContent : '';
    $('rrbAdminNoticeActionStatus').textContent = '';
    $('rrbAdminNoticeActionSave').style.display = 'inline-flex';
    $('rrbAdminNoticeActionDelete').style.display = 'none';
    $('rrbAdminNoticeActionModal').style.display = 'flex';
  }
  function openDelete(id){
    if(!adminModeOn()) return;
    ensureActionModal();
    actionId = String(id); actionMode = 'delete';
    $('rrbAdminNoticeActionTitle').textContent = 'Delete Notification?';
    $('rrbAdminNoticeActionText').style.display = 'none';
    $('rrbAdminNoticeActionStatus').textContent = 'এই Notification স্থায়ীভাবে মুছে ফেলবেন?';
    $('rrbAdminNoticeActionSave').style.display = 'none';
    $('rrbAdminNoticeActionDelete').style.display = 'inline-flex';
    $('rrbAdminNoticeActionModal').style.display = 'flex';
  }

  window.rrbEditAdminNotice = openEdit;
  window.rrbDeleteAdminNotice = openDelete;

  function syncPostAccess(){
    const page = $('notificationsPage');
    if(!page) return;
    tagNoticeCards();
    const existing = $('rrbAdminPostButton');
    if(!adminModeOn()){
      if(existing) existing.remove();
      const postModal = $('rrbAdminPostModal');
      if(postModal) postModal.style.display = 'none';
      page.querySelectorAll('.rrb-admin-notice button').forEach(b => b.style.display = 'none');
      closeActionModal();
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
        if(adminModeOn() && typeof window.rrbOpenAdminPost === 'function') window.rrbOpenAdminPost();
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
  const oldSaved = window.onAdminNotificationSaved;
  window.onAdminNotificationSaved = function(message){
    if(oldSaved) oldSaved.apply(this, arguments);
    closeActionModal();
  };
  const oldError = window.onAdminNotificationError;
  window.onAdminNotificationError = function(message){
    if(oldError) oldError.apply(this, arguments);
    const status = $('rrbAdminNoticeActionStatus');
    if(status && $('rrbAdminNoticeActionModal') && $('rrbAdminNoticeActionModal').style.display !== 'none')
      status.textContent = message || 'Operation failed.';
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
    if(sw) observer.observe(sw, {attributes:true, attributeFilter:['aria-checked']});
    const page = $('notificationsPage');
    if(page) observer.observe(page, {childList:true, subtree:true});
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
print("Admin notification Edit/Update/Delete now use an in-app modal and remain available only while Admin Mode is ON.")
