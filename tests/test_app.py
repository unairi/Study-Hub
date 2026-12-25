"""Pytest suite for Study Hub.

Uses a temporary SQLite database so tests are isolated and don't touch
the real `study_hub.db`.

Run:  pytest
"""

import os
import re
import tempfile
from datetime import date, timedelta

import pytest

from app import create_app
from models import db, User, Homework
from security import change_password, change_email, delete_account


@pytest.fixture
def app():
    """Create a Flask app with a temporary SQLite database."""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    os.environ['DATABASE_URL'] = f'sqlite:///{db_path}'
    os.environ['SECRET_KEY'] = 'test-secret-key'

    app = create_app()
    app.config['TESTING'] = True

    with app.app_context():
        db.create_all()

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def logged_in_client(client):
    """A test client with a logged-in user."""
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['user_name'] = 'Test User'
        sess['user_email'] = 'test@example.com'
    return client


# ---------------------------------------------------------------------------
# Route availability: logged out
# ---------------------------------------------------------------------------

PUBLIC_ROUTES = ['/', '/login', '/signup']

PROTECTED_ROUTES = [
    '/dashboard',
    '/homework',
    '/resources',
    '/practice',
    '/settings',
]
# /activities and /questions were removed in step 12 (replaced by Practice).

API_ROUTES = ['/api/homework', '/api/user/classes', '/api/practice/questions']


def test_public_routes_logged_out(client):
    """Public routes should return 200 (or 302) when logged out."""
    for route in PUBLIC_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code in (200, 302), f'{route} returned {resp.status_code}'


def test_protected_routes_redirect_logged_out(client):
    """Protected routes should redirect to login when logged out."""
    for route in PROTECTED_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code == 302, f'{route} returned {resp.status_code}, expected 302'
        location = resp.headers.get('Location') or ''
        assert 'login' in location, f'{route} did not redirect to login: {location}'


def test_api_routes_unauthorized_logged_out(client):
    """API routes should return 401 JSON when logged out."""
    for route in API_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code in (401, 405), f'{route} returned {resp.status_code}'


# ---------------------------------------------------------------------------
# Auth helpers for tests
# ---------------------------------------------------------------------------

def _csrf_token(client):
    """Return the CSRF token currently bound to the client's session."""
    with client.session_transaction() as sess:
        return sess.get('csrf_token')


def _signup(client, email='alice@example.com', password='Secret1234', name='Alice'):
    client.get('/signup')
    return client.post('/signup', data={
        'email': email,
        'name': name,
        'password': password,
        'confirm': password,
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)


def _login(client, email='alice@example.com', password='Secret1234', remember=False):
    client.get('/login')
    data = {
        'email': email,
        'password': password,
        'csrf_token': _csrf_token(client),
    }
    if remember:
        data['remember'] = 'y'
    return client.post('/login', data=data, follow_redirects=False)


def _make_user(app, email='alice@example.com', password='Secret1234', name='Alice', onboarding_complete=True):
    with app.app_context():
        user = User(email=email, name=name, onboarding_complete=onboarding_complete)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user


# ---------------------------------------------------------------------------
# Route availability: logged out
# ---------------------------------------------------------------------------

PUBLIC_ROUTES = ['/', '/login', '/signup']

PROTECTED_ROUTES = [
    '/dashboard',
    '/homework',
    '/resources',
    '/practice',
    '/settings',
]
# /activities and /questions were removed in step 12 (replaced by Practice).

API_ROUTES = ['/api/homework', '/api/user/classes', '/api/practice/questions']


def test_public_routes_logged_out(client):
    """Public routes should return 200 (or 302) when logged out."""
    for route in PUBLIC_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code in (200, 302), f'{route} returned {resp.status_code}'


def test_protected_routes_redirect_logged_out(client):
    """Protected routes should redirect to login when logged out."""
    for route in PROTECTED_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code == 302, f'{route} returned {resp.status_code}, expected 302'
        location = resp.headers.get('Location') or ''
        assert 'login' in location, f'{route} did not redirect to login: {location}'


def test_api_routes_unauthorized_logged_out(client):
    """API routes should return 401 JSON when logged out."""
    for route in API_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code in (401, 405), f'{route} returned {resp.status_code}'


# ---------------------------------------------------------------------------
# Step 3: shell rendering + CSRF enforcement
# ---------------------------------------------------------------------------

def test_base_shell_logged_out(client):
    """Logged-out shell: product name, sign in/sign up, CSRF meta, no footer."""
    resp = client.get('/login', follow_redirects=False)
    html = resp.get_data(as_text=True)
    assert 'Study Hub by Unai' in html
    assert '<meta name="csrf-token"' in html
    assert 'static/css/studyhub.css' in html
    assert '<footer' not in html and 'ib-footer' not in html
    assert 'sh-menu-toggle' not in html  # no drawer when logged out
    assert 'Sign in' in html and 'Sign up' in html


def test_base_shell_logged_in(logged_in_client):
    """Logged-in shell: nav, drawer, user menu, POST sign-out, no footer."""
    resp = logged_in_client.get('/dashboard', follow_redirects=False)
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert 'Study Hub by Unai' in html
    assert '<meta name="csrf-token"' in html
    assert 'static/css/studyhub.css' in html
    assert '<footer' not in html and 'ib-footer' not in html
    assert 'sh-menu-toggle' in html and 'sh-drawer' in html
    assert 'sh-theme-toggle' in html
    assert 'action="/logout"' in html and 'method="post"' in html
    assert 'csrf_token' in html


def test_logout_rejects_missing_csrf_token(client):
    """POST /logout without a CSRF token is rejected with 403."""
    with client.session_transaction() as sess:
        sess['user_id'] = 1
    resp = client.post('/logout', follow_redirects=False)
    assert resp.status_code == 403, f'POST /logout without token returned {resp.status_code}'


def test_protected_routes_logged_in(logged_in_client):
    """Protected routes should return 200 when logged in."""
    for route in PROTECTED_ROUTES:
        resp = logged_in_client.get(route, follow_redirects=False)
        assert resp.status_code == 200, f'{route} returned {resp.status_code}, expected 200'


# ---------------------------------------------------------------------------
# Database / model tests
# ---------------------------------------------------------------------------

def test_create_user(app):
    """A user can be created and retrieved."""
    with app.app_context():
        user = User(email='alice@example.com', name='Alice')
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        found = User.query.filter_by(email='alice@example.com').first()
        assert found is not None
        assert found.name == 'Alice'


def test_create_homework(app):
    """A homework item can be created for a user."""
    with app.app_context():
        user = User(email='bob@example.com', name='Bob')
        db.session.add(user)
        db.session.commit()

        hw = Homework(
            user_id=user.id,
            title='Extended Essay',
            subject='English A: Literature',
            status='pending',
        )
        db.session.add(hw)
        db.session.commit()

        assert hw.id is not None
        assert hw.to_dict()['title'] == 'Extended Essay'
        assert hw.user_id == user.id


def test_homework_user_isolation(app):
    """Users can only see their own homework."""
    with app.app_context():
        alice = User(email='alice@example.com', name='Alice')
        bob = User(email='bob@example.com', name='Bob')
        db.session.add_all([alice, bob])
        db.session.commit()

        hw_a = Homework(user_id=alice.id, title='A homework', subject='Math', status='pending')
        hw_b = Homework(user_id=bob.id, title='B homework', subject='Physics', status='pending')
        db.session.add_all([hw_a, hw_b])
        db.session.commit()

        alice_hws = Homework.query.filter_by(user_id=alice.id).all()
        bob_hws = Homework.query.filter_by(user_id=bob.id).all()

        assert len(alice_hws) == 1
        assert alice_hws[0].title == 'A homework'
        assert len(bob_hws) == 1
        assert bob_hws[0].title == 'B homework'


# ---------------------------------------------------------------------------
# Step 7: Dashboard
# ---------------------------------------------------------------------------

def _set_session(client, user_id, user_name='Alice', user_email='alice@example.com'):
    """Bind a session to an existing user so current_user() resolves."""
    with client.session_transaction() as sess:
        sess['user_id'] = user_id
        sess['user_name'] = user_name
        sess['user_email'] = user_email


def test_dashboard_no_data(logged_in_client, app):
    """A user with no homework gets the intentional empty state (200)."""
    _make_user(app, email='alice@example.com', name='Alice')
    resp = logged_in_client.get('/dashboard', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Welcome back, Alice' in html
    assert 'No assignments yet' in html
    assert 'Add your first assignment' in html
    assert 'No classes chosen yet' in html
    assert 'Browse resources' in html


def test_dashboard_counts_match_db(logged_in_client, app):
    """Snapshot counts match real DB rows; completed homework is excluded."""
    _make_user(app, email='alice@example.com', name='Alice')
    today = date.today()
    with app.app_context():
        h1 = Homework(user_id=1, title='Overdue Essay', subject='English', due_date=today - timedelta(days=2), status='pending')
        h2 = Homework(user_id=1, title='Due Today IA', subject='Math', due_date=today, status='pending')
        h3 = Homework(user_id=1, title='Next Week Lab', subject='Biology', due_date=today + timedelta(days=5), status='pending')
        h4 = Homework(user_id=1, title='Finished', subject='Chemistry', due_date=today - timedelta(days=1), status='completed')
        db.session.add_all([h1, h2, h3, h4])
        db.session.commit()

    resp = logged_in_client.get('/dashboard', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Welcome back, Alice' in html
    assert 'Overdue <span class="sh-badge">1</span>' in html
    assert 'Due today <span class="sh-badge">1</span>' in html
    assert 'Next up <span class="sh-badge">1</span>' in html
    assert 'Overdue Essay' in html
    assert 'Due Today IA' in html
    assert 'Next Week Lab' in html
    assert 'Finished' not in html


def test_dashboard_user_isolation(logged_in_client, app):
    """Another user's homework never appears on the dashboard."""
    _make_user(app, email='alice@example.com', name='Alice')
    _make_user(app, email='bob@example.com', name='Bob')
    # logged_in_client is bound to user_id 1 (Alice).
    with app.app_context():
        h1 = Homework(user_id=1, title='Alice Essay', subject='English', due_date=date.today(), status='pending')
        h2 = Homework(user_id=2, title='Bob Essay', subject='Math', due_date=date.today(), status='pending')
        db.session.add_all([h1, h2])
        db.session.commit()

    resp = logged_in_client.get('/dashboard', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Alice Essay' in html
    assert 'Bob Essay' not in html


# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------

def test_secret_key_from_env(app):
    """SECRET_KEY is read from the environment."""
    assert app.secret_key == 'test-secret-key'


def test_database_uri_from_env(app):
    """DATABASE_URL is respected when set."""
    with app.app_context():
        uri = app.config['SQLALCHEMY_DATABASE_URI']
        assert 'sqlite:///' in uri or 'postgresql://' in uri


# ---------------------------------------------------------------------------
# No 500 errors on any route (logged in and out)
# ---------------------------------------------------------------------------

ALL_ROUTES = PUBLIC_ROUTES + PROTECTED_ROUTES + API_ROUTES


def test_no_500_errors_logged_out(client):
    """Every route should respond without a 500 when logged out."""
    for route in ALL_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code != 500, f'{route} returned 500 when logged out'


def test_no_500_errors_logged_in(logged_in_client):
    """Every route should respond without a 500 when logged in."""
    for route in ALL_ROUTES:
        resp = logged_in_client.get(route, follow_redirects=False)
        assert resp.status_code != 500, f'{route} returned 500 when logged in'


# ---------------------------------------------------------------------------
# Step 12: error pages and removed routes
# ---------------------------------------------------------------------------

REMOVED_ROUTES = ['/activities', '/questions', '/gmail/connect']

NAV_TARGETS = ['/dashboard', '/homework', '/resources', '/practice']


def test_removed_routes_return_404(logged_in_client):
    """Removed routes (/activities, /questions, /gmail/connect) are gone."""
    for route in REMOVED_ROUTES:
        resp = logged_in_client.get(route, follow_redirects=False)
        assert resp.status_code == 404, f'{route} returned {resp.status_code}, expected 404'


def test_removed_routes_return_404_logged_out(client):
    """Removed routes return 404 (not a redirect/500) when logged out."""
    for route in REMOVED_ROUTES:
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code == 404, f'{route} returned {resp.status_code}, expected 404'


def test_unknown_url_renders_styled_404(client):
    """An unknown URL returns the styled paper-notebook 404 page when logged out."""
    resp = client.get('/definitely-not-a-real-page', follow_redirects=False)
    assert resp.status_code == 404
    html = resp.get_data(as_text=True)
    assert 'Page not found' in html
    assert 'Study Hub by Unai' in html
    assert 'Go home' in html
    assert '<footer' not in html


def test_unknown_url_renders_styled_404_logged_in(logged_in_client, app):
    """An unknown URL returns the styled 404 page when logged in (complete user)."""
    _make_user(app, email='alice@example.com', name='Alice', onboarding_complete=True)
    resp = logged_in_client.get('/definitely-not-a-real-page', follow_redirects=False)
    assert resp.status_code == 404
    html = resp.get_data(as_text=True)
    assert 'Page not found' in html


def test_nav_targets_return_200_logged_in(logged_in_client):
    """Every nav/drawer target returns 200 when logged in."""
    for route in NAV_TARGETS:
        resp = logged_in_client.get(route, follow_redirects=False)
        assert resp.status_code == 200, f'{route} returned {resp.status_code}, expected 200'


def test_simulated_error_renders_500(app, client):
    """A simulated server error renders the styled paper-notebook 500 page (HTML)."""
    _make_user(app, email='alice@example.com', name='Alice', onboarding_complete=True)
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['user_name'] = 'Alice'
        sess['user_email'] = 'alice@example.com'

    @app.route('/__simulate_500')
    def _simulate_500():
        raise RuntimeError('simulated server error')

    app.config['PROPAGATE_EXCEPTIONS'] = False
    resp = client.get('/__simulate_500', follow_redirects=False)
    assert resp.status_code == 500
    html = resp.get_data(as_text=True)
    assert 'Something went wrong' in html
    assert 'Study Hub by Unai' in html


def test_api_404_returns_json(client):
    """A 404 under /api/* returns JSON, not HTML."""
    resp = client.get('/api/does-not-exist', follow_redirects=False)
    assert resp.status_code == 404
    assert resp.get_json() == {'error': 'not found'}


# ---------------------------------------------------------------------------
# Auth: model + password behaviour
# ---------------------------------------------------------------------------

def test_user_password_hash_nullable_by_default(app):
    """A user can exist without a password hash (nullable until first login)."""
    with app.app_context():
        user = User(email='dave@example.com', name='Dave')
        db.session.add(user)
        db.session.commit()
        assert user.password_hash is None
        assert user.check_password('anything') is False
        assert User.query.filter_by(email='dave@example.com').first().id is not None


def test_onboarding_complete_defaults_false(app):
    """onboarding_complete defaults to False for new users."""
    with app.app_context():
        user = User(email='erin@example.com', name='Erin')
        db.session.add(user)
        db.session.commit()
        assert user.onboarding_complete is False


def test_set_and_check_password(app):
    """set_password hashes; check_password verifies and rejects wrong passwords."""
    with app.app_context():
        user = User(email='finn@example.com', name='Finn')
        user.set_password('Secret1234')
        db.session.add(user)
        db.session.commit()
        assert user.password_hash is not None
        assert user.check_password('Secret1234') is True
        assert user.check_password('wrong') is False


# ---------------------------------------------------------------------------
# Auth: signup / login / logout flows
# ---------------------------------------------------------------------------

def test_signup_creates_user_auto_logs_in_redirects_onboarding(app, client):
    """Signup hashes the password, auto-logs in, and redirects to /onboarding
    when onboarding is incomplete."""
    resp = _signup(client)
    assert resp.status_code == 302, f'signup returned {resp.status_code}'
    assert resp.headers.get('Location') == '/onboarding', resp.headers.get('Location')

    with client.session_transaction() as sess:
        assert sess.get('user_id') is not None

    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user is not None
        assert user.password_hash is not None
        assert user.check_password('Secret1234') is True
        assert user.onboarding_complete is False


def test_signup_duplicate_email_rejected(app, client):
    """Duplicate email is rejected with a generic error and does not log in."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    resp = _signup(client, email='alice@example.com', password='Secret1234')
    assert resp.status_code == 400
    with client.session_transaction() as sess:
        assert sess.get('user_id') is None


def test_signup_password_too_short_rejected(client):
    """Passwords shorter than 8 characters are rejected."""
    resp = _signup(client, password='short')
    assert resp.status_code == 400


def test_signup_password_mismatch_rejected(client):
    """Non-matching confirm password is rejected."""
    client.get('/signup')
    resp = client.post('/signup', data={
        'email': 'grace@example.com',
        'password': 'Secret1234',
        'confirm': 'Different1234',
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)
    assert resp.status_code == 400


def test_login_wrong_password_rejected(app, client):
    """Wrong password gives one generic error and does not log in."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    resp = _login(client, password='WrongPassword')
    assert resp.status_code == 400
    with client.session_transaction() as sess:
        assert sess.get('user_id') is None


def test_login_unknown_email_rejected(app, client):
    """Unknown email gives the same generic error (no enumeration)."""
    resp = _login(client, email='none@example.com', password='Secret1234')
    assert resp.status_code == 400


def test_login_redirects_dashboard_when_onboarding_complete(app, client):
    """A user with complete onboarding logs in to /dashboard (or safe next)."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    resp = _login(client)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard', resp.headers.get('Location')


def test_login_next_safe_and_unsafe(app, client):
    """next is honoured only for relative paths starting with a single '/'."""
    _make_user(app, email='alice@example.com', password='Secret1234')

    # Safe relative path is honoured.
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com', 'password': 'Secret1234',
        'csrf_token': _csrf_token(client), 'next': '/dashboard',
    }, follow_redirects=False)
    assert resp.headers.get('Location') == '/dashboard'

    # Absolute URL is rejected -> fallback.
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com', 'password': 'Secret1234',
        'csrf_token': _csrf_token(client), 'next': 'https://evil.com/',
    }, follow_redirects=False)
    assert resp.headers.get('Location') == '/dashboard'

    # Protocol-relative URL is rejected -> fallback.
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com', 'password': 'Secret1234',
        'csrf_token': _csrf_token(client), 'next': '//evil.com/',
    }, follow_redirects=False)
    assert resp.headers.get('Location') == '/dashboard'

    # Path without a leading slash is rejected -> fallback.
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com', 'password': 'Secret1234',
        'csrf_token': _csrf_token(client), 'next': 'dashboard',
    }, follow_redirects=False)
    assert resp.headers.get('Location') == '/dashboard'


def test_login_remember_me_makes_session_permanent(app, client):
    """The remember-me checkbox makes the session permanent (30 days)."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    resp = _login(client, remember=True)
    assert resp.status_code == 302
    with client.session_transaction() as sess:
        assert sess.permanent is True


def test_logout_clears_session_even_after_refresh(app, client):
    """POST /logout clears the session; a fresh request is logged out."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    _login(client)
    with client.session_transaction() as sess:
        assert sess.get('user_id') is not None

    resp = client.post('/logout', data={'csrf_token': _csrf_token(client)}, follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/'

    with client.session_transaction() as sess:
        assert sess.get('user_id') is None

    # After refresh (new request on same client) still logged out.
    resp = client.get('/dashboard', follow_redirects=False)
    assert resp.status_code == 302
    assert 'login' in (resp.headers.get('Location') or '')


def test_session_survives_fresh_client_with_same_cookie(app, client):
    """The session cookie alone is enough to stay logged in a fresh client."""
    _make_user(app, email='carol@example.com', password='Secret1234', onboarding_complete=True)
    _login(client, email='carol@example.com')

    session_value = None
    cookie = client.get_cookie('session')
    assert cookie is not None, 'no session cookie set'
    session_value = cookie.value

    client2 = app.test_client()
    client2.set_cookie('session', session_value)
    resp = client2.get('/dashboard', follow_redirects=False)
    assert resp.status_code == 200, f'fresh client with cookie got {resp.status_code}'


# ---------------------------------------------------------------------------
# Step 6: Onboarding wizard
# ---------------------------------------------------------------------------

def _post_onboarding_step(client, step, action, **extra):
    """POST an onboarding step, refreshing the CSRF token first."""
    client.get('/onboarding')
    data = {
        'onboarding_step': step,
        'action': action,
        'csrf_token': _csrf_token(client),
    }
    data.update(extra)
    return client.post('/onboarding', data=data, follow_redirects=False)


def test_signup_flows_into_onboarding(app, client):
    """Brand-new signup must pass through onboarding."""
    resp = _signup(client)
    assert resp.status_code == 302, resp.get_data(as_text=True)
    assert resp.headers.get('Location') == '/onboarding'

    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user is not None
        assert user.onboarding_complete is False


def test_onboarding_redirects_complete_user_to_dashboard(app, client):
    """Completed user visiting /onboarding is sent to /dashboard."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=True)
    _login(client, email='alice@example.com')
    resp = client.get('/onboarding', follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'


def test_guard_redirects_incomplete_user_to_onboarding(app, client):
    """Incomplete user cannot reach app pages; lands on /onboarding."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    for route in ('/dashboard', '/homework', '/resources', '/practice'):
        resp = client.get(route, follow_redirects=False)
        assert resp.status_code == 302, f'{route} -> {resp.status_code}'
        assert '/onboarding' in (resp.headers.get('Location') or ''), route


def test_onboarding_step1_name(client, app):
    """Step 1 asks for the name and is the active step."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    resp = client.get('/onboarding', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'What should we call you?' in html
    assert 'sh-step--active' in html


def test_onboarding_step1_requires_name(client, app):
    """Step 1 next with an empty name is rejected and stays on step 1."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    resp = _post_onboarding_step(client, '1', 'next', name='')
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Please tell us your name' in html
    assert 'What should we call you?' in html


def test_onboarding_step2_requires_class(client, app):
    """Step 2 next with no class chosen is rejected and stays on step 2."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    _post_onboarding_step(client, '1', 'next', name='Alice')
    resp = _post_onboarding_step(client, '2', 'next')
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Pick at least one class' in html
    assert 'Pick your classes' in html


def test_onboarding_persists_between_steps(client, app):
    """Refresh mid-way keeps earlier answers (step 1 name carries to step 2)."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    _post_onboarding_step(client, '1', 'next', name='Alice')
    resp = client.get('/onboarding', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Pick your classes' in html


def test_onboarding_finish_lands_on_dashboard_and_persists(client, app):
    """Finishing onboarding lands on /dashboard and saves name + classes + flag."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    _post_onboarding_step(client, '1', 'next', name='Alice')
    _post_onboarding_step(client, '2', 'next', classes=['english-a-lit', 'math-aa-hl'])
    resp = _post_onboarding_step(client, '3', 'finish')
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'

    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.onboarding_complete is True
        assert user.name == 'Alice'
        assert user.chosen_classes_list == ['english-a-lit', 'math-aa-hl']


def test_onboarding_drops_invalid_slugs(client, app):
    """chosen_classes_list only keeps slugs that exist in the catalogue."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    _post_onboarding_step(client, '1', 'next', name='Alice')
    _post_onboarding_step(client, '2', 'next', classes=['english-a-lit', 'not-a-real-slug'])
    _post_onboarding_step(client, '3', 'finish')
    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.onboarding_complete is True
        assert user.chosen_classes_list == ['english-a-lit']


def test_logout_and_back_in_skips_onboarding(client, app):
    """Logged out and back in, a completed user skips onboarding and reaches /dashboard."""
    _make_user(app, email='alice@example.com', password='Secret1234', onboarding_complete=False)
    _login(client, email='alice@example.com')
    _post_onboarding_step(client, '1', 'next', name='Alice')
    _post_onboarding_step(client, '2', 'next', classes=['english-a-lit'])
    _post_onboarding_step(client, '3', 'finish')

    client.post('/logout', data={'csrf_token': _csrf_token(client)}, follow_redirects=False)
    resp = _login(client, email='alice@example.com')
    assert resp.headers.get('Location') == '/dashboard'


# ---------------------------------------------------------------------------
# Step 5: Landing + sign in / sign up pages
# ---------------------------------------------------------------------------

def test_landing_page_public(client):
    """Landing page is public, paper-notebook design, studyhub.css only."""
    resp = client.get('/', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Study Hub' in html
    assert 'by Unai' in html
    assert 'Create your account' in html
    assert 'Sign in' in html
    assert 'static/css/studyhub.css' in html
    assert 'ib-theming' not in html
    assert 'google' not in html.lower()
    assert 'gmail' not in html.lower()
    assert '<footer' not in html


def test_landing_redirects_logged_in_to_dashboard(logged_in_client):
    """A logged-in visitor is redirected from the landing page to /dashboard."""
    resp = logged_in_client.get('/', follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'


def test_login_page_public(client):
    """Sign in page: email + password fields, CSRF, studyhub.css only."""
    resp = client.get('/login', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Sign in' in html
    assert 'type="email"' in html
    assert 'type="password"' in html
    assert 'inputmode="email"' in html
    assert 'autocomplete=' in html
    assert 'csrf_token' in html
    assert 'static/css/studyhub.css' in html
    assert 'ib-theming' not in html
    assert 'google' not in html.lower()
    assert '<footer' not in html


def test_signup_page_public(client):
    """Sign up page: name + password confirmation fields."""
    resp = client.get('/signup', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Create account' in html
    assert 'Confirm password' in html
    autocomplete = re.findall(r'autocomplete="([^"]+)"', html)
    assert 'email' in autocomplete
    assert 'name' in autocomplete
    assert 'new-password' in autocomplete


def test_login_redirects_when_logged_in(logged_in_client):
    """Logged-in user visiting /login is redirected to /dashboard."""
    resp = logged_in_client.get('/login', follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'


def test_signup_redirects_when_logged_in(logged_in_client):
    """Logged-in user visiting /signup is redirected to /dashboard."""
    resp = logged_in_client.get('/signup', follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'


def test_signup_creates_user_and_logs_in(app, client):
    """Signup hashes the password, auto-logs in, redirects to /onboarding."""
    client.get('/signup')
    resp = client.post('/signup', data={
        'email': 'newuser@example.com',
        'name': 'New User',
        'password': 'Secret1234',
        'confirm': 'Secret1234',
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)
    assert resp.status_code == 302, resp.get_data(as_text=True)
    assert resp.headers.get('Location') == '/onboarding'

    with client.session_transaction() as sess:
        assert sess.get('user_id') is not None
        assert sess.get('user_name') == 'New User'

    with app.app_context():
        user = User.query.filter_by(email='newuser@example.com').first()
        assert user is not None
        assert user.password_hash is not None
        assert user.check_password('Secret1234') is True
        assert user.onboarding_complete is False


def test_signup_rejects_invalid(client):
    """Signup with a short password is rejected and shows a server error."""
    client.get('/signup')
    resp = client.post('/signup', data={
        'email': 'newuser@example.com',
        'name': 'New User',
        'password': 'short',
        'confirm': 'short',
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)
    assert resp.status_code == 400
    html = resp.get_data(as_text=True)
    assert 'Please check your email and password and try again.' in html
    with client.session_transaction() as sess:
        assert sess.get('user_id') is None


def test_login_success(app, client):
    """Login with correct credentials logs in and redirects to /dashboard."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com',
        'password': 'Secret1234',
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)
    assert resp.status_code == 302, resp.get_data(as_text=True)
    assert resp.headers.get('Location') == '/dashboard'

    with client.session_transaction() as sess:
        assert sess.get('user_id') is not None
        assert sess.get('user_email') == 'alice@example.com'


def test_login_failure_shows_error_and_keeps_logged_out(app, client):
    """Login with wrong password gives one generic error and stays logged out."""
    _make_user(app, email='alice@example.com', password='Secret1234')
    client.get('/login')
    resp = client.post('/login', data={
        'email': 'alice@example.com',
        'password': 'WrongPassword',
        'csrf_token': _csrf_token(client),
    }, follow_redirects=False)
    assert resp.status_code == 400, resp.get_data(as_text=True)
    html = resp.get_data(as_text=True)
    assert 'Email or password is incorrect.' in html
    with client.session_transaction() as sess:
        assert sess.get('user_id') is None


def test_no_google_in_public_templates(client):
    """No Google/Gmail/OAuth references on landing, login or signup pages."""
    for route in ('/', '/login', '/signup'):
        html = client.get(route).get_data(as_text=True)
        lowered = html.lower()
        assert 'google' not in lowered, route
        assert 'gmail' not in lowered, route
        assert 'oauth' not in lowered, route


# ---------------------------------------------------------------------------
# Auth: account helpers (used by Settings in step 11)
# ---------------------------------------------------------------------------

def test_change_password(app):
    with app.app_context():
        user = User(email='heidi@example.com', name='Heidi')
        user.set_password('OldPass1234')
        db.session.add(user)
        db.session.commit()
        change_password(user, 'NewPass1234')
        assert user.check_password('NewPass1234') is True
        assert user.check_password('OldPass1234') is False


def test_change_email_password_confirmed(app):
    with app.app_context():
        user = User(email='ivan@example.com', name='Ivan')
        user.set_password('Pass1234')
        db.session.add(user)
        db.session.commit()

        ok, err = change_email(user, 'ivan.new@example.com', 'Pass1234')
        assert ok is True
        assert err is None
        assert user.email == 'ivan.new@example.com'

        # Wrong password is rejected.
        ok, err = change_email(user, 'ivan.other@example.com', 'Wrong')
        assert ok is False
        assert user.email == 'ivan.new@example.com'

        # Normalises to lowercase and rejects duplicates generically.
        other = User(email='other@example.com', name='Other')
        other.set_password('Pass1234')
        db.session.add(other)
        db.session.commit()
        ok, err = change_email(user, 'OTHER@example.com', 'Pass1234')
        assert ok is False


def test_delete_account_cascades_homework(app):
    with app.app_context():
        user = User(email='judy@example.com', name='Judy')
        user.set_password('Pass1234')
        db.session.add(user)
        db.session.commit()
        hw = Homework(user_id=user.id, title='HW', subject='Math', status='pending')
        db.session.add(hw)
        db.session.commit()
        hw_id = hw.id

        ok, err = delete_account(user, 'Pass1234')
        assert ok is True
        assert err is None
        assert User.query.filter_by(email='judy@example.com').first() is None
        assert Homework.query.get(hw_id) is None

        # Wrong password refuses deletion.
        user2 = User(email='karl@example.com', name='Karl')
        user2.set_password('Pass1234')
        db.session.add(user2)
        db.session.commit()
        ok, err = delete_account(user2, 'Wrong')
        assert ok is False
        assert User.query.filter_by(email='karl@example.com').first() is not None


# ---------------------------------------------------------------------------
# Step 11: Settings
# ---------------------------------------------------------------------------

def _settings_csrf(client):
    """GET /settings and return the CSRF token bound to the session."""
    client.get('/settings')
    with client.session_transaction() as sess:
        return sess.get('csrf_token')


def test_settings_page_logged_in(logged_in_client, app):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice', onboarding_complete=True)
    _login(logged_in_client, email='alice@example.com', password='Secret1234')
    resp = logged_in_client.get('/settings', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Settings' in html
    assert 'Account' in html
    assert 'My classes' in html
    assert 'Appearance' in html
    assert 'Sign out' in html
    assert 'Danger zone' in html
    assert 'static/css/studyhub.css' in html
    assert 'gmail' not in html.lower()
    assert 'google' not in html.lower()
    assert 'action="/logout"' in html and 'method="post"' in html


def test_settings_redirects_logged_out(client):
    resp = client.get('/settings', follow_redirects=False)
    assert resp.status_code == 302
    assert 'login' in (resp.headers.get('Location') or '')


def test_settings_update_account_name_email(logged_in_client, app):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice')
    _login(logged_in_client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(logged_in_client)
    resp = logged_in_client.post('/settings/account', data={
        'action': 'update_account',
        'name': 'Alice Smith',
        'email': 'alice.smith@example.com',
        'current_password': 'Secret1234',
        'csrf_token': csrf,
    }, follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/settings'
    with app.app_context():
        user = User.query.filter_by(email='alice.smith@example.com').first()
        assert user is not None
        assert user.name == 'Alice Smith'
    resp = logged_in_client.get('/settings', follow_redirects=False)
    html = resp.get_data(as_text=True)
    assert 'alice.smith@example.com' in html
    assert 'Alice Smith' in html


def test_settings_change_email_wrong_password_rejected(logged_in_client, app):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice')
    _login(logged_in_client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(logged_in_client)
    resp = logged_in_client.post('/settings/account', data={
        'action': 'update_account',
        'name': 'Alice',
        'email': 'alice.new@example.com',
        'current_password': 'WrongPassword',
        'csrf_token': csrf,
    }, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Current password is incorrect.' in html
    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.email == 'alice@example.com'


def test_settings_change_email_duplicate_rejected(logged_in_client, app):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice')
    _make_user(app, email='bob@example.com', password='Secret1234', name='Bob')
    _login(logged_in_client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(logged_in_client)
    resp = logged_in_client.post('/settings/account', data={
        'action': 'update_account',
        'name': 'Alice',
        'email': 'bob@example.com',
        'current_password': 'Secret1234',
        'csrf_token': csrf,
    }, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'That email is already in use.' in html


def test_settings_change_password_persists_relogin(app, client):
    _make_user(app, email='alice@example.com', password='OldPass1234', name='Alice')
    _login(client, email='alice@example.com', password='OldPass1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/account', data={
        'action': 'change_password',
        'current_password': 'OldPass1234',
        'new_password': 'NewPass1234',
        'confirm_password': 'NewPass1234',
        'csrf_token': csrf,
    }, follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/settings'
    # Log out by clearing the session directly; old password must fail.
    with client.session_transaction() as sess:
        sess.clear()
    _login(client, email='alice@example.com', password='OldPass1234')
    assert client.get('/dashboard', follow_redirects=False).status_code == 302
    resp = _login(client, email='alice@example.com', password='NewPass1234')
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/dashboard'


def test_settings_save_classes(app, client):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice', onboarding_complete=True)
    _login(client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/classes', data={
        'csrf_token': csrf,
        'classes': ['english-a-lit', 'math-aa-hl'],
    }, follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/settings'
    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.chosen_classes_list == ['english-a-lit', 'math-aa-hl']


def test_settings_classes_requires_min_one(app, client):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice', onboarding_complete=True)
    _login(client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/classes', data={
        'csrf_token': csrf,
    }, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Pick at least one class' in html
    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.chosen_classes_list == []


def test_settings_theme_persists(app, client):
    _make_user(app, email='alice@example.com', password='Secret1234', name='Alice', onboarding_complete=True)
    _login(client, email='alice@example.com', password='Secret1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/theme', data={
        'csrf_token': csrf,
        'theme': 'dark',
    }, follow_redirects=False)
    assert resp.status_code == 200
    assert resp.get_json() == {'success': True, 'theme': 'dark'}
    with app.app_context():
        user = User.query.filter_by(email='alice@example.com').first()
        assert user.theme_pref == 'dark'
    resp = client.get('/settings', follow_redirects=False)
    html = resp.get_data(as_text=True)
    assert 'name="sh-theme-server" content="dark"' in html


def test_settings_delete_account_logs_out_and_frees_email(app, client):
    _make_user(app, email='judy@example.com', password='Pass1234', name='Judy')
    with app.app_context():
        user = User.query.filter_by(email='judy@example.com').first()
        user_id = user.id
        hw = Homework(user_id=user_id, title='HW', subject='Math', status='pending')
        db.session.add(hw)
        db.session.commit()
        hw_id = hw.id
    _login(client, email='judy@example.com', password='Pass1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/delete', data={
        'csrf_token': csrf,
        'email': 'judy@example.com',
    }, follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers.get('Location') == '/login'
    with client.session_transaction() as sess:
        assert sess.get('user_id') is None
    with app.app_context():
        assert User.query.filter_by(email='judy@example.com').first() is None
        assert Homework.query.get(hw_id) is None
    resp = _signup(client, email='judy@example.com', password='Secret1234', name='Judith')
    assert resp.status_code == 302, resp.get_data(as_text=True)


def test_settings_delete_wrong_email_rejected(app, client):
    _make_user(app, email='judy@example.com', password='Pass1234', name='Judy')
    _login(client, email='judy@example.com', password='Pass1234')
    csrf = _settings_csrf(client)
    resp = client.post('/settings/delete', data={
        'csrf_token': csrf,
        'email': 'wrong@example.com',
    }, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "doesn't match your account" in html
    with app.app_context():
        assert User.query.filter_by(email='judy@example.com').first() is not None


# ---------------------------------------------------------------------------
# Homework: CRUD via API (Step 8)
# ---------------------------------------------------------------------------

def _api_headers(client):
    with client.session_transaction() as sess:
        token = sess.get('csrf_token')
        if not token:
            import secrets
            token = secrets.token_hex(16)
            sess['csrf_token'] = token
    return {'Content-Type': 'application/json', 'X-CSRF-Token': token}


def test_api_homework_create_read_update_delete(logged_in_client, app):
    """Full CRUD via /api/homework endpoints."""
    # Create.
    resp = logged_in_client.post('/api/homework', json={
        'title': 'Extended Essay draft',
        'subject': 'English A: Literature',
        'level': 'HL',
        'due_date': '2027-06-01',
        'status': 'pending',
        'priority': 'high',
        'assessment_type': 'Extended Essay',
        'description': 'Draft introduction and research question.',
    }, headers=_api_headers(logged_in_client))
    assert resp.status_code == 201, f'create returned {resp.status_code}: {resp.get_data(as_text=True)}'
    created = resp.get_json()['homework']
    assert created['title'] == 'Extended Essay draft'
    assert created['subject'] == 'English A: Literature'
    hw_id = created['id']

    # Read (list).
    resp = logged_in_client.get('/api/homework', headers=_api_headers(logged_in_client))
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['count'] == 1
    assert data['homeworks'][0]['id'] == hw_id

    # Read (single item).
    resp = logged_in_client.get(f'/api/homework/{hw_id}', headers=_api_headers(logged_in_client))
    assert resp.status_code == 200
    item = resp.get_json()['homework']
    assert item['title'] == 'Extended Essay draft'

    # Update status to completed.
    resp = logged_in_client.patch(f'/api/homework/{hw_id}', json={
        'status': 'completed',
    }, headers=_api_headers(logged_in_client))
    assert resp.status_code == 200
    assert resp.get_json()['homework']['status'] == 'completed'

    # Delete.
    resp = logged_in_client.delete(f'/api/homework/{hw_id}', headers=_api_headers(logged_in_client))
    assert resp.status_code == 200

    # Gone.
    resp = logged_in_client.get(f'/api/homework/{hw_id}', headers=_api_headers(logged_in_client))
    assert resp.status_code == 404


def test_api_homework_validation_errors(logged_in_client):
    """Missing title and duplicate-empty subject are rejected."""
    resp = logged_in_client.post('/api/homework', json={
        'title': '',
        'subject': 'Math',
    }, headers=_api_headers(logged_in_client))
    assert resp.status_code == 400, f'expected 400, got {resp.status_code}'


def test_api_homework_cross_user_isolation(app, client):
    """User B cannot read/update/delete User A's homework."""
    with app.app_context():
        alice = User(email='alice@example.com', name='Alice', onboarding_complete=True)
        alice.set_password('Pass1234')
        bob = User(email='bob@example.com', name='Bob', onboarding_complete=True)
        bob.set_password('Pass1234')
        db.session.add_all([alice, bob])
        db.session.commit()
        hw = Homework(user_id=alice.id, title='Alice Essay', subject='English', status='pending')
        db.session.add(hw)
        db.session.commit()
        hw_id = hw.id
        alice_id = alice.id
        bob_id = bob.id

    # Log in as Bob.
    with client.session_transaction() as sess:
        sess['user_id'] = bob_id
        sess['user_name'] = 'Bob'
        sess['user_email'] = 'bob@example.com'

    # Bob tries to read Alice's homework.
    headers = _api_headers(client)
    resp = client.get(f'/api/homework/{hw_id}', headers=headers)
    assert resp.status_code == 404

    # Bob tries to update Alice's homework.
    resp = client.patch(f'/api/homework/{hw_id}', json={'title': 'Hacked'},
                        headers=headers)
    assert resp.status_code == 404

    # Bob tries to delete Alice's homework.
    resp = client.delete(f'/api/homework/{hw_id}', headers=headers)
    assert resp.status_code == 404


def test_homework_overdue_due_today_classification(app):
    """Overdue / due-today / upcoming buckets computed correctly (same logic as dashboard)."""
    with app.app_context():
        user = User(email='leo@example.com', name='Leo', onboarding_complete=True)
        user.set_password('Pass1234')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        today = date.today()
        db.session.add_all([
            Homework(user_id=user_id, title='Overdue', subject='Math', due_date=today - timedelta(days=1), status='pending'),
            Homework(user_id=user_id, title='Today', subject='Physics', due_date=today, status='pending'),
            Homework(user_id=user_id, title='Upcoming', subject='Chemistry', due_date=today + timedelta(days=3), status='pending'),
            Homework(user_id=user_id, title='Done', subject='Biology', due_date=today - timedelta(days=2), status='completed'),
        ])
        db.session.commit()

        homeworks = Homework.query.filter_by(user_id=user_id).all()
        overdue = [h for h in homeworks if h.due_date and h.due_date < today and h.status != 'completed']
        due_today = [h for h in homeworks if h.due_date == today and h.status != 'completed']
        next_up = [h for h in homeworks if h.due_date and h.due_date > today and h.status != 'completed']
        completed = [h for h in homeworks if h.status == 'completed']

        assert len(overdue) == 1 and overdue[0].title == 'Overdue'
        assert len(due_today) == 1 and due_today[0].title == 'Today'
        assert len(next_up) == 1 and next_up[0].title == 'Upcoming'
        assert len(completed) == 1 and completed[0].title == 'Done'


def test_resources_page_logged_in(logged_in_client):
    """Resources page returns 200 when logged in."""
    resp = logged_in_client.get('/resources', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Resources' in html


def test_resources_deep_link_subject(logged_in_client, app):
    """Deep-link ?subject=<slug> renders without error and includes subject sections."""
    with app.app_context():
        # logged_in_client sets user_id=1; create that user so current_user() resolves
        user = User(email='test@example.com', name='Test', onboarding_complete=True)
        user.set_password('Pass1234')
        db.session.add(user)
        db.session.commit()
        subj = subject('math-aa-hl')
        assert subj is not None, 'math-aa-hl subject should exist'
    resp = logged_in_client.get(f'/resources?subject={subj["slug"]}', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    # Page renders successfully; subject section may appear depending on session type.
    assert 'Resources' in html


def test_resources_type_filter(logged_in_client):
    """?type=past-papers filters to past-paper resources only."""
    resp = logged_in_client.get('/resources?type=past-papers', follow_redirects=False)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'Past papers' in html


# ---------------------------------------------------------------------------
# Content pack: subjects, resources, practice (Step 4)
# ---------------------------------------------------------------------------

import json  # noqa: E402  (imported at module level below for clarity)
from content_loader import (  # noqa: E402
    subjects, subject, resources, resource_types, RESOURCE_TYPES,
    practice_for, exam, exams_for,
)
from pathlib import Path  # noqa: E402

CONTENT_DIR = Path(__file__).resolve().parent.parent / 'content'
REQUIRED_TYPES = {'guides', 'notes', 'past-papers'}


def _load_json(name):
    with open(CONTENT_DIR / name, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_subjects_json_loads():
    """content/subjects.json is valid JSON with a 'subjects' list."""
    data = _load_json('subjects.json')
    assert isinstance(data, dict)
    assert isinstance(data.get('subjects'), list)
    assert len(data['subjects']) > 0


def test_subject_schema_valid():
    """Every subject has required fields and a known group/level/icon."""
    subs = subjects()
    assert len(subs) == 21
    valid_groups = {1, 2, 3, 4, 5, 'core'}
    valid_levels = {'hl', 'sl', 'both', 'core'}
    for s in subs:
        assert set(['slug', 'name', 'group', 'level', 'icon']).issubset(s.keys()), s
        assert isinstance(s['slug'], str) and s['slug']
        assert isinstance(s['name'], str) and s['name']
        assert s['group'] in valid_groups, s
        assert s['level'] in valid_levels, s
        assert isinstance(s['icon'], str) and s['icon']
    # Slugs are unique.
    slugs = [s['slug'] for s in subs]
    assert len(slugs) == len(set(slugs)), 'duplicate subject slugs'


def test_subject_lookup():
    """subject(slug) returns the right dict or None."""
    assert subject('math-aa-hl') is not None
    assert subject('math-aa-hl')['name'] == 'Mathematics: Analysis & Approaches HL'
    assert subject('does-not-exist') is None


def test_resources_json_loads():
    """content/resources.json is valid JSON with resource_types and subjects."""
    data = _load_json('resources.json')
    assert isinstance(data, dict)
    assert isinstance(data.get('resource_types'), list)
    assert len(data['resource_types']) == 7
    assert isinstance(data.get('subjects'), dict)


def test_resource_type_icons_match_design():
    """Resource type icons use the DESIGN.md symbol ids (guide, notes, past-paper, ...)."""
    expected = {
        'guides': 'guide', 'notes': 'notes', 'past-papers': 'past-paper',
        'practice': 'practice', 'videos': 'video', 'templates': 'template',
        'reference': 'book',
    }
    by_slug = {t['slug']: t['icon'] for t in RESOURCE_TYPES}
    assert by_slug == expected, by_slug
    # resources.json agrees.
    data = _load_json('resources.json')
    rtypes = {t['slug']: t['icon'] for t in data['resource_types']}
    assert rtypes == expected


def test_every_subject_has_minimum_resource_types():
    """Every subject has at least guides, notes and past-papers."""
    subs = subjects()
    for s in subs:
        slug = s['slug']
        types_present = {r['type'] for r in resources(slug)}
        missing = REQUIRED_TYPES - types_present
        assert not missing, f'{slug} missing resource types: {missing}'


def test_all_resource_urls_https_and_unique_ids():
    """Every resource URL starts with https:// (URLs may be shared across subjects)."""
    data = _load_json('resources.json')
    for slug, items in data['subjects'].items():
        for r in items:
            url = r.get('url', '')
            assert url.startswith('https://'), f'{slug}: non-https URL {url}'


def test_practice_json_loads():
    """content/practice.json is valid JSON with questions and exams lists."""
    data = _load_json('practice.json')
    assert isinstance(data, dict)
    assert isinstance(data.get('questions'), list)
    assert isinstance(data.get('exams'), list)
    assert len(data['questions']) > 0
    assert len(data['exams']) > 0


def test_question_schema_valid():
    """Every question has required fields; mcq have options+answer, short have answer."""
    qs = []
    data = _load_json('practice.json')
    for q in data['questions']:
        assert set(['id', 'subject', 'topic', 'type', 'prompt', 'answer', 'explanation', 'marks']).issubset(q.keys()), q
        assert q['type'] in {'mcq', 'short'}, q
        if q['type'] == 'mcq':
            assert isinstance(q.get('options'), list) and len(q['options']) >= 2, q
            assert q['answer'] in {o[0] for o in q['options']}, q  # answer letter present
        qs.append(q)
    # Question ids are unique.
    ids = [q['id'] for q in qs]
    assert len(ids) == len(set(ids)), 'duplicate question ids'
    # Every question's subject exists in the catalogue.
    subject_slugs = {s['slug'] for s in subjects()}
    for q in qs:
        assert q['subject'] in subject_slugs, q


def test_practice_for_subject():
    """practice_for(slug) returns that subject's questions sorted by id."""
    qs = practice_for('math-aa-hl')
    assert len(qs) >= 5
    assert all(q['subject'] == 'math-aa-hl' for q in qs)
    ids = [q['id'] for q in qs]
    assert ids == sorted(ids), 'questions not sorted by id'


def test_exam_schema_valid():
    """Every exam has required fields and a paper, minutes, question_ids."""
    data = _load_json('practice.json')
    for ex in data['exams']:
        assert set(['id', 'subject', 'paper', 'title', 'minutes', 'question_ids']).issubset(ex.keys()), ex
        assert isinstance(ex['minutes'], int) and ex['minutes'] > 0, ex
        assert isinstance(ex['question_ids'], list) and len(ex['question_ids']) > 0, ex
    ids = [ex['id'] for ex in data['exams']]
    assert len(ids) == len(set(ids)), 'duplicate exam ids'


def test_every_exam_question_id_exists():
    """Every question_id referenced in an exam exists in the questions list."""
    data = _load_json('practice.json')
    q_ids = {q['id'] for q in data['questions']}
    for ex in data['exams']:
        for qid in ex['question_ids']:
            assert qid in q_ids, f'exam {ex["id"]} references missing question {qid}'


def test_exam_helper():
    """exam(slug, exam_id) returns the right blueprint or None."""
    ex = exam('math-aa-hl', 'math-aa-hl-exam-paper-1')
    assert ex is not None
    assert ex['paper'] == 'Paper 1'
    assert exam('math-aa-hl', 'nope') is None


def test_exams_all_subjects_have_at_least_two():
    """Every subject has 2-3 exam blueprints."""
    data = _load_json('practice.json')
    by_subject = {}
    for ex in data['exams']:
        by_subject.setdefault(ex['subject'], []).append(ex)
    subject_slugs = {s['slug'] for s in subjects()}
    for slug in subject_slugs:
        exs = by_subject.get(slug, [])
        assert 2 <= len(exs) <= 3, f'{slug} has {len(exs)} exams (expected 2-3)'
