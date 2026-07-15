from datetime import datetime
from app import db
from app.models import ItemAuction, User
import pytest

@pytest.fixture
def setupTestData(app):
    user = User(userID=105, uName="user_105", email="user105@email.com", password="hashedpassword", priorityID=1)

    db.session.add(user)
    db.session.commit()

    yield

    db.session.delete(user)
    db.session.rollback()
    db.session.remove()

# tests for error message if user is not logged in
def testUpdateNoLogin(client, app):
    response = client.post("/updateinfo/100", follow_redirects=True)

    assert response.status_code == 200
    assert b"You are not authorised to access this page!" in response.data

def testUpdatesCorrectly(client, setupTestData):
    with client.session_transaction() as session:
        session['userID'] = 105
    response = client.post("/updateinfo/105", data={
        "uName": "user105",
        "email": "user105@email.com"
    }, follow_redirects=True)

    test = User.query.filter_by(userID=105).first()

    print(response.data)

    assert response.status_code == 200
    assert b"Information was successfully updated!" in response.data
    assert test.uName == "user105"

