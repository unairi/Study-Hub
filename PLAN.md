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
- [ ] **Complete Flask app factory** — Add `create_app()` or app initialization in `app.py` that registers all blueprints and sets up routes
- [ ] **Authentication system** — Implement user login/register flow (currently login template exists but no auth logic)
- [ ] **Gmail OAuth integration** — Connect composio-gmail for auto-discovery of Google Sheets from emails
- [ ] **Google Sheets API** — Set up Sheets discovery and resource sync from email attachments/links
- [ ] **Homework API endpoints** — Implement `/api/homework` CRUD operations and progress tracking
- [ ] **Practice questions API** — Implement `/api/practice/questions` generation and filtering
- [ ] **Progress tracking** — Add subject-level progress calculations and visualization

---

## Up Next (Prioritized)

- [ ] **Create Flask app factory** in `app.py` — Initialize app with all blueprints registered, login manager, and basic context processors. This is the foundation for all other features.
- [ ] **Implement authentication routes** — Add `/login`, `/logout`, `/register` routes using the existing templates and blueprint structure.
- [ ] **Set up Gmail MCP connection** — Connect composio-gmail via OpenClaw settings to enable OAuth flow for Sheets auto-discovery.
- [ ] **Build homework API routes** — Implement the homework management API (create, read, update, mark complete) connecting to the homework template.
- [ ] **Connect Gmail OAuth and test sync** — After auth is working, connect the Gmail integration and test that Sheets are discovered from emails.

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