"""Blueprint registration."""
from backend.routes.files import bp as files_bp
from backend.routes.match import bp as match_bp
from backend.routes.meta import bp as meta_bp
from backend.routes.persons import bp as persons_bp


def register_blueprints(app):
    app.register_blueprint(persons_bp)
    app.register_blueprint(match_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(meta_bp)
