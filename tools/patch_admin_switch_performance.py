from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Shorten the transition and reduce simultaneous paint/compositing work.
replacements = {
    "rrbExpand 1250ms": "rrbExpand 650ms",
    "rrbRing 1150ms": "rrbRing 600ms",
    "rrbFlash 950ms": "rrbFlash 480ms",
    "rrbParticle 1050ms": "rrbParticle 560ms",
    "Array.from({length:24}": "Array.from({length:12}",
    "(i*15)": "(i*30)",
    "},1320);": "},760);",
}
for old, new in replacements.items():
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one occurrence of {old!r}, found {count}")
    s = s.replace(old, new, 1)

# Avoid a forced synchronous layout (offsetWidth) when restarting the overlay.
old = "o.classList.remove('active');void o.offsetWidth;o.classList.add('active');busy=true;"
new = "o.classList.remove('active');requestAnimationFrame(()=>o.classList.add('active'));busy=true;"
if s.count(old) != 1:
    raise SystemExit("Could not locate the Admin Switch animation restart sequence")
s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("Optimized Admin Switch: shorter GPU-friendly transition, 12 particles, no forced layout.")
