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
