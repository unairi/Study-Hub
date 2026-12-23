"""
IB Study Hub - Flask Application
A comprehensive study management system for International Baccalaureate students.
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime, timedelta
import os

app = Flask(__name__, template_folder='templates', static_folder='static')

# Sample data for templates
SAMPLE_HOMEWORK = [
    {
        'id': 1,
        'title': 'Physics HL Option D: Stationary Waves IA',
        'subject': 'Physics',
        'assessment_type': 'Internal Assessment',
        'description': 'Investigate the relationship between frequency and wavelength in stationary waves on a string.',
        'due_date': datetime.now() + timedelta(days=2),
        'status': 'due_soon',
        'priority': 'high',
        'progress': 30,
        'subject_code': '7',
        'level': 'HL'
    },
    {
        'id': 2,
        'title': 'History IA: Cold War Proxy Conflicts',
        'subject': 'History',
        'assessment_type': 'Internal Assessment',
        'description': 'Analyse the causes and consequences of proxy conflicts during the Cold War period.',
        'due_date': datetime.now() + timedelta(days=5),
        'status': 'in_progress',
        'priority': 'medium',
        'progress': 60,
        'subject_code': '3',
        'level': 'HL'
    },
    {
        'id': 3,
        'title': 'Mathematics AA HL Calculus Task Stream',
        'subject': 'Mathematics',
        'assessment_type': 'Task Stream',
        'description': 'Explore the application of integration techniques in solving real-world optimisation problems.',
        'due_date': datetime.now() + timedelta(days=14),
        'status': 'not_started',
        'priority': 'low',
        'progress': 0,
        'subject_code': '0',
        'level': 'HL'
    },
    {
        'id': 4,
        'title': 'Spanish B Oral Examination Preparation',
        'subject': 'Spanish B',
        'assessment_type': 'External Assessment',
        'description': 'Prepare for oral examination covering personal response and visual text.',
        'due_date': datetime.now() + timedelta(days=20),
        'status': 'not_started',
        'priority': 'medium',
        'progress': 0,
        'subject_code': '5',
        'level': 'SL'
    },
    {
        'id': 5,
        'title': 'Chemistry Lab Report: Electrolysis',
        'subject': 'Chemistry',
        'assessment_type': 'Internal Assessment',
        'description': 'Investigate factors affecting the efficiency of electrolysis processes.',
        'due_date': datetime.now() - timedelta(days=1),
        'status': 'overdue',
        'priority': 'high',
        'progress': 90,
        'subject_code': '6',
        'level': 'SL'
    },
    {
        'id': 6,
        'title': 'TOK Essay: Knowledge and Technology',
        'subject': 'TOK',
        'assessment_type': 'Essay',
        'description': 'Explore the relationship between knowledge and technological development in the 21st century.',
        'due_date': datetime.now() + timedelta(days=7),
        'status': 'not_started',
        'priority': 'high',
        'progress': 0,
        'subject_code': 'TOK',
        'level': ''
    }
]

SAMPLE_ACTIVITIES = [
    {
        'id': 1,
        'title': 'CAS Service Project: Community Garden',
        'date': '2026-11-15',
        'type': 'service',
        'description': 'Weekly maintenance of the school community garden as part of CAS Service.',
        'hours': 2,
        'status': 'in_progress'
    },
    {
        'id': 2,
        'title': 'IB Mock Exams',
        'date': '2026-05-15',
        'type': 'exam',
        'description': 'Practice examinations for all subjects. Study intensively during this period.',
        'hours': 0,
        'status': 'upcoming'
    },
    {
        'id': 3,
        'title': 'Creativity: School Play Auditions',
        'date': '2026-03-01',
        'type': 'eading',
        'description': 'Audition preparations for the annual school play production.',
        'hours': 0,
        'status': 'completed'
    },
    {
        'id': 4,
        'title': 'Group 4 Project: Renewable Energy',
        'date': '2026-04-20',
        'type': 'collaborative',
        'description': 'Cross-curricular science project on sustainable energy solutions.',
        'hours': 0,
        'status': 'in_progress'
    }
]

SAMPLE_QUESTIONS = [
    {
        'id': 1,
        'title': 'Understanding Einstein Field Equations in Physics HL',
        'subject': 'Physics',
        'excerpt': 'I am struggling to comprehend the mathematical formulation of general relativity...',
        'date': '2026-12-20',
        'answers': 3,
        'upvotes': 12
    },
    {
        'id': 2,
        'title': 'TOK Claim: Technology Creates Knowledge',
        'subject': 'TOK',
        'excerpt': 'I need help developing my argument about how technology influences knowledge creation...',
        'date': '2026-12-18',
        'answers': 5,
        'upvotes': 21
    },
    {
        'id': 3,
        'title': 'History IA Source Critique: Cold War Archives',
        'subject': 'History',
        'excerpt': 'How do I properly critique Soviet-era archival sources for my IA on the Cold War?',
        'date': '2026-12-15',
        'answers': 2,
        'upvotes': 8
    }
]

CORE_SUBJECTS = [
    {
        'name': 'Mathematics Analysis and Approaches HL',
        'icon': '🔢',
        'resources': [
            {'title': 'Formula Booklet', 'url': '#', 'type': 'PDF'},
            {'title': 'Past Papers 2020-2025', 'url': '#', 'type': 'Archive'},
            {'title': 'Topic Revision Guides', 'url': '#', 'type': 'Notes'},
            {'title': 'Problem Solving Videos', 'url': '#', 'type': 'Video'},
        ]
    },
    {
        'name': 'Sciences (Physics, Chemistry, Biology)',
        'icon': '🔬',
        'resources': [
            {'title': 'Subject Guides', 'url': '#', 'type': 'PDF'},
            {'title': 'Lab Reports Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Data-Based Inquiry Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'AA/TS Exploration Materials', 'url': '#', 'type': 'Resources'},
        ]
    },
    {
        'name': 'History HL/SL',
        'icon': '📜',
        'resources': [
            {'title': 'Essay Planning Templates', 'url': '#', 'type': 'Template'},
            {'title': 'Paper 1 Practice Questions', 'url': '#', 'type': 'Practice'},
            {'title': 'Source Analysis Guides', 'url': '#', 'type': 'Guide'},
            {'title': 'Topic Commentaries Archive', 'url': '#', 'type': 'Archive'},
        ]
    },
    {
        'name': 'Language A: Literature',
        'icon': '📖',
        'resources': [
            {'title': 'Comparative Commentaries', 'url': '#', 'type': 'Guide'},
            {'title': 'Poetry Analysis Tools', 'url': '#', 'type': 'Template'},
            {'title': 'Textbook Study Notes', 'url': '#', 'type': 'Notes'},
            {'title': 'Oral HL Preparation', 'url': '#', 'type': 'Guide'},
        ]
    }
]


@app.route('/')
def index():
    """Redirect to dashboard"""
    return redirect(url_for('dashboard'))


@app.route('/dashboard')
def dashboard():
    """Dashboard home page"""
    homeworks = sorted(SAMPLE_HOMEWORK, key=lambda x: x['due_date'])
    activities = sorted(SAMPLE_ACTIVITIES, key=lambda x: x['date'])
    
    return render_template('dashboard.html',
        active_page='dashboard',
        homeworks=homeworks,
        activities=activities
    )


@app.route('/homework')
def homework():
    """Homework listing page"""
    overdue = [h for h in SAMPLE_HOMEWORK if h['status'] == 'overdue']
    due_today = [h for h in SAMPLE_HOMEWORK if h['status'] == 'due_today']
    due_soon = [h for h in SAMPLE_HOMEWORK if h['status'] == 'due_soon']
    not_started = [h for h in SAMPLE_HOMEWORK if h['status'] == 'not_started']
    
    # Sort all homework by due date
    all_homework = sorted(SAMPLE_HOMEWORK, key=lambda x: x['due_date'])
    
    # Format due dates
    for hw in all_homework:
        hw['due_date'] = hw['due_date'].strftime('%Y-%m-%d')
        hw['due_soon'] = hw['status'] == 'due_soon'
        hw['overdue'] = hw['status'] == 'overdue'
    
    return render_template('homework.html',
        active_page='homework',
        all_homework=all_homework
    )


@app.route('/activities')
def activities():
    """Activities/CAS page - separate from homework"""
    return render_template('activities.html',
        active_page='activities',
        activities=SAMPLE_ACTIVITIES
    )


@app.route('/questions')
def questions():
    """Questions and help page"""
    return render_template('questions.html',
        active_page='questions',
        recent_questions=SAMPLE_QUESTIONS
    )


@app.route('/resources')
def resources():
    """Resources page"""
    return render_template('resources.html',
        active_page='resources',
        core_subjects=CORE_SUBJECTS
    )


@app.route('/profile')
def profile():
    """User profile page"""
    profile = {
        'name': 'Alex Chen',
        'program': 'IB Diploma Programme',
        'year': '2',
        'initials': 'AC',
        'subjects': [
            {'name': 'Mathematics Analysis and Approaches', 'level': 'HL', 'code': '7', 'grade': '5'},
            {'name': 'Physics', 'level': 'HL', 'code': '7', 'grade': '6'},
            {'name': 'Chemistry', 'level': 'SL', 'code': '6', 'grade': '6'},
            {'name': 'Biology', 'level': 'SL', 'code': '6', 'grade': '5'},
            {'name': 'History', 'level': 'HL', 'code': '3', 'grade': '7'},
            {'name': 'Spanish B', 'level': 'SL', 'code': '5', 'grade': '6'},
            {'name': 'English A: Language and Literature', 'level': 'HL', 'code': '1', 'grade': '6'},
            {'name': 'Theory of Knowledge', 'level': '', 'code': 'TOK', 'grade': 'A'},
        ],
        'ee_topic': 'The Role of Technology in Shaping Modern Knowledge',
        'ee_status': 'Research Phase'
    }
    
    stats = {
        'homework_completed': 24,
        'homework_total': 42,
        'activities_completed': 18,
        'activities_total': 25,
        'study_hours': 89,
        'ee_status': 'Research Phase',
        'tok_status': 'Drafting',
        'cas_status': 'Submitted'
    }
    
    badges = [
        {'icon': '🏆', 'name': 'IA Master', 'description': 'Completed all internal assessments'},
        {'icon': '📚', 'name': 'TOK Scholar', 'description': 'Submitted TOK essay'},
        {'icon': '🌱', 'name': 'CAS Achiever', 'description': '100 hours of CAS completed'},
        {'icon': '🎓', 'name': 'EE Excell', 'description': 'Extended Essay A grade'},
    ]
    
    return render_template('profile.html',
        active_page='profile',
        profile=profile,
        stats=stats,
        badges=badges
    )


@app.route('/homework/new', methods=['GET', 'POST'])
def new_homework():
    """New homework assignment page"""
    if request.method == 'POST':
        # In a real app, this would save to a database
        return redirect(url_for('homework'))
    return render_template('new_homework.html', active_page='homework')


@app.route('/activities/new', methods=['GET', 'POST'])
def new_activity():
    """New activity page"""
    if request.method == 'POST':
        # In a real app, this would save to a database
        return redirect(url_for('activities'))
    return render_template('new_activity.html', active_page='activities')


# API endpoints for AJAX calls
@app.route('/api/homework/status/<int:homework_id>')
def homework_status(homework_id):
    """Update homework status"""
    return jsonify({'success': True})


@app.route('/api/stats')
def api_stats():
    """Get current statistics"""
    return jsonify({
        'homework_completed': 24,
        'homework_total': 42,
        'activities_completed': 18,
        'activities_total': 25
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)