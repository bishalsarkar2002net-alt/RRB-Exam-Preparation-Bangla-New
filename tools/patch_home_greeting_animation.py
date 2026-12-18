from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Remove the costly greeting animation implementation entirely.
s = re.sub(
    r'<style id="rrb-home-greeting-cyclic-animation-css">.*?</style>\\s*',
    '',
    s,
    flags=re.S,
)
s = re.sub(
    r'<script id="rrb-home-greeting-cyclic-animation">.*?</script>\\s*',
    '',
    s,
    flags=re.S,
)

# If a prior patch wrapped the greeting characters, restore a single plain text node.
s = re.sub(
    r'<span class="rrb-greeting-animation-text"[^>]*>(.*?)</span>',
    lambda m: re.sub(r'<[^>]+>', '', m.group(1)),
    s,
    flags=re.S,
)
s = s.replace(' rrb-greeting-sequence', '').replace('rrb-greeting-sequence ', '')

p.write_text(s, encoding="utf-8")
print("Removed greeting animation; kept the plain Hello! Student Name greeting.")
