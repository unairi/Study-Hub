# Study Hub — Project Map

## How to run

**Local development:**
```bash
# Copy env example
cp .env.example .env
# Edit .env if you want to override SECRET_KEY or DATABASE_URL

# Install deps
pip install -r requirements.txt

# Run
python3 app.py
# → http://localhost:5000
```

**Tests:**
```bash
source .venv/bin/activate   # if using the venv
pytest
```

**Database migrations (Flask-Migrate):**
```bash
flask db init        # once
flask db migrate     # after model changes
flask db upgrade     # apply migrations
```

## Environment variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `SECRET_KEY` | Session signing key | `dev-secret-key-change-in-production` |
| `DATABASE_URL` | SQLAlchemy DB URI (Postgres or SQLite) | `instance/study_hub.db` |
| `FLASK_ENV` | Flask environment | `development` |
| `VERCEL` | Set to `1` on Vercel | unset |

## Route table

### Public
| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Landing page (redirects to dashboard if logged in) |
| `/login` | GET | Sign in page |
| `/signup` | GET | Sign up page (renders login template) |
| `/auth/callback` | GET | Auth callback (demo sign-in stub) |

### Protected (require login)
| Route | Method | Purpose |
|-------|--------|---------|
| `/dashboard` | GET | Dashboard |
| `/homework` | GET | Homework list |
| `/homework/new` | GET, POST | New homework form |
| `/activities` | GET | Activities page |
| `/questions` | GET | Questions page |
| `/resources` | GET | Resources listing |
| `/practice` | GET | Practice questions |
| `/profile` | GET | User profile |
| `/gmail/connect` | GET | Gmail connect page |

### API (JSON, require login)
| Route | Method | Purpose |
|-------|--------|---------|
| `/api/homework` | GET, POST | List / create homework |
| `/api/homework/<id>` | GET, PUT, PATCH, DELETE | Read / update / delete homework |
| `/api/practice/questions` | GET | Practice questions (stub: empty list) |
| `/api/user/classes` | POST | Save user's chosen classes |

### Logout
| Route | Method | Purpose |
|-------|--------|---------|
| `/logout` | GET | Clear session, redirect to landing |

## Models

**`User`** (`models.py`)
- `id`, `email` (unique), `name`, `chosen_classes` (JSON text), `provider`, `created_at`
- Properties: `homeworks`, `homework_count`, `chosen_classes_list`

**`Homework`** (`models.py`)
- `id`, `user_id`, `title`, `subject`, `level`, `due_date`, `status`, `description`, `priority`, `assessment_type`, `created_at`, `updated_at`
- Properties: `is_overdue`, `progress`
- Method: `to_dict()`

## Blueprints

Route definitions live in `blueprints/*.py`, registered via `blueprints/__init__.py`:

| Module | Blueprint | Routes |
|--------|-----------|--------|
| `blueprints/auth.py` | `auth_bp` | `/login`, `/logout`, `/signup`, `/auth/callback` |
| `blueprints/homework.py` | `homework_bp` | `/dashboard`, `/homework`, `/homework/new` |
| `blueprints/resources.py` | `resources_bp` | `/resources` |
| `blueprints/practice.py` | `practice_bp` | `/practice`, `/questions` |
| `blueprints/profile.py` | `profile_bp` | `/profile` |
| `blueprints/activities.py` | `activities_bp` | `/activities` |
| `blueprints/gmail.py` | `gmail_bp` | `/gmail/connect` |
| `blueprints/api.py` | `api_bp` | `/api/homework`, `/api/homework/<id>`, `/api/practice/questions`, `/api/user/classes` |

## Templates

Located in `templates/`. Base layout: `templates/base.html`. Page templates extend `base.html` and override `{% block content %}`, `{% block title %}`, `{% block extra_css %}`, `{% block extra_js %}`.

Templates use hardcoded `href="/..."` URLs (not `url_for`).

## Static assets

- `static/css/ib-theming.css` — legacy design system (still loaded for pages not yet migrated)
- `static/css/studyhub.css` — new paper-notebook design system (step 3)
- `static/fonts/` — self-hosted web fonts (step 3)
- `static/icons.svg` — icon sprite (step 3)
- `static/js/app.js` — drawer, user menu, toast, apiFetch helper (step 3)

## Data

Content pack (Step 4), all under `content/` and loaded/cached by `content_loader.py`:

- `content/subjects.json` — canonical subject catalogue. Each subject: `slug`, `name`, `group` (1–5 or `core`), `level` (`hl`/`sl`/`both`/`core`), `icon`. `chosen_classes` stores slugs. Covers every subject in `resources_data.py` plus DP core (TOK/EE/CAS).
- `content/resources.json` — resources / past papers using fixed type taxonomy: `guides`, `notes`, `past-papers`, `practice`, `videos`, `templates`, `reference`. Each resource: `title`, `url` (https://), `type`, optional `notes`, `source`. Every subject has at least guides, notes and past-papers. All links live-checked via `scripts/link_check.py` (zero dead links).
- `content/practice.json` — per subject ~16 questions (`id`, `topic`, `type mcq|short`, `prompt`, `options` for mcq, `answer`, `explanation`, `marks`) plus 2–3 exam blueprints (`id`, `title`, `paper`, `minutes`, `question_ids`).
- `content_loader.py` — cached helpers: `subjects()`, `subject(slug)`, `resources(slug=None, type=None)`, `RESOURCE_TYPES` / `resource_types()` (ordered slug/label/icon matching `docs/DESIGN.md` icon list), `practice_for(slug)`, `exam(slug, exam_id)`, `exams_for(slug)`.
- `scripts/link_check.py` — validates every resource URL starts with `https://` and resolves (HTTP 2xx). Reports zero dead links on success.

## Database

Local dev: SQLite at `instance/study_hub.db`.  
Production (Vercel): Postgres via `DATABASE_URL` (Neon via Vercel Marketplace).

## Conventions

- New pages use `static/css/studyhub.css` tokens/components (see `docs/DESIGN.md`)
- Legacy pages still use `static/css/ib-theming.css` (to be removed in step 13)
- No Google OAuth anywhere — accounts are email + password
- No footer / copyright on any page
- Product name: "Study Hub by Unai"
