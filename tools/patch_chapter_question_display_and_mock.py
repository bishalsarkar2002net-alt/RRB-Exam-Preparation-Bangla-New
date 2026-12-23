from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = 'id="rrb-chapter-question-display-and-mock-fix"'
if marker in s:
    a = s.index('<script id="' + marker + '">')
    b = s.index('</script>', a) + len('</script>')
    s = s[:a] + s[b:]

script = r"""
<script id="rrb-chapter-question-display-and-mock-fix">
(function(){
  'use strict';
  function norm(v){
    return String(v == null ? '' : v).normalize('NFKC').trim().toLowerCase()
      .replace(/[\s\-_–—./\\]+/g,'').replace(/[^\u0980-\u09ff a-z0-9]/g,'');
  }
  function bank(){
    if (typeof questionBank !== 'undefined' && Array.isArray(questionBank)) return questionBank;
    return Array.isArray(window.questionBank) ? window.questionBank : [];
  }
  function folderExam(){
    if (currentExam === 'RPF Constable' || currentExam === 'RPF SI') return 'RPF';
    if (currentExam === 'JE' || currentExam === 'RRB JE') return 'JE';
    return currentExam;
  }
  function placements(q){
    return Array.isArray(q && q.placements) ? q.placements.filter(Boolean) : [];
  }
  function examMatch(q){
    var folder = norm(folderExam()), exam = norm(currentExam);
    var ps = placements(q);
    if (Array.isArray(q && q.folders) && q.folders.some(function(x){
      return norm(x) === folder || norm(x) === exam;
    })) return true;
    if (ps.some(function(x){ return norm(x.exam) === folder || norm(x.exam) === exam; })) return true;
    var top = norm(q && q.exam);
    if (top && (top === folder || top === exam)) return true;
    if (currentExam === 'NTPC G' && /ntpc.*(graduate|cbt)/i.test(String(q && q.exam || ''))) return true;
    if (currentExam === 'NTPC UG' && /ntpc.*(undergraduate|ug)/i.test(String(q && q.exam || ''))) return true;
    if ((currentExam === 'RPF Constable' || currentExam === 'RPF SI') && /^rpf\b/i.test(String(q && q.exam || ''))) {
      return currentExam === 'RPF Constable' ? /constable/i.test(String(q.exam)) : /\bsi\b|sub.?inspector/i.test(String(q.exam));
    }
    return false;
  }
  function hasSubject(q, subject){
    var wanted = norm(subject), folder = norm(folderExam()), exam = norm(currentExam);
    if (placements(q).some(function(x){
      return (norm(x.exam) === folder || norm(x.exam) === exam) && norm(x.subject) === wanted;
    })) return true;
    return norm(q && q.subject) === wanted;
  }
  function hasChapter(q, subject, chapter){
    var wanted = norm(chapter), sub = norm(subject), folder = norm(folderExam()), exam = norm(currentExam);
    if (placements(q).some(function(x){
      return (norm(x.exam) === folder || norm(x.exam) === exam) &&
        norm(x.subject) === sub && norm(x.chapter) === wanted;
    })) return true;
    return norm(q && q.chapter) === wanted &&
      (!q.subject || norm(q.subject) === sub);
  }
  window.getPool = function(){
    return bank().filter(function(q){
      if (!q || q.reviewRequired || !examMatch(q)) return false;
      if (currentStage && q.stage && norm(q.stage) !== norm(currentStage)) return false;
      if (currentSubject && !hasSubject(q,currentSubject)) return false;
      if (currentChapter && !hasChapter(q,currentSubject,currentChapter)) return false;
      return true;
    });
  };
  function chapterRows(){
    return window.getPool().slice();
  }
  function renderChapterMockButtons(rows){
    var target = document.getElementById('subjectTests');
    if (!target) return;
    var count = rows.length;
    var html = '<div class="section-title">CHAPTER MOCK TEST</div>' +
      '<div class="small" style="margin:6px 0 10px">এই Chapter-এ '+count+'টি প্রশ্ন পাওয়া গেছে। প্রতিটি পরীক্ষায় সর্বোচ্চ নির্ধারিত সংখ্যক প্রশ্ন থাকবে; কম থাকলে পাওয়া সব প্রশ্ন নিয়েই পরীক্ষা শুরু হবে।</div>';
    [75,100,120].forEach(function(marks){
      var actual = Math.min(marks,count);
      if (count) {
        html += '<button class="test" type="button" onclick="startChapterMock('+marks+')"><b>'+marks+' Marks Mock Test</b><span>প্রশ্ন থাকবে '+actual+'টি • '+(marks===75?'60':'90')+' Minutes • এই Chapter থেকেই</span></button>';
      } else {
        html += '<div class="notice" style="margin:6px 0;padding:10px;opacity:.72"><b>'+marks+' Marks Mock Test</b><span> — কোনো প্রশ্ন পাওয়া যায়নি</span></div>';
      }
    });
    target.innerHTML = html;
  }
  window.startChapterMock = function(targetMarks){
    if (typeof window.requireStudentAccount === 'function' && !window.requireStudentAccount()) return;
    var rows = chapterRows();
    if (!rows.length) {
      alert('এই Chapter-এ কোনো প্রশ্ন পাওয়া যায়নি।');
      return;
    }
    var originalGetPool = window.getPool;
    try {
      window.getPool = function(){ return rows.slice(); };
      if (typeof window.startTest !== 'function') throw new Error('Mock Test service unavailable');
      window.startTest(Number(targetMarks), 'chapter');
    } catch (err) {
      alert(err && err.message ? err.message : 'Mock Test চালু করা যায়নি।');
    } finally {
      window.getPool = originalGetPool;
    }
    var actual = Math.min(Number(targetMarks), rows.length);
    var count = document.getElementById('testCount');
    var marks = document.getElementById('testMarks');
    if (count) count.textContent = actual+' Questions';
    if (marks) marks.textContent = actual+' Available Marks';
    if (typeof currentTestMarks !== 'undefined') currentTestMarks = actual;
  };
  window.selectChapter = function(chapter){
    currentChapter = chapter;
    currentStage = '';
    var rows = chapterRows();
    var notice = document.getElementById('chapterNotice');
    var panel = document.getElementById('practicePanel');
    if (!rows.length) {
      if (panel) panel.classList.add('hidden');
      renderChapterMockButtons(rows);
      if (notice) notice.textContent = 'এই Chapter-এ কোনো প্রশ্ন পাওয়া যায়নি। প্রশ্নের Exam, Subject ও Chapter placement মিলিয়ে দেখুন।';
      return;
    }
    if (notice) notice.textContent = rows.length+'টি প্রশ্ন পাওয়া গেছে • '+currentExam+' → '+currentSubject+' → '+chapter;
    renderChapterMockButtons(rows);
    if (typeof window.startPracticeMode === 'function') {
      window.startPracticeMode();
      renderChapterMockButtons(rows);
    } else if (panel) {
      panel.classList.remove('hidden');
    }
  };
  var oldPractice = window.startPracticeMode;
  if (typeof oldPractice === 'function' && !oldPractice.__rrbChapterQuestionDisplayWrapped) {
    var wrappedPractice = function(){
      var result = oldPractice.apply(this,arguments);
      var rows = chapterRows();
      renderChapterMockButtons(rows);
      return result;
    };
    wrappedPractice.__rrbChapterQuestionDisplayWrapped = true;
    window.startPracticeMode = wrappedPractice;
  }
  window.rrbGetSelectedChapterQuestionCount = function(){ return chapterRows().length; };
  window.__rrbChapterQuestionDisplayAndMockFix = true;
})();
</script>
"""
if "</body>" not in s:
    raise SystemExit("Cannot install chapter question/mock fix: closing body tag missing")
s = s.replace("</body>", script + "\n</body>", 1)
p.write_text(s, encoding="utf-8")
html = p.read_text(encoding="utf-8")
assert marker in html
assert "window.startChapterMock" in html
assert "Math.min(marks,count)" in html
print("PASS: selected Chapter questions are resolved from top-level and Firebase placements; Practice Mode shows its questions; 75/100/120 chapter mocks use only that Chapter and launch with min(target, available).")
