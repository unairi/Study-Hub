"""API blueprint: homework CRUD, practice questions, user classes."""

from datetime import datetime
import json as _json
from flask import Blueprint, jsonify, request, session

from security import api_unauthorized, current_user
from models import db, Homework, User

api_bp = Blueprint('api', __name__)


@api_bp.route('/api/homework', methods=['GET', 'POST'], endpoint='api_homework')
@api_unauthorized
def api_homework():
    user_id = session.get('user_id')
    if request.method == 'GET':
        homeworks = (
            Homework.query.filter_by(user_id=user_id)
            .order_by(
                Homework.due_date.is_(None).asc(),
                Homework.due_date.asc(),
                Homework.created_at.desc(),
            )
            .all()
        )
        return jsonify({'homeworks': [h.to_dict() for h in homeworks], 'count': len(homeworks)})

    data = request.get_json() or {}
    title = (data.get('title') or '').strip()
    if not title:
        return jsonify({'error': 'title is required'}), 400
    subject = (data.get('subject') or '').strip()
    if not subject:
        return jsonify({'error': 'subject is required'}), 400
    due_date = None
    if data.get('due_date'):
        try:
            due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()
        except ValueError:
            due_date = None
    hw = Homework(
        user_id=user_id,
        title=title,
        subject=subject,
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


@api_bp.route(
    '/api/homework/<int:homework_id>',
    methods=['GET', 'PUT', 'PATCH', 'DELETE'],
    endpoint='api_homework_item',
)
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


@api_bp.route('/api/practice/questions', methods=['GET'], endpoint='api_practice_questions')
@api_unauthorized
def api_practice_questions():
    subject = request.args.get('subject', '')
    return jsonify({
        'questions': [],
        'count': 0,
        'subject': subject,
    })


@api_bp.route('/api/user/classes', methods=['POST'], endpoint='api_user_classes')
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


@api_bp.route('/api/user/dashboard/widgets', methods=['GET', 'POST'], endpoint='api_user_dashboard_widgets')
@api_unauthorized
def api_user_dashboard_widgets():
    user = current_user()
    if not user:
        return jsonify({'error': 'unauthorized'}), 401
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'widget_prefs': user.widget_prefs,
        })
    data = request.get_json() or {}
    prefs = data.get('widget_prefs', {})
    if not isinstance(prefs, dict):
        return jsonify({'error': 'widget_prefs must be a dict'}), 400
    user.widget_prefs = prefs
    db.session.commit()
    return jsonify({
        'success': True,
        'widget_prefs': user.widget_prefs,
    })
