"""
IB Study Hub - Flask Application
A comprehensive study management system for International Baccalaureate students.
"""

import os
import json
import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps

import flask
from flask import Flask, render_template, request, redirect, url_for, jsonify, session as flask_session

# ── Configuration ──────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("STUDY_HUB_SECRET", secrets.token_hex(32))
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = False  # Set True behind HTTPS

# ── Database ───────────────────────────────────────────────────────────────
DATABASE_PATH = os.environ.get(
    "STUDY_HUB_DB",
    "/Users/unai/StudyHub/data/communications.db",
)

def get_db():
    """Get a DB connection, creating the tables if needed."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    _init_db(conn)
    return conn


def _init_db(conn):
    """Initialize database tables."""
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Homework table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_name TEXT NOT NULL,
            subject TEXT NOT NULL,
            ib_topic TEXT,
            ib_level TEXT,
            due_date TEXT NOT NULL,
            priority TEXT DEFAULT 'medium',
            description TEXT,
            source TEXT DEFAULT 'manual',
            status TEXT DEFAULT 'not_started',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Gmail sync state
    cur.execute("""
        CREATE TABLE IF NOT EXISTS gmail_state (
            user_id INTEGER PRIMARY KEY,
            connected INTEGER DEFAULT 0,
            last_sync TEXT,
            emails_scanned INTEGER DEFAULT 0,
            sheets_discovered INTEGER DEFAULT 0,
            last_error TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Synced sheets / resources
    cur.execute("""
        CREATE TABLE IF NOT EXISTS synced_sheets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            sheet_title TEXT,
            sheet_id TEXT,
            discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Practice questions
    cur.execute("""
        CREATE TABLE IF NOT EXISTS practice_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            ib_topic TEXT,
            ib_level TEXT,
            question_text TEXT NOT NULL,
            answer TEXT,
            hint TEXT,
            difficulty TEXT DEFAULT 'medium',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # User progress / stats
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_progress (
            user_id INTEGER PRIMARY KEY,
            total_homework INTEGER DEFAULT 0,
            completed_homework INTEGER DEFAULT 0,
            total_activities INTEGER DEFAULT 0,
            completed_activities INTEGER DEFAULT 0,
            study_hours INTEGER DEFAULT 0,
            ee_status TEXT DEFAULT '',
            tok_status TEXT DEFAULT '',
            cas_status TEXT DEFAULT '',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()


# Initialize DB on first import
try:
    _init_db(get_db())
except Exception:
    pass


# ── Auth helpers ───────────────────────────────────────────────────────────
def login_required(f):
    """Decorator to require login for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if flask_session.get("user_id") is None:
            return redirect(url_for("login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Return the current user dict or None."""
    user_id = flask_session.get("user_id")
    if user_id is None:
        return None
    conn = get_db()
    cur = conn.execute("SELECT id, username, full_name, email FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def hash_password(pw):
    """Return a bcrypt-like hash (fallback to sha256 if bcrypt unavailable)."""
    try:
        import bcrypt
        return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
    except ImportError:
        import hashlib
        return hashlib.sha256(pw.encode()).hexdigest()


def verify_password(pw, pw_hash):
    """Verify a password against its hash."""
    try:
        import bcrypt
        return bcrypt.checkpw(pw.encode(), pw_hash.encode())
    except ImportError:
        import hashlib
        return hashlib.sha256(pw.encode()).hexdigest() == pw_hash


# ── Sample data (fallback when DB is empty) ────────────────────────────────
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

# Enhanced IB Subjects with More Comprehensive Resources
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


# ── API: Homework (CRUD) ───────────────────────────────────────────────────
@app.route('/api/homework', methods=['GET', 'POST'])
def api_homework():
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'GET':
        # Query params: ?subject=Economics&status=pending&limit=10
        subject = request.args.get('subject')
        status = request.args.get('status')
        limit = request.args.get('limit', type=int, default=50)

        q = "SELECT * FROM homework WHERE 1=1"
        params = []

        if subject:
            q += " AND subject = ?"
            params.append(subject)
        if status:
            q += " AND status = ?"
            params.append(status)

        q += " ORDER BY due_date ASC LIMIT ?"
        params.append(limit)

        cur.execute(q, params)
        rows = cur.fetchall()
        homework = [dict(r) for r in rows]
        conn.close()
        return jsonify(homework)

    elif request.method == 'POST':
        data = request.get_json() or {}
        task_name = data.get('task_name', '').strip()
        subject = data.get('subject', '').strip()
        ib_topic = data.get('ib_topic', '').strip()
        ib_level = data.get('ib_level', '').strip()
        due_date = data.get('due_date', '')
        priority = data.get('priority', 'medium')
        description = data.get('description', '').strip()
        source = data.get('source', 'manual')
        status = data.get('status', 'not_started')

        if not task_name or not subject:
            conn.close()
            return jsonify({'error': 'task_name and subject are required'}), 400

        # Parse due_date
        try:
            due = datetime.strptime(due_date, '%Y-%m-%d').date() if due_date else datetime.now().date()
        except (ValueError, TypeError):
            due = datetime.now().date()

        cur.execute(
            """INSERT INTO homework
               (task_name, subject, ib_topic, ib_level, due_date, priority, description, source, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (task_name, subject, ib_topic, ib_level, due.isoformat(),
             priority, description, source, status)
        )
        conn.commit()

        # Return the new record
        cur.execute("SELECT * FROM homework WHERE id = ?", (cur.lastrowid,))
        new_hw = dict(cur.fetchone())
        conn.close()
        return jsonify(new_hw), 201


@app.route('/api/homework/<int:hw_id>', methods=['PATCH', 'DELETE'])
def api_homework_item(hw_id):
    conn = get_db()
    cur = conn.cursor()

    if request.method == 'PATCH':
        data = request.get_json() or {}
        updates = []
        params = []

        field_map = {
            'status': 'status',
            'priority': 'priority',
            'description': 'description',
        }
        for key, db_col in field_map.items():
            if key in data:
                updates.append(f"{db_col} = ?")
                params.append(data[key])

        if not updates:
            conn.close()
            return jsonify({'error': 'No valid fields to update'}), 400

        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(hw_id)

        q = f"UPDATE homework SET {', '.join(updates)} WHERE id = ?"
        cur.execute(q, params)
        conn.commit()

        cur.execute("SELECT * FROM homework WHERE id = ?", (hw_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            return jsonify(dict(row))
        return jsonify({'error': 'Not found'}), 404

    elif request.method == 'DELETE':
        cur.execute("DELETE FROM homework WHERE id = ?", (hw_id,))
        conn.commit()
        conn.close()
        return jsonify({'result': 'deleted'})


# ── API: Gmail / Sheets integration ────────────────────────────────────────
@app.route('/api/gmail/status', methods=['GET'])
def api_gmail_status():
    """Return Gmail sync state for the current user."""
    user = get_current_user()
    if user is None:
        return jsonify({'connected': False, 'needs_oauth': True})

    conn = get_db()
    cur = conn.execute(
        "SELECT connected, last_sync, emails_scanned, sheets_discovered, last_error "
        "FROM gmail_state WHERE user_id = ?",
        (user['id'],)
    )
    row = cur.fetchone()
    conn.close()

    if row:
        result = {
            'connected': bool(row['connected']),
            'last_sync': row['last_sync'] or 'Never',
            'emails_scanned': row['emails_scanned'] or 0,
            'sheets_discovered': row['sheets_discovered'] or 0,
            'last_error': row['last_error'] or None,
        }
        # If not connected and no error, needs oauth
        if not result['connected'] and not result['last_error']:
            result['needs_oauth'] = True
        else:
            result['needs_oauth'] = False
        return jsonify(result)
    else:
        # No row yet — first-time user
        conn = get_db()
        cur.execute(
            """INSERT INTO gmail_state (user_id) VALUES (?)""",
            (user['id'],)
        )
        conn.commit()
        conn.close()
        return jsonify({
            'connected': False,
            'needs_oauth': True,
            'last_sync': 'Never',
            'emails_scanned': 0,
            'sheets_discovered': 0,
            'last_error': None
        })


@app.route('/api/gmail/sync', methods=['POST'])
def api_gmail_sync():
    """Trigger Gmail → Google Sheets sync pipeline."""
    user = get_current_user()
    if user is None:
        return jsonify({'error': 'Unauthenticated'}), 401

    # Mark as syncing
    conn = get_db()
    cur = conn.execute(
        """UPDATE gmail_state SET last_error = NULL WHERE user_id = ?""",
        (user['id'],)
    )
    conn.commit()

    # In a real app, this would call the Gmail/Composio pipeline.
    # For now, simulate discovery of sheets from sample data.
    try:
        # Simulate finding sheets from recent emails
        sample_sheets = [
            {'title': 'Physics IA Samples', 'sheet_id': 'physics-ia-2024'},
            {'title': 'Math AA Revision Notes', 'sheet_id': 'math-aa-2024'},
            {'title': 'History IA Criteria', 'sheet_id': 'history-criteria'},
        ]

        total = len(sample_sheets)
        last_sync = datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')

        cur.execute(
            """UPDATE gmail_state
               SET connected = 1, last_sync = ?, emails_scanned = 50, sheets_discovered = ?
               WHERE user_id = ?""",
            (last_sync, total, user['id'])
        )

        # Insert synced sheet records
        for s in sample_sheets:
            cur.execute(
                """INSERT INTO synced_sheets (user_id, sheet_title, sheet_id)
                   VALUES (?, ?, ?) ON CONFLICT(sheet_id) DO NOTHING""",
                (user['id'], s['title'], s['sheet_id'])
            )

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': f'Sync complete! Discovered {total} Google Sheets.',
            'last_sync': last_sync,
            'emails_scanned': 50,
            'sheets_discovered': total,
        })

    except Exception as e:
        conn.close()
        # Mark error state
        try:
            conn = get_db()
            conn.execute(
                """UPDATE gmail_state SET last_error = ? WHERE user_id = ?""",
                (str(e), user['id'])
            )
            conn.commit()
            conn.close()
        except Exception:
            pass
        return jsonify({
            'success': False,
            'message': f'Sync failed: {str(e)}',
        }), 500


# ── API: Practice questions ────────────────────────────────────────────────
@app.route('/api/practice/questions', methods=['GET'])
def api_practice_questions():
    """Get practice questions, optionally filtered by subject/level."""
    conn = get_db()
    cur = conn.cursor()

    subject = request.args.get('subject')
    ib_level = request.args.get('ib_level')
    limit = request.args.get('limit', type=int, default=10)

    q = "SELECT * FROM practice_questions WHERE 1=1"
    params = []

    if subject:
        q += " AND subject = ?"
        params.append(subject)
    if ib_level:
        q += " AND ib_level = ?"
        params.append(ib_level)

    q += " ORDER BY RANDOM() LIMIT ?"
    params.append(limit)

    cur.execute(q, params)
    rows = cur.fetchall()
    questions = [dict(r) for r in rows]
    conn.close()
    return jsonify(questions)


@app.route('/api/practice/questions', methods=['POST'])
def api_practice_questions_create():
    """Create a new practice question."""
    user = get_current_user()
    if user is None:
        return jsonify({'error': 'Unauthenticated'}), 401

    data = request.get_json() or {}
    subject = data.get('subject', '').strip()
    ib_topic = data.get('ib_topic', '').strip()
    ib_level = data.get('ib_level', 'medium').strip()
    question_text = data.get('question_text', '').strip()
    answer = data.get('answer', '').strip()
    hint = data.get('hint', '').strip()

    if not subject or not question_text:
        return jsonify({'error': 'subject and question_text are required'}), 400

    conn = get_db()
    cur = conn.execute(
        """INSERT INTO practice_questions
           (subject, ib_topic, ib_level, question_text, answer, hint, created_by)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (subject, ib_topic, ib_level, question_text, answer, hint, user['username'])
    )
    conn.commit()

    cur.execute("SELECT * FROM practice_questions WHERE id = ?", (cur.lastrowid,))
    new_q = dict(cur.fetchone())
    conn.close()
    return jsonify(new_q), 201


# ── API: Stats ────────────────────────────────────────────────────────────
@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Get current user statistics."""
    user = get_current_user()
    if user is None:
        # Return defaults for unauthenticated
        return jsonify({
            'homework_completed': 0,
            'homework_total': 0,
            'activities_completed': 0,
            'activities_total': 0,
            'study_hours': 0,
        })

    conn = get_db()
    cur = conn.execute(
        """SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours
           FROM user_progress WHERE user_id = ?""",
        (user['id'],)
    )
    row = cur.fetchone()
    conn.close()

    if row:
        return jsonify({
            'homework_completed': row['completed_homework'] or 0,
            'homework_total': row['total_homework'] or 0,
            'activities_completed': row['completed_activities'] or 0,
            'activities_total': row['total_activities'] or 0,
            'study_hours': row['study_hours'] or 0,
        })
    else:
        return jsonify({
            'homework_completed': 0,
            'homework_total': 0,
            'activities_completed': 0,
            'activities_total': 0,
            'study_hours': 0,
        })


# ── Auth routes ────────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if flask_session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db()
        cur = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()

        if row and verify_password(password, row['password_hash']):
            flask_session["user_id"] = row['id']
            flask_session["username"] = row['username']
            return redirect(request.args.get('next') or url_for('dashboard'))
        else:
            # Don't reveal whether user exists
            flash_error = "Invalid credentials"
            return render_template('auth/login.html', flash_error=flash_error)

    return render_template('auth/login.html')


@app.route('/logout')
def logout():
    """Logout."""
    flask_session.pop("user_id", None)
    flask_session.pop("username", None)
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new user."""
    if flask_session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        email = request.form.get('email', '').strip()

        if not username or not password:
            return render_template('auth/register.html', error="Username and password required")

        password_hash = hash_password(password)

        conn = get_db()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                (username, password_hash, email)
            )
            # Initialize user progress row
            conn.execute(
                """INSERT INTO user_progress (user_id) VALUES (?)""",
                (cur.lastrowid,)
            )
            conn.commit()
            flask_session["user_id"] = cur.lastrowid
            flask_session["username"] = username
            return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:
            conn.close()
            return render_template('auth/register.html', error="Username already exists")

    return render_template('auth/register.html')


# ── Existing routes (adapted for auth) ─────────────────────────────────────
@app.route('/')
def index():
    """Redirect to dashboard."""
    if flask_session.get("user_id"):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard home page."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC LIMIT 6")
    homeworks = [dict(r) for r in cur.fetchall()]

    cur = conn.execute("SELECT * FROM activities ORDER BY date ASC LIMIT 4")
    activities = [dict(r) for r in cur.fetchall()]

    # Get user stats
    cur = conn.execute(
        "SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours "
        "FROM user_progress WHERE user_id = ?",
        (flask_session["user_id"],)
    )
    row = cur.fetchone()
    stats = {
        'homework_completed': row['completed_homework'] or 0,
        'homework_total': row['total_homework'] or 0,
        'activities_completed': row['completed_activities'] or 0,
        'activities_total': row['total_activities'] or 0,
        'study_hours': row['study_hours'] or 0,
    }
    conn.close()

    return render_template('dashboard.html',
        active_page='dashboard',
        homeworks=homeworks,
        activities=activities,
        stats=stats,
        user=get_current_user()
    )


@app.route('/homework')
@login_required
def homework():
    """Homework listing page with filters and CRUD."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC")
    all_homework = [dict(r) for r in cur.fetchall()]

    # Format due dates and add derived fields
    for hw in all_homework:
        if isinstance(hw['due_date'], str):
            try:
                hw['due_date'] = datetime.strptime(hw['due_date'], '%Y-%m-%d').strftime('%Y-%m-%d')
            except ValueError:
                hw['due_date'] = hw['due_date']
        hw['due_soon'] = hw['status'] == 'due_soon'
        hw['overdue'] = hw['status'] == 'overdue'

    # Count by status
    status_counts = {}
    for hw in all_homework:
        s = hw['status']
        status_counts[s] = status_counts.get(s, 0) + 1

    conn.close()

    return render_template('homework.html',
        active_page='homework',
        all_homework=all_homework,
        status_counts=status_counts,
        user=get_current_user()
    )


@app.route('/activities')
@login_required
def activities():
    """Activities/CAS page."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM activities ORDER BY date ASC")
    all_activities = [dict(r) for r in cur.fetchall()]
    conn.close()

    return render_template('activities.html',
        active_page='activities',
        activities=all_activities,
        user=get_current_user()
    )


@app.route('/questions')
@login_required
def questions():
    """Questions and help page with practice question generation."""
    conn = get_db()
    # Get recent questions from DB
    cur = conn.execute("SELECT * FROM practice_questions ORDER BY created_at DESC LIMIT 6")
    recent_questions = [dict(r) for r in cur.fetchall()]

    # Also get sample questions as fallback
    conn.close()

    return render_template('questions.html',
        active_page='questions',
        recent_questions=recent_questions,
        user=get_current_user()
    )


@app.route('/resources')
@login_required
def resources():
    """Resources page."""
    conn = get_db()
    # Get synced sheets for this user
    cur = conn.execute(
        "SELECT * FROM synced_sheets ORDER BY discovered_at DESC LIMIT 10"
    )
    synced_sheets = [dict(r) for r in cur.fetchall()]
    conn.close()

    return render_template('resources.html',
        active_page='resources',
        core_subjects=CORE_SUBJECTS,
        synced_sheets=synced_sheets,
        user=get_current_user()
    )


@app.route('/profile')
@login_required
def profile():
    """User profile page with Gmail sync and subject breakdown."""
    conn = get_db()
    user = get_current_user()

    # Get user's subjects from homework
    cur = conn.execute("""
        SELECT ib_subject as subject, ib_level as level, COUNT(*) as assignments
        FROM homework
        WHERE user_id = ?
        GROUP BY ib_subject, ib_level
    """, (flask_session["user_id"],))
    subjects = [dict(r) for r in cur.fetchall()]

    # Get Gmail status
    cur = conn.execute(
        "SELECT connected, last_sync, emails_scanned, sheets_discovered, last_error "
        "FROM gmail_state WHERE user_id = ?",
        (user['id'],)
    )
    gmail_row = cur.fetchone()
    conn.close()

    connected = bool(gmail_row['connected'] if gmail_row else False)
    last_sync = gmail_row['last_sync'] if gmail_row else 'Never'
    emails_scanned = gmail_row['emails_scanned'] if gmail_row else 0
    sheets_discovered = gmail_row['sheets_discovered'] if gmail_row else 0
    last_error = gmail_row['last_error'] if gmail_row else None

    # Build subject breakdown
    subjects_breakdown = []
    ns_counts = {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0, '6': 0, 'core': 0}

    # Map IB groups
    group_map = {
        'English A': '1', 'Literature': '1', 'Language A': '1',
    }
    # Simple grouping based on subject names
    for subj in subjects:
        name = subj['subject'] or 'Unknown'
        level = subj['level'] or 'SL'
        # Determine group
        group = 'core'  # default
        if any(kw in name for kw in ['Math', 'Mathematics']):
            group = '5'
        elif any(kw in name for kw in ['Physics', 'Chemistry', 'Biology', 'ESS', 'Science']):
            group = '4'
        elif any(kw in name for kw in ['History', 'Geography', 'Economics', 'Business']):
            group = '3'
        elif any(kw in name for kw in ['Spanish', 'French', 'German', 'English B', 'Language Acquisition']):
            group = '2'
        else:
            group = '1'  # Language & Literature default

        ns_counts[group] = ns_counts.get(group, 0) + 1

        # Calculate progress from practice questions
        q_conn = get_db()
        q_cur = q_conn.execute(
            "SELECT COUNT(*) as count FROM practice_questions WHERE subject = ?",
            (name,)
        )
        q_row = q_cur.fetchone()
        q_conn.close()

        progress = 0
        if q_row and q_row['count'] > 0:
            # Estimate based on answered vs total
            progress = min(100, (q_row['count'] % 50))

        subjects_breakdown.append({
            'name': name,
            'level': level,
            'assignments': subj['assignments'] or 0,
            'progress': progress,
            'group': group,
        })

    # Get sync state
    sync_connected = connected
    sync_status = 'connected' if sync_connected else ('needs-oauth' if not last_error else 'disconnected')

    conn.close()

    return render_template('profile.html',
        active_page='profile',
        profile=user,
        subjects=subjects_breakdown,
        gmail_connected=sync_connected,
        gmail_last_sync=last_sync,
        gmail_emails_scanned=emails_scanned,
        gmail_sheets_discovered=sheets_discovered,
        gmail_last_error=last_error,
        gmail_status=sync_status,
        ns_counts=ns_counts,
        user=get_current_user()
    )


# ── Flash helper (simple) ──────────────────────────────────────────────────
def flash_error(message):
    """Store an error message in session to display on next render."""
    flask_session.setdefault('_flash', [])
    flask_session['_flash'].append({'type': 'error', 'message': message})


# ── Keep old sample routes working for backward compatibility ──────────────
# These render the old templates with sample data when no user is logged in
# but will redirect to auth if user is logged in.

@app.route('/homework/sample')
@login_required
def homework_sample():
    """Sample homework view (authenticated)."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC LIMIT 6")
    homeworks = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template('homework.html',
        active_page='homework',
        all_homework=homeworks,
        user=get_current_user()
    )


# ── Error handlers ──────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500


if __name__ == '__main__':
    # Ensure data dir exists
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5002)