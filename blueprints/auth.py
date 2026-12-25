"""Auth blueprint: email/password signup, login, logout, onboarding.

No Google OAuth. No demo student. All state-changing routes are CSRF-protected
via the ``require_csrf`` hook registered in ``app.py``.
"""

from urllib.parse import urlparse

from flask import Blueprint, flash, render_template, request, session, redirect, url_for

from content_loader import subject_groups, subjects
from models import db, User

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
            classes = [c for c in request.form.getlist('classes') if c in valid_slugs]
            if not classes:
                flash('Pick at least one class to continue.', 'error')
                return render_template(
                    'onboarding.html',
                    step='2',
                    draft=draft,
                    groups=groups,
                    subjects_by_slug=subjects_by_slug,
                    user=user,
                )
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
