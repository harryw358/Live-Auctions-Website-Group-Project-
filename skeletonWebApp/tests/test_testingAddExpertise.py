from datetime import datetime
from app import db
from app.models import ItemAuction, Bids, Dialogue, User
import pytest
from app.forms import ExpertiseForm

#test that items show properly and can be selected
def TestExpertiseSelections(client, app):
    with client.session_transaction() as sess:
        sess['userID'] = 101
        sess['priorityID'] = 2

    form = ExpertiseForm()

    expectedChoices = {
        ('Collectables'),
        ('Electronics'),  
        ('Fashion'),
        ('Jewellery'),
        ('Toys'),
        ('Literature'),
        ('Health & Beauty')
    }

    assert form.itemExpertise.choices == expectedChoices

    form_data = {'itemExpertise': 'Electronics'}
    form = ExpertiseForm(data=form_data)

    assert form.validate_on_submit()
    assert form.itemExpertise.data == 'Electronics'

    form_data = {'itemExpertise': "Invalid"}
    form = ExpertiseForm(data=form_data)

    assert not form.validate_on_submit()

#Test that user gets redirected
def testExpertUserLoggedIn(client, app):
    with client.session_transaction() as sess:
        sess['userID'] = 104
        sess['priorityID'] = 1

    response = client.get("/authenticate/100")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that admin gets redirected
def testAuthenticateAdminLoggedIn(client, app):
    with client.session_transaction() as sess:
        sess['userID'] = 105
        sess['priorityID'] = 3

    response = client.get("/authenticate/100")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Access denied. Login as an expert to view this page." in response.data

#Test that non logged in user gets a flash saying they need to log in
def testAuthenticateNotLoggedIn(client, app):
    response = client.get("/expert")
    assert response.status_code == 302 #redirect code

    response = client.get(response.location)

    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"You are not logged in!" in response.data
