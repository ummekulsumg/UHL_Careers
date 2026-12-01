from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["UPLOAD_FOLDER"] = str(app.config["UPLOAD_FOLDER"])
    db.init_app(app)
    login_manager.init_app(app)

    from app.models import User, Category, Job, Application, Interview, Notification
    from app.routes import auth, main, candidate, recruiter, admin, interview
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp, url_prefix="/auth")
    app.register_blueprint(candidate.bp, url_prefix="/candidate")
    app.register_blueprint(recruiter.bp, url_prefix="/recruiter")
    app.register_blueprint(admin.bp, url_prefix="/admin")
    app.register_blueprint(interview.bp, url_prefix="/interview")

    @app.context_processor
    def inject_notifications():
        from flask_login import current_user
        count = 0
        if current_user.is_authenticated:
            count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
        return {"unread_notifications": count}

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    with app.app_context():
        db.create_all()
        if Category.query.count() == 0:
            for name in ["Software Development", "Data Science", "AI & Machine Learning",
                         "Web Development", "Cybersecurity", "UI/UX Design", "Database"]:
                db.session.add(Category(name=name))
            db.session.commit()
        if app.config.get("SEED_DEMO_DATA", True):
            from app.seed_data import seed_catalogue
            seed_catalogue()
    return app
