#!/usr/bin/env python3
"""Study Hub Flask Application Factory.

Creates and configures the Flask app with all blueprints registered,
Jinja context processors, and route handlers.
"""

import os
from flask import Flask, render_template, request, session, redirect, url_for, jsonify

from blueprints import register_blueprints
from models import db, User
from security import require_csrf, csrf_token
from flask_migrate import Migrate

# CORE_SUBJECTS data (kept from original app.py) - for backward compatibility
CORE_SUBJECTS = [
    {
        'name': 'Mathematics Analysis and Approaches HL',
        'icon': '🔢',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Problem Solving Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
            {'title': 'Internal Assessment Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'Mathematics Analysis and Approaches SL',
        'icon': '🔢',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Problem Solving Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
            {'title': 'Internal Assessment Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'Mathematics Applications and Interpretation HL',
        'icon': '📊',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Data Interpretation Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
            {'title': 'Internal Assessment Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'Mathematics Applications and Interpretation SL',
        'icon': '📊',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Data Interpretation Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
            {'title': 'Internal Assessment Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'Sciences (Physics)',
        'icon': '🔬',
        'group': '4',
        'resources': [
            {'title': 'Subject Guide', 'url': '#', 'type': 'PDF'},
            {'title': 'Lab Reports Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Data-Based Inquiry Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Physics IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'Option Topics (A-D)', 'url': '#', 'type': 'Notes'},
        ]
    },
    {
        'name': 'Sciences (Chemistry)',
        'icon': '⚗️',
        'group': '4',
        'resources': [
            {'title': 'Subject Guide', 'url': '#', 'type': 'PDF'},
            {'title': 'Lab Reports Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Data-Based Inquiry Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Chemistry IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'Option Topics (A-E)', 'url': '#', 'type': 'Notes'},
        ]
    },
    {
        'name': 'Sciences (Biology)',
        'icon': '🧬',
        'group': '4',
        'resources': [
            {'title': 'Subject Guide', 'url': '#', 'type': 'PDF'},
            {'title': 'Lab Reports Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Data-Based Inquiry Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Biology IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'Option Topics (A-E)', 'url': '#', 'type': 'Notes'},
        ]
    },
    {
        'name': 'History HL/SL',
        'icon': '📜',
        'group': '3',
        'resources': [
            {'title': 'Essay Planning Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Paper 1 Practice Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Source Analysis Guides', 'url': '#', 'type': 'Guide'},
            {'title': 'Topic Commentaries Archive', 'url': '#', 'type': 'Archive'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Internal Assessment Guide', 'url': '#', 'type': 'Guide'},
            {'title': 'Paper 2 Essay Structures', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'History (Route 2: 20th Century)',
        'icon': '🗺️',
        'group': '3',
        'resources': [
            {'title': 'Paper 1 Practice Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Paper 2 Essay Structures', 'url': '#', 'type': 'Guide'},
            {'title': 'Source Analysis Guides', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'English A: Literature',
        'icon': '📖',
        'group': '1',
        'resources': [
            {'title': 'Comparative Commentaries', 'url': '#', 'type': 'Guide'},
            {'title': 'Poetry Analysis Tools', 'url': '#', 'type': 'Template'},
            {'title': 'Textbook Study Notes', 'url': '#', 'type': 'Notes'},
            {'title': 'Oral HL Preparation', 'url': '#', 'type': 'Guide'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'IOC (Internal Oral Commentary) Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'English A: Language and Literature',
        'icon': '📝',
        'group': '1',
        'resources': [
            {'title': 'Comparative Commentaries', 'url': '#', 'type': 'Guide'},
            {'title': 'Textual Analysis Guide', 'url': '#', 'type': 'Guide'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'IOC (Internal Oral Commentary) Guide', 'url': '#', 'type': 'Guide'},
        ]
    },
    {
        'name': 'Spanish B',
        'icon': '🇪🇸',
        'group': '2',
        'resources': [
            {'title': 'Oral Preparation Guide', 'url': '#', 'type': 'Guide'},
            {'title': 'Written Assignment Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Grammar & Vocabulary Exercises', 'url': '#', 'type': 'Practice'},
        ]
    },
    {
        'name': 'French B',
        'icon': '🇫🇷',
        'group': '2',
        'resources': [
            {'title': 'Oral Preparation Guide', 'url': '#', 'type': 'Guide'},
            {'title': 'Written Assignment Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Grammar & Vocabulary Exercises', 'url': '#', 'type': 'Practice'},
        ]
    },
    {
        'name': 'Physics HL',
        'icon': '📐',
        'group': '4',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Core Topics Notes', 'url': '#', 'type': 'Notes'},
            {'title': 'Option Topics (A-D)', 'url': '#', 'type': 'Notes'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Physics IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
        ]
    },
    {
        'name': 'Chemistry HL',
        'icon': '⚗️',
        'group': '4',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Core Topics Notes', 'url': '#', 'type': 'Notes'},
            {'title': 'Option Topics (A-E)', 'url': '#', 'type': 'Notes'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Chemistry IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
        ]
    },
    {
        'name': 'Biology HL',
        'icon': '🧬',
        'group': '4',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Core Topics Notes', 'url': '#', 'type': 'Notes'},
            {'title': 'Option Topics (A-E)', 'url': '#', 'type': 'Notes'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Biology IA Exploration', 'url': '#', 'type': 'Guide'},
            {'title': 'Practical Skills Videos', 'url': '#', 'type': 'Video'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
        ]
    },
    {
        'name': 'Mathematics AI HL',
        'icon': '📈',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Data Analysis Projects', 'url': '#', 'type': 'Project'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
        ]
    },
    {
        'name': 'Mathematics AI SL',
        'icon': '📈',
        'group': '5',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Data Analysis Projects', 'url': '#', 'type': 'Project'},
            {'title': 'IB Style Mock Exams', 'url': '#', 'type': 'Exam'},
        ]
    },
]


def create_app():
    """Application factory: create and configure the Flask app."""
    app = Flask(__name__)
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Session cookie settings
    app.config['SESSION_COOKIE_SECURE'] = os.environ.get('VERCEL') == '1'
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['PERMANENT_SESSION_LIFETIME'] = 60 * 60 * 24 * 30  # 30 days

    # --- Database (Flask-SQLAlchemy) ---
    # DATABASE_URL env var (postgres:// -> postgresql:// for psycopg 3).
    # Falls back to instance/study_hub.db for local development.
    # The old Vercel /tmp SQLite hack is removed; use DATABASE_URL on Vercel.
    database_url = os.environ.get('DATABASE_URL')
    if database_url and database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)

    app_dir = os.path.dirname(os.path.abspath(__file__))
    if os.environ.get('VERCEL') == '1':
        # On Vercel, the filesystem is read-only except /tmp.
        # Use /tmp for SQLite fallback (not recommended for production; set DATABASE_URL).
        default_db_uri = 'sqlite:////tmp/study_hub.db'
    else:
        default_db_uri = 'sqlite:///' + os.path.join(app_dir, 'instance', 'study_hub.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url or default_db_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    Migrate(app, db)
    
    # CSRF protection for state-changing requests (POST/PUT/PATCH/DELETE).
    require_csrf(app)
    
    # Ensure instance folder exists (only for local development)
    if os.environ.get('VERCEL') != '1':
        os.makedirs(os.path.join(app_dir, 'instance'), exist_ok=True)

    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            print(f"Warning: Could not create database tables: {e}")

    # Register all blueprints (route definitions live in blueprints/*.py)
    register_blueprints(app)

    # ------------------------------------------------------------------ Onboarding guard
    # Logged-in users with incomplete onboarding can only reach /onboarding,
    # /settings (where it can be edited later), /logout, static assets and
    # API endpoints; every other app page redirects to /onboarding. Completed
    # users visiting /onboarding are sent to /dashboard by the route itself.
    _ONBOARDING_EXEMPT_PATHS = {'/onboarding', '/settings', '/logout'}

    @app.before_request
    def _redirect_incomplete_onboarding():
        path = request.path
        if path.startswith('/static/') or path.startswith('/api/'):
            return None
        if path in _ONBOARDING_EXEMPT_PATHS:
            return None
        if not session.get('user_id'):
            return None
        user = db.session.get(User, session['user_id'])
        if user is None or user.onboarding_complete:
            return None
        return redirect(url_for('auth.onboarding'))

    # Landing page route
    @app.route('/')
    def index():
        # If logged in, redirect to dashboard
        if session.get('user_id'):
            return redirect(url_for('homework.dashboard'))
        # Show landing page for logged-out users
        return render_template('landing.html')

    # ------------------------------------------------------------------ Error pages
    # HTML errors render the styled paper-notebook error pages; /api/* routes
    # return JSON so API clients never receive an HTML error page.
    @app.errorhandler(404)
    def _not_found(e):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'not found'}), 404
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def _server_error(e):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'internal server error'}), 500
        return render_template('errors/500.html'), 500

    # Context processor to make user info available in all templates
    @app.context_processor
    def inject_context():
        user_id = session.get('user_id')
        user_name = session.get('user_name', 'Student')
        user_email = session.get('user_email', 'student@example.com')
        user_initials = user_name[:2].upper() if user_name else 'U'
        user_theme_pref = 'system'
        profile_picture_url = None
        if user_id:
            user = db.session.get(User, user_id)
            if user and user.theme_pref:
                user_theme_pref = user.theme_pref
            if user and user.profile_picture_url:
                profile_picture_url = user.profile_picture_url

        return dict(
            user_id=user_id,
            user_name=user_name,
            user_email=user_email,
            user_initials=user_initials,
            user_theme_pref=user_theme_pref,
            profile_picture_url=profile_picture_url,
            csrf_token=csrf_token,
        )

    return app


# Create app instance for direct running
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
