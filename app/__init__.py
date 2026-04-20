import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///garden.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder, 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024  # 8MB max upload

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Existing blueprints
    from app.routes.auth import auth as auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.main import main as main_bp
    app.register_blueprint(main_bp)

    from app.routes.zones import zones as zones_bp
    app.register_blueprint(zones_bp)

    from app.routes.plants import plants as plants_bp
    app.register_blueprint(plants_bp)

    from app.routes.tasks import tasks as tasks_bp
    app.register_blueprint(tasks_bp)

    from app.routes.work_logs import work_logs as work_logs_bp
    app.register_blueprint(work_logs_bp)

    from app.routes.announcements import announcements as announcements_bp
    app.register_blueprint(announcements_bp)

    from app.routes.inventory import inventory as inventory_bp
    app.register_blueprint(inventory_bp)

    # New feature blueprints
    from app.routes.harvest import harvest as harvest_bp
    app.register_blueprint(harvest_bp)

    from app.routes.watering import watering as watering_bp
    app.register_blueprint(watering_bp)

    from app.routes.photos import photos as photos_bp
    app.register_blueprint(photos_bp)

    from app.routes.seeds import seeds as seeds_bp
    app.register_blueprint(seeds_bp)

    from app.routes.pests import pests as pests_bp
    app.register_blueprint(pests_bp)

    from app.routes.public import public as public_bp
    app.register_blueprint(public_bp)

    from app.routes.export import export as export_bp
    app.register_blueprint(export_bp)

    from app.routes.map_api import map_api
    app.register_blueprint(map_api)

    from app.routes.map_view import map_view
    app.register_blueprint(map_view)

    with app.app_context():
        from app import models  # Ensure all models are registered
        db.create_all()

    return app
