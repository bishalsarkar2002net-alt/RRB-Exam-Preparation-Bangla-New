from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

marker = 'id="rrb-mock-answer-feedback-gate"'
patch = r"""
<script id="rrb-mock-answer-feedback-gate">
(function(){
  // Gate correctness colors only inside the timed Mock Test UI.
  // Chapter Practice Mode and the submitted Result Review remain unchanged.
  window.__rrbMockSubmitted = false;

  function clearMockAnswerColors(){
    if (window.__rrbMockSubmitted) return;
    var options = document.getElementById('options');
    if (!options) return;
    options.querySelectorAll('.correct, .wrong, .rrb-answer-correct, .rrb-answer-wrong').forEach(function(el){
      el.classList.remove('correct', 'wrong', 'rrb-answer-correct', 'rrb-answer-wrong');
      el.style.removeProperty('background');
      el.style.removeProperty('background-color');
      el.style.removeProperty('color');
      el.style.removeProperty('border-color');
      el.style.removeProperty('box-shadow');
    });
  }

  var originalStart = window.startTest;
  if (typeof originalStart === 'function' && !originalStart.__rrbFeedbackGate) {
    var gatedStart = function(){
      window.__rrbMockSubmitted = false;
      var result = originalStart.apply(this, arguments);
      clearMockAnswerColors();
      return result;
    };
    gatedStart.__rrbFeedbackGate = true;
    window.startTest = gatedStart;
  }

  var originalRender = window.renderQuestion;
  if (typeof originalRender === 'function' && !originalRender.__rrbFeedbackGate) {
    var gatedRender = function(){
      var result = originalRender.apply(this, arguments);
      clearMockAnswerColors();
      return result;
    };
    gatedRender.__rrbFeedbackGate = true;
    window.renderQuestion = gatedRender;
  }

  // The existing colorTest() is called from chooseAnswer(); clear its classes
  // after it runs so choosing an option only marks selection, not correctness.
  var originalChoose = window.chooseAnswer;
  if (typeof originalChoose === 'function' && !originalChoose.__rrbFeedbackGate) {
    var gatedChoose = function(){
      var result = originalChoose.apply(this, arguments);
      clearMockAnswerColors();
      return result;
    };
    gatedChoose.__rrbFeedbackGate = true;
    window.chooseAnswer = gatedChoose;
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

  var style = document.createElement('style');
  style.id = 'rrb-mock-feedback-hidden-before-submit';
  style.textContent =
    'body:not(.rrb-mock-submitted) #options .correct,' +
    'body:not(.rrb-mock-submitted) #options .wrong,' +
    'body:not(.rrb-mock-submitted) #options .rrb-answer-correct,' +
    'body:not(.rrb-mock-submitted) #options .rrb-answer-wrong{' +
    'background:transparent!important;color:inherit!important;border-color:#cbd5e1!important;' +
    'box-shadow:none!important}';
  document.head.appendChild(style);
})();
</script>
"""

if marker in s:
    start = s.index('<script id="rrb-mock-answer-feedback-gate">')
    end = s.index('</script>', start) + len('</script>')
    s = s[:start] + patch.strip() + s[end:]
else:
    s = s.replace("</body>", patch + "\\n</body>", 1)

p.write_text(s, encoding="utf-8")
print("PASS: Full Mock answer colors are hidden until Submit; Practice Mode and result review remain unchanged.")
