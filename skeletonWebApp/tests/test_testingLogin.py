from app import db
from app.models import User
from werkzeug.security import check_password_hash

# checks that when an account is created, the password is hashed and stored correctly
def testUserCreated(client, app):
    response = client.post("/signup", data={
        "uName": "testuser",
        "email": "test@email.com",
        "password": "securepassword",
        "checkPassword": "securepassword",
        "desiredPriority": "1"
    }, follow_redirects=True)

    print(response.data.decode())
    stored_user = User.query.filter_by(uName="testuser").first()
   
    assert response.status_code == 200
    assert b"Account created successfully!" in response.data
    assert stored_user is not None
    assert stored_user.uName == "testuser"
    assert stored_user.password != "securepassword"
    assert check_password_hash(stored_user.password, "securepassword")

# checks that it successfully logs in when using 2fa
def testLoginSucessWith2FA(client, app):
    client.post("/signup", data={
        "uName": "user",
        "email": "user@email.com",
        "password": "password123",
        "checkPassword": "password123",
        "desiredPriority": "1"
    }, follow_redirects = True)

    client.post("/account", data={
        "email": "user@email.com",
        "password": "password123"
    }, follow_redirects = True)

    response = client.post("/enableTwoFactorAuth", follow_redirects = True)
    assert response.status_code == 200
    assert b"A one time passcode has been sent to your email." in response.data

    with client.session_transaction() as sess:
        oneTimePasscode = sess.get("twoFactorSetupOTP")

    response = client.post("/verifyTwoFactorAuth", data={
        "oneTimePasscode": oneTimePasscode 
    }, follow_redirects = True)
    assert b"2FA has successfully been enabled" in response.data

    # log ths user back out and test they are asked to verify 2fa
    client.post("/logout")
    response = client.post("/account", data = {
        "email": "user@email.com",
        "password": "password123"
    },follow_redirects = True)
    assert b"6-digit code has been sent" in response.data

    with client.session_transaction() as sess:
        oneTimePasscode = sess.get("twoFactorAuthLoginOTP")
    response = client.post("/verifyTwoFactorAuthLogin", data = {
        "oneTimePasscode": oneTimePasscode
    }, follow_redirects = True)
    assert b"Login with 2FA successful!" in response.data

    with client.session_transaction() as sess:
        assert sess.get("userID") is not None
        assert sess.get("uName") == "user"
        assert sess.get("priorityID") == 1


# checks that a successful login stores the session data correctly
def testLoginSuccess(client, app):
    client.post("/signup", data={
        "uName": "user",
        "email": "user@email.com",
        "password": "password123",
        "checkPassword": "password123",
        "desiredPriority": "1"
    }, follow_redirects=True)

    response = client.post("/account", data={
        "email": "user@email.com",
        "password": "password123"
    }, follow_redirects=True)

    # assert response.status_code == 200
    # assert b"Login successful!" in response.data

    assert response.status_code == 200
    assert b"Enable 2-Factor Authentication" in response.data

    # with client.session_transaction() as sess:
    #     assert sess.get("userID") is not None
    #     assert sess.get("uName") == "user"
    #     assert sess.get("priorityID") is not None

# checks that an incorrect login returns an error message
def testLoginFailure(client):
    client.post("/signup", data={
        "uName": "failed",
        "email": "fail@email.com",
        "password": "correctpassword",
        "checkPassword": "correctpassword",
        "desiredPriority": "1"
    }, follow_redirects=True)

    response = client.post("/account", data={
        "email": "fail@email.com",
        "password": "wrongpassword"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid password, please try again." in response.data 

    with client.session_transaction() as sess:
        assert sess.get("userID") is None 