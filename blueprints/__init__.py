"""
Blueprint initialization for Study Hub.

Registers all application blueprints with API versioning.
"""

from flask import Blueprint

# Create blueprints
auth_bp = Blueprint('auth', __name__)
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')
homework_bp = Blueprint('homework', __name__)
activities_bp = Blueprint('activities', __name__)
practice_bp = Blueprint('practice', __name__)
progress_bp = Blueprint('progress', __name__)
gmail_bp = Blueprint('gmail', __name__)
resources_bp = Blueprint('resources', __name__)

# Export blueprints for app registration
blps = {
    'auth': auth_bp,
    'api': api_bp,
    'homework': homework_bp,
    'activities': activities_bp,
    'practice': practice_bp,
    'progress': progress_bp,
    'gmail': gmail_bp,
    'resources': resources_bp,
}


def register_blueprints(app):
    """Register all blueprints with the Flask app."""
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(homework_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(practice_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(gmail_bp)
    app.register_blueprint(resources_bp)