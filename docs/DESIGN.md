# Study Hub — Design System

Paper notebook. Warm paper, ink text, one highlighter accent, stamp green,
serif headings + humanist sans + mono labels. Self-hosted fonts, no Google
Fonts link, no emoji as UI icons, no purple gradients, no glassmorphism, no
giant rounded stat tiles.

This document is the reference for every step after Step 3. Legacy pages still
use `static/css/ib-theming.css`; it is loaded first and aliased into the new
palette by `static/css/studyhub.css` (compatibility layer). `ib-theming.css`
is deleted in step 13.

## Files

| File | Purpose |
|---|---|
| `static/css/studyhub.css` | Design system tokens + components (new pages) |
| `static/css/ib-theming.css` | Legacy design system (loaded temporarily, deleted step 13) |
| `static/fonts/*.woff2` | Self-hosted Fraunces + Instrument Sans |
| `static/icons.svg` | Icon sprite (outline, 24×24, stroke 2) |
| `templates/_icons.html` | Jinja macro `icon(name, size=20)` |
| `static/js/app.js` | Drawer, user menu, toast, `window.apiFetch`, theme UI |
| `templates/base.html` | App shell (header, drawer, user menu, theme toggle, no footer) |

## Theme

Theme is controlled by `data-theme="light" \| "dark"` on `<html>`, set by a
synchronous pre-paint script in `base.html` before first paint (no flash of the
wrong theme).

- Pre-paint reads `localStorage` key **`sh-theme`** (`light` \| `dark` \|
  `system`), falls back to `system`, resolves `system` against
  `prefers-color-scheme`, and writes `data-theme` + `data-sh-theme-mode`.
- `window.StudyHub.applyTheme(mode)` / `cycleTheme()` keep the UI in sync at
  runtime; `system` re-resolves when the OS preference changes.
- Persisted per device in localStorage now; posted to the user's account
  preference in step 11.
- Dark: warm charcoal surface (`#211C17`), cream text (`#F3EFE4`), accents
  toned for contrast.

Light palette (CSS custom properties, prefixed `sh-`):

| Token | Value | Role |
|---|---|---|
| `--sh-surface` | `#FBF9F4` | warm paper background |
| `--sh-surface-secondary` | `#F2ECE0` | slightly darker paper |
| `--sh-surface-hover` | `#E8DFCE` | hover state |
| `--sh-text` | `#232E3A` | ink / navy body text |
| `--sh-text-secondary` | `#4A5560` | |
| `--sh-text-muted` | `#8A8F98` | pencil grey |
| `--sh-text-inverse` | `#FBF9F4` | |
| `--sh-accent` | `#D97706` | highlighter orange (loud accent) |
| `--sh-accent-hover` | `#B45309` | |
| `--sh-accent-bg` | `#FDF3E2` | |
| `--sh-stamp` | `#3F8A57` | stamp green (success) |
| `--sh-stamp-bg` | `#E3F0E8` | |
| `--sh-stamp-text` | `#2E6A44` | |
| `--sh-danger` | `#C0504A` | |
| `--sh-danger-bg` | `#FBECEA` | |
| `--sh-border` | `#D8CEBD` | |
| `--sh-border-focus` | `#D97706` | |
| `--sh-shadow-sm/md/lg` | — | paper-like soft shadows |

Dark palette overrides all colours under `[data-theme="dark"]` (see
`studyhub.css`); accents are toned up (`#FB923C`, `#6FB07E`) for contrast on
warm charcoal.

## Type scale

| Token | Size | Use |
|---|---|---|
| `--sh-text-xs` | 0.75rem (12px) | labels, chips |
| `--sh-text-sm` | 0.875rem (14px) | body small, meta |
| `--sh-text-base` | 1rem (16px) | body |
| `--sh-text-lg` | 1.125rem (18px) | |
| `--sh-text-xl` | 1.25rem (20px) | |
| `--sh-text-2xl` | 1.5rem (24px) | headings |
| `--sh-text-3xl` | 2rem (32px) | display headings |
| `--sh-text-4xl` | 2.75rem (44px) | wordmark |

Fonts (self-hosted woff2 in `static/fonts/`):

- Headings: **Fraunces** (serif) — `var(--sh-font-serif)`
- Body: **Instrument Sans** (humanist sans) — `var(--sh-font-sans)`
- Labels/dates/metadata: mono — `var(--sh-font-mono)` (ui-monospace → SF Mono
  → Menlo → monospace)

## Spacing, radius, borders, shadows

- Spacing: 4px grid, `--sh-space-1` (4px) … `--sh-space-16` (64px).
- Radius: `--sh-radius-sm` 6px, `--sh-radius` 10px, `--sh-radius-md` 14px,
  `--sh-radius-lg` 18px, `--sh-radius-pill` 999px.
- Borders: `1px solid var(--sh-border)`; focus `--sh-border-focus`.
- Minimum touch target: `--sh-touch-target: 44px`.
- Respect `prefers-reduced-motion` (all transitions/animations disabled).

## Components

**Buttons — `.sh-btn`** with modifiers `.sh-btn--primary`, `.sh-btn--secondary`,
`.sh-btn--ghost`, `.sh-btn--danger`, `.sh-btn--sm`, `.sh-btn--block`.
Primary is highlighter orange with white text; danger is stamp-red; ghost is
barely there; secondary is outline.

**Forms — `.sh-label`, `.sh-field`, `.sh-input`, `.sh-select`, `.sh-textarea`**.
Labels are bold sentence case; inputs have a subtle focus ring.

**Card — `.sh-card`** (bordered paper sheet), `.sh-card--raised`.

**Chip / tag — `.sh-chip` / `.sh-tag`** (small, bold, pill). **Stamp —
`.sh-stamp`** (stamp green border + background) for success labels.

**Tabs — `.sh-tabs` + `.sh-tab` / `.sh-tab--active`.**

**Modal — `.sh-modal-backdrop` + `.sh-modal`** (centred, max 520px,
max-height 90vh) and `.sh-modal--sheet` (bottom sheet). Close via
`.sh-modal-close` or Esc (handled in page JS).

**Toast — `window.showToast(message, {type, duration})`**; `.sh-toast`,
`.sh-toast--success`, `.sh-toast--error` at bottom-right.

**Empty state — `.sh-empty` + `.sh-empty-title`.**

**Badge — `.sh-badge`.**

**Rule line — `.sh-rule`.**

## Icon sprite

`static/icons.svg` — Lucide-style outline symbols, `viewBox="0 0 24 24"`,
`stroke-width="2"`, round caps/joins, `stroke="currentColor"`.

Macro (from `templates/_icons.html`):

```
{{ icon('home') }}               # 20×20
{{ icon('settings', size=24) }}
{{ icon('log-out', cls='sh-icon--large') }}
```

Required icons (symbol ids):

`home`, `book`, `notebook`, `pencil`, `check`, `clock`, `calendar`,
`settings`, `menu`, `x`, `sun`, `moon`, `log-out`, `user`, `search`, `filter`,
`external-link`, `chevron-left`, `chevron-right`, `plus`, `trash`, `edit`,
`alert`, `guide`, `notes`, `past-paper`, `practice`, `video`, `template`,
`formula`.

## Shell (`base.html`)

- `<title>` ends with "– Study Hub by Unai"; wordmark "Study Hub" + small "by
  Unai"; product name "Study Hub by Unai" everywhere.
- `<meta name="csrf-token">` is rendered; `window.apiFetch` adds the
  `X-CSRF-Token` header (CSRF enforced by `security.require_csrf` on
  POST/PUT/PATCH/DELETE).
- **No footer and no copyright line on any page.**
- **Logged-in desktop:** top bar: wordmark → nav links with icons
  (Dashboard, Homework, Resources, Practice, Settings) → theme toggle → user
  menu (avatar + name → Settings, Sign out as a POST form with CSRF token).
- **Logged-in mobile:** compact header: wordmark + hamburger → slide-in drawer
  (overlay, Esc to close, focus trap inside the panel, scroll lock on `<html>`)
  with the same links, Light/Dark/System theme buttons, Settings, Sign out.
- **Logged-out:** minimal header: wordmark + Sign in + Sign up.
- Below ~1100px header width the drawer replaces the nav (container query).
- `aria-current="page"` marks the active link; `aria-expanded`/`hidden` manage
  the user menu; drawer uses `data-open`.

## Compatibility layer (temporary)

`studyhub.css` aliases legacy variables so un-migrated pages (still on
`ib-theming.css`) render in the paper theme instead of breaking:

`--ib-blue`, `--ib-light-blue`, `--ib-dark-blue`, `--ib-yellow`,
`--ib-light-yellow`, `--ib-dark-yellow`, `--ib-gray-*` (10…900),
`--ib-success`, `--ib-danger`, `--ib-warning`, `--ib-info`,
`--ib-border-radius`, `--ib-shadow-*`, `--ib-font-family`,
`--ib-font-size-base`, `--surface`, `--text`, `--border`, `--brand`, `--muted`
— plus warm subject accents (`--subject-math`, … `--subject-core-bg`) with no
purple.

`ib-theming.css` remains loaded for legacy pages until step 13 deletes it;
new pages load `studyhub.css` only.

## Usage rules

1. New pages: `studyhub.css` only, component classes above, icons via the macro.
2. No emoji as UI icons; no purple gradients; no glassmorphism; no giant
   rounded stat tiles.
3. Keep everything working at 360px, 768px and 1440px in light and dark.
4. Dark mode via `data-theme` only — no `prefers-color-scheme` component CSS.
5. When deleting `ib-theming.css` (step 13), remove the compatibility aliases
   from `studyhub.css` too.
