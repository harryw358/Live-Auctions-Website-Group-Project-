from datetime import datetime
from app import db
from app.models import ItemAuction, Bids, Dialogue, User, ExpertAllocation
import pytest
#Create test item and bid in the database
@pytest.fixture
def setupTestData(app):
    # Create test users
    seller = User(userID=106, uName="seller106", email="seller106@email.com", password="hashedpassword", priorityID=1)
    expert = User(userID=107, uName="expert107", email="expert107@email.com", password="hashedpassword", priorityID=2)
    
    # Create a test item
    testItem = ItemAuction(
        itemID=100,
        userID=106,
        itemName="Test Item",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Pending Review",
        authenticationRequested=False,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2025, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID=107
    )

    # Commit to the database
    db.session.add_all([seller, expert, testItem])
    db.session.commit()
    
    yield
    
    # Cleanup after test
    db.session.delete(testItem)
    db.session.delete(seller)
    db.session.delete(expert)
    db.session.rollback()
    db.session.remove()


#Test item details are displayed correctly
def testViewItemDetails(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 107
        sess['priorityID'] = 2
      
    response = client.get("/authenticate/100")
    assert response.status_code == 200
    assert b"Test Item" in response.data
    assert b"Electronics" in response.data
    assert b"testing an electronic item" in response.data
    assert b"Need to ask the seller more?" in response.data
    assert b'href="/dialogue/100/106"' in response.data

#test that authenticity can be set
def TestAuthenticitySelections(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 107
        sess['priorityID'] = 2

    #testing where response is accept
    response = client.post("/authenticate/100", data={"action": "Accept"}, follow_redirects=True)
    item = ItemAuction.query.get(100)
    assert response.status_code == 200
    assert item.authenticity == "accepted"
    assert b"Action recorded" in response.data

    #testing where response is reject
    response = client.post("/authenticate/100", data={"action": "Reject"}, follow_redirects=True)
    item = ItemAuction.query.get(100)
    assert response.status_code == 200
    assert item.authenticity == "rejected"
    assert b"Action recorded" in response.data

    #testing where response is second opinion
    response = client.post("/authenticate/100", data={"action": "Second Opinion"}, follow_redirects=True)
    item = ItemAuction.query.get(100)
    allocation = ExpertAllocation.query.filter_by(itemID=100, userID=107).first()
    assert response.status_code == 200
    assert item.authenticity == "notRequested"
    assert item.authenticationRequested == True
    assert allocation is None  # Expert allocation should be deleted
    assert b"Item has been taken off your tasks" in response.data

#Test that user gets redirected
def testExpertUserLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 104
        sess['priorityID'] = 1

    response = client.get("/authenticate/100")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that admin gets redirected
def testAuthenticateAdminLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 105
        sess['priorityID'] = 3

    response = client.get("/authenticate/100")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that non logged in user gets a flash saying they need to log in
def testAuthenticateNotLoggedIn(client, setupTestData):
    response = client.get("/expert")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"You are not logged in!" in response.data
