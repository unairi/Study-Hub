"""Resources blueprint: resources listing page."""

from flask import Blueprint, render_template

from security import login_required, current_user
from resources_data import resources_by_class

resources_bp = Blueprint('resources', __name__)


@resources_bp.route('/resources', endpoint='resources')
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
