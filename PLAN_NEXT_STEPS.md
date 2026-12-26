# Plan: Full Customize Page Integration

## Overview
Create a unified `/customize` page that brings together all user customization options in one place:
- Profile picture upload/change
- Display name editing
- Theme selection (light/dark/system)
- Classes selection
- Dashboard widget toggles

This will be the destination for the new "Customize" menu item added to the user dropdown.

## Current State Assessment

### Already Existing (no changes needed):
- ✅ Theme customization: `settings.html` + `auth.py` `settings_theme()` endpoint
- ✅ Classes customization: `settings.html` + `auth.py` `settings_classes()` endpoint  
- ✅ Name editing: `settings.html` + `auth.py` `settings_account()` endpoint
- ✅ Profile picture upload: API endpoint + model + base template + settings form
- ✅ Dashboard widget toggles: `dashboard.html` + `api.py` endpoint

### New Required Changes:

#### 1. Create `/customize` Route (`blueprints/auth.py`)
- GET: Show customize form pre-populated with current settings
- POST: Handle all save operations (profile picture, name, theme, classes, widgets)

#### 2. Create `templates/customize.html` (new file)
- Consolidated form with all sections:
  - Profile picture (with preview)
  - Display name
  - Theme picker
  - Classes picker
  - Dashboard widget toggles
- JavaScript to handle form submission and sections

#### 3. Update `/settings` Route
- May redirect to customize or keep both
- Or: make settings a subset/shortcut to customize

#### 4. API Enhancements
- Ensure all existing endpoints still work
- The customize POST will call the same underlying functions as settings endpoints

## Implementation Plan

### Step 1: Add `/customize` Route to `blueprints/auth.py`
- GET route: `@auth_bp.route('/customize', methods=['GET'], endpoint='customize')`
- POST route: `@auth_bp.route('/customize', methods=['POST'], endpoint='customize_save')`
- GET should render `templates/customize.html` with user data
- POST should save all preferences and redirect to `/settings` or `/`

### Step 2: Create `templates/customize.html`
- Extends `base.html`
- Sections:
  1. **Profile** (picture + name)
  2. **Appearance** (theme)
  3. **Subjects** (classes)
  4. **Dashboard** (widget toggles)
- Each section shows current values and has save controls
- JavaScript to handle live previews and form submission

### Step 3: Update `/settings` Route (optional)
- Could redirect to `/customize` for new users
- Or keep both, with settings being a subset

### Step 4: Test and Verify
- All existing functionality works
- New customize page works end-to-end
- Profile picture upload works from both customize and settings pages

## Detailed Changes

### File: `blueprints/auth.py`
Add after `settings_theme()` route (around line 265):
```python
@auth_bp.route('/customize', methods=['GET'], endpoint='customize')
@login_required
def customize():
    """Customize page: all user preferences in one place."""
    user = current_user()
    if user is None:
        return jsonify({'error': 'unauthorized'}), 401
    
    catalogue = subjects()
    groups = _onboarding_groups(catalogue)
    
    return render_template(
        'customize.html',
        user=user,
        groups=groups,
        theme_pref=user.theme_pref or 'system',
        chosen_classes=user.chosen_classes_list or [],
        widget_prefs=user.widget_prefs,
    )

@auth_bp.route('/customize', methods=['POST'], endpoint='customize_save')
@login_required
def customize_save():
    """Save all customization preferences."""
    user = current_user()
    if user is None:
        return jsonify({'error': 'unauthorized'}), 401
    
    # Handle profile picture
    if 'profile_picture' in request.files:
        from security import _save_profile_picture
        result = _save_profile_picture(request.files['profile_picture'], user)
        if result.get('ok'):
            user.profile_picture_url = result['url']
        else:
            return jsonify({'error': result.get('err')}), 400
    
    # Handle name
    name = request.form.get('name') or ''
    if name.strip():
        user.name = name.strip()
    
    # Handle theme
    theme = request.form.get('theme') or ''
    if theme in ('light', 'dark', 'system'):
        user.theme_pref = theme
    
    # Handle classes
    classes = [c for c in request.form.getlist('classes') if c in {s['slug'] for s in subjects()}]
    if classes:
        user.chosen_classes_list = classes
    
    # Handle widget preferences
    widget_prefs = request.form.get('widget_prefs')
    if widget_prefs:
        try:
            import json
            user.widget_prefs = widget_prefs
        except:
            pass
    
    db.session.commit()
    
    return jsonify({'success': True, 'user': user.to_dict()})
```

### File: `templates/customize.html` (NEW)
```html
{% extends "base.html" %}
{% from '_icons.html' import icon %}
{% block title %}Customize{% endblock %}
{% block stylesheets %}
<link rel="stylesheet" href="/static/css/studyhub.css">
{% endblock %}

{% block content %}
<div class="sh-settings">
  <h1 class="sh-heading-1">{{ icon('palette', size=24) }}Customize</h1>
  <p>Personalize your Study Hub experience.</p>

  <!-- Profile section -->
  <section class="sh-settings-section">
    <h2>{{ icon('user', size=20) }}Profile</h2>
    <div class="sh-field">
      <label class="sh-label" for="customize-name">Display name</label>
      <input class="sh-input" id="customize-name" name="name" type="text"
             value="{{ user.name or '' }}"/>
    </div>
    
    <div class="sh-field">
      <label class="sh-label">Profile picture</label>
      {% if user.profile_picture_url %}
        <img src="{{ user.profile_picture_url }}" alt="Profile picture" style="max-width: 100px; border-radius: var(--sh-radius-pill); margin-top: 8px;">
      {% endif %}
      <form method="post" action="/customize" enctype="multipart/form-data" style="margin-top: 12px;">
        <input type="file" name="profile_picture" accept="image/*" style="display: none;" id="customize-pic-input"/>
        <button type="button" class="sh-btn sh-btn--small" style="margin-top: 8px;" onclick="document.getElementById('customize-pic-input').click();">Change</button>
        <p class="sh-text-muted sh-mono" style="font-size: 0.75rem; margin-top: 4px;">PNG, JPG, JPEG, GIF, WebP. Max 20MB.</p>
      </form>
    </div>
  </section>

  <!-- Appearance section -->
  <section class="sh-settings-section">
    <h2>{{ icon('sun', size=20) }}>Appearance</h2>
    <p>Pick your theme. It is saved to your account and applied on every device you sign in on.</p>
    <form method="post" action="/customize" id="theme-form">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>
      <input type="hidden" name="theme" id="customize-theme-value" value="{{ user.theme_pref or 'system' }}"/>
      <div class="sh-theme-picker">
        <button type="button" class="sh-theme-mode{{ ' sh-theme-mode--active' if (user.theme_pref or 'system') == 'light' else '' }}"
                data-sh-theme-mode="light">
          {{ icon('sun', size=18) }}<span>Light</span>
        </button>
        <button type="button" class="sh-theme-mode{{ ' sh-theme-mode--active' if (user.theme_pref or 'system') == 'dark' else '' }}"
                data-sh-theme-mode="dark">
          {{ icon('moon', size=18) }}<span>Dark</span>
        </button>
        <button type="button" class="sh-theme-mode{{ ' sh-theme-mode--active' if (user.theme_pref or 'system') == 'system' else '' }}"
                data-sh-theme-mode="system">
          {{ icon('clock', size=18) }}<span>System</span>
        </button>
      </div>
    </form>
  </section>

  <!-- Subjects section -->
  <section class="sh-settings-section">
    <h2>{{ icon('book', size=20) }}>My classes</h2>
    <p>Choose the IB subjects you're taking. This filters the Resources page. At least one is required.</p>
    
    <div class="sh-field">
      <label class="sh-label" for="customize-class-search">Search subjects</label>
      <input class="sh-input" id="customize-class-search" type="search" placeholder="Filter subjects…"
             aria-controls="customize-subjects" autocomplete="off"/>
    </div>
    
    <div class="sh-subjects" id="customize-subjects">
      {% for group in groups %}
        <div class="sh-subject-group" data-group="{{ group.key }}">
          <h3 class="sh-group-title">{{ group.label }}</h3>
          <div class="sh-subject-grid">
            {% for subject in group.subjects %}
              <label class="sh-subject-card" data-subject="{{ subject.slug | lower }}">
                <input type="checkbox" name="classes" value="{{ subject.slug }}"
                       {% if subject.slug in (user.chosen_classes_list or []) %}checked{% endif %}>
                <span class="sh-subject-card__bd">
                  <span class="sh-subject-card__icon">{{ icon(subject.icon, size=24) }}</span>
                  <span class="sh-subject-card__name">{{ subject.name }}</span>
                </span>
              </label>
            {% endfor %}
          </div>
        </div>
      {% endfor %}
    </div>
    
    <p class="sh-hint">Selected: <strong id="customize-selected-count">{{ (user.chosen_classes_list or [])|length }}</strong> &middot; at least one required</p>
    
    <form method="post" action="/customize">
      <button class="sh-btn sh-btn--primary" type="submit">Save classes</button>
    </form>
  </section>

  <!-- Dashboard section -->
  <section class="sh-settings-section">
    <h2>{{ icon('grid', size=20) }}>Dashboard</h2>
    <p>Choose which widgets to show on your dashboard.</p>
    
    <form method="post" action="/customize" id="widget-form">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>
      <input type="hidden" name="widget_prefs" id="widget-prefs-value"
             value="{{ user.widget_prefs or json.dumps({'show_homework': True, 'show_resources': True, 'show_practice_stats': True}) }}"/>
      
      <div class="sh-field">
        <label class="sh-label">
          <input type="checkbox" name="widget_prefs" value='{"show_homework": true}' 
                 {{ 'checked' if (user.widget_prefs and json.loads(user.widget_prefs).get('show_homework')) else '' }}/>
          Upcoming homework
        </label>
      </div>
      
      <div class="sh-field">
        <label class="sh-label">
          <input type="checkbox" name="widget_prefs" value='{"show_resources": true}' 
                 {{ 'checked' if (user.widget_prefs and json.loads(user.widget_prefs).get('show_resources')) else '' }}/>
          Resources count
        </label>
      </div>
      
      <div class="sh-field">
        <label class="sh-label">
          <input type="checkbox" name="widget_prefs" value='{"show_practice_stats": true}' 
                 {{ 'checked' if (user.widget_prefs and json.loads(user.widget_prefs).get('show_practice_stats')) else '' }}/>
          Practice attempts stats
        </label>
      </div>
      
      <button class="sh-btn sh-btn--primary" type="submit">Save dashboard</button>
    </form>
  </section>
</div>

{% block extra_js %}
<script>
(function () {
  // ---- Theme picker: persist to the account, then apply locally ----
  var themeForm = document.getElementById('theme-form');
  var themeValue = document.getElementById('customize-theme-value');
  var themeButtons = themeForm ? themeForm.querySelectorAll('.sh-theme-mode') : [];
  function setActive(mode) {
    themeButtons.forEach(function (b) {
      var active = b.getAttribute('data-sh-theme-mode') === mode;
      b.classList.toggle('sh-theme-mode--active', active);
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }
  setActive(themeValue ? themeValue.value : 'system');
  themeButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var mode = btn.getAttribute('data-sh-theme-mode');
      if (!mode) return;
      if (themeValue) themeValue.value = mode;
      setActive(mode);
      localStorage.setItem('sh-theme', mode);
      if (window.StudyHub && window.StudyHub.applyTheme) {
        window.StudyHub.applyTheme(mode);
      }
      var tokenEl = document.querySelector('meta[name="csrf-token"]');
      var token = tokenEl ? tokenEl.getAttribute('content') : '';
      window.apiFetch('/customize', {
        method: 'POST',
        body: { theme: mode, csrf_token: token },
      }).then(function (resp) {
        if (!resp.ok) {
          window.showToast('Could not save theme preference.', { type: 'error' });
        }
      });
    });
  });

  // ---- Classes: live search + selected count ----
  var container = document.getElementById('customize-subjects');
  if (!container) return;
  var checkboxes = container.querySelectorAll('input[name="classes"]');
  var countEl = document.getElementById('customize-selected-count');
  var search = document.getElementById('customize-class-search');

  function updateCount() {
    var n = 0;
    checkboxes.forEach(function (cb) {
      if (cb.checked) n += 1;
    });
    if (countEl) countEl.textContent = n;
  }
  checkboxes.forEach(function (cb) { cb.addEventListener('change', updateCount); });
  updateCount();

  if (search) {
    search.addEventListener('input', function (event) {
      var q = event.target.value.toLowerCase();
      container.querySelectorAll('.sh-subject-group').forEach(function (group) {
        var visible = false;
        group.querySelectorAll('.sh-subject-card').forEach(function (card) {
          var match = q === '' || card.textContent.toLowerCase().indexOf(q) !== -1;
          card.style.display = match ? '' : 'none';
          visible = visible || match;
        });
        group.style.display = visible ? '' : 'none';
      });
    });
  }

  // ---- Widget toggles: save on form submit ----
  var widgetForm = document.getElementById('widget-form');
  var widgetValue = document.getElementById('widget-prefs-value');
  if (widgetForm) {
    widgetForm.addEventListener('submit', function (event) {
      // Save widget prefs via API
      var tokenEl = document.querySelector('meta[name="csrf-token"]');
      var token = tokenEl ? tokenEl.getAttribute('content') : '';
      window.apiFetch('/customize', {
        method: 'POST',
        body: { widget_prefs: widgetValue.value, csrf_token: token },
      }).then(function (resp) {
        if (!resp.ok) {
          window.showToast('Could not save dashboard preferences.', { type: 'error' });
        }
      });
    });
  }
})();
</script>
{% endblock %}
{% endblock %}
```

### File: `app.py` (minor update)
- Ensure `profile_picture_url` is in context processor (already done by subagent)

### File: `blueprints/api.py` (if separate, or use auth.py endpoints)
- The customize POST will reuse the same logic as settings endpoints

## Priority
1. Create `templates/customize.html` 
2. Add `/customize` routes to `blueprints/auth.py`
3. Test end-to-end functionality
4. Verify all existing functionality still works