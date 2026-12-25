"""Gmail blueprint: Gmail connection page (placeholder)."""

from flask import Blueprint, render_template

from security import optionally_login_required

gmail_bp = Blueprint('gmail', __name__)


@gmail_bp.route('/gmail/connect', endpoint='gmail_connect')
@optionally_login_required
def gmail_connect():
    return render_template('gmail_connect.html')
