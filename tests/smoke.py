"""WS6 — Scripted smoke test for Study Hub.

Verifies:
  * Every nav route resolves (200 for public, 302 redirect-to-login for protected)
    when logged out — no 500s, no 404s.
  * Every nav route resolves (200) when logged in.
  * Theme support: CSS loads, pre-first-paint theme script present in base.html
    and landing.html.
  * No hard-coded white surfaces left in templates (WS5 acceptance).
  * Theme toggle and sun/moon icons present in base.html.

Run:  python3 tests/smoke.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# Ensure the project root is importable when run directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app

APP_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = APP_ROOT / "templates"

# Routes that should be public (200 when logged out)
PUBLIC_ROUTES = ["/", "/login", "/signup"]

# Routes that require login (302 redirect-to-login when logged out, 200 when in)
PROTECTED_ROUTES = [
    "/dashboard",
    "/homework",
    "/homework/new",
    "/activities",
    "/questions",
    "/resources",
    "/practice",
    "/profile",
    "/gmail/connect",
]

# API routes (401 JSON when logged out)
API_ROUTES = ["/api/homework", "/api/user/classes", "/api/practice/questions"]

app = None  # set in main()

FAILURES = []


def check(condition, message):
    if not condition:
        FAILURES.append(message)
        print(f"  FAIL: {message}")
    else:
        print(f"  ok: {message}")


def test_logged_out():
    print("\n== Logged-out route checks ==")
    client = app.test_client()
    for route in PUBLIC_ROUTES:
        resp = client.get(route, follow_redirects=False)
        check(resp.status_code in (200, 302), f"GET {route} -> {resp.status_code} (expect 200/302)")

    for route in PROTECTED_ROUTES:
        resp = client.get(route, follow_redirects=False)
        check(
            resp.status_code == 302,
            f"GET {route} -> {resp.status_code} (expect 302 redirect to login)",
        )
        if resp.status_code == 302:
            check(
                "login" in (resp.headers.get("Location") or ""),
                f"{route} redirects to login (Location={resp.headers.get('Location')})",
            )

    for route in API_ROUTES:
        resp = client.get(route, follow_redirects=False)
        check(resp.status_code in (401, 405), f"GET {route} -> {resp.status_code} (expect 401 JSON or 405)")


def test_logged_in():
    print("\n== Logged-in route checks ==")
    client = app.test_client()
    # Simulate a logged-in session (email/password auth has no /auth/callback).
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Smoke User"
        sess["user_email"] = "smoke@example.com"

    for route in PROTECTED_ROUTES:
        resp = client.get(route, follow_redirects=False)
        check(resp.status_code == 200, f"GET {route} -> {resp.status_code} (expect 200)")


def test_theme_support():
    print("\n== WS5 theme support checks ==")
    base = (TEMPLATE_DIR / "base.html").read_text()
    landing = (TEMPLATE_DIR / "landing.html").read_text()

    check("localStorage.getItem" in base, "base.html has pre-first-paint theme script")
    check("localStorage.getItem" in landing, "landing.html has pre-first-paint theme script")
    check("sh-theme-toggle" in base, "base.html has theme toggle button")
    check("data-sh-theme-mode" in base and "sh-theme-mode" in base, "base.html has theme mode buttons")
    check("data-theme" in base or "setAttribute('data-theme'" in base, "base.html sets data-theme")
    check('"Study Hub by Unai"' in base or "Study Hub by Unai" in base, 'product name "Study Hub by Unai" in base.html')
    check("<meta name=\"csrf-token\"" in base, "base.html exposes CSRF token meta tag")
    check("static/css/studyhub.css" in base, "base.html loads studyhub.css")
    check("static/js/app.js" in base, "base.html loads static/js/app.js")
    check("<footer" not in base and "ib-footer" not in base, "base.html has no footer")
    check("sh-menu-toggle" in base and "sh-drawer" in base, "base.html has mobile drawer shell")
    check('action="/logout"' in base and 'method="post"' in base, "base.html signs out via POST form")

    studyhub = (APP_ROOT / "static" / "css" / "studyhub.css").read_text()
    css = studyhub + "\n" + (APP_ROOT / "static" / "css" / "ib-theming.css").read_text()
    for token in ["--surface", "--text", "--border", "--brand", "--muted", "--radius"]:
        check(token in css, f"CSS defines token {token}")
    for size in ["--space-4", "--space-6", "--space-8"]:
        check(size in css, f"CSS defines spacing token {size}")
    check("--touch-target" in css, "CSS defines minimum touch target")
    check("[data-theme=\"dark\"]" in css, "CSS has dark-mode token overrides")
    check("--sh-accent" in studyhub, "studyhub.css defines the highlighter accent token")
    check("--sh-stamp" in studyhub, "studyhub.css defines the stamp green token")
    check("font-family: 'Fraunces'" in studyhub, "studyhub.css self-hosts Fraunces")
    check("font-family: 'Instrument Sans'" in studyhub, "studyhub.css self-hosts Instrument Sans")
    for token in ["--surface", "--text", "--border", "--brand", "--muted", "--radius"]:
        check(token in css, f"CSS defines token {token}")
    for size in ["--space-4", "--space-6", "--space-8"]:
        check(size in css, f"CSS defines spacing token {size}")
    check("--touch-target" in css, "CSS defines minimum touch target")
    check("[data-theme=\"dark\"]" in css, "CSS has dark-mode token overrides")


def test_no_hard_coded_whites():
    print("\n== WS5 hard-coded-white audit ==")
    # Patterns that indicate a hard-coded white surface (not a brand button)
    bad_patterns = [r"background:\s*white", r"background-color:\s*white"]
    allowed_white = {"login.html"}  # Google brand button is intentionally white

    for tmpl in sorted(TEMPLATE_DIR.glob("*.html")):
        # Recurse into errors/
        for path in sorted(TEMPLATE_DIR.rglob("*.html")):
            text = path.read_text()
            name = path.relative_to(TEMPLATE_DIR).as_posix()
            for pat in bad_patterns:
                if re.search(pat, text):
                    if name in allowed_white and "google" in text.lower():
                        continue
                    FAILURES.append(f"Hard-coded white background in {name}")
                    print(f"  FAIL: {name} has hard-coded white background")


def main():
    global app
    app = create_app()

    test_logged_out()
    test_logged_in()
    test_theme_support()
    test_no_hard_coded_whites()

    print("\n" + "=" * 50)
    if FAILURES:
        print(f"WS6 SMOKE TEST: {len(FAILURES)} FAILURE(S)")
        for f in FAILURES:
            print(f"  - {f}")
        raise SystemExit(1)
    print("WS6 SMOKE TEST: ALL CHECKS PASSED")
    raise SystemExit(0)


if __name__ == "__main__":
    main()
