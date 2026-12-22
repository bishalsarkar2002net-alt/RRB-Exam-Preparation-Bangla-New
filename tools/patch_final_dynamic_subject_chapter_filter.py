from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-final-dynamic-subject-chapter-filter"'
if marker in s:
    print("PASS: final dynamic subject/chapter filter already installed.")
    raise SystemExit(0)

script = r"""
<script id="rrb-final-dynamic-subject-chapter-filter">
(function(){
  function examFolder(){
    if (currentExam === 'RPF Constable' || currentExam === 'RPF SI') return 'RPF';
    if (currentExam === 'JE' || currentExam === 'RRB JE') return 'JE';
    return currentExam;
  }
  function rowsForExam(){
    var folder = examFolder();
    return (Array.isArray(questionBank) ? questionBank : []).filter(function(q){
      if (!q || q.reviewRequired) return false;
      var folders = Array.isArray(q.folders) ? q.folders : [];
      var placements = Array.isArray(q.placements) ? q.placements : [];
      var tagged = folders.indexOf(folder) >= 0 || placements.some(function(p){ return p && p.exam === folder; });
      if (!tagged) return false;
      var source = String(q.exam || '');
      if (currentExam === 'RPF Constable' && !/RPF\s+Constable/i.test(source) && !placements.some(function(p){return p.exam === folder;})) return false;
      if (currentExam === 'RPF SI' && !/RPF\s+SI/i.test(source) && !placements.some(function(p){return p.exam === folder;})) return false;
      if (currentExam === 'NTPC G' && /NTPC\s+UG/i.test(source)) return false;
      if (currentExam === 'NTPC UG' && /NTPC\s+GRADUATE|NTPC\s+G\b/i.test(source)) return false;
      if (currentStage && q.stage && String(q.stage).toLowerCase() !== String(currentStage).toLowerCase()) return false;
      return true;
    });
  }
  window.getPool = function(){
    return rowsForExam().filter(function(q){
      var placements = Array.isArray(q.placements) ? q.placements : [];
      if (currentSubject) {
        var subjectMatch = placements.some(function(p){return p.exam === examFolder() && String(p.subject||'').toLowerCase() === String(currentSubject).toLowerCase();}) ||
          String(q.subject||'').trim().toLowerCase() === String(currentSubject).trim().toLowerCase();
        if (!subjectMatch) return false;
      }
      if (currentChapter) {
        var chapterMatch = placements.some(function(p){return p.exam === examFolder() && String(p.subject||'').toLowerCase() === String(currentSubject||'').toLowerCase() && String(p.chapter||'').toLowerCase() === String(currentChapter).toLowerCase();}) ||
          String(q.chapter||'').trim().toLowerCase() === String(currentChapter).trim().toLowerCase();
        if (!chapterMatch) return false;
      }
      return true;
    });
  };
  window.openExam = function(name){
    currentExam = name; currentStage = ''; currentSubject = ''; currentChapter = '';
    hideAll();
    document.getElementById('examPage').classList.remove('hidden');
    document.getElementById('examTitle').textContent = name;
    var subjects = ((typeof rrbSubjectMap !== 'undefined' && rrbSubjectMap[name]) || (typeof examSubjects !== 'undefined' && examSubjects[name]) || []);
    var cards = subjects.map(function(subject){
      currentSubject = subject; currentChapter = '';
      return {name:subject, count:window.getPool().length};
    }).filter(function(x){return x.count > 0;});
    currentSubject = ''; currentChapter = '';
    document.getElementById('subjectGrid').innerHTML = cards.map(function(item,i){
      return '<button class="subject" onclick="openSubject('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Subject '+(i+1)+' • '+item.count+' Questions → Chapters</small></button>';
    }).join('');
    if (!cards.length) document.getElementById('subjectGrid').innerHTML = '<div class="notice">এই পরীক্ষার জন্য এখনো কোনো প্রশ্ন পাওয়া যায়নি। Admin প্রশ্ন যোগ করলে Sync হওয়ার পর Subject Folder এখানে দেখা যাবে।</div>';
    document.getElementById('fullTests').innerHTML = '<button class="subject" onclick="openFullMockFolder()"><b>📝 Full Mock Test</b><small>All available subjects together</small></button>';
  };
  window.openSubject = function(subject){
    currentSubject = subject; currentChapter = ''; currentStage = '';
    hideAll();
    document.getElementById('subjectPage').classList.remove('hidden');
    var panel = document.getElementById('practicePanel');
    if (panel) panel.classList.add('hidden');
    document.getElementById('subjectTitle').textContent = currentExam+' • '+subject;
    var rows = window.getPool();
    var chapterNames = Array.from(new Set(rows.map(function(q){return String(q.chapter||'').trim();}).filter(Boolean)));
    var chapterCards = chapterNames.map(function(chapter){
      currentChapter = chapter;
      return {name:chapter,count:window.getPool().length};
    }).filter(function(x){return x.count > 0;});
    currentChapter = '';
    document.getElementById('chapterGrid').innerHTML = chapterCards.map(function(item,i){
      return '<button class="subject" onclick="selectChapter('+JSON.stringify(item.name)+')"><b>📁 '+item.name+'</b><small>Chapter '+(i+1)+' • '+item.count+' Questions</small></button>';
    }).join('');
    document.getElementById('subjectTests').innerHTML = '';
    document.getElementById('chapterNotice').textContent = chapterCards.length ? 'শুধুমাত্র প্রশ্ন থাকা Chapter Folder দেখানো হচ্ছে।' : 'এই Subject-এ এখনো কোনো Chapter প্রশ্ন নেই। Admin প্রশ্ন যোগ করলে Sync হওয়ার পর Chapter এখানে দেখা যাবে।';
  };
  window.selectChapter = function(chapter){
    currentChapter = chapter; currentStage = '';
    var pool = window.getPool();
    var panel = document.getElementById('practicePanel');
    if (panel) panel.classList.add('hidden');
    var tests = document.getElementById('subjectTests');
    if (!pool.length) {
      tests.innerHTML = '';
      document.getElementById('chapterNotice').textContent = 'এই Chapter-এ এখনো কোনো প্রশ্ন নেই।';
      return;
    }
    tests.innerHTML = '<button class="test" onclick="startPracticeMode()"><b>Practice Mode</b><span>No Timer • No Marks • One question at a time</span></button>' +
      [10,20,75,100,120].map(function(m){
        return '<button class="test" onclick="startTest('+m+',\'chapter\')"><b>'+m+' Marks</b><span>'+durationLabel(m)+' • Chapter Mock Test</span></button>';
      }).join('');
    document.getElementById('chapterNotice').textContent = pool.length+' matching questions available for '+currentExam+' → '+currentSubject+' → '+chapter+'.';
  };
  window.rrbRefreshSubjectChapterFolders = function(){
    if (document.getElementById('examPage') && !document.getElementById('examPage').classList.contains('hidden')) window.openExam(currentExam);
    else if (document.getElementById('subjectPage') && !document.getElementById('subjectPage').classList.contains('hidden')) window.openSubject(currentSubject);
  };
  window.addEventListener('rrb-question-bank-updated', window.rrbRefreshSubjectChapterFolders);
  var oldApply = window.applyLiveContent;
  if (typeof oldApply === 'function' && !oldApply.__rrbRefreshWrapped) {
    var wrapped = function(data){var result=oldApply.apply(this,arguments);window.rrbRefreshSubjectChapterFolders();return result;};
    wrapped.__rrbRefreshWrapped = true;
    window.applyLiveContent = wrapped;
  }
  window.__rrbFinalDynamicSubjectChapterFilter = true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install final filter: closing body tag missing")
s = s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
assert marker in p.read_text(encoding="utf-8")
print("PASS: final exam/subject/chapter filtering uses the current question bank, hides empty folders, shows per-chapter counts, and refreshes after online updates.")
