# Study Hub — Fix & Rework Plan (planning only, no code changed)

**Date:** 2026-12-24
**Scope:** Diagnose and propose a split of work across sessions/agents. Nothing has been
implemented, committed or pushed. `git status` is clean.

> Read this alongside `PLAN.md` (current build plan). This document is the *access-control
> and UX/design* plan the user asked for. It supersedes nothing; it adds a front line
> that must be fixed before feature work lands.

---

## 1. What is actually wrong (verified against the running app)

Server: `python3 app.py` on port 5111, `app.py` 381 lines, single-file routes in `app.py`
plus `blueprints/__init__.py` that declares 8 blueprints with **zero routes in them**.

| URL | Status | Problem |
|---|---|---|
| `/` | 302 → `/login` | Root is the login page, not a landing page (user wants about + login) |
| `/login` | 200 | Page works, but there is no real auth: it calls `/auth/callback`, which **404s** |
| `/signup` | 200 | Renders the same login template; no signup route/handler |
| `/dashboard` | 200 | Renders, but receives hard-coded `homeworks=[]`, `activities=[]` — always empty |
| `/homework` | 200 | Static template; links to `/homework/new` which **404s** |
| `/homework/new` | **404** | Dead link from dashboard |
| `/activities` | **500** | Jinja syntax error: unknown `{% empty %}` tag (line ~288) |
| `/activities/new` | **404** | Dead link from dashboard |
| `/questions` | 200 | Static; `/api/practice/questions` returns empty array |
| `/resources` | **500** | Jinja syntax error: list comprehension `[r for cls ... for r in ...]` inside Jinja (line 93) |
| `/practice` | 200 | Static shell |
| `/profile` | 200 | Static; `/api/v1/homework` **404** (blueprints define no routes) |
| `/gmail/connect` | 200 | Static shell |

Additional structural findings:

1. **No authentication gate at all.** `session.get('user_id')` only decides whether the header
   shows a user menu. `base.html` renders the full nav (Dashboard, Homework, Activities,
   Questions, Resources, Practice, Profile) on the public login page, so every page is
   reachable without logging in — and `/dashboard` shows empty data.
2. **Duplicate templates.** `templates/login.html` and `templates/auth/login.html` are
   byte-identical copies; both link to `/auth/callback`.
3. **Hard-coded light themes in templates.** 27 occurrences of `background: #fff` /
   `white` in templates (e.g. `.sheet-section`, `.ib-overview-card`), so dark mode
   leaves white panels. CSS dark mode is also only 13 rules and is not applied to
   cards, buttons, inputs, or the theme toggle.
4. **Theme toggle hard-codes `color: white`** (`.ib-theme-toggle`) — unreadable in light
   mode. Theme state lives only in `localStorage` and is applied after DOM load (flash
   of wrong theme on load); it is not per-user.
5. **Broken CSS layering.** `.ib-card` and `.ib-btn` are redefined later in the file,
   and `.subject-chip` is defined twice (once in CSS, once inline in `dashboard.html`).
   Theme colours are duplicated across components instead of coming from tokens.
6. **Dead nav/API surface.** `/homework/new`, `/activities/new`, `/api/v1/*`,
   `/auth/callback` all 404 while being linked from the UI.
7. **Data layer is fake.** `app.py` returns empty arrays from `/api/homework` and
   `/api/practice/questions`; blueprints exist but hold no routes; `resources_data.py`
   is the only real data source (and is what `/resources` should use, but crashes first).

### How to reproduce

```bash
cd /Users/unai/.openclaw/workspace/Study-Hub-Project
PORT=5111 python3 app.py
curl -o /dev/null -w '%{http_code}\n' localhost:5111/activities   # 500
curl -o /dev/null -w '%{http_code}\n' localhost:5111/resources     # 500
curl -o /dev/null -w '%{http_code}\n' localhost:5111/homework/new  # 404
curl -s localhost:5111/login | grep -c 'href="/dashboard"'         # nav leaks to public
```

---

## 2. Target behaviour (what "done" means)

1. **`/` = public landing page.** Short "what Study Hub is", the subject/resource
   promise, a "Get started" button, and Sign in / Create account. No dashboard links.
2. **Unauthenticated visitors see only the landing page and auth pages.** The app
   header nav (Dashboard/Homework/Activities/Questions/Resources/Practice/Profile) is
   hidden unless a session exists. Any protected URL redirects to login with a
   `next=` return path.
3. **Login actually works.** Google OAuth (`/auth/callback`) or email/password, with a
   real session, then redirect to `/dashboard` (or `next`). `/signup` is a distinct page.
4. **`/dashboard` = personalized.** Greeting, stats, upcoming work, quick actions —
   all backed by real data (or honest empty states) once Workstream 4 lands.
5. **Homework & resources are real, not placeholders.** Create/list/edit/delete
   homework with subjects, due dates, status; resources browseable by subject/group.
6. **Clean, consistent UI.** One design token set, no hard-coded white surfaces in
   templates, dark mode that actually inverts every surface, theme choice remembered
   per device without a flash, comfortable button spacing and touch targets.
7. **Nothing that 404s or 500s.** Every linked route resolves; every error page is
   styled (no Flask default 404).

---

## 3. Workstreams (for parallel sessions)

Each workstream: goal, files, acceptance criteria, dependencies, explicit "do not touch".

### WS1 — Access control & auth model (highest priority, unblocks everything)
- **Goal:** one source of truth for "logged in"; protect all app routes.
- **Work:** add `@login_required` / `current_user` helpers (Flask-Login or a small
  session helper), `before_request` guard for `/dashboard`, `/homework*`, `/activities*`,
  `/questions`, `/resources`, `/practice`, `/profile`, `/api/*` (JSON 401 instead of
  redirect for API), `next=` redirect handling, real `/login` and `/signup` handlers,
  implement or stub `/auth/callback` safely (never 404), delete `templates/auth/login.html`
  duplication, session cookie hardening (`SESSION_COOKIE_*`, secret from env).
- **Files:** `app.py`, new `auth/` or `security.py`, `templates/base.html` (nav gating),
  `templates/login.html`, `templates/auth/login.html` (delete/redirect), `templates/errors/*`.
- **Acceptance:** logged-out GET `/dashboard`, `/homework`, `/activities`, `/questions`,
  `/resources`, `/practice`, `/profile` all redirect to login with `next`; API returns 401
  JSON; login page shows no dashboard nav; after login `next` lands correctly; logout
  clears session and returns to landing.
- **Depends on:** nothing. **Do not touch:** data files, CSS colours (WS5).

### WS2 — Crash fixes & route inventory (small, do first alongside WS1)
- **Goal:** zero 500s and zero dead links; a route map that matches the nav.
- **Work:** fix `activities.html` `{% empty %}` → `{% else %}` inside `for`, fix
  `resources.html` Jinja list comprehension → `namespace()`/loop or pass precomputed
  data from the view; add `@app.errorhandler(404/500)` styled pages; register the
  missing `/homework/new`, `/activities/new` routes or remove the buttons;
  decide `/api/v1/homework` vs `/api/homework` and be consistent; add a test that
  walks every nav link and asserts 200/302.
- **Files:** `templates/activities.html`, `templates/resources.html`, `app.py`,
  `templates/errors/404.html`, `templates/errors/500.html` (new).
- **Acceptance:** all 12 URLs return 200 or a correct 302; no Jinja `TemplateSyntaxError`
  in logs; no `href="#"` placeholders left in primary nav.
- **Depends on:** nothing (but WS1 decides which routes are public). **Do not touch:** feature logic.

### WS3 — Landing page + information architecture
- **Goal:** the `/` experience the user described: brief about the site, login/signup
  entry, then a personalized dashboard.
- **Work:** new public landing template (hero, 3–4 benefit cards, subject-group
  preview, auth CTA, footer). Keep the existing login card for the auth page only.
  Move nav to appear post-login. Define the IA: Dashboard → (Overview, Homework,
  Activities, Practice/Questions, Resources, Profile, Gmail).
- **Files:** new `templates/landing.html`, `templates/auth/login.html` (real sign-in),
  `templates/auth/signup.html` (new), `base.html` (nav + auth-aware header), `app.py`
  routes `/` and `/dashboard`.
- **Acceptance:** logged-out `/` explains the site and offers login; no app pages
  reachable from the landing page; after login the dashboard is the landing target;
  mobile layout of landing verified.
- **Depends on:** WS1 (so login is real). **Do not touch:** WS4 data, WS5 tokens.

### WS4 — Homework & resources functionality (the "should be hidden until login" + real content)
- **Goal:** homework and resources actually work and are scoped to the logged-in user.
- **Work:** data model + persistence (SQLite via Flask-SQLAlchemy or JSON/SQLite file;
  decide one), `/api/homework` CRUD with ownership, due-date/status, dashboard
  "upcoming" query; `/resources` reads `resources_data.py` correctly (no Jinja
  comprehensions) with search/filter by group/type; wire `/homework/new` and
  `/activities/new` forms; remove hard-coded `homeworks=[]`/`activities=[]`.
- **Files:** `app.py` routes or `blueprints/homework.py`, `blueprints/resources.py`,
  new model/module, `templates/homework.html`, `templates/new_homework.html`,
  `templates/resources.html`, `templates/dashboard.html` (data-driven), `resources_data.py`
  (read-only unless data is wrong).
- **Acceptance:** a logged-in user sees only their own homework; creating an item
  shows it on dashboard and homework page; resource page lists subjects with counts and
  working links (or explicit "link unavailable" state); no hardcoded empty arrays.
- **Depends on:** WS1 (user identity), WS2 (routes exist). **Do not touch:** WS5 styling.

### WS5 — Design system, spacing, and dark/light mode
- **Goal:** stop the "messy UI": consistent spacing, non-touching buttons, coherent
  palette, and a dark mode that genuinely works.
- **Work:** consolidate CSS onto tokens (`--surface`, `--text`, `--border`,
  `--brand`, `--muted`, `--radius`, `--space-*`); delete duplicated `.ib-card` /
  `.ib-btn` / `.subject-chip` definitions; replace the 27 hard-coded white surfaces in
  templates with tokens; fix `.ib-theme-toggle` text colour; implement a correct
  theme script (apply `data-theme` before first paint via inline head script, persist
  per-device, respect `prefers-color-scheme` only as default); audit every component in
  light and dark for contrast (WCAG AA body text); fix button gaps/padding and
  touch targets ≥44px; verify responsive breakpoints.
- **Files:** `static/css/ib-theming.css` (restructure), `templates/base.html` (theme
  script + header), page templates with hard-coded colours, `templates/login.html`.
- **Acceptance:** light and dark screenshots of all pages with no white boxes, no
  invisible text, no overlapping/crowded buttons; theme survives reload without flash;
  contrast checked on primary text/buttons/badges.
- **Depends on:** WS2/WS3 for the actual pages; can start on CSS tokens in parallel
  but final page audit must come last. **Do not touch:** data/auth logic.

### WS6 — QA / verification pass (final, can be one agent)
- **Goal:** prove the fix rather than claim it.
- **Work:** scripted smoke test (all routes, logged-out and logged-in, light/dark),
  mobile viewport pass, keyboard/aria pass on nav, theme toggle, form validation;
  run before/after screenshots; report any remaining 500/404/link rot.
- **Files:** new `tests/smoke.py` (or similar), nothing functional.
- **Acceptance:** all checks green; any failure listed with file/line, not "fixed
  hopefully".
- **Depends on:** WS1–WS5 merged.

---

## 4. Suggested sequence & assignment

| Order | Workstream | Why this order |
|---|---|---|
| 1 | WS1 auth/access | Everything else is visible/public until this lands |
| 2 | WS2 crashes + routes | Cheap, removes the 500s/404s, unblocks testing |
| 3 | WS3 landing/IA | The visible "first impression" fix |
| 4 | WS4 homework/resources | Real data work, biggest effort |
| 5 | WS5 design/dark mode | Best done last so it audits the real pages |
| 6 | WS6 QA | Verifies the whole |

Practical split: **Session A** = WS1+WS2 (backend/security, fewer files), **Session B** =
WS3 (templates/IA) starting after WS1, **Session C** = WS4 (data/CRUD), **Session D** =
WS5 (CSS/template styling), **Session E** = WS6 (QA). Run A and D's token work in
parallel if desired; keep B and C behind A.

Rules for every session: work in `/Users/unai/.openclaw/workspace/Study-Hub-Project/`,
branch off `main`, commit small, **do not push without explicit approval**, run the app
and verify with curl/browser, and update `PLAN.md` checkboxes when done.

---

## 5. Non-goals for this pass

Gmail/Sheets integration (already only a stub in `PLAN.md`), calendar, drag-and-drop,
PDF export, PWA/mobile app, AI question generation, peer features. These stay in
`PLAN.md`'s backlog — mixing them in would hide the access/UI fixes.

## 6. Decisions (agreed with you)

- **Login:** Google OAuth only (`/auth/callback`); no email/password, no separate signup form. `templates/login.html` stays as the login page.
- **Homework storage:** SQLite via Flask-SQLAlchemy (`Homework` table: id, title, subject, level, due_date, status, created_at). Replaces the empty `homeworks=[]` arrays and allows per-user ownership.
- **Resources:** Pull from the published Google Sheet/CSV (≈ one row per class × subject). Requires connecting the `composio-googlesheets` MCP plugin (OAuth) first. Render as an aesthetic card grid (theme, subject chip, type label, link). Public view = all classes; logged-in view = filtered by the user's chosen classes from the Profile page.
- **Execution order** is set out step by step in `PLAN.md` under "Decisions & Ordered Execution Plan".
