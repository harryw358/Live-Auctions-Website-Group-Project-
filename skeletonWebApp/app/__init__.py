from flask import Flask, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_admin import Admin
from flask_babel import Babel
from flask_mail import Mail, Message
from config import Config

# Create Flask extensions without binding them to the app yet
babel = Babel()
admin = Admin(template_mode = 'bootstrap4')
db = SQLAlchemy()
migrate = Migrate()
mail = Mail()

def get_locale():
    if request.args.get('lang'):
        session['lang'] = request.args.get('lang')
    return session.get('lang', 'en')


# Create app function will allow us to create separate instances of app used for normal use and one for testing
def create_app(config_class = Config):
    # Create app object
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Flask mail configurations
    # code adapted from Flask-Mail documentation available at: https://flask-mail.readthedocs.io/en/latest/
    app.config['MAIL_PORT'] = 465
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_USE_TLS'] = False
    app.config['MAIL_USE_SSL'] = True
    app.config['MAIL_USERNAME'] = 'eslayauctions@gmail.com'
    app.config['MAIL_PASSWORD'] = 'igmh ubjm loxc onoz' 
    app.config['MAIL_DEFAULT_SENDER'] = 'noreply@eslay.com' # this is what the user will see, tasks

    # Add app object to Flask extensions
    db.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    admin.init_app(app)
    babel.init_app(app, locale_selector = get_locale)

    from app.views import main
    app.register_blueprint(main)
    from app import models, tasks

    return app
