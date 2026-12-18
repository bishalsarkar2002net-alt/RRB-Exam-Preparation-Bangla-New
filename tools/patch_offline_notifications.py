from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

script = r"""
<script id="rrb-offline-notifications">
(function(){
  const KEY='rrb_local_notifications_v1';
  const SEEN='rrb_seen_content_ids_v1';
  const TTL=30*60*1000;
  function read(key, fallback){try{return JSON.parse(localStorage.getItem(key)||'null')??fallback;}catch(e){return fallback;}}
  function write(key,value){try{localStorage.setItem(key,JSON.stringify(value));}catch(e){}}
  function clean(){
    const now=Date.now();
    const items=read(KEY,[]).filter(x=>{
      if(!x||x.id===undefined||Number(x.createdAt)<=0)return false;
      const permanent=String(x.id).startsWith('q:')||String(x.id).startsWith('ca:')||x.kind==='question';
      return permanent||(now-Number(x.createdAt)<TTL);
    });
    write(KEY,items);
    return items;
  }
  function escapeHtml(v){return String(v==null?'':v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function adminCanManage(){
    const role=window.rrbQuestionAdminState||{};
    const sw=document.getElementById('rrbAdminThemeSwitch');
    return role.admin===true && !!sw && sw.getAttribute('aria-checked')==='true'
      && !!document.documentElement.getAttribute('data-rrb-admin-theme');
  }
  function closeManageDialog(){\n    const old=document.getElementById('rrbNotificationManageDialog');\n    if(old)old.remove();\n  }\n  function openManageDialog(id,mode){\n    if(!adminCanManage())return;\n    const item=clean().find(x=>String(x.id)===String(id));\n    if(!item)return;\n    closeManageDialog();\n    const overlay=document.createElement('div');\n    overlay.id='rrbNotificationManageDialog';\n    overlay.style.cssText='position:fixed;inset:0;z-index:2147483000;background:rgba(0,0,0,.72);display:flex;align-items:center;justify-content:center;padding:18px;box-sizing:border-box;';\n    const editing=mode==='edit';\n    overlay.innerHTML='<section role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"rrbNoticeDialogTitle\" style=\"width:100%;max-width:440px;max-height:85vh;overflow:auto;background:#fff;color:#172033;border-radius:16px;padding:18px;box-sizing:border-box;box-shadow:0 12px 40px rgba(0,0,0,.35)\"><h3 id=\"rrbNoticeDialogTitle\" style=\"margin:0 0 14px;font-size:19px\">'+(editing?'নোটিফিকেশন Edit / Update':'নোটিফিকেশন Delete')+'</h3>'+(editing?'<label style=\"display:block;font-weight:600;margin:8px 0 5px\">Title</label><input id=\"rrbNoticeEditTitle\" maxlength=\"160\" style=\"width:100%;box-sizing:border-box;padding:11px;border:1px solid #9ca3af;border-radius:8px;font-size:16px\" value=\"'+escapeHtml(item.title||'')+'\"><label style=\"display:block;font-weight:600;margin:12px 0 5px\">Message</label><textarea id=\"rrbNoticeEditBody\" rows=\"5\" style=\"width:100%;box-sizing:border-box;padding:11px;border:1px solid #9ca3af;border-radius:8px;font-size:16px;resize:vertical\">'+escapeHtml(item.body||'')+'</textarea><p style=\"font-size:12px;color:#64748b;margin:8px 0 0\">মূল ৩০ মিনিটের সময়সীমা অপরিবর্তিত থাকবে।</p>':'<p style=\"line-height:1.5\">আপনি কি এই ৩০ মিনিটের পোস্টটি Delete করতে চান? এই কাজটি আর ফিরিয়ে আনা যাবে না।</p>')+'<div style=\"display:flex;gap:10px;justify-content:flex-end;margin-top:18px\"><button type=\"button\" id=\"rrbNoticeDialogCancel\" style=\"padding:10px 15px;border:1px solid #64748b;border-radius:8px;background:#fff;color:#172033;font-weight:600\">Cancel</button><button type=\"button\" id=\"rrbNoticeDialogConfirm\" style=\"padding:10px 15px;border:0;border-radius:8px;background:'+(editing?'#166534':'#b91c1c')+';color:#fff;font-weight:700\">'+(editing?'Update':'Delete')+'</button></div></section>';\n    document.body.appendChild(overlay);\n    overlay.addEventListener('click',function(e){if(e.target===overlay)closeManageDialog();});\n    document.getElementById('rrbNoticeDialogCancel').addEventListener('click',closeManageDialog);\n    document.getElementById('rrbNoticeDialogConfirm').addEventListener('click',function(){\n      if(!adminCanManage()){closeManageDialog();return;}\n      const items=clean(),current=items.find(x=>String(x.id)===String(id));\n      if(!current){closeManageDialog();render();return;}\n      if(editing){\n        const title=(document.getElementById('rrbNoticeEditTitle').value||'').trim();\n        const body=(document.getElementById('rrbNoticeEditBody').value||'').trim();\n        if(!title&&!body){\n          const msg=document.createElement('p');msg.textContent='Title অথবা message লিখুন।';msg.style.cssText='color:#b91c1c;font-weight:600;margin:10px 0 0';\n          const section=overlay.querySelector('section');const old=section.querySelector('[data-validation]');if(old)old.remove();msg.setAttribute('data-validation','1');section.insertBefore(msg,section.querySelector('div'));return;\n        }\n        current.title=title;current.body=body;\n        write(KEY,items);\n      }else{\n        write(KEY,items.filter(x=>String(x.id)!==String(id)));\n      }\n      closeManageDialog();render();\n    });\n  }\n  window.rrbEditLocalNotification=function(id){openManageDialog(id,'edit');};\n  window.rrbDeleteLocalNotification=function(id){openManageDialog(id,'delete');};\n  function add(title,body,id){
    const items=clean();
    if(items.some(x=>String(x.id)===String(id)))return;
    const permanent=String(id).startsWith('q:')||String(id).startsWith('ca:');
    items.push({id:String(id),kind:permanent?'question':'update',title:title,body:body,createdAt:Date.now()});
    write(KEY,items);
  }
  function ids(data){
    const out=[];
    (Array.isArray(data.questions)?data.questions:[]).forEach((q,i)=>out.push('q:'+String(q.id??i)));
    (Array.isArray(data.currentAffairs)?data.currentAffairs:[]).forEach((q,i)=>out.push('ca:'+String(q.id??i)));
    (Array.isArray(data.notifications)?data.notifications:[]).forEach((n,i)=>out.push('n:'+String(n.id??(n.title||i))));
    return out;
  }
  function detect(data){
    const current=ids(data), previous=read(SEEN,null);
    if(Array.isArray(previous)){
      const old=new Set(previous.map(String));
      current.forEach(id=>{
        if(!old.has(id)){
          if(id.startsWith('q:')||id.startsWith('ca:'))
            add('💥🔥 NEW QUESTIONS ADDED!','নতুন প্রশ্ন যোগ হয়েছে। অ্যাপ খুলে অনুশীলন করুন।',id);
          else
            add('🎯 NEW MOCK TEST / UPDATE!','নতুন আপডেট এসেছে। অ্যাপে দেখে নিন।',id);
        }
      });
    }
    write(SEEN,current);
    render();
  }
  function render(){
    const items=clean();
    const list=document.getElementById('notificationsList');
    const count=document.getElementById('notificationCount');
    const data=window.liveContentData||{};
    const existing=Array.isArray(data.notifications)?data.notifications:[];
    const questions=Array.isArray(data.questions)?data.questions:[];
    const affairs=Array.isArray(data.currentAffairs)?data.currentAffairs:[];
    if(count)count.textContent=String(items.length+existing.length+questions.length+affairs.length);
    if(!list)return;
    const canManage=adminCanManage();
    const alerts=items.slice().reverse().map(x=>'<div class="notice" data-local-notification-id="'+escapeHtml(x.id)+'" style="margin-bottom:10px"><b>'+escapeHtml(x.title)+'</b><p>'+escapeHtml(x.body)+'</p><small>সংরক্ষিত নোটিফিকেশন • ৩০ মিনিট</small>'+(canManage?'<div style="display:flex;gap:8px;margin-top:9px"><button type="button" class="secondary" onclick="rrbEditLocalNotification('+JSON.stringify(String(x.id))+')">✏️ Edit / Update</button><button type="button" class="adm-btn adm-danger" onclick="rrbDeleteLocalNotification('+JSON.stringify(String(x.id))+')">Delete</button></div>':'')+'</div>');
    const updates=existing.slice().reverse().map(n=>'<div class="notice"><b>'+escapeHtml(n.title||'Update')+'</b><p>'+escapeHtml(n.description||'New content added')+'</p></div>');
    // Never reveal question text/options in the public notification list.
    // Opening a question goes through the Firebase student-account gate.
    const questionCards=questions.slice().reverse().map((q,i)=>'<button type="button" class="notice" style="width:100%;text-align:left" onclick="openSingleQuestion('+JSON.stringify(String(q.id===undefined?i:q.id))+')"><b>💥🔥 NEW QUESTIONS ADDED!</b><p>নতুন প্রশ্ন যোগ হয়েছে। প্রশ্নটি দেখতে Login / Create Account করুন।</p><small>'+escapeHtml(q.exam||q.subject||'Exam Question')+' • Tap to view</small></button>');
    const affairCards=affairs.slice().reverse().slice(0,20).map(q=>'<div class="notice"><b>'+escapeHtml(q.topic||q.title||'Current Affairs')+'</b><p>নতুন Current Affairs আপডেট যোগ হয়েছে।</p><small>'+escapeHtml(q.date||'Current Affairs')+'</small></div>');
    const all=alerts.concat(updates,questionCards,affairCards);
    if(!all.length){list.innerHTML='<div class="notice">এখনো কোনো নতুন আপডেট নেই। নতুন প্রশ্ন দেখতে ইন্টারনেট সংযোগ দিয়ে অ্যাপ খুলুন।</div>';return;}
    list.innerHTML=all.join('');
  }
  const original=window.applyLiveContent;
  if(typeof original==='function'){
    window.applyLiveContent=function(data){
      const result=original.apply(this,arguments);
      try{if(data)detect(data);}catch(e){}
      return result;
    };
  }
  window.renderNotifications=render;
  document.addEventListener('DOMContentLoaded',render);
  setInterval(render,15000);
  window.rrbClearLocalNotifications=function(){write(KEY,[]);render();};
})();
</script>
"""
if 'id="rrb-offline-notifications"' not in s:
    if "</body>" not in s:
        raise SystemExit("HTML body closing tag not found")
    s=s.replace("</body>",script+"\n</body>",1)
p.write_text(s,encoding="utf-8")
print("Installed permanent question notifications and 30-minute transient update notifications.")
