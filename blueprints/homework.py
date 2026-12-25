"""Homework blueprint: homework list and new-assignment form."""

import re
from datetime import date, datetime
from flask import Blueprint, render_template, request, session, redirect, url_for

from security import current_user, login_required
from models import db, Homework

homework_bp = Blueprint('homework', __name__)


def _slugify(text):
    """Lowercase a class name into a URL-friendly subject slug."""
    return re.sub(r'[^a-z0-9]+', '-', (text or '').strip().lower()).strip('-')


@homework_bp.route('/dashboard', endpoint='dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    user = current_user()
    today = date.today()

    homeworks = (
        Homework.query.filter_by(user_id=user_id)
        .order_by(
            Homework.due_date.is_(None).asc(),
            Homework.due_date.asc(),
            Homework.created_at.desc(),
        )
        .all()
    )

    overdue = [
        h for h in homeworks
        if h.due_date and h.due_date < today and h.status != 'completed'
    ]
    due_today = [
        h for h in homeworks
        if h.due_date == today and h.status != 'completed'
    ]
    next_up = [
        h for h in homeworks
        if h.due_date and h.due_date > today and h.status != 'completed'
    ]

    display_name = (user.name if user else None) or session.get('user_name') or 'Student'
    first_name = display_name.split()[0] if display_name else 'Student'

    chosen_classes = [
        {'name': name, 'slug': _slugify(name)}
        for name in (user.chosen_classes_list if user else [])
    ]

    return render_template('dashboard.html',
        first_name=first_name,
        today_display=today.strftime('%A, %B %d, %Y'),
        homeworks=homeworks,
        overdue=overdue,
        due_today=due_today,
        next_up=next_up,
        chosen_classes=chosen_classes,
    )


@homework_bp.route('/homework', endpoint='homework')
@login_required
def homework():
    user_id = session.get('user_id')
    homeworks = (
        Homework.query.filter_by(user_id=user_id)
        .order_by(
            Homework.due_date.is_(None).asc(),
            Homework.due_date.asc(),
            Homework.created_at.desc(),
        )
        .all()
    )
    return render_template('homework.html',
        active_page='homework',
        homeworks=[h.to_dict() for h in homeworks],
    )


@homework_bp.route('/homework/new', methods=['GET'], endpoint='new_homework')
@login_required
def new_homework():
    # The create/edit flow now happens via the modal sheet embedded in
    # /homework. GET just lands there so the "Add homework" button works.
    return redirect(url_for('homework.homework'))


@homework_bp.route('/homework/create', methods=['POST'], endpoint='homework_create')
@login_required
def homework_create():
    """Create a new homework item (called from the modal sheet)."""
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
    return redirect(url_for('homework.homework'))
