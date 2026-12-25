"""
Blueprint initialization for Study Hub.

Imports all blueprint modules (which register their routes) and registers
each blueprint with the Flask app.
"""


def register_blueprints(app):
    """Register all blueprints with the Flask app."""
    # Import route modules so their route decorators are evaluated.
    from blueprints import auth, homework, resources, practice, profile, activities, gmail, api  # noqa: F401

    app.register_blueprint(auth.auth_bp)
    app.register_blueprint(api.api_bp)
    app.register_blueprint(homework.homework_bp)
    app.register_blueprint(activities.activities_bp)
    app.register_blueprint(practice.practice_bp)
    app.register_blueprint(profile.profile_bp)
    app.register_blueprint(gmail.gmail_bp)
    app.register_blueprint(resources.resources_bp)
