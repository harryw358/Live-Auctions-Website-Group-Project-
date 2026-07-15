from datetime import datetime
from app import db
from app.models import ItemAuction,  User, WatchedItems
import pytest

#Create test item
@pytest.fixture
def setupTestData(app):
    seller = User(userID=100, uName="testuser", email="testuser@email.com", password="hashedpassword", priorityID=1)
    watcher = User(userID=101, uName="testuser", email="testuser@email.com", password="hashedpassword", priorityID=1)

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
        endTime=datetime(2025, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
    )

    #item to be unwatched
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
        endTime=datetime(2025, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
    )

    watchingItem1 = WatchedItems(userID=101, itemID = 100)
    watchingItem2 = WatchedItems(userID=101, itemID = 101)

    db.session.add_all([ testItem1, testItem2, watchingItem1, watchingItem2])
    db.session.commit()

    yield

    #cleaning up after tests
    db.session.delete(testItem1)
    db.session.delete(testItem2)
    db.session.delete(watchingItem1)
    db.session.delete(watchingItem2)
    db.session.rollback()
    db.session.remove()

#Test that logged in user can see the items they are selling correctly
def testWatchedItemsLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101

    response = client.get("/watchedItems")
    assert response.status_code == 200
    assert b"Test Item 1" in response.data
    assert b"Test Item 2" in response.data
    assert b"Unwatch" in response.data

#test that logged in user with no items gets correct display
def testViewMyItemsNoItems(client, app):
    #user with no items
    testUser = User(userID=102, uName="noitemsuser", email="noitems@email.com", password="hashedpassword", priorityID=1)
    db.session.add(testUser)
    db.session.commit()

    with client.session_transaction() as sess:
        sess['userID'] = 102

    response = client.get("/watchedItems")
    assert response.status_code == 200
    assert b"You are not watching any items" in response.data

    db.session.delete(testUser)
    db.session.commit()

#Test that non logged in user gets a flash saying they need to log in
def testViewMyItemsNotLoggedIn(client, setupTestData):
    response = client.get("/watchedItems")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"You must be logged in to see your watched items." in response.data

#testing if the unwatch button deletes a item from the watched table
def testUnwatchItem(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101

    response = client.post('/unwatch/101')

    #redirect
    assert response.status_code == 302

    #seeing if item not in watched any more
    assert b"Test Item 2" not in response.data
