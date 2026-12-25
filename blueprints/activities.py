"""Activities blueprint: CAS activities page (placeholder)."""

from flask import Blueprint, render_template

from security import login_required

activities_bp = Blueprint('activities', __name__)


@activities_bp.route('/activities', endpoint='activities')
@login_required
def activities():
    return render_template('activities.html')
