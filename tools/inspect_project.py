from pathlib import Path
root=Path("app/src/main")
print("=== APP SOURCE INVENTORY ===", flush=True)
for p in sorted(root.rglob("*")):
    if p.is_file():
        print(f"FILE {p} ({p.stat().st_size} bytes)", flush=True)
print("=== JAVA/KOTLIN ENTRY FILES ===", flush=True)
for p in sorted(root.rglob("*")):
    if p.is_file() and p.suffix in (".java",".kt"):
        name=p.name.lower()
        if "main" in name or "activity" in name or "login" in name or "profile" in name:
            print(f"\n===== {p} =====", flush=True)
            try:
                print(p.read_text(errors="replace")[:22000], flush=True)
            except Exception as e:
                print(f"READ ERROR: {e}", flush=True)


# Inspect the original WebView app UI and account-related JavaScript before editing.
html = root / "assets" / "index.html"
if html.exists():
    import re
    source = html.read_text(encoding="utf-8", errors="replace")
    print("\n=== HTML ACCOUNT / NAVIGATION INSPECTION ===", flush=True)
    patterns = [
        r'<section[^>]*id="profilePage"[^>]*>.*?</section>',
        r'function\\s+(?:showProfile|saveStudentAccount|hideAll|goHome|requireStudentAccount|updateStudentGreeting)\\s*\\([^)]*\\)\\s*\\{',
        r'function\\s+(?:showProfile|saveStudentAccount|hideAll|goHome|requireStudentAccount|updateStudentGreeting)\\s*\\([^)]*\\).*?(?=\\nfunction\\s+|</script>)',
        r'<script[^>]*src="[^"]+"[^>]*>',
        r'firebase[^\\n]{0,240}',
        r'localStorage[^\\n]{0,240}',
    ]
    for pattern in patterns:
        matches = list(re.finditer(pattern, source, re.I | re.S))
        for match in matches[:8]:
            print("\n--- MATCH ---\n" + source[max(0, match.start()-250):min(len(source), match.end()+1800)], flush=True)
