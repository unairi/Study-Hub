"""Resources blueprint: user-friendly resources listing with filters."""

from flask import Blueprint, request, render_template

from security import login_required, current_user
from content_loader import resources as content_resources, RESOURCE_TYPES, subjects, subject_slugs

resources_bp = Blueprint('resources', __name__)


@resources_bp.route('/resources', endpoint='resources')
@login_required
def resources():
    user = current_user()
    chosen = user.chosen_classes_list if user else []

    # Query params
    view = request.args.get('view', 'mine' if chosen else 'all')
    subject_filter = request.args.get('subject', '')
    type_filter = request.args.get('type', '')
    search = (request.args.get('search') or '').strip().lower()

    # All available subjects (for "All classes" view)
    all_subjects = subjects()

    # Determine which subjects to show
    if view == 'all':
        show_subjects = all_subjects
    else:
        show_subjects = [s for s in all_subjects if s['slug'] in chosen]

    # Apply subject filter
    if subject_filter:
        show_subjects = [s for s in show_subjects if s['slug'] == subject_filter]

    # Build subject sections with resources
    subject_sections = []
    for s in show_subjects:
        slug = s['slug']
        res_list = content_resources(slug=slug, type=type_filter or None)

        # Apply search filter
        if search:
            res_list = [
                r for r in res_list
                if search in (r.get('title', '') + ' ' + r.get('notes', '')).lower()
            ]

        if not res_list:
            continue

        # Group resources by type for display
        by_type = {}
        for r in res_list:
            rtype = r.get('type', 'guides')
            by_type.setdefault(rtype, []).append(r)

        subject_sections.append({
            'slug': slug,
            'name': s['name'],
            'group': s.get('group', ''),
            'level': s.get('level', ''),
            'icon': s.get('icon', 'book'),
            'resource_count': len(res_list),
            'by_type': by_type,
        })

    # Sort sections: chosen classes first (when in "mine" view), then alphabetically
    if view == 'mine':
        chosen_set = set(chosen)
        subject_sections.sort(key=lambda s: (s['slug'] not in chosen_set, s['name']))
    else:
        subject_sections.sort(key=lambda s: s['name'])

    return render_template('resources.html',
        active_page='resources',
        view=view,
        subject_filter=subject_filter,
        type_filter=type_filter,
        search=search,
        subject_sections=subject_sections,
        resource_types=RESOURCE_TYPES,
        chosen_classes=chosen,
        all_subjects=all_subjects,
        show_all=(view == 'all'),
    )
