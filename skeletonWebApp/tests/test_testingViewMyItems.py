from datetime import datetime
from app import db
from app.models import ItemAuction,  User
import pytest

#Create test item

@pytest.fixture
def setupTestData(app):

    testItem1 = ItemAuction(
        itemID=100,
        userID=100,
        itemName="Test Item 1",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="notRequested",
        authenticationRequested=False,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
    )

    testItem2 = ItemAuction(
        itemID=101,
        userID=100,
        itemName="Test Item 2",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="notRequested",
        authenticationRequested=False,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
    )

    db.session.add_all([testItem1, testItem2])
    db.session.commit()

    yield

    db.session.delete(testItem1)
    db.session.delete(testItem2)
    db.session.rollback()
    db.session.remove()

#Test that logged in user can see the items they are selling correctly
def testViewMyItemsLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 100

    response = client.get("/viewMyItems")
    assert response.status_code == 200
    assert b"Test Item 1" in response.data
    assert b"Test Item 2" in response.data
    assert b'href="/viewItem/100"' in response.data
    assert b'href="/viewItem/101"' in response.data

#test that logged in user with no items gets correct display
def testViewMyItemsNoItems(client, app):
    #user with no items
    testUser = User(userID=101, uName="noitemsuser", email="noitems@email.com", password="hashedpassword", priorityID=1)
    db.session.add(testUser)
    db.session.commit()

    with client.session_transaction() as sess:
        sess['userID'] = 101

    response = client.get("/viewMyItems")
    assert response.status_code == 200
    assert b"You are not selling any items" in response.data

    db.session.delete(testUser)
    db.session.commit()

#Test that non logged in user gets a flash saying they need to log in
def testViewMyItemsNotLoggedIn(client, setupTestData):
    response = client.get("/viewMyItems")
    assert response.status_code == 200
    assert b"User not logged in" in response.data
    assert b"View my Auctions" in response.data

