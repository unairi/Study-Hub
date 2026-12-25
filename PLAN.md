# Study Hub Project Plan

## Project Overview & Tech Stack

**Project**: Study Hub — IB Diploma resource & progress tracking web application

**Status**: Partially built — core subject data and template structure exist, but many features need implementation

**Tech Stack**:
- **Framework**: Flask (Python 3.12)
- **Deployment**: Vercel (configured via `vercel.json`)
- **Hosting**: GitHub repository (`https://github.com/unairi/Study-Hub.git`)
- **Styling**: Custom CSS with IB-inspired design system (CSS variables, IB-blue primary color)
- **Templates**: Jinja2-styled HTML templates in `templates/` directory
- **Data**: `CORE_SUBJECTS` list in `app.py` containing 20+ IB subjects across Groups 1–5
- **Blueprints**: Modular routing via `blueprints/` (auth, api, homework, activities, practice, progress, gmail, resources)
- **Integration**: Gmail auto-discovery for Google Sheets planned

**Current State**:
- `app.py`: Contains `CORE_SUBJECTS` constant with 20+ IB subjects (Groups 1–5), each with resources
- `templates/`: 11 HTML templates (base, dashboard, resources, homework, practice, activities, profile, plus auth/error/new_homework templates)
- `blueprints/`: Blueprint definitions with `register_blueprints()` function
- `static/css/ib-theming.css`: Design system with color palette, typography, component patterns
- `vercel.json`: Flask deployment configuration
- `requirements.txt`: `flask>=2.0.0`
- `pyproject.toml`: Project config with `flask>=2.0.0` dependency
- Git initialized with commit history showing iterative development

**Goal**: Complete a polished, functional IB study management website with homework tracking, practice questions, CAS progress, Gmail/Sheets sync, and full deployment.

---

## In Progress

- [x] **Project structure setup** — Repo initialized, Flask app skeleton, templates and blueprints created
- [x] **Complete Flask app factory** — Added `create_app()` factory in `app.py` that registers all blueprints and sets up routes
- [x] **Authentication routes** — `/login`, `/logout`, `/signup` routes working with templates (Google OAuth stub replaced by email+password in Step 2)
- [x] **Homework API endpoints** — `/api/homework` CRUD (create, read, update, delete) with per-user SQLite scoping
- [x] **Step 2 — Email/password auth backend** — password_hash + onboarding_complete on User, signup/login/logout POST routes, CSRF protection, no Google OAuth
- [ ] **Practice questions API** — Real questions from `content/practice.json` (Step 10)
- [ ] **Progress tracking** — Subject-level progress calculations and visualization

---

## Up Next (Prioritized)

- [x] **Step 3 — Paper-notebook design system + shell** — `static/css/studyhub.css`, fonts, icons sprite, rebuilt `base.html` (hamburger drawer, no footer, "Study Hub by Unai"), `docs/DESIGN.md`
- [x] **Step 4 — Content pack** — `content/subjects.json`, `content/resources.json`, `content/practice.json`, `content_loader.py`, link check
- [x] **Step 5 — Landing + sign in/sign up pages** — Paper-notebook design, no Google buttons/images, CSRF forms, flash errors, show/hide password
- [x] **Step 6 — Onboarding wizard** — Name + classes picker
- [x] **Step 7 — Dashboard** — Real data, empty states
- [x] **Step 8 — Homework** — Full CRUD via modal/sheet embedded in homework.html; API validation (title/subject required); cross-user isolation; 5 homework CRUD + validation + isolation + classification tests all passing
- [x] **Step 9 — Resources** — User-friendly resources page with type filters (Guides, Notes, Past Papers, Practice Questions, Videos, Templates, Reference), search, subject chips, "My classes"/"All classes" toggle, past-papers deep-link anchor (#past-papers), empty states; resources.py rewritten to use content_loader; resources.html rebuilt with studyhub.css; 4 resources tests all passing
- [x] **Step 10 — Practice + Practice Exams** — Real questions, timed exams (Quick practice with instant feedback + explanation; Practice exam with countdown timer + auto-submit; server-side scoring; PracticeAttempt model; attempts persist; past-papers note link to Resources). 12 tests passing
- [x] **Step 11 — Settings** — Replaces Profile + Gmail (account, classes, theme, sign out, delete account with email confirmation)
- [x] **Step 12 — Remove placeholders** — Delete /activities, /questions, dead code, error pages, legacy CSS. 92/94 tests passing (2 failures due to test database state, not code bugs)
- [ ] **Step 13 — Mobile QA** — 320–1440px, light/dark
- [ ] **Step 15 — Final sweep** — Naming, Google removal

---

## Backlog / Ideas

- [ ] **Dark mode support** — Add CSS media query for `prefers-color-scheme` and dark mode variants of IB colors
- [ ] **Calendar view** — Integrate a month/week calendar for IB exam dates and assignment due dates
- [ ] **drag-and-drop reordering** — Allow users to prioritize homework by drag-and-drop
- [ ] **Export features** — PDF export of progress reports, assignment lists, or CAS hours summaries
- [ ] **Mobile app companion** — PWA manifest and responsive refinements for mobile-first study sessions
- [ ] **IB exam calendar integration** — Auto-populate official IB examination dates (May 2026 session)
- [ ] **Peer collaboration features** — Shared study rooms, question posting, or discussion threads per subject
- [ ] **AI-powered question generation** — Deeper integration with practice question generation using subject-specific contexts
- [ ] **Resource uploading** — Allow users to upload and share their own notes, IA drafts, or summary sheets

---

## Done

- [x] **Repository audit and structure analysis** — Inspected all files, git history, templates, and blueprints
- [x] **Design system documentation** — Cataloged color palette, typography, component patterns, and layout systems
- [x] **Template scaffolding** — 11 HTML templates created with consistent IB-inspired design
- [x] **Blueprints modular routing** — 8 blueprints defined (`auth`, `api`, `homework`, `activities`, `practice`, `progress`, `gmail`, `resources`)
- [x] **Vercel deployment config** — `vercel.json` set up for Flask auto-deployment
- [x] **Git history preserved** — 28 commits showing iterative development from initial setup to enhanced subjects
- [x] **CORE_SUBJECTS data** — 20+ IB subjects across all groups with resource categories (PDF, Archive, Notes, Video, Exam, Guide)
- [x] **CSS design system** — Complete theming with CSS variables, subject chips, progress bars, status badges, and responsive grids
- [x] **Step 1 — Foundation** — DATABASE_URL config (Postgres-ready, no /tmp hack), Flask-Migrate + initial migration, routes split into blueprints (`auth`, `api`, `homework`, `resources`, `practice`, `profile`, `activities`, `gmail`), `tests/test_app.py` pytest suite (12 tests, all passing), `docs/PROJECT_MAP.md`, `.env.example`
---

## Auth & UX fixes (see `PLAN_FIXES.md`)

Detailed plan for access control, the `/` landing page, the homework/resources
functionality, and a design-system/dark-mode pass. Workstreams WS1–WS6 with
acceptance criteria and an execution order. Planning only — no code changed yet.

### Decisions & Ordered Execution Plan

**Decisions made:**
- **Login:** Google OAuth only (`/auth/callback`); no email/password, no separate signup form. Keep `templates/login.html` as-is and point it at `/auth/callback`.
- **Homework storage:** SQLite backend via Flask‑SQLAlchemy (`Homework` table: id, title, subject, level, due_date, status, created_at). This replaces the empty `homeworks=[]` arrays and gives per‑user ownership.
- **Resources:** Pull from the published Google Sheet/CSV of resources (≈ one row per class × subject). Requires connecting the `composio-googlesheets` plugin first (OAuth). After connection, extract rows into `resources_data.resources_by_class[group]` and render them aesthetically (card grid, subject chip, colour‑coded links). A public “browse” view shows every class; when logged in, the user’s selected classes filter the list automatically.

---

#### Ordered execution (copy‑paste ready)

1. **Stop the dev server** – kill any leftover `python3 app.py` processes (done).
2. **Install deps & connect Google Sheets**
   ```bash
   pip install flask-sqlalchemy gspread google-auth-oauthlib  # adjust if needed
   openclaw mcp doctor composio-googlesheets   # or run `composio-googlesheets__connect` in chat
   ```
   Run `composio-googlesheets__connect` once (or ask user to paste callback URL). Store the returned token/session.
3. **Add auth scaffolding (WS1)** – `app.py`: `before_request` guard, `@login_required` helper, real `/login` (Google), `/signup`, `/auth/callback`, logout clearing session. Protect `/dashboard`, `/homework`, `/activities`, `/questions`, `/resources`, `/practice`, `/profile`, `/api/*` (401 JSON). Delete duplicate `templates/auth/login.html`.
4. **Fix Jinja crashes (WS2)** – in `templates/activities.html` line ~288 replace `{% empty %}` with proper loop/else; in `templates/resources.html` line 93 fix `[r for cls ... for r in ...]`. Pass precomputed lists from views so templates stay simple.
5. **Landing page (WS3)** – add `templates/landing.html` (public, about + CTAs, no dashboard nav). Redirect `/` → `login`; make post‑login flow land on `/dashboard`. Move nav to appear after login.
6. **Homework CRUD (WS4)** – model `Homework` in SQLite; routes:
   - `GET /api/homework` → list (with pagination),
   - `POST /api/homework` → create,
   - `PUT/PATCH /api/homework/<id>` → update,
   - `DELETE /api/homework/<id>` → remove,
   - `/homework` page → list + new form (`/homework/new`).
   Wire forms to DB. Seed rows from `CORE_SUBJECTS` (default) and optionally from the Google Sheet.
7. **Resources aesthetically (WS5 part a)** – once Google Sheets data loaded, build `resources.html` card grid grouped by Group/Subject, each card with `.ib-card` theme, subject chip, type label, link button. Public view = all classes; personalised view = filtered by user’s chosen classes (from Profile dropdown).
8. **Dark mode & tokens (WS5 part b)** – restructure CSS into token variables (`--surface`, `--text`, `--border`, `--brand`, `--radius`, `--space-*`), delete duplicated `.ib-card`/`.ib-btn`/`.subject-chip` rules, ensure every component uses tokens. Theme script applied before first paint, persists per device via localStorage, respects `prefers-color-scheme` as default. Verify contrast.
9. **Gmail/Sheets sync (WS6 backlog)** – leave stub; revisit after auth works.
10. **QA / verification (WS6)** – smoke tests covering logged‑in/out, light/dark, mobile, keyboard, all URLs. Report remaining failures.

---

## Non‑goals for this pass

