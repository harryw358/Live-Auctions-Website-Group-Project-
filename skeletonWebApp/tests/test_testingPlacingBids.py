from datetime import datetime
from app import db
from app.models import ItemAuction, Bids
import pytest

@pytest.fixture
def setupTestData(app):
    # Create a test item
    testItem = ItemAuction(
        itemID=100,
        userID=100,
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
        assignedExpertID=101
    )
    db.session.add(testItem)
    db.session.commit()

    yield

    db.session.delete(testItem)
    db.session.rollback()
    db.session.remove()

# tests for error message and no bid created when price is lower than current price
def testBidLowerPrice(client, setupTestData):
    with client.session_transaction() as session:
        session['userID'] = 1
    response = client.post("/placebid/100", data={
        "price": 3
    }, follow_redirects=True)

    stored_bid = Bids.query.filter_by(userID=session['userID']).first()

    assert response.status_code == 200
    assert b"Bid must be higher than current price!" in response.data
    assert stored_bid is None

# tests for success message and bid created
def testBidLogin(client, setupTestData):
    with client.session_transaction() as session:
        session['userID'] = 1
    response = client.post("/placebid/100", data={
        "price": 70,
        "auctionID": 100
    }, follow_redirects=True)

    stored_bid = Bids.query.filter_by(userID=session['userID']).first()

    assert response.status_code == 200
    assert b"Bid was successfully placed!" in response.data
    assert stored_bid is not None
    assert stored_bid.price == 70

    db.session.delete(stored_bid)