#!/usr/bin/env python3
"""Study Hub Flask Application Factory.

Creates and configures the Flask app with all blueprints registered,
 Jinja context processors, and route handlers.
"""

import os
from flask import Flask, render_template, jsonify, request, session, redirect, url_for

from blueprints import register_blueprints
from resources_data import resources_data
from security import login_required, api_unauthorized, optionally_login_required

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

    # Set CORE_SUBJECTS and resources_data as app context for template access
    app.CORE_SUBJECTS = CORE_SUBJECTS
    app.resources_data = resources_data

    # Context processor to make CORE_SUBJECTS, resources_data and user info available in all templates
    @app.context_processor
    def inject_context():
        # Determine if user is "logged in" for template purposes
        user_id = session.get('user_id')
        user_name = session.get('user_name', 'Student')
        user_email = session.get('user_email', 'student@example.com')
        user_initials = user_name[:2].upper() if user_name else 'U'

        # Resources summary for template
        resources_summary = {}
        if hasattr(app, 'resources_data'):
            rd = app.resources_data
            if 'class_summary' in rd:
                resources_summary = rd['class_summary']

        return dict(
            user_id=user_id,
            user_name=user_name,
            user_email=user_email,
            user_initials=user_initials,
            resources_summary=resources_summary,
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
        # Get user info for template
        user_id = session.get('user_id')
        user_name = session.get('user_name', 'Student')
        user_email = session.get('user_email', 'student@example.com')
        user_initials = user_name[:2].upper() if user_name else 'U'

        return render_template('dashboard.html', 
            active_page='dashboard',
            user_id=user_id,
            user_name=user_name,
            user_email=user_email,
            user_initials=user_initials,
            homeworks=[],
            activities=[],
            upcoming_activities=[]
        )

    @app.route('/homework')
    @login_required
    def homework():
        return render_template('homework.html')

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
        return render_template('resources.html', subjects=CORE_SUBJECTS, resources_data=resources_data)

    @app.route('/practice')
    @login_required
    def practice():
        return render_template('practice.html')

    @app.route('/profile')
    @login_required
    def profile():
        return render_template('profile.html')

    # API routes with @api_unauthorized
    @app.route('/api/homework', methods=['GET', 'POST'])
    @api_unauthorized
    def api_homework():
        if request.method == 'GET':
            return jsonify({'homeworks': [], 'count': 0})
        elif request.method == 'POST':
            data = request.get_json() or {}
            return jsonify({
                'success': True,
                'homework': {
                    'id': 1,
                    'title': data.get('title', 'New Assignment'),
                    'subject': data.get('subject', 'Mathematics'),
                    'due_date': data.get('due_date', ''),
                    'status': 'pending',
                }
            })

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