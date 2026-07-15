from datetime import datetime
from app import db
from app.models import ItemAuction, Bids, Dialogue, User
import pytest
#Create test item and bid in the database
@pytest.fixture
def setupTestData(app):
    # Create test users
    seller = User(userID=110, uName="seller110", email="seller110@email.com", password="hashedpassword", priorityID=1)
    bidder = User(userID=220, uName="bidder220", email="bidder220@email.com", password="hashedpassword", priorityID=1)
    expert = User(userID=330, uName="expert330", email="expert330@email.com", password="hashedpassword", priorityID=2)
    
    # Create a test item
    testItem = ItemAuction(
        itemID=100,
        userID=110,
        itemName="Test Item",
        itemType="Electronics",
        itemDescription="testing an electronic item",
        authenticity="Verified",
        authenticationRequested=False,
        image="/static/test_image.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2025, 3, 30, 12, 0, 0),
        minPrice=10.0,
        currentPrice=50.0,
        processed=False,
        paid=False,
        assignedExpertID=3
    )
    # Create bid for item
    testBid = Bids(auctionID=100, userID=220, price=50.0, bidTime=datetime(2025, 3, 20, 15, 0, 0))
    # Create dialogue
    testDialogue = Dialogue(itemID=100, userID1=110, userID2=330)
    # Commit to the database
    db.session.add_all([seller, bidder, expert, testItem, testBid, testDialogue])
    db.session.commit()
    
    yield
    
    # Cleanup after test
    db.session.delete(testDialogue)
    db.session.delete(testBid)
    db.session.delete(testItem)
    db.session.delete(seller)
    db.session.delete(bidder)
    db.session.delete(expert)
    db.session.rollback()
    db.session.remove()

#Test item details are displayed correctly
def testViewItemDetails(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 110  
    response = client.get("/viewItem/100")
    assert response.status_code == 200
    assert b"Test Item" in response.data
    assert b"Electronics" in response.data
    assert b"testing an electronic item" in response.data

    
#Test the page correctly handles no bids
def testViewItemNoBids(client, app):
    #create new item with no bids
    testItem = ItemAuction(
        itemID=101,
        userID=110,
        itemName="No Bid Item",
        itemType="Furniture",
        itemDescription="A furniture item with no bids",
        authenticity="notRequested",
        authenticationRequested=False,
        image="/static/no_bid.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2025, 3, 31, 18, 0, 0),
        minPrice=20.0,
        currentPrice=20.0,
        processed=False,
        paid=False
    )
    db.session.add(testItem)
    db.session.commit()
    
    with client.session_transaction() as sess:
        sess['userID'] = 110  
    response = client.get("/viewItem/101")
    assert response.status_code == 200
    assert b"No bids yet" in response.data
    
    db.session.delete(testItem)
    db.session.commit()


#Test the dialogue link shows when dialogue exists
def testDialogueExists(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 110  
    response = client.get("/viewItem/100")
    assert response.status_code == 200
    assert b"Talk with the expert" in response.data


#Test the expert link does not appear when no dialogue exists
def testItemNoDialogue(client, app):
    testItem = ItemAuction(
        itemID=102,
        userID=110,
        itemName="No Expert Item",
        itemType="Accessory",
        itemDescription="No expert available",
        authenticity="Pending",
        authenticationRequested=False,
        image="/static/no_expert.jpg",
        startTime=datetime(2025, 3, 20, 12, 0, 0),
        endTime=datetime(2025, 4, 5, 14, 0, 0),
        minPrice=15.0,
        currentPrice=15.0,
        processed=False,
        paid=False
    )
    db.session.add(testItem)
    db.session.commit()
    with client.session_transaction() as sess:
        sess['userID'] = 110  

    response = client.get("/viewItem/102")

    assert response.status_code == 200
    assert b"Talk with the expert" not in response.data
    db.session.delete(testItem)
    db.session.commit()
