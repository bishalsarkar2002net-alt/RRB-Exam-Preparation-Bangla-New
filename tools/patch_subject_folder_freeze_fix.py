from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# The Admin stability MutationObserver watches chapterGrid subtree. Its refresh()
# previously assigned small.textContent unconditionally. That creates a
# childList mutation every time the observer runs, re-queues refresh forever,
# and can starve WebView input/scroll handling. Only write when the value changes.
needle = "if(sm)sm.textContent='Chapter '+(i+1)+' • '+chapterCount(e,s,c)+' Questions';"
replacement = "if(sm){let label='Chapter '+(i+1)+' • '+chapterCount(e,s,c)+' Questions';if(sm.textContent!==label)sm.textContent=label;}"
if needle not in s:
    raise SystemExit("Expected unconditional chapter-count write not found; refusing unsafe patch.")
s = s.replace(needle, replacement, 1)

# Remove the competing count-only wrapper from earlier repair; the Admin
# stability controller is the single owner of live count labels.
tag = '<script id="rrb-live-chapter-question-counts">'
if tag in s:
    start = s.index(tag)
    end = s.index("</script>", start) + len("</script>")
    s = s[:start] + s[end:]

p.write_text(s, encoding="utf-8")
assert replacement in p.read_text(encoding="utf-8")
assert tag not in p.read_text(encoding="utf-8")
print("PASS: chapter-count MutationObserver now writes only on actual value changes; removed duplicate count updater.")
