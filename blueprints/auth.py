"""Auth blueprint: email/password signup, login, logout, onboarding.

No Google OAuth. No demo student. All state-changing routes are CSRF-protected
via the ``require_csrf`` hook registered in ``app.py``.
"""

from urllib.parse import urlparse
import os
from werkzeug.utils import secure_filename

from flask import Blueprint, flash, jsonify, render_template, request, session, redirect, url_for

from content_loader import subject_groups, subjects
from models import db, User
from security import (
    change_email,
    change_password,
    current_user,
    delete_account,
    login_required,
)

auth_bp = Blueprint('auth', __name__)

PASSWORD_MIN_LENGTH = 8

# Order the IB groups are presented in during onboarding.
ONBOARDING_GROUP_ORDER = ['1', '2', '3', '4', '5', 'core']


def _onboarding_groups(catalogue):
    """Return catalogue subjects grouped by IB group, in display order."""
    groups = subject_groups()
    by_group: dict[str, list[dict]] = {}
    for subject in catalogue:
        by_group.setdefault(str(subject.get('group')), []).append(subject)
    ordered = []
    for key in ONBOARDING_GROUP_ORDER:
        if key in by_group:
            ordered.append({
                'key': key,
                'label': groups.get(key, key),
                'subjects': sorted(by_group[key], key=lambda s: s['name']),
            })
    return ordered


def _onboarding_step(draft, step):
    """Resolve the onboarding step to show, never allowing steps to be skipped."""
    if step not in ('1', '2', '3'):
        step = '1' if not draft.get('name') else ('2' if not draft.get('classes') else '3')
    if step == '2' and not draft.get('name'):
        step = '1'
    if step == '3' and not draft.get('classes'):
        step = '2'
    return step


def _is_safe_next(next_url):
    """Return True only for relative paths starting with a single '/'."""
    if not next_url or not isinstance(next_url, str):
        return False
    if not next_url.startswith('/'):
        return False
    if next_url.startswith('//'):
        return False
    return urlparse(next_url).scheme == ''


def _resolve_next(next_url, default='/dashboard'):
    """Return a validated relative next path, falling back to ``default``."""
    return next_url if _is_safe_next(next_url) else default


def _redirect_after_login(user, next_url):
    """After login/signup: incomplete onboarding -> /onboarding, else -> next or /dashboard."""
    if not user.onboarding_complete:
        return redirect('/onboarding')
    return redirect(_resolve_next(next_url) or '/dashboard')


@auth_bp.route('/login', methods=['GET', 'POST'], endpoint='login')
def login():
    next_url = _resolve_next(request.args.get('next') or request.form.get('next'))

    if request.method == 'GET' and session.get('user_id'):
        return redirect('/dashboard')

    if request.method == 'GET':
        return render_template('login.html', mode='login', next_url=next_url)

    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        # One generic error whether the email exists or the password is wrong.
        flash('Email or password is incorrect.', 'error')
        return render_template('login.html', mode='login', next_url=next_url), 400

    session['user_id'] = user.id
    session['user_name'] = user.name or ''
    session['user_email'] = user.email
    session.permanent = bool(request.form.get('remember'))
    flash('Welcome back.', 'success')
    return _redirect_after_login(user, next_url)


@auth_bp.route('/signup', methods=['GET', 'POST'], endpoint='signup')
def signup():
    next_url = _resolve_next(request.args.get('next') or request.form.get('next'))

    if request.method == 'GET' and session.get('user_id'):
        return redirect('/dashboard')

    if request.method == 'GET':
        return render_template('login.html', mode='signup', next_url=next_url)

    email = (request.form.get('email') or '').strip().lower()
    name = (request.form.get('name') or '').strip() or None
    password = request.form.get('password') or ''
    confirm = request.form.get('confirm') or ''

    if (
        not email
        or len(password) < PASSWORD_MIN_LENGTH
        or password != confirm
    ):
        # Generic error: does not reveal whether the email is taken.
        flash('Please check your email and password and try again.', 'error')
        return render_template('login.html', mode='signup', next_url=next_url), 400

    if User.query.filter_by(email=email).first():
        flash('Please check your email and password and try again.', 'error')
        return render_template('login.html', mode='signup', next_url=next_url), 400

    user = User(email=email, name=name, onboarding_complete=False)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    session['user_id'] = user.id
    session['user_name'] = user.name or ''
    session['user_email'] = user.email
    session.permanent = bool(request.form.get('remember'))
    flash('Account created. Welcome to Study Hub.', 'success')
    return _redirect_after_login(user, next_url)


@auth_bp.route('/logout', methods=['POST'], endpoint='logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@auth_bp.route('/profile', methods=['GET'], endpoint='profile')
@login_required
def profile_redirect():
    """/profile has been replaced by /settings."""
    return redirect(url_for('auth.settings'))


@auth_bp.route('/settings', methods=['GET'], endpoint='settings')
@login_required
def settings():
    """Settings page: account, classes, appearance, sign out, danger zone."""
    user = current_user()
    if user is None:
        # Session refers to a missing account; treat as logged out.
        session.clear()
        return redirect(url_for('auth.login'))

    catalogue = subjects()
    groups = _onboarding_groups(catalogue)
    return render_template(
        'settings.html',
        user=user,
        groups=groups,
    )


@auth_bp.route('/settings/account', methods=['POST'], endpoint='settings_account')
@login_required
def settings_account():
    """Update display name / email, or change password (password-confirmed)."""
    user = current_user()
    if user is None:
        session.clear()
        return redirect(url_for('auth.login'))

    action = (request.form.get('action') or '').strip()

    if action == 'change_password':
        current_password = request.form.get('current_password') or ''
        new_password = request.form.get('new_password') or ''
        confirm = request.form.get('confirm_password') or ''
        if not user.check_password(current_password):
            flash('Current password is incorrect.', 'error')
            return redirect(url_for('auth.settings'))
        if len(new_password) < PASSWORD_MIN_LENGTH:
            flash('New password must be at least 8 characters.', 'error')
            return redirect(url_for('auth.settings'))
        if new_password != confirm:
            flash('New password and confirmation do not match.', 'error')
            return redirect(url_for('auth.settings'))
        change_password(user, new_password)
        flash('Password changed.', 'success')

    elif action == 'update_account':
        name = (request.form.get('name') or '').strip() or None
        new_email = (request.form.get('email') or '').strip().lower()
        current_password = request.form.get('current_password') or ''
        if not new_email:
            flash('Email is required.', 'error')
            return redirect(url_for('auth.settings'))
        ok, err = change_email(user, new_email, current_password)
        if not ok:
            flash(err or 'Could not update email.', 'error')
            return redirect(url_for('auth.settings'))
        user.name = name
        db.session.commit()
        session['user_name'] = user.name or ''
        session['user_email'] = user.email
        flash('Account updated.', 'success')

    else:
        flash('Invalid request.', 'error')

    return redirect(url_for('auth.settings'))


@auth_bp.route('/settings/classes', methods=['POST'], endpoint='settings_classes')
@login_required
def settings_classes():
    """Save the user's chosen classes (min 1, catalogue slugs only)."""
    user = current_user()
    if user is None:
        session.clear()
        return redirect(url_for('auth.login'))

    catalogue = subjects()
    valid_slugs = {s['slug'] for s in catalogue}
    classes = [c for c in request.form.getlist('classes') if c in valid_slugs]
    if not classes:
        flash('Pick at least one class to continue.', 'error')
        return redirect(url_for('auth.settings'))
    user.chosen_classes_list = classes
    db.session.commit()
    flash('Classes saved.', 'success')
    return redirect(url_for('auth.settings'))


@auth_bp.route('/settings/theme', methods=['POST'], endpoint='settings_theme')
@login_required
def settings_theme():
    """Persist the user's theme preference (light / dark / system)."""
    user = current_user()
    if user is None:
        return jsonify({'error': 'unauthorized'}), 401

    data = request.get_json(silent=True) or {}
    theme = (data.get('theme') or request.form.get('theme') or '').strip()
    if theme not in ('light', 'dark', 'system'):
        return jsonify({'error': 'Invalid theme.'}), 400
    user.theme_pref = theme
    db.session.commit()
    return jsonify({'success': True, 'theme': theme})


@auth_bp.route('/customize', methods=['GET'], endpoint='customize')
@login_required
def customize():
    """Customize page: all user preferences in one place."""
    user = current_user()
    if user is None:
        session.clear()
        return redirect(url_for('auth.login'))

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
        session.clear()
        return redirect(url_for('auth.login'))

    # Handle profile picture
    if 'profile_picture' in request.files:
        from security import _save_profile_picture
        result = _save_profile_picture(request.files['profile_picture'], user)
        if result.get('ok'):
            user.profile_picture_url = result['url']
        else:
            flash(result.get('err', 'Could not save profile picture.'), 'error')

    # Handle name
    name = (request.form.get('name') or '').strip()
    if name:
        user.name = name

    # Handle theme
    theme = (request.form.get('theme') or '').strip()
    if theme in ('light', 'dark', 'system'):
        user.theme_pref = theme

    # Handle classes
    catalogue = subjects()
    valid_slugs = {s['slug'] for s in catalogue}
    classes = [c for c in request.form.getlist('classes') if c in valid_slugs]
    if classes:
        user.chosen_classes_list = classes

    # Handle widget preferences
    widget_prefs = (request.form.get('widget_prefs') or '').strip()
    if widget_prefs:
        try:
            import json
            user.widget_prefs = widget_prefs
        except (ValueError, TypeError):
            pass

    db.session.commit()
    flash('Changes saved.', 'success')
    return redirect(url_for('auth.settings'))


def _save_profile_picture(file_storage, user):
    """Save an uploaded profile picture and return the URL.

    Saves to ``static/profile_pictures/`` with a unique filename.
    Returns the static URL path (e.g. ``/static/profile_pictures/xxx.jpg``).
    """
    if not file_storage or not file_storage.filename:
        return None
    # Allow common image types only
    allowed = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
    if ext not in allowed:
        return None
    # Generate a unique filename based on user id and a timestamp/uuid
    filename = f'user_{user.id}_profile.{ext}'
    # Use a simple approach: append a random suffix to avoid collisions
    import uuid
    filename = f'user_{user.id}_{uuid.uuid4().hex[:8]}_profile.{ext}'
    upload_dir = os.path.join('static', 'profile_pictures')
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file_storage.save(filepath)
    # Return a URL that works both locally and on Vercel.
    # On Vercel, static files are served from the root /static/... path.
    return f'/static/profile_pictures/{filename}'


@auth_bp.route('/settings/profile-picture', methods=['POST'], endpoint='settings_profile_picture')
@login_required
def settings_profile_picture():
    """Handle profile picture upload.

    Expects a multipart/form-data POST with a file field named ``profile_picture``.
    Returns JSON with the picture URL or error status.
    """
    user = current_user()
    if user is None:
        return jsonify({'error': 'unauthorized'}), 401

    file_storage = request.files.get('profile_picture')
    url = _save_profile_picture(file_storage, user)
    if url is None:
        return jsonify({'error': 'Invalid or missing file.'}), 400

    user.profile_picture_url = url
    db.session.commit()
    return jsonify({'success': True, 'url': url})


@auth_bp.route('/settings/delete', methods=['POST'], endpoint='settings_delete')
@login_required
def settings_delete():
    """Delete the account after typed email confirmation, then log out."""
    user = current_user()
    if user is None:
        session.clear()
        return redirect(url_for('auth.login'))

    confirm_email = (request.form.get('email') or '').strip().lower()
    if confirm_email != (user.email or '').lower():
        flash("The email address doesn't match your account.", 'error')
        return redirect(url_for('auth.settings'))

    ok, err = delete_account(user, confirm_email=confirm_email)
    if not ok:
        flash(err or 'Could not delete account.', 'error')
        return redirect(url_for('auth.settings'))

    session.clear()
    flash('Your account has been deleted.', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/onboarding', methods=['GET', 'POST'], endpoint='onboarding')
def onboarding():
    """Onboarding wizard: name, then class picker, then confirmation.

    Draft answers live in the session so a refresh mid-wizard keeps them.
    Works without JavaScript: every step transition is a server-side POST.
    """
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login', next='/onboarding'))

    user = db.session.get(User, user_id)
    if user is None:
        # Session refers to a missing account; treat as logged out.
        session.clear()
        return redirect(url_for('auth.login'))

    if user.onboarding_complete:
        return redirect(url_for('homework.dashboard'))

    draft = session.setdefault('onboarding_draft', {'name': '', 'classes': []})
    if not draft.get('name') and user.name:
        draft['name'] = user.name
    # Pre-select user's previously chosen classes if draft is empty
    if not draft.get('classes') and user.chosen_classes_list:
        draft['classes'] = list(user.chosen_classes_list)
    session['onboarding_draft'] = draft  # mark nested mutation as modified

    catalogue = subjects()
    valid_slugs = {s['slug'] for s in catalogue}
    subjects_by_slug = {s['slug']: s['name'] for s in catalogue}
    groups = _onboarding_groups(catalogue)
    step = _onboarding_step(draft, request.args.get('step', ''))

    if request.method == 'POST':
        form_step = (request.form.get('onboarding_step') or '').strip()
        action = (request.form.get('action') or '').strip()

        if form_step == '1' and action in ('next', 'back'):
            name = (request.form.get('name') or '').strip()
            if action == 'next':
                if not name:
                    flash('Please tell us your name before continuing.', 'error')
                    return render_template(
                        'onboarding.html',
                        step='1',
                        draft=draft,
                        groups=groups,
                        subjects_by_slug=subjects_by_slug,
                        user=user,
                    )
                draft['name'] = name
                session['onboarding_draft'] = draft
                session.modified = True
                return redirect(url_for('auth.onboarding') + '?step=2')
            return redirect(url_for('auth.onboarding') + '?step=1')

        if form_step == '2' and action == 'back':
            return redirect(url_for('auth.onboarding') + '?step=1')

        if form_step == '2' and action == 'next':
            # Get selected classes from form checkboxes
            selected = [c for c in request.form.getlist('classes') if c in valid_slugs]
            
            # Apply level selection from radio buttons
            # Build a slug-to-level mapping from the catalogue
            catalogue = subjects()
            level_map = {s['slug']: s['level'] for s in catalogue}
            
            # Adjust class slugs based on level selection from radio buttons
            classes = []
            for slug in selected:
                level = level_map.get(slug)
                # If a level radio was explicitly selected for this slug
                radio_key_prefix = 'level_' + slug
                radio_value = request.form.get(radio_key_prefix)
                if radio_value in ('hl', 'sl'):
                    # Use the selected level to determine the final slug
                    if level == 'both':
                        # For "both" subjects, the radio selection determines the level
                        # Keep slug as-is but we track the choice
                        pass  # Store slug as-is for backward compatibility
                    elif level == 'hl' or level == 'sl':
                        # For hl/sl subjects, ensure slug reflects the selected level
                        if radio_value == 'hl' and not slug.endswith('-hl'):
                            slug = slug + '-hl'
                        elif radio_value == 'sl' and not slug.endswith('-sl'):
                            slug = slug + '-sl'
                classes.append(slug)
            
            if not classes and not draft.get('classes'):
                flash('Pick at least one class to continue.', 'error')
                return render_template(
                    'onboarding.html',
                    step='2',
                    draft=draft,
                    groups=groups,
                    subjects_by_slug=subjects_by_slug,
                    user=user,
                )
            elif not classes and draft.get('classes'):
                # Use draft classes if form has none (e.g., returning user)
                classes = draft['classes']
            
            draft['classes'] = classes
            session['onboarding_draft'] = draft
            session.modified = True
            return redirect(url_for('auth.onboarding') + '?step=3')

        if form_step == '3' and action == 'back':
            return redirect(url_for('auth.onboarding') + '?step=2')

        if form_step == '3' and action == 'finish':
            classes = [c for c in draft.get('classes', []) if c in valid_slugs]
            user.name = (draft.get('name') or '').strip() or user.name
            user.chosen_classes_list = classes
            user.onboarding_complete = True
            db.session.commit()
            session['user_name'] = user.name
            session.pop('onboarding_draft', None)
            session.modified = True
            flash("You're all set — here's your dashboard.", 'success')
            return redirect(url_for('homework.dashboard'))

    return render_template(
        'onboarding.html',
        step=step,
        draft=draft,
        groups=groups,
        subjects_by_slug=subjects_by_slug,
        user=user,
    )
