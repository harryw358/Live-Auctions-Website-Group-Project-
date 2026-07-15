import pytest
import sys
import os

testsDir = os.path.dirname(os.path.abspath(__file__))
projectRoot = os.path.dirname(testsDir)
sys.path.insert(0, projectRoot)

from flask_sqlalchemy import SQLAlchemy
from app import create_app, db
from config import TestingConfig

@pytest.fixture
def app():
    # Create the app
    app = create_app(TestingConfig)
    # Update configurations, idea to use update app config is from this documentation: https://flask.palletsprojects.com/en/stable/config/
    app.config.update({
    app.config["TESTING"]: True,
    app.config["WTF_CSRF_ENABLED"]: False,
    app.config['SQLALCHEMY_DATABASE_URI']: 'sqlite:///test.db'
    })

    # self.app = app.test_client()
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        # db.session.rollback()
        db.drop_all()

@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client