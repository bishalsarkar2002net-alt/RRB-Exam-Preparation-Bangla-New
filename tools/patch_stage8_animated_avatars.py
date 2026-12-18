from pathlib import Path
import re
p = Path("app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")
style = r"""
<style id="rrb-animated-avatar-css">
@keyframes rrbAvatarFloat {
  0%,100% { transform:translate3d(0,0,0) rotate(-1deg) scale(1); }
  25% { transform:translate3d(0,-3px,0) rotate(0deg) scale(1.012); }
  50% { transform:translate3d(0,-7px,0) rotate(1deg) scale(1.025); }
  75% { transform:translate3d(0,-3px,0) rotate(0deg) scale(1.012); }
}
@keyframes rrbAvatarGlow {
  0%,100% { box-shadow:0 0 0 2px #94a3b8,0 5px 14px #0002; }
  50% { box-shadow:0 0 0 4px #60a5fa,0 9px 22px #3b82f655; }
}
@keyframes rrbAvatarChoiceFloat {
  0%,100% { transform:translateY(0) scale(1); }
  50% { transform:translateY(-5px) scale(1.025); }
}
.rrb-avatar-button img {
  animation:rrbAvatarFloat 3s ease-in-out infinite,rrbAvatarGlow 3s ease-in-out infinite;
  transform-origin:50% 65%;
  will-change:transform;
}
.rrb-avatar-choice img {
  animation:rrbAvatarChoiceFloat 2.8s ease-in-out infinite;
  will-change:transform;
}
.rrb-avatar-choice button:nth-child(2) img { animation-delay:-1.4s; }
.rrb-avatar-choice button.selected {
  border-color:#2563eb!important;
  background:#eff6ff!important;
  box-shadow:0 0 0 2px #2563eb33;
}
.rrb-avatar-button:active img { transform:scale(.96); }
html[data-rrb-theme="dark"] .rrb-avatar-choice button.selected { background:#203b61!important; }
@media (prefers-reduced-motion: reduce) {
  .rrb-avatar-button img,.rrb-avatar-choice img { animation:none!important; will-change:auto; }
}
</style>
"""
pattern = r'<style id="rrb-animated-avatar-css">.*?</style>'
if re.search(pattern, h, re.S):
    h = re.sub(pattern, lambda _: style.strip(), h, count=1, flags=re.S)
else:
    if "</head>" not in h:
        raise SystemExit("HTML head close tag missing")
    h = h.replace("</head>", style + "\n</head>", 1)
required = ["rrbAvatarFloat","rrbAvatarGlow","rrbAvatarChoiceFloat","rrb-avatar-button img","rrb-avatar-choice img","prefers-reduced-motion","Animated Male","Animated Female","rrbOpenAvatarChooser"]
missing = [x for x in required if x not in h]
if missing:
    raise SystemExit("Stage 8 avatar animation validation failed: " + ", ".join(missing))
if h.count('id="rrb-animated-avatar-css"') != 1:
    raise SystemExit("Stage 8 animation CSS block is missing or duplicated")
p.write_text(h, encoding="utf-8")
print("Stage 8 animated Male/Female avatars installed and validated.")
