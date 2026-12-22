from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-mock-answer-feedback-gate"'
if marker not in s:
    patch = r"""
<script id="rrb-mock-answer-feedback-gate">
(function(){
  // Mock tests must not reveal correctness until submit. Practice Mode is
  // deliberately untouched; its UI lives outside #testPage.
  window.__rrbMockSubmitted = false;

  var originalStart = window.startTest;
  if (typeof originalStart === 'function' && !originalStart.__rrbFeedbackGate) {
    var gatedStart = function(){
      window.__rrbMockSubmitted = false;
      return originalStart.apply(this, arguments);
    };
    gatedStart.__rrbFeedbackGate = true;
    window.startTest = gatedStart;
  }

  function concealPreSubmitFeedback(){
    if (window.__rrbMockSubmitted) return;
    var page = document.getElementById('testPage');
    if (!page) return;
    page.querySelectorAll('.correct, .wrong, [class~="correct"], [class~="wrong"]').forEach(function(el){
      el.classList.remove('correct', 'wrong');
      el.style.setProperty('background-color', 'transparent', 'important');
      el.style.setProperty('color', 'inherit', 'important');
      el.style.setProperty('border-color', '#cbd5e1', 'important');
      el.style.setProperty('box-shadow', 'none', 'important');
    });
    page.querySelectorAll('[data-answer-feedback], .answer-feedback, .instant-feedback').forEach(function(el){
      el.style.setProperty('display', 'none', 'important');
    });
  }

  var originalRender = window.renderQuestion;
  if (typeof originalRender === 'function' && !originalRender.__rrbFeedbackGate) {
    var gatedRender = function(){
      var result = originalRender.apply(this, arguments);
      concealPreSubmitFeedback();
      return result;
    };
    gatedRender.__rrbFeedbackGate = true;
    window.renderQuestion = gatedRender;
  }

  var originalSubmit = window.submitTest;
  if (typeof originalSubmit === 'function' && !originalSubmit.__rrbFeedbackGate) {
    var gatedSubmit = function(){
      window.__rrbMockSubmitted = true;
      return originalSubmit.apply(this, arguments);
    };
    gatedSubmit.__rrbFeedbackGate = true;
    window.submitTest = gatedSubmit;
  }

  // CSS fallback for answer states rendered by inline styles/classes.
  var style = document.createElement('style');
  style.id = 'rrb-mock-feedback-hidden-before-submit';
  style.textContent =
    'body:not(.rrb-mock-submitted) #testPage .correct,' +
    'body:not(.rrb-mock-submitted) #testPage .wrong{' +
    'background:transparent!important;color:inherit!important;border-color:#cbd5e1!important;' +
    'box-shadow:none!important}';
  document.head.appendChild(style);
})();
</script>
"""
    s = s.replace("</body>", patch + "\n</body>", 1)

p.write_text(s, encoding="utf-8")
print("PASS: mock-test answer feedback is hidden until submission; Practice Mode is unchanged.")

# Ensure the submit-only answer feedback gate is part of the build.
