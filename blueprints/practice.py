"""Practice blueprint: practice questions page."""

from flask import Blueprint, render_template

from security import login_required

practice_bp = Blueprint('practice', __name__)


@practice_bp.route('/practice', endpoint='practice')
@login_required
def practice():
    return render_template('practice.html')


@practice_bp.route('/questions', endpoint='questions')
@login_required
def questions():
    return render_template('questions.html')
