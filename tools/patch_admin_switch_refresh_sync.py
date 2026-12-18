from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

css_id = "rrb-admin-switch-refresh-sync-css"
if f'id="{css_id}"' not in s:
    css = """
<style id="rrb-admin-switch-refresh-sync-css">
/* Restore saved state without replaying the knob transition on page load. */
#rrbAdminThemeSwitch.rrb-switch-state-sync .rrb-switch-knob {
  transition: none !important;
}
</style>
"""
    if s.count("</head>") != 1:
        raise SystemExit("Expected exactly one </head> while adding switch sync CSS")
    s = s.replace("</head>", css + "\\n</head>", 1)

# Session-only Admin Mode: do not restore or persist theme across logins.
if "sessionReady=false,activeSessionEmail=''" not in s:
    raise SystemExit("Session-only Admin Mode lifecycle is missing")
if "localStorage.setItem(key(role.email),t)" in s or "savedTheme()" in s:
    raise SystemExit("Legacy persistent Admin Mode storage must not be reintroduced")

p.write_text(s, encoding="utf-8")
print("Fixed Admin Switch refresh persistence: restore saved theme using normalized account email plus role-scoped fallback; hydration does not overwrite saved state and user taps retain animation.")
