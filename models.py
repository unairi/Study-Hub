#!/usr/bin/env python3
"""Study Hub database models.

Defines SQLAlchemy models for Homework and other entities.
"""
import json
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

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
        email: User's email (unique)
        name: User's display name
        chosen_classes: List of class names the user is taking
        provider: Authentication provider (google, etc.)
        created_at: When the user was created
    """
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=True)
    chosen_classes = db.Column(db.Text, nullable=True)  # JSON string of class names
    provider = db.Column(db.String(20), default='google')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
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
        """Store chosen classes as JSON text."""
        self.chosen_classes = json.dumps(classes or [])