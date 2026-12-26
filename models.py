#!/usr/bin/env python3
"""Study Hub database models.

Defines SQLAlchemy models for Homework, User and other entities.
"""
import json
from datetime import datetime
import sqlalchemy as sa
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

from content_loader import subject_slugs

db = SQLAlchemy()


class Homework(db.Model):
    """Homework/Assignment model for tracking IB assignments.
    
    Attributes:
        id: Primary key
        user_id: ID of the user who owns this homework
        title: Assignment title
        subject: IB subject name
        level: HL or SL
        due_date: When it's due
        status: Current status (pending, in_progress, completed, overdue, etc.)
        description: Additional details
        priority: Urgency level (low, medium, high, urgent)
        assessment_type: Type of assessment (IA, Exam, Paper 1, etc.)
        created_at: When the homework was created
        updated_at: When it was last updated
    """
    __tablename__ = 'homework'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False, index=True)
    level = db.Column(db.String(10), nullable=True)
    due_date = db.Column(db.Date, nullable=True, index=True)
    status = db.Column(db.String(20), default='pending', index=True)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(10), default='medium', index=True)
    assessment_type = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert homework to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'subject': self.subject,
            'level': self.level,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'status': self.status,
            'progress': self.progress,
            'description': self.description,
            'priority': self.priority,
            'assessment_type': self.assessment_type,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @property
    def is_overdue(self):
        """Check if the homework is overdue."""
        if not self.due_date or self.status == 'completed':
            return False
        return self.due_date < datetime.utcnow().date()
    
    @property
    def progress(self):
        """Calculate progress percentage based on status."""
        status_progress = {
            'completed': 100,
            'submitted': 100,
            'in_progress': 50,
            'reviewing': 75,
            'pending': 0,
            'overdue': 0,
            'due_today': 0,
            'due_soon': 0,
        }
        return status_progress.get(self.status, 0)


class User(db.Model):
    """User model for authentication and profile management.
    
    Attributes:
        id: Primary key
        email: User's email (unique, stored lowercase)
        name: User's display name
        chosen_classes: List of class names the user is taking (JSON text)
        password_hash: Werkzeug password hash (nullable until first login)
        onboarding_complete: Whether onboarding (name + classes) is done
        created_at: When the user was created
    """
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=True)
    chosen_classes = db.Column(db.Text, nullable=True)  # JSON string of class names
    password_hash = db.Column(db.String(256), nullable=True)  # nullable until first login
    onboarding_complete = db.Column(
        db.Boolean, default=False, nullable=False, server_default=sa.false()
    )
    theme_pref = db.Column(db.String(20), default='system', nullable=False)  # 'light' | 'dark' | 'system'
    widget_prefs = db.Column(db.Text, nullable=True)  # JSON string of widget visibility preferences
    profile_picture_url = db.Column(db.String(256), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def set_password(self, password):
        """Hash and store the user's password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify a plain-text password against the stored hash.

        Returns False if the user has no password hash set (e.g. accounts
        created before email/password auth existed).
        """
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    @property
    def homeworks(self):
        """Get all homework for this user."""
        return Homework.query.filter_by(user_id=self.id).all()
    
    @property
    def homework_count(self):
        """Get count of active homework items."""
        return Homework.query.filter_by(user_id=self.id).count()

    @property
    def chosen_classes_list(self):
        """Get chosen classes as a Python list (stored as JSON text)."""
        if not self.chosen_classes:
            return []
        try:
            value = json.loads(self.chosen_classes)
            return value if isinstance(value, list) else []
        except (ValueError, TypeError):
            return []

    @chosen_classes_list.setter
    def chosen_classes_list(self, classes):
        """Store chosen classes as JSON text.

        Only subject slugs that exist in the catalogue are kept; anything else
        is silently dropped so the stored list always matches the catalogue.
        """
        valid_slugs = set(subject_slugs())
        slugs = [str(slug) for slug in (classes or []) if str(slug) in valid_slugs]
        self.chosen_classes = json.dumps(slugs)

    @property
    def widget_prefs(self):
        """Get widget preferences as a dict (stored as JSON text)."""
        if not self.widget_prefs:
            return {
                'show_homework': True,
                'show_resources': True,
                'show_practice_stats': True,
            }
        try:
            return json.loads(self.widget_prefs)
        except (ValueError, TypeError):
            return {
                'show_homework': True,
                'show_resources': True,
                'show_practice_stats': True,
            }

    @widget_prefs.setter
    def widget_prefs(self, prefs):
        """Store widget preferences as JSON text."""
        self.widget_prefs = json.dumps(prefs or {})


class PracticeAttempt(db.Model):
    """Practice attempt record for tracking user practice/exam results.

    Attributes:
        id: Primary key
        user_id: ID of the user who took the attempt
        subject_slug: Subject slug the attempt was for
        mode: 'quick' or 'exam'
        score: Number of correct answers
        total: Total number of questions
        duration_seconds: How long the attempt took
        created_at: When the attempt was created
    """
    __tablename__ = 'practice_attempt'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False, index=True)
    subject_slug = db.Column(db.String(100), nullable=False, index=True)
    mode = db.Column(db.String(20), nullable=False)  # 'quick' or 'exam'
    score = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False, default=0)
    duration_seconds = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert attempt to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'subject_slug': self.subject_slug,
            'mode': self.mode,
            'score': self.score,
            'total': self.total,
            'percent': round(self.score / self.total * 100) if self.total else 0,
            'duration_seconds': self.duration_seconds,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }