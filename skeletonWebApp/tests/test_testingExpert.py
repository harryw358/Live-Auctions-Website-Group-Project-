from datetime import datetime
from app import db
from app.models import ItemAuction,  User, WatchedItems, ExpertAllocation
import pytest

#Create test item
@pytest.fixture
def setupTestData(app):
    testExpert = User(userID=101, uName="testuser", email="testuser@email.com", password="hashedpassword", priorityID=2)

    #item that should show up 1
    testItem1 = ItemAuction(
        itemID=100,
        userID=100,
        itemName="Test Item 1",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Pending Review",
        authenticationRequested=True,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID= 101 #101 is ID of expert
    )

    #item that should show up 2
    testItem2 = ItemAuction(
        itemID=101,
        userID=100,
        itemName="Test Item 2",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Pending Review",
        authenticationRequested=True,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID = 101
    )

    #item that shouldnt show up beacuse its assigned to a different expert
    testItem3 = ItemAuction(
        itemID=102,
        userID=100,
        itemName="Test Item 3",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Pending Review",
        authenticationRequested=True,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID = 102 #allocated to different expert
    )

    #item that shouldnt show up beacuse its been authenticated
    testItem4 = ItemAuction(
        itemID=103,
        userID=100,
        itemName="Test Item 4",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Accepted",
        authenticationRequested=True,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2026, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID = 101
    )


    expertAllocation1 = ExpertAllocation(userID = 101, itemID =100, allocationTime= datetime(2025, 3, 30, 12, 0, 0))
    expertAllocation2 = ExpertAllocation(userID = 101, itemID= 101, allocationTime= datetime(2025, 3, 30, 12, 0, 0))


    db.session.add_all([testExpert, testItem1, testItem2, testItem3, testItem4, expertAllocation1, expertAllocation2])
    db.session.commit()

    yield

    db.session.delete(expertAllocation1)
    db.session.delete(expertAllocation2)
    db.session.delete(testItem1)
    db.session.delete(testItem2)
    db.session.delete(testItem3)
    db.session.delete(testItem4)
    db.session.delete(testExpert)
    db.session.rollback()
    db.session.remove()

#Test that logged in expert can see the items they are allocated correctly
def testExpertLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101
        sess['priorityID'] = 2

    response = client.get("/expert")
    assert response.status_code == 200

    assert b"Test Item 1" in response.data
    assert b"Test Item 2" in response.data
    assert b"Electronics" in response.data
    assert b"testing an electronic item" in response.data
    assert b"Authenticate" in response.data
    assert b"Update My Availability" in response.data
    assert b"Update My Expertise" in response.data

#test that logged in expert with no allocations gets correct display
def testExpertNoItems(client, app):
    #expert with no items allocated
    testUser = User(userID=200, uName="noitemsuser", email="noitems@email.com", password="hashedpassword", priorityID=1)
    db.session.add(testUser)
    db.session.commit()

    with client.session_transaction() as sess:
        sess['userID'] = 200
        sess['priorityID'] = 2

    response = client.get("/expert")
    assert response.status_code == 200
    assert b"Update My Availability" in response.data
    assert b"No items to authenticate" in response.data
    assert b"Update My Expertise" in response.data

    db.session.delete(testUser)
    db.session.commit()

#Test that user gets redirected
def testExpertUserLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 100
        sess['priorityID'] = 1

    response = client.get("/expert")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that admin gets redirected
def testExpertAdminLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 100
        sess['priorityID'] = 3

    response = client.get("/expert")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that non logged in user gets a flash saying they need to log in
def testExpertNotLoggedIn(client, setupTestData):
    response = client.get("/expert")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"You are not logged in!" in response.data

#test that items assiged to a different expert are not shown, and items not requested for authenticity not shown
def testExpertAllocatedtoOther(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101
        sess['priorityID'] = 2

    response = client.get("/expert")
    assert response.status_code == 200

    assert b"Test Item 3" not in response.data
    assert b"Test Item 4" not in response.data
