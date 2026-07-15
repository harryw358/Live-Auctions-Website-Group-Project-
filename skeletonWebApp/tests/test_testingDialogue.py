from datetime import datetime
from app import db
from app.models import ItemAuction, Bids, Dialogue, User, Message, DialogueImages
import pytest


@pytest.fixture
def setupTestData(app):
    # Create test users with unique usernames
    seller = User(userID=100, uName="seller_100", email="seller@email.com", password="hashedpassword", priorityID=1)
    expert = User(userID=101, uName="expert_101", email="expert@email.com", password="hashedpassword", priorityID=2)
    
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
    
    # Create dialogue
    testDialogue = Dialogue(dialogueID=1, itemID=100, userID1=100, userID2=101)
    
    # Creating messages from each user- expert to seller
    testMessage1 = Message(
        dialogueID=1,
        senderID=101,
        message="Message from expert",
        timeSent=datetime(2025, 3, 30, 15, 0, 0)
    )
    # seller to expert
    testMessage2 = Message(
        dialogueID=1,
        senderID=100,
        message="Message from seller",
        timeSent=datetime(2025, 3, 30, 15, 0, 0)
    )
    
    testImage = DialogueImages(image="/static/test_image.jpg", dialogueID=1)
    
    # Commit to the database
    db.session.add_all([seller, expert, testItem, testDialogue, testMessage1, testMessage2, testImage])
    db.session.commit()
    
    yield
    
    # Cleanup after test
    db.session.delete(testImage) 
    db.session.delete(testMessage2)
    db.session.delete(testMessage1)
    db.session.delete(testDialogue)
    db.session.delete(testItem)
    db.session.delete(expert)
    db.session.delete(seller)
    db.session.rollback()
    db.session.remove()


#Test that non logged in user gets a flash saying they need to log in
def testDialogueNotLoggedIn(client, setupTestData):

    response = client.get("/dialogue/100/100")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"You are not logged in!" in response.data

def testDialogueLoggedIn(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101

    response = client.get("/dialogue/100/100")
    assert response.status_code == 200

    assert b'Test Item' in response.data
    assert b'Message from expert' in response.data
    assert b'Message from seller' in response.data
    assert b'No additonal images' not in response.data

#test page works with no images uploaded
def testDialogueNoImage(client, setupTestData):
    with client.session_transaction() as sess:
        sess['userID'] = 101

    # Create a test dialogue without an image
    testDialogue2 = Dialogue(dialogueID=2, itemID=100, userID1=100, userID2=101)
    db.session.add(testDialogue2)
    db.session.commit()

    response = client.get("/dialogue/100/100")
    assert response.status_code == 200

    assert b'No additonal images' not in response.data
    
    # Optionally, clean up
    db.session.delete(testDialogue2)
    db.session.commit()


