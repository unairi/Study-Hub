"""Security and authentication for Study Hub."""


def login_required(f):
    """Decorator to require login for a route."""

    from functools import wraps
    import flask

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not flask.session.get('user_id'):
            next_url = flask.request.full_path
            return flask.redirect(flask.url_for('login', next=next_url))
        return f(*args, **kwargs)

    return decorated_function


def api_unauthorized(f):
    """Decorator to return 401 JSON for API endpoints when not authenticated."""

    from functools import wraps
    import flask

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not flask.session.get('user_id'):
            return flask.jsonify({'error': 'unauthorized'}), 401
        return f(*args, **kwargs)

    return decorated_function


def optionally_login_required(f):
    """Decorator: login required for HTML routes, 401 JSON for API routes."""

    from functools import wraps
    import flask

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
            return flask.redirect(flask.url_for('login', next=next_url))

        return f(*args, **kwargs)

    return decorated_function