"""Security and authentication for Study Hub.

Session-based email/password auth, CSRF protection, and account-management
helpers used by the auth blueprint and later steps (Settings, etc.).
"""

import secrets
from functools import wraps

import flask
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User


def login_required(f):
    """Decorator to require login for a route."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not flask.session.get('user_id'):
            next_url = flask.request.full_path
            return flask.redirect(flask.url_for('auth.login', next=next_url))
        return f(*args, **kwargs)

    return decorated_function


def api_unauthorized(f):
    """Decorator to return 401 JSON for API endpoints when not authenticated."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not flask.session.get('user_id'):
            return flask.jsonify({'error': 'unauthorized'}), 401
        return f(*args, **kwargs)

    return decorated_function


def optionally_login_required(f):
    """Decorator: login required for HTML routes, 401 JSON for API routes."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        has_session = bool(flask.session.get('user_id'))
        path = flask.request.path

        # API endpoints: always return 401 JSON if not authenticated
        if path.startswith('/api/'):
            if not has_session:
                return flask.jsonify({'error': 'unauthorized'}), 401
            return f(*args, **kwargs)

        # HTML routes: redirect to login if not authenticated
        if not has_session:
            next_url = flask.request.full_path
            return flask.redirect(flask.url_for('auth.login', next=next_url))

        return f(*args, **kwargs)

    return decorated_function


def current_user():
    """Return the logged-in User model instance, or None."""
    user_id = flask.session.get('user_id')
    if not user_id:
        return None
    return db.session.get(User, user_id)


# ---------------------------------------------------------------------------
# CSRF protection
# ---------------------------------------------------------------------------

def csrf_token():
    """Return the current CSRF token, generating and storing one if needed.

    Bound to the session so it travels with the session cookie. Safe to call
    from Jinja templates (registered as a Jinja global in ``app.py``).
    """
    token = flask.session.get('csrf_token')
    if not token:
        token = secrets.token_hex(32)
        flask.session['csrf_token'] = token
    return token


def _read_csrf_token():
    """Read the CSRF token from a form field or the X-CSRF-Token header."""
    if flask.request.form and flask.request.form.get('csrf_token'):
        return flask.request.form.get('csrf_token')
    return flask.request.headers.get('X-CSRF-Token')


def require_csrf(app):
    """Register a before_request hook that enforces CSRF on state-changing methods.

    Enforced on POST / PUT / PATCH / DELETE. HTML forms send the token in the
    ``csrf_token`` field; API clients send it in the ``X-CSRF-Token`` header.
    GET / HEAD / OPTIONS are never enforced.

    Returns the registered before_request function (kept for testing/introspection).
    """

    @app.before_request
    def _csrf_protect():
        if flask.request.method not in ('POST', 'PUT', 'PATCH', 'DELETE'):
            return
        token = _read_csrf_token()
        session_token = flask.session.get('csrf_token')
        if not token or not session_token or not secrets.compare_digest(token, session_token):
            body = {'error': 'csrf token missing or invalid'}
            if flask.request.path.startswith('/api/') or flask.request.is_json:
                return flask.jsonify(body), 403
            flask.abort(403)

    return _csrf_protect


# ---------------------------------------------------------------------------
# Account helpers (used by auth routes now, Settings in step 11)
# ---------------------------------------------------------------------------

def change_password(user, new_password):
    """Replace the user's password hash."""
    user.set_password(new_password)
    db.session.commit()


def change_email(user, new_email, password):
    """Change the user's email after confirming their current password.

    Returns ``(ok, error_message)``. Email is normalised to lowercase and
    uniqueness is checked without revealing whether an address exists.
    """
    new_email = (new_email or '').strip().lower()
    if not new_email:
        return False, 'Email is required.'
    if not user.check_password(password or ''):
        return False, 'Current password is incorrect.'
    existing = User.query.filter_by(email=new_email).first()
    if existing and existing.id != user.id:
        return False, 'That email is already in use.'
    user.email = new_email
    db.session.commit()
    return True, None


def delete_account(user, confirm_email):
    """Delete the user's account, cascading to their homework.

    Confirm email must match the user's email. Practice attempts are deleted
    once that table exists (added in a later step); for now the owned homework
    rows are removed. Returns ``(ok, error_message)``.
    """
    if confirm_email != (user.email or '').lower():
        return False, "The email address doesn't match your account."
    from models import Homework

    Homework.query.filter_by(user_id=user.id).delete(synchronize_session=False)
    db.session.delete(user)
    db.session.commit()
    return True, None


def _save_profile_picture(file_storage, user):
    """Save a uploaded profile picture for a user.

    Validates file type, generates a unique filename, saves to
    ``static/profile_pictures/``, and returns ``(ok, url)`` or ``(err, None)``.
    """
    import os
    from werkzeug.utils import secure_filename
    from models import db

    # Validate file type
    allowed = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    filename = secure_filename(file_storage.filename or '')
    if not filename:
        return False, 'No filename.'
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext not in allowed:
        return False, f'Invalid file type. Allowed: {", ".join(allowed)}'

    # Generate unique filename: user_{id}_{uuid}.{ext}
    import uuid
    unique_name = f'user_{user.id}_{uuid.uuid4().hex[:8]}.{ext}'
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'profile_pictures')
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, unique_name)
    file_storage.save(file_path)

    url = f'/static/profile_pictures/{unique_name}'
    return True, url
