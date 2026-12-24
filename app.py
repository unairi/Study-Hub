#!/usr/bin/env python3
"""Study Hub Flask Application Factory.

Creates and configures the Flask app with all blueprints registered,
 Jinja context processors, and route handlers.
"""

import os
import json
from datetime import datetime
from flask import Flask, render_template, jsonify, request, session, redirect, url_for

from blueprints import register_blueprints
from resources_data import resources_by_class, total_resources
from security import login_required, api_unauthorized, optionally_login_required
from models import db, Homework, User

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

    # Register all blueprints
    register_blueprints(app)

    # --- Database (Flask-SQLAlchemy) ---
    # On Vercel serverless the deployment filesystem is read-only except /tmp,
    # so a file-based SQLite DB must live in /tmp (or a DATABASE_URL override).
    app_dir = os.path.dirname(os.path.abspath(__file__))
    default_db_uri = 'sqlite:///' + os.path.join(app_dir, 'study_hub.db')
    if os.environ.get('VERCEL') == '1':
        default_db_uri = 'sqlite:////tmp/study_hub.db'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', default_db_uri)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()

    # Expose resources data (from resources_data.py) and subjects to templates
    app.resources_data = {
        'resources_by_class': resources_by_class,
        'total_resources': total_resources,
    }
    app.CORE_SUBJECTS = CORE_SUBJECTS
    app.ALL_RESOURCE_CLASSES = list(resources_by_class.keys())

    # Context processor to make user info and resources available in all templates
    @app.context_processor
    def inject_context():
        # Determine if user is "logged in" for template purposes
        user_id = session.get('user_id')
        user_name = session.get('user_name', 'Student')
        user_email = session.get('user_email', 'student@example.com')
        user_initials = user_name[:2].upper() if user_name else 'U'

        return dict(
            user_id=user_id,
            user_name=user_name,
            user_email=user_email,
            user_initials=user_initials,
            resources_by_class=app.resources_data['resources_by_class'],
            total_resources=app.resources_data['total_resources'],
            all_resource_classes=app.ALL_RESOURCE_CLASSES,
        )

    # Landing page route
    @app.route('/')
    def index():
        # If logged in, redirect to dashboard
        if session.get('user_id'):
            return redirect(url_for('dashboard'))
        # Show landing page for logged-out users
        return render_template('landing.html')

    # Protected routes with @login_required
    @app.route('/dashboard')
    @login_required
    def dashboard():
        user_id = session.get('user_id')
        user_name = session.get('user_name', 'Student')
        user_email = session.get('user_email', 'student@example.com')
        user_initials = user_name[:2].upper() if user_name else 'U'

        user = current_user()
        homeworks = (
            Homework.query.filter_by(user_id=user_id)
            .order_by(Homework.due_date.is_(None).asc(), Homework.due_date.asc(), Homework.created_at.desc())
            .all()
        )
        activities = []
        upcoming_activities = []

        return render_template('dashboard.html',
            active_page='dashboard',
            user_id=user_id,
            user_name=user_name,
            user_email=user_email,
            user_initials=user_initials,
            homeworks=[h.to_dict() for h in homeworks],
            activities=activities,
            upcoming_activities=upcoming_activities,
            chosen_classes=user.chosen_classes_list if user else [],
        )

    @app.route('/homework')
    @login_required
    def homework():
        user_id = session.get('user_id')
        homeworks = (
            Homework.query.filter_by(user_id=user_id)
            .order_by(Homework.due_date.is_(None).asc(), Homework.due_date.asc(), Homework.created_at.desc())
            .all()
        )
        return render_template('homework.html',
            active_page='homework',
            homeworks=[h.to_dict() for h in homeworks],
        )

    @app.route('/homework/new', methods=['GET', 'POST'])
    @login_required
    def new_homework():
        if request.method == 'POST':
            user_id = session.get('user_id')
            due_date = None
            raw_due = (request.form.get('due_date') or '').strip()
            if raw_due:
                try:
                    due_date = datetime.strptime(raw_due, '%Y-%m-%d').date()
                except ValueError:
                    due_date = None
            hw = Homework(
                user_id=user_id,
                title=(request.form.get('title') or '').strip() or 'Untitled Assignment',
                subject=(request.form.get('subject') or '').strip(),
                level=(request.form.get('level') or None),
                due_date=due_date,
                status=(request.form.get('status') or 'pending'),
                description=(request.form.get('description') or '').strip(),
                priority=(request.form.get('priority') or 'medium'),
                assessment_type=(request.form.get('assessment-type') or request.form.get('assessment_type') or '').strip(),
            )
            db.session.add(hw)
            db.session.commit()
            return redirect(url_for('homework'))
        return render_template('new_homework.html', active_page='homework')

    @app.route('/activities')
    @login_required
    def activities():
        return render_template('activities.html')

    @app.route('/questions')
    @login_required
    def questions():
        return render_template('questions.html')

    @app.route('/resources')
    @login_required
    def resources():
        user = current_user()
        chosen = user.chosen_classes_list if user else []
        all_classes = list(resources_by_class.keys())

        # Build subject cards with counts. When the user has chosen classes,
        # filter to those (logged-in personalised view); otherwise show all
        # classes (public/browse view).
        subjects = []
        for class_name in all_classes:
            if chosen and class_name not in chosen:
                continue
            raw_resources = resources_by_class.get(class_name, []) or []
            class_resources = []
            for r in raw_resources:
                link = r.get('link') or ''
                class_resources.append({
                    'link': link,
                    'type': r.get('type') or 'Resource',
                    'notes': r.get('notes') or '',
                    'is_url': link.startswith('http'),
                })
            subjects.append({
                'name': class_name,
                'count': len(class_resources),
                'resources': class_resources,
            })

        return render_template('resources.html',
            active_page='resources',
            subjects=subjects,
            chosen_classes=chosen,
            all_classes=all_classes,
            show_all=not bool(chosen),
        )

    # Save the user's chosen classes (from Profile). Stored as JSON on the
    # User model and used to personalise the /resources view.
    @app.route('/api/user/classes', methods=['POST'])
    @api_unauthorized
    def api_user_classes():
        user = current_user()
        if not user:
            return jsonify({'error': 'unauthorized'}), 401
        data = request.get_json() or {}
        classes = data.get('classes', [])
        if not isinstance(classes, list):
            return jsonify({'error': 'classes must be a list'}), 400
        user.chosen_classes_list = classes
        db.session.commit()
        return jsonify({'success': True, 'classes': user.chosen_classes_list})

    @app.route('/practice')
    @login_required
    def practice():
        return render_template('practice.html')

    @app.route('/profile')
    @login_required
    def profile():
        user_id = session.get('user_id')
        user = current_user()
        profile = {
            'name': user.name or 'Student',
            'email': user.email or 'student@example.com',
            'initials': (user.name[:2].upper() if user.name else 'US'),
            'school': 'IB School',
            'program': 'IB Diploma Programme',
        }
        all_classes = list(resources_by_class.keys())
        return render_template('profile.html',
            user=user,
            profile=profile,
            all_classes=all_classes,
            chosen_classes=user.chosen_classes_list if user else [],
        )

    # API routes with @api_unauthorized
    @app.route('/api/homework', methods=['GET', 'POST'])
    @api_unauthorized
    def api_homework():
        user_id = session.get('user_id')
        if request.method == 'GET':
            homeworks = (
                Homework.query.filter_by(user_id=user_id)
                .order_by(Homework.due_date.is_(None).asc(), Homework.due_date.asc(), Homework.created_at.desc())
                .all()
            )
            return jsonify({'homeworks': [h.to_dict() for h in homeworks], 'count': len(homeworks)})

        data = request.get_json() or {}
        due_date = None
        if data.get('due_date'):
            try:
                due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()
            except ValueError:
                due_date = None
        hw = Homework(
            user_id=user_id,
            title=(data.get('title') or '').strip() or 'Untitled Assignment',
            subject=(data.get('subject') or '').strip(),
            level=(data.get('level') or None),
            due_date=due_date,
            status=(data.get('status') or 'pending'),
            description=(data.get('description') or '').strip(),
            priority=(data.get('priority') or 'medium'),
            assessment_type=(data.get('assessment_type') or '').strip(),
        )
        db.session.add(hw)
        db.session.commit()
        return jsonify({'success': True, 'homework': hw.to_dict()}), 201

    @app.route('/api/homework/<int:homework_id>', methods=['GET', 'PUT', 'PATCH', 'DELETE'])
    @api_unauthorized
    def api_homework_item(homework_id):
        user_id = session.get('user_id')
        hw = Homework.query.filter_by(id=homework_id, user_id=user_id).first()
        if not hw:
            return jsonify({'error': 'not found'}), 404
        if request.method == 'GET':
            return jsonify({'homework': hw.to_dict()})
        if request.method == 'DELETE':
            db.session.delete(hw)
            db.session.commit()
            return jsonify({'success': True})
        data = request.get_json() or {}
        if 'title' in data:
            hw.title = (data['title'] or '').strip() or hw.title
        if 'subject' in data:
            hw.subject = (data['subject'] or '').strip()
        if 'level' in data:
            hw.level = data['level'] or None
        if 'due_date' in data:
            if data['due_date']:
                try:
                    hw.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()
                except ValueError:
                    pass
            else:
                hw.due_date = None
        if 'status' in data:
            hw.status = data['status']
        if 'description' in data:
            hw.description = (data['description'] or '').strip()
        if 'priority' in data:
            hw.priority = data['priority']
        if 'assessment_type' in data:
            hw.assessment_type = (data['assessment_type'] or '').strip()
        db.session.commit()
        return jsonify({'success': True, 'homework': hw.to_dict()})

    @app.route('/api/practice/questions', methods=['GET'])
    @api_unauthorized
    def api_practice_questions():
        subject = request.args.get('subject', '')
        return jsonify({
            'questions': [],
            'count': 0,
            'subject': subject,
        })

    # Gmail connection route with @optionally_login_required
    @app.route('/gmail/connect')
    @optionally_login_required
    def gmail_connect():
        return render_template('gmail_connect.html')

    # --- current user helper ---
    def current_user():
        """Return the logged-in User model instance, or None."""
        user_id = session.get('user_id')
        if not user_id:
            return None
        return db.session.get(User, user_id)

    # Auth callback (Google OAuth callback endpoint). No real Google OAuth
    # credentials are configured for this project, so this is a dev-friendly
    # stub that signs in as a persistent demo user and sets the session.
    # It intentionally never 404s (WS1 requirement).
    @app.route('/auth/callback')
    def auth_callback():
        next_url = request.args.get('next') or url_for('dashboard')
        email = session.get('pending_email') or 'demo@studyhub.local'
        name = session.get('pending_name') or 'Demo Student'
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, name=name, provider='google')
            db.session.add(user)
            db.session.commit()
        session['user_id'] = user.id
        session['user_name'] = user.name
        session['user_email'] = user.email
        session.pop('pending_email', None)
        session.pop('pending_name', None)
        return redirect(next_url)

    # Auth routes (simple placeholder)
    @app.route('/login')
    def login():
        next_url = request.args.get('next') or url_for('index')
        return render_template('login.html', next_url=next_url)

    @app.route('/logout')
    def logout():
        session.pop('user_id', None)
        session.pop('user_name', None)
        session.pop('user_email', None)
        return redirect(url_for('index'))

    @app.route('/signup')
    def signup():
        return render_template('login.html')

    return app


# Create app instance for direct running
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)