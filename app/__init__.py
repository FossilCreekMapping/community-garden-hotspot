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

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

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

    with app.app_context():
        from app import models  # Ensure all models are registered
        db.create_all()

    return app
