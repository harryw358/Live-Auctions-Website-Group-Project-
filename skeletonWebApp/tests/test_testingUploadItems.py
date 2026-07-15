from datetime import datetime
from app import db
from app.models import ItemAuction
import pytest

# tests for error message and no item created when user isn't logged in
def testUploadNoLogin(client, app):
    response = client.post("/upload", data={
        "itemName": "uniquename",
        "itemType": "Collectables",
        "itemDescription": "description",
        "image": "link",
        "endTime": "2025-09-29T16:45",
        "minPrice": 3
    }, follow_redirects=True)

    stored_item = ItemAuction.query.filter_by(itemName="uniquename").first()

    assert response.status_code == 200
    assert b"You must be logged in to upload an item." in response.data
    assert stored_item is None

# tests for success message and correct item created when logged in
def testUploadLogin(client, app):
    with client.session_transaction() as session:
        session['userID'] = 1
    response = client.post("/upload", data={
        "itemName": "name",
        "itemType": "Collectables",
        "itemDescription": "description",
        "image": "link",
        "endTime": "2025-09-29T16:45",
        "minPrice": 3
    }, follow_redirects=True)

    stored_item = ItemAuction.query.filter_by(itemName="name").first()

    assert response.status_code == 200
    assert b"Item was successfully uploaded!" in response.data
    assert stored_item is not None
    assert stored_item.minPrice == 3
    assert stored_item.currentPrice == 3