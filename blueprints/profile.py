"""Profile blueprint: profile page."""

from flask import Blueprint, render_template, session

from security import login_required, current_user
from resources_data import resources_by_class

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', endpoint='profile')
@login_required
def profile():
    user = current_user()
    if user:
        profile = {
            'name': user.name or 'Student',
            'email': user.email or 'student@example.com',
            'initials': (user.name[:2].upper() if user.name else 'US'),
            'school': 'IB School',
            'program': 'IB Diploma Programme',
        }
        chosen_classes = user.chosen_classes_list
    else:
        profile = {
            'name': session.get('user_name', 'Student'),
            'email': session.get('user_email', 'student@example.com'),
            'initials': (session.get('user_name', 'Student')[:2].upper() if session.get('user_name') else 'US'),
            'school': 'IB School',
            'program': 'IB Diploma Programme',
        }
        chosen_classes = []
    all_classes = list(resources_by_class.keys())
    return render_template('profile.html',
        user=user,
        profile=profile,
        all_classes=all_classes,
        chosen_classes=chosen_classes,
    )
