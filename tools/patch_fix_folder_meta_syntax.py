from pathlib import Path
p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
bad = "return cache().find(f=>f&&(!f.folderType||f.folderType===t)&&same(f,x));});}"
good = "return cache().find(f=>f&&(!f.folderType||f.folderType===t)&&same(f,x));}"
count = s.count(bad)
if count:
    s = s.replace(bad, good)
    p.write_text(s, encoding="utf-8")
    print(f"PASS: repaired {count} malformed folder metadata callback(s).")
else:
    print("PASS: no malformed folder metadata callback found.")

# Trigger a fresh workflow run after adding this repair step to build-apk.yml.
