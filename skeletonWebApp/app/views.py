from flask import render_template, flash, jsonify, request, url_for, redirect, session, current_app, Blueprint
from app import db, admin, models, mail
from .forms import UploadForm, LoginForm, SignupForm, BidForm, AuthenticateForm, MessageForm, AvailabilityForm, UpdateForm, ChangePasswordForm, ExpertiseForm, FeesForm, EnableTwoFactorAuthForm, VerifyTwoFactorAuthForm
from werkzeug.security import generate_password_hash, check_password_hash
from flask_admin.contrib.sqla import ModelView
from .models import User, ItemAuction, Bids, ExpertAllocation, Dialogue, Message, db, Notifications, Expertise, PriorityRequest, WatchedItems, ExpertAvailability, WinningBid, Fees, Income
import stripe
# STRIPE_PUBLIC_KEY = '' removed for testing
from flask_mail import Message as MailMessage
from sqlalchemy import func
import pytz
import os

utc = pytz.timezone('UTC')
bst = pytz.timezone('Europe/London')

# Idea to use Blueprint object from this documentation: https://flask.palletsprojects.com/en/stable/blueprints/
main = Blueprint('main', __name__)

admin.add_view(ModelView(User, db.session))
admin.add_view(ModelView(ItemAuction, db.session))
admin.add_view(ModelView(Bids, db.session))
admin.add_view(ModelView(Fees, db.session))
admin.add_view(ModelView(Income, db.session))
admin.add_view(ModelView(WinningBid, db.session))
admin.add_view(ModelView(Notifications, db.session))
admin.add_view(ModelView(ExpertAvailability, db.session))
admin.add_view(ModelView(Expertise, db.session))
 
from datetime import datetime, timedelta, date

import time
import random
import string

# Function for initialising admin accounts (Expert and Manager)
def initialiseAdminAccounts():
    doCreateExpert = False
    doCreateManager = False 

    # Check if Expert account exists, if not create a new one
    existingExpert = models.User.query.filter_by(uName = "expert").first()
    if not existingExpert:
        doCreateExpert = True

    # Check if Manager account exists, if not create a new one
    existingManager = models.User.query.filter_by(uName = "manager").first()
    if not existingManager:
        doCreateManager = True

    # Create a hashed password from "Password123"
    hashedPassword = generate_password_hash("Password123")

    if doCreateExpert:
        # Create Expert account
        expertUser = models.User(
            uName = "expert",
            email = "expert@gmail.com",
            priorityID = 2,
            password = hashedPassword
        )
        db.session.add(expertUser)

    if doCreateManager:
        # Create Manager account
        managerUser = models.User(
            uName = "manager",
            email = "manager@gmail.com",
            priorityID = 3,
            password = hashedPassword
        )
        db.session.add(managerUser)

    # Add both accounts to database
    db.session.commit()

@main.route('/')
@main.route('/home')
def index():
    # Default fees in db
    existingFee = Fees.query.first()
    if not existingFee:
        defaultFee = Fees(
            timeConfigured = datetime.utcnow(),
            regularItemFee = 1.0,
            authenticatedItemFee = 5.0, 
            userID = None
        )
        db.session.add(defaultFee)
        db.session.commit()
    # gets item with highest number of bids    
    initialiseAdminAccounts()
    item=None
    item1=None
    item2=None
    currentTime = datetime.utcnow()
    if models.ItemAuction.query.filter((ItemAuction.endTime > currentTime) & (ItemAuction.authenticity=="accepted")).first():
        items = ItemAuction.query.filter((ItemAuction.endTime > currentTime) & (ItemAuction.authenticity=="accepted")).all()
        for i in items:
            print(i.itemName)
            print(i.endTime)
        item = models.ItemAuction.query.filter((ItemAuction.endTime > currentTime) & (ItemAuction.authenticity=="accepted")).first()
        default=0
        for i in items:
            counter = 0
            for j in i.bids:
                counter+=1
            if counter>default:
                item = models.ItemAuction.query.filter_by(itemID=i.itemID).first()
                default = counter   
        # gets 2 items that are nearest to end time
        if models.ItemAuction.query.filter((ItemAuction.endTime > currentTime) & (ItemAuction.itemID!=item.itemID) & (ItemAuction.authenticity=="accepted")).first():
            item1 = models.ItemAuction.query.filter((ItemAuction.endTime > currentTime) & (ItemAuction.itemID!=item.itemID) & (ItemAuction.authenticity=="accepted")).first()
            for i in items:
                if i.endTime < item1.endTime and i.itemID!=item.itemID:
                    item1 = models.ItemAuction.query.filter_by(itemID=i.itemID).first()  
        
        if item1:
            if models.ItemAuction.query.filter((models.ItemAuction.itemID!=item1.itemID) & (models.ItemAuction.itemID!=item.itemID) & (ItemAuction.authenticity=="accepted")).first():
                items2 = models.ItemAuction.query.filter((models.ItemAuction.itemID!=item1.itemID) & (models.ItemAuction.itemID!=item.itemID) & (ItemAuction.endTime > currentTime) & (ItemAuction.authenticity=="accepted")).all()
                item2 = models.ItemAuction.query.filter((models.ItemAuction.itemID!=item1.itemID) & (ItemAuction.endTime > currentTime) & (ItemAuction.authenticity=="accepted") & (models.ItemAuction.itemID!=item.itemID)).first()
                for i in items2:
                    if i.endTime < item2.endTime:
                        item2 = models.ItemAuction.query.filter_by(itemID=i.itemID).first()
    return render_template('home.html', item=item, item1=item1, item2=item2,
                            title='Home')

# app route for account page
# logs user in and starts a session
@main.route('/account', methods=['GET', 'POST'])
def account():
    form = LoginForm()
    notifications = []
    if form.validate_on_submit():
        user = models.User.query.filter_by(email=form.email.data).first()
        if user is None:
            flash('Email not found, please Signup below or try again', 'error')
        elif user.password and check_password_hash(user.password, form.password.data):
            session['userID'] = user.userID
            session['uName'] = user.uName
            session['priorityID'] = user.priorityID

            # Check if the user has ever logged in before
            if not user.hasLoggedInBefore:
                # Prompts the user to enable 2FA by redirecting them
                # to the /enableTwoFactorAuth app route
                return redirect(url_for('main.enableTwoFactorAuth'))

            # Check if the user has 2FA enabled
            if user.hasTwoFactorAuthEnabled:
                # Trigger the second authentication step
                oneTimePasscode = ''.join(random.choices(string.digits, k = 6))
                session['twoFactorAuthLoginOTP'] = oneTimePasscode

                # Send the code to the user through email
                message = MailMessage(
                    subject="Your 2FA login code",
                    body="Your 2FA login code is: " + str(oneTimePasscode),
                    recipients=[user.email]
                )
                mail.send(message)

                # Notify the user that the code has been sent to their email address
                flash("The 6-digit code has been sent to your email address.")
                return redirect(url_for('main.verifyTwoFactorAuthLogin'))

            # If 2FA isn't enabled then log the user in straight away
            flash('Login successful!', 'success')

            print("session id")
            print(session['userID'])
            session['priorityID'] = user.priorityID
            return redirect(url_for('main.index'))
        else:
            flash('Invalid password, please try again.', 'error')

    return render_template('account.html', title='Account', form=form, notifications=[])

@main.route('/logout', methods=['POST'])
def logout():
    # deletes current session then redirects to account page
    session.pop('userID', None)
    session.pop('uName', None)
    session.pop('priorityID', None)

    flash('You have been logged out.')
    return redirect(url_for('main.account'))

# app route for signup page
# adds new users into the database and verifies details
@main.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        existing_user = models.User.query.filter_by(email=form.email.data).first()
        existing_username = models.User.query.filter_by(uName=form.uName.data).first()
        if existing_user:
            flash('A user with this email already exists.', 'error')
        elif existing_username:
            flash('This username is already taken. Please choose another one.', 'error')
        else:
            hashed_password = generate_password_hash(form.password.data)

            new_user = models.User(
                uName=form.uName.data,
                email=form.email.data,
                priorityID=1,
                password=hashed_password
            )

            db.session.add(new_user)
            db.session.commit()

            desiredPriority = int(form.desiredPriority.data)
            if desiredPriority in [2, 3]:
                priority_request = PriorityRequest(
                    userID=new_user.userID,
                    requestedPriority=desiredPriority
                )
                db.session.add(priority_request)
                db.session.commit()
                flash("Your request to be a higher priority role has been submitted for approval", "info")
            else:
                flash('Account created successfully!', 'success')
            return redirect(url_for('main.account'))
    else:
        if form.password.data != form.checkPassword.data:
            flash('Passwords do not match.', 'error')

    return render_template('signup.html', title='Sign Up', form=form)


@main.route('/enableTwoFactorAuth', methods = ['POST', 'GET'])
def enableTwoFactorAuth():
    # TODO : return the user to the login page but jump to
    # the part after where the system prompts the 
    # user to enable 2FA
    form = EnableTwoFactorAuthForm()

    if form.validate_on_submit():
        user = models.User.query.filter_by(userID = session['userID']).first()

        if user.hasTwoFactorAuthEnabled:
            flash("2FA is already enabled on your account.")
            return redirect(url_for('account'))

        oneTimePasscode = ''.join(random.choices(string.digits, k = 6))

        session['twoFactorSetupOTP'] = oneTimePasscode

        message = MailMessage(
            subject = "Enable 2FA OTP",
            recipients = [user.email],
            body = "Your one time passcode is " + str(oneTimePasscode)
        )
        mail.send(message)

        flash("A one time passcode has been sent to your email.")
        return redirect(url_for('main.verifyTwoFactorAuth'))

    return render_template('enableTwoFactorAuth.html', form=form)

@main.route('/verifyTwoFactorAuth', methods = ['POST', 'GET'])
def verifyTwoFactorAuth():
    form = VerifyTwoFactorAuthForm()

    if form.validate_on_submit():
        user = models.User.query.filter_by(userID = session['userID']).first()
        if form.oneTimePasscode.data == session.get('twoFactorSetupOTP'):
            # Set hasLoggedInBefore to true so the user isnt prompted to set up 2FA when they log in again
            user.hasTwoFactorAuthEnabled = True
            user.hasLoggedInBefore = True
            db.session.commit()

            # Remove one time passcode from session for account security
            session.pop('twoFactorAuthOTP', None)

            # Notify the user that they now have enabled 2FA
            flash("2FA has successfully been enabled on your account!")
            return redirect(url_for('main.account'))
        else:
            flash("The code you have entered is incorrect, please try again.")

    return render_template('verifyTwoFactorAuth.html', title='Verify 2FA code', form=form)

@main.route('/verifyTwoFactorAuthLogin', methods=['POST', 'GET'])
def verifyTwoFactorAuthLogin():
    form = VerifyTwoFactorAuthForm()

    if form.validate_on_submit():
        user = models.User.query.filter_by(userID = session['userID']).first()
        if form.oneTimePasscode.data == session.get('twoFactorAuthLoginOTP'):
            # The code the user has entered is correct then log the user in

            # Remove one time passcode from session for account security
            session.pop('twoFactorAuthLoginOTP', None)

            # Notify the user that they have logged in with 2FA
            flash('Login with 2FA successful!', 'success')
            return redirect(url_for('main.index'))
        else:
            flash("The code you have entered is incorrect, please try again.")

    return render_template('verifyTwoFactorAuth.html', title='Verify 2FA code', form=form)

@main.route('/bids')
def bid():
    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("Please login to view your bids!", "error")
        return redirect('/account')
    return render_template('bids.html',
                            title='Bids')


# AI Expert Allocation to Items

# Each expert gets an amount of points based on how "compatible" they are with particular item,
# based on questions such as their expertise category, availability schedule, workload balance, 
# and even previous authentication history looking at their
# time to authenticate rates and how long they have been an expert

# The experts score will start at 100 and take into account "negative" marking which has advantages:
# - Penalise less suitable experts by ranking them lower and preventing those with minor qualities from being reccomended
# - More precise differentiations between qualified experts


def calculateExpertScore(expertID, itemID):
    expertise = models.Expertise.query.filter_by(userID=expertID).first()
    expert = models.User.query.filter_by(userID=expertID).first()
    
    if not expert:
        return "Expert not found"
    
    print(f"Debug: Expert to calculate score for: {expert.uName}")
    
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    if not expert or not item:
        return('expert or item not found')
    score = 100

    if expertise:
        expertiseTopic = expertise.expertiseTopic
        itemTopic = item.itemType
        print(f"Expertise topic: {expertiseTopic}")
    
        # Expert category check
        if expertiseTopic is None or expertiseTopic != itemTopic:
            score -= 20

    # Workload balance - ensure expert does not have too many things to authenticate
    count = models.ExpertAllocation.query.filter_by(userID=expertID).count()
    if count > 5:
        score -= 20

    # Expert availability
    currentTime = datetime.utcnow()
    currentDay = datetime.utcnow().strftime("%A").lower()
    expertAvailability = models.ExpertAvailability.query.filter_by(expertID=expertID).first()

    if expertAvailability:
        availableToday = getattr(expertAvailability, f"available{currentDay.capitalize()}", False)
        startTime = getattr(expertAvailability, f"availabilityStartTime{currentDay.capitalize()}", None)
        endTime = getattr(expertAvailability, f"availabilityEndTime{currentDay.capitalize()}", None)
        
        if not availableToday or not startTime or not endTime or not (startTime <= currentTime <= endTime):
            score -= 20
    else:
        score -= 20

    print(f"Score: {score}")
    return score

def suggestExpert(itemID):
    print("Suggesting expert.")
    
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    if not item:
        print("Item not found.")
        return None

    experts = models.User.query.filter_by(priorityID=2).all()

    if not experts:
        print("No experts found.")
        return None

    bestExpert = None
    firstExpert = experts[0]  # Instead of querying again, use the first in the list
    bestScore = calculateExpertScore(firstExpert.userID, itemID)

    for expert in experts:
        score = calculateExpertScore(expert.userID, itemID)
        if isinstance(score, str):
            continue  # Skip experts with invalid scores
        
        if score >= bestScore:
            bestExpert = expert
            bestScore = score

    if bestExpert:
        return bestExpert
    else:
        print("Returning no best expert.")
        return None

 

@main.route('/upload', methods=['GET', 'POST'])
def upload():
    form = UploadForm()
    currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()
    regFee = currentFees.regularItemFee
    authFee = currentFees.authenticatedItemFee
    if form.validate_on_submit():
        user_id = session.get('userID')

        if not user_id:
            flash("You must be logged in to upload an item.", "error")
            return redirect(url_for('main.account'))

        if len(form.image.data)>1000:
            flash("Image link is too long!")
            return redirect('/upload')
        
        # gets endtime in utc and bst
        # inspired by code from this resource https://stackoverflow.com/questions/57128794/pandas-dataframe-convert-data-from-bst-clock-to-gmt-utc-and-vice-versa
        d = datetime.strptime(form.endTime.data, "%Y-%m-%dT%H:%M")
        utctime = utc.localize(d)
        time = bst.localize(d)

        print("COPY")
        print(form.endTime.data)

        if utctime != time:
            # checks for daylight savings and minuses an hour to keep timezones correct
            time = time - timedelta(hours=1)
            print("PRINTTT")
            print(time.astimezone(bst))
            time = time.astimezone(bst)

        new = models.ItemAuction(
            itemName=form.itemName.data,
            itemType=form.itemType.data,
            itemDescription=form.itemDescription.data,
            image=form.image.data,
            #format the time
            #https://www.geeksforgeeks.org/python-datetime-strptime-function/
            endTime=time,
            minPrice=form.minPrice.data,
            userID=session['userID'],
            authenticity="notRequested",
            startTime=datetime.utcnow(),
            currentPrice=form.minPrice.data,
            authenticationRequested=form.authenticate.data
            )
        db.session.add(new)
        db.session.commit()
        if form.authenticate.data:
            # Use AI algorithm to suggest an expert (returns an Expertise object)
            bestExpert = suggestExpert(new.itemID)

            if bestExpert:
                # Upload new ExpertAllocation to database with suggested expert
                newAllocation = models.ExpertAllocation(itemID=new.itemID, userID=bestExpert.userID)
                db.session.add(newAllocation)
                
                # Update authenticity to pending review
                new.authenticity = "Pending Review"
                db.session.commit()

                flash(f"Authentication requested, automatically assigned to expert! A {authFee}% fee applies.", "success")
            else:
                flash(f"Authentication requested, waiting for manager to allocate request to expert! A {authFee}% fee applies", "success")
        else:
            flash("Item was successfully uploaded!", "success")

    if form.minPrice.data:
        if form.minPrice.data<0.5 or form.minPrice.data>10000:
            flash("Minimum price out of required range")
    return render_template('upload.html',
                            title='Upload Items', form=form, regFee=regFee, authFee=authFee)

@main.route('/auctions')
def auctions():
    return render_template('auctions.html',
                            title='Auctions')

@main.route('/api/auctions', methods=['GET'])
def getCurrentAuctions():
    # Returns current auctions as JSON
    currentTime = datetime.utcnow()
    currentAuctions = ItemAuction.query.filter(ItemAuction.endTime > currentTime).all()
    displayDetails = []
    for auction in currentAuctions:
        displayDetails.append({
            "itemID": auction.itemID,
            "userID": auction.userID,
            "image": auction.image,
            "itemName": auction.itemName,
            "endTime": auction.endTime,
            "currentPrice": auction.currentPrice,
            "minPrice": auction.minPrice
        })
    return jsonify(displayDetails)


@main.route('/placebid/<itemID>', methods=['GET', 'POST'])
def placebid(itemID):

    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("Login to place a bid!")
        return redirect('/auctions')

    form=BidForm()
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    if form.validate_on_submit():
        previousHighestBid = db.session.query(Bids).filter(Bids.auctionID==itemID).order_by(Bids.price.desc()).first()


        if form.price.data>item.currentPrice:
            new = models.Bids(
                price=form.price.data,
                bidTime=datetime.utcnow(),
                userID=session['userID'],
                auctionID=itemID
            )
            db.session.add(new)
            item.currentPrice=form.price.data
            db.session.commit()
            flash("Bid was successfully placed!")
            #notify user 
            # firstBid = db.session.query(Bids).join(ItemAuction).filter(Bids.auctionID==itemID).order_by(ItemAuction.startTime.asc()).first()
            # if firstBid is None:
            if previousHighestBid and previousHighestBid.userID != session['userID']:
                storeNotification('outbid', item.itemName, previousHighestBid.userID)
                # getNotifications('outbid', firstBid.userID)
                # print('Sent a notification to', firstBid.userID)

        else:
            flash("Bid must be higher than current price!")
    if form.price.data:
        if form.price.data>10000:
            flash("Cannot bid higher than £10,000")
    form.price.data=""
    return render_template('placebid.html', title='Place', form=form, item=item)
 
@main.route('/watch/<itemID>', methods=['GET', 'POST'])
def watch(itemID):
    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("Login to watch an item!")
        return redirect('/auctions')  

    userID=session['userID']
    
    newWatch = models.WatchedItems(
        itemID=itemID,
        userID =userID)
    db.session.add(newWatch)
    db.session.commit()
    flash("This item has been added to your watched items!", 'success')
    return redirect(url_for('main.auctions'))



@main.route('/api/bids', methods=['GET'])
def getMyBids():
    # Returns current user's bids as JSON
    if 'userID' not in session:
        return jsonify({"error": "User not logged in"})
    currentUserID = session['userID']

    winningArg = request.args.get('winning', 'false').lower()

    if winningArg == "true":
        # Shows bids that are in WinningBids table and userID matches the currentUserID
        query = db.session.query(Bids, ItemAuction).join(WinningBid, WinningBid.bidID == Bids.bidID).join(ItemAuction, Bids.auctionID == ItemAuction.itemID).filter(WinningBid.winningUserID == currentUserID)
    else:
        # Only shows bids that are not in WinningBids table and userID matches the currentUserID
        query = db.session.query(Bids, ItemAuction).join(ItemAuction, Bids.auctionID == ItemAuction.itemID).outerjoin(WinningBid, WinningBid.bidID == Bids.bidID).filter(Bids.userID == currentUserID, WinningBid.bidID == None)

    myBids = query.all()

    # myBids = db.session.query(Bids, ItemAuction).join(ItemAuction, Bids.auctionID == ItemAuction.itemID).filter(Bids.userID == currentUserID).all()
    displayDetails = []
    for bid, auction in myBids:
        displayDetails.append({
            "itemID": auction.itemID,
            "image": auction.image,
            "itemName": auction.itemName,
            "endTime": auction.endTime,
            "price": bid.price,
            "bidTime": bid.bidTime,
            "paid": auction.paid
        })
    return jsonify(displayDetails)

@main.route('/viewMyItems', methods=['GET', 'POST'])
def viewMyItems():
    if 'userID' in session:
        userID=session['userID']
        currentTime = datetime.utcnow()

        # uses dictionary to get adjusted times for each item
        timesList = {}

        #find all items
        myItems = ItemAuction.query.filter(models.ItemAuction.userID == userID, ItemAuction.endTime > currentTime).all()
        d = datetime.now()
        utctime = utc.localize(d)
        time = bst.localize(d)
        if utctime != time:
            for i in myItems:
                timesList[i.itemID] = i.endTime + timedelta(hours=1)
        print(timesList)
        return render_template('viewMyItems.html', title='View my Auctions', myItems = myItems, timesList=timesList)
    flash("User not logged in")
    return render_template('viewMyItems.html', title='View my Auctions')

@main.route('/viewItem/<itemID>', methods=['GET', 'POST'])
def viewItem(itemID):
    userID=session['userID']
    currentTime = datetime.utcnow()

    #get the item selected
    item = models.ItemAuction.query.filter(
    models.ItemAuction.itemID == itemID
    ).first()

    d = datetime.now()
    utctime = utc.localize(d)
    time = bst.localize(d)
    
    #get the bids for the item selected
    highestBid = models.Bids.query.filter(models.Bids.auctionID == item.itemID).order_by(models.Bids.bidTime.desc()).first()


    #find if theres a dialogue for this user and this item 
    dialogue1 = Dialogue.query.filter(Dialogue.itemID == itemID, Dialogue.userID1 == userID).first()
    dialogue2 = Dialogue.query.filter(Dialogue.itemID == itemID, Dialogue.userID2 == userID).first()
    if dialogue1:
        expert = dialogue1.userID2
    elif dialogue2:
        expert = dialogue2.userID1
    else:
        expert = None
    print(expert)

    if utctime != time:
        time = item.endTime + timedelta(hours=1)

    return render_template('viewItem.html', title='View Item', item = item, expert=expert, bid=highestBid, time=time)

@main.route('/manager', methods=['GET', 'POST'])
def manager():
    # ensure user is a manager
    if 'priorityID' not in session or session['priorityID'] != 3:
        flash("Access denied. Login as a manager to view this page.")
        return redirect(url_for('main.index'))
    
    form=FeesForm()

    currentTime = datetime.utcnow()

    # get items that need to be authenticated
    items_to_authenticate = ItemAuction.query.filter(
        ItemAuction.authenticationRequested == True,
        ItemAuction.endTime > currentTime,
        ItemAuction.authenticity == "notRequested"
    ).all()

    # fetch all experts and their expertise
    experts_with_expertise = db.session.query(User, Expertise).outerjoin(Expertise, Expertise.userID == User.userID).filter(User.priorityID == 2).all()  # Assuming priorityID 2 represents experts

    # fetch all users to change priority
    users = User.query.all()

    priority_requests = PriorityRequest.query.all()

    # list of days expert can work on (all weekdays)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    current_day = datetime.utcnow().strftime('%A')

    available_experts_data = []
    upcoming_experts_data = []

    # gets all experts
    available_experts = db.session.query(User, ExpertAvailability).join(ExpertAvailability).filter(
        User.priorityID == 2,
        ExpertAvailability.holidayMode == False 
    ).distinct().all()

    for expert, avail in available_experts:
        # checks exert avalibility for each weekday
        for day in days:
            available_field = f'available{day}'
            start_time_field = f'availabilityStartTime{day}'
            end_time_field = f'availabilityEndTime{day}'

            # avalible is false here again, 
            # due to the boolean for avalible being 0 in the expert availibility table
            if getattr(avail, available_field) == False:  
                start_time = getattr(avail, start_time_field)
                end_time = getattr(avail, end_time_field)

                if start_time and end_time:
                    expert_entry = {
                        "userID": expert.userID,
                        "uName": expert.uName,
                        "email": expert.email,
                        "weekday": day,
                        "start_time": start_time.strftime('%H:%M:%S'),
                        "end_time": end_time.strftime('%H:%M:%S')
                    }
                    
                    # if expert free today add them to list of currently avalible experts
                    if day == current_day:
                        available_experts_data.append(expert_entry)

                    # add experts that will be free in the next 7 days
                    upcoming_experts_data.append(expert_entry)

    # fetch most recent fees configuration
    currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()

    # retrieve form data of updated fees
    form=FeesForm()
    if form.validate_on_submit():
        new = models.Fees(
            userID=session['userID'],
            timeConfigured=datetime.utcnow(),
            regularItemFee=form.regularItemFee.data,
            authenticatedItemFee=form.authenticatedItemFee.data
            )
        db.session.add(new)
        db.session.commit()
        currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()
        flash("Fees were successfully updated!", "success")

    # retrieve sales data from the past week
    weekAgo = datetime.utcnow() - timedelta(days=7)
    salesInfo = (
        db.session.query(
            func.sum(Income.initialAmount).label("totalSales"),
            func.sum(Income.companyIncome).label("totalIncome")
        )
        .join(ItemAuction)
        .filter(ItemAuction.endTime >= weekAgo)
        .filter(Income.companyIncome > 0)
        .first()
    )
    if salesInfo.totalSales:
        totalSales = salesInfo.totalSales
    else:
        totalSales = 0
    if salesInfo.totalIncome:
        totalIncome = salesInfo.totalIncome
    else:
        totalIncome = 0
    if totalSales > 0:
        companyIncomePercentage = (totalIncome / totalSales) * 100
    else:
        companyIncomePercentage = 0

    graphSalesInfo = (
        db.session.query(
            func.date(ItemAuction.endTime).label("date"),
            func.sum(Income.companyIncome).label("companyIncome")
        )
        .join(ItemAuction, ItemAuction.itemID == Income.itemID)
        .filter(ItemAuction.endTime >= weekAgo)
        .group_by(func.date(ItemAuction.endTime))
        .order_by(func.date(ItemAuction.endTime))
        .all()
    )

    graphData = []

    for row in graphSalesInfo:
        graphData.append({'date': str(row.date), 'income': float(row.companyIncome)})

    # # fetch most recent fees configuration
    # currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()

    # # retrieve form data of updated fees
    # form=FeesForm()
    # if form.validate_on_submit():
    #     new = models.Fees(
    #         userID=session['userID'],
    #         timeConfigured=datetime.utcnow(),
    #         regularItemFee=form.regularItemFee.data,
    #         authenticatedItemFee=form.authenticatedItemFee.data
    #         )
    #     db.session.add(new)
    #     db.session.commit()
    #     currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()
    #     flash("Fees were successfully updated!", "success")

    # # retrieve sales data from the past week
    # weekAgo = datetime.utcnow() - timedelta(days=7)
    # salesInfo = (
    #     db.session.query(
    #         func.sum(Income.initialAmount).label("totalSales"),
    #         func.sum(Income.companyIncome).label("totalIncome")
    #     )
    #     .join(ItemAuction)
    #     .filter(ItemAuction.endTime >= weekAgo)
    #     .filter(Income.companyIncome > 0)
    #     .first()
    # )
    # if salesInfo.totalSales:
    #     totalSales = salesInfo.totalSales
    # else:
    #     totalSales = 0
    # if salesInfo.totalIncome:
    #     totalIncome = salesInfo.totalIncome
    # else:
    #     totalIncome = 0
    # if totalSales > 0:
    #     companyIncomePercentage = (totalIncome / totalSales) * 100
    # else:
    #     companyIncomePercentage = 0

    return render_template('manager.html', title='Manager', 
                           items_to_authenticate=items_to_authenticate, 
                           experts_with_expertise=experts_with_expertise, 
                           users=users,
                           priorityRequests=priority_requests,
                           available_experts=available_experts_data,
                           upcoming_experts=upcoming_experts_data,
                           currentFees = currentFees,
                           form = form,
                           totalSales = totalSales,
                           totalIncome = totalIncome,
                           companyIncomePercentage = companyIncomePercentage,
                           graphData=graphData)


@main.route('/change_priority/<int:userID>', methods=['POST'])
def change_priority(userID):
    # ensure user is a manager
    if 'priorityID' not in session or session['priorityID'] != 3:
        flash("Access denied. Only managers can change priorities.")
        return redirect(url_for('main.manager'))

    user = User.query.get(userID)
    if not user:
        flash("User not found.", "error")
        return redirect(url_for('main.manager'))

    # get the new priority from the form
    new_priority = request.form.get('priority')
    if new_priority not in ['1', '2', '3']:
        flash("Invalid priority level.", "error")
        return redirect(url_for('main.manager'))

    user.priorityID = int(new_priority)
    db.session.commit()

    flash(f"Priority updated for {user.uName}.", "success")
    return redirect(url_for('main.manager'))


@main.route('/approve_priority/<int:request_id>', methods=['POST'])
def approve_priority(request_id):
    if 'priorityID' not in session or session['priorityID'] != 3:
        flash("Access denied. Only managers can approve requests.", "danger")
        return redirect(url_for('main.manager'))

    request_entry = PriorityRequest.query.get(request_id)
    if not request_entry:
        flash("Request not found.", "danger")
        return redirect(url_for('main.manager'))

    # updates the user priority
    user = User.query.get(request_entry.userID)
    if user:
        user.priorityID = request_entry.requestedPriority
        db.session.delete(request_entry)
        db.session.commit()
        flash(f"User {user.uName} has been upgraded to their requested role.", "success")

    return redirect(url_for('main.manager'))

@main.route('/assign_expert/<int:itemID>', methods=['POST'])
def assign_expert(itemID):
    if 'priorityID' not in session or session['priorityID'] != 3:
        flash("Access denied. Only managers can assign item authentications to experts.", "error")
        return redirect(url_for('main.manager'))

    expertID = request.form.get('expertID')

    # check if the item exists
    item = ItemAuction.query.filter_by(itemID=itemID).first()
    if not item:
        flash("Item not found.", "error")
        return redirect(url_for('main.manager'))

    # check if an expert is already assigned to the item
    existingAssignment = models.ExpertAllocation.query.filter_by(itemID=itemID).first()
    if existingAssignment:
        flash("An expert is already assigned to to authenticate this item.", "warning")
        return redirect(url_for('main.manager'))

    # assign item to expert
    new_allocation = ExpertAllocation(itemID=itemID, userID=expertID)
    db.session.add(new_allocation)
    item.authenticity = "Pending Review"
    db.session.commit()

    flash(f"Expert assigned successfully!", "success")

    #send notification to expert 
    storeNotification('expertAllocated', item.itemName, expertID)
    return redirect(url_for('main.manager'))

@main.route('/expert', methods=['GET', 'POST'])
def expert():
    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("You are not logged in!")
        return redirect('/account')

    # Ensure user is an expert
    if 'priorityID' not in session or session['priorityID'] != 2:
        flash("Access denied. Login as an expert to view this page.")
        return redirect(url_for('main.index'))

    userID=session['userID']
    currentTime = datetime.utcnow()
    
    expertise = db.session.query(Expertise).filter(
    models.Expertise.userID == userID
    ).first()
        
    expertItems = db.session.query(ItemAuction).join(
    ExpertAllocation, ExpertAllocation.itemID == ItemAuction.itemID).filter(
    ExpertAllocation.userID == userID, ItemAuction.endTime > currentTime, 
    ItemAuction.authenticity == "Pending Review").all()

    # code to display availability of expert
    updated = False
    if models.ExpertAvailability.query.filter_by(expertID=session['userID']).first():
        updated = True
        user = models.ExpertAvailability.query.filter_by(expertID=session['userID']).first()
    else:
        user = None
        updated = False

    return render_template('expert.html', title='Expert', expertItems = expertItems, updated=updated, user=user, expertise=expertise)

@main.route('/addExpertise', methods=['GET', 'POST'])
def addExpertise():
    #make sure users logged in
    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("You are not logged in!")
        return redirect('/account')

    # Ensure user is an expert
    if 'priorityID' not in session or session['priorityID'] != 2:
        flash("Access denied. Login as an expert to view this page.")
        return redirect(url_for('main.index'))
    
    userID=session['userID']
    form=ExpertiseForm()

    userExpertise = db.session.query(Expertise).filter(
    models.Expertise.userID == userID
    ).first()
    
    if form.validate_on_submit():
        #create expertise if expert is new
        if userExpertise is None:
            newExpertise = models.Expertise(
                expertiseTopic=form.itemExpertise.data,
                userID =userID)
            db.session.add(newExpertise)
            db.session.commit()
            flash("Expertise added!", 'success')
            return redirect(url_for('main.expert'))
        #update expertise if ones already in table
        else:
            userExpertise.expertiseTopic=form.itemExpertise.data
            db.session.commit()
            flash("Expertise changed", 'success')
            return redirect(url_for('main.expert'))

    return render_template('addExpertise.html', title='Add Expertise', form=form)
    


@main.route('/authenticate/<itemID>', methods=['GET', 'POST'])
def authenticate(itemID):
    userID=session['userID']

    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("You are not logged in!")
        return redirect('/account')

    # Ensure user is an expert
    if 'priorityID' not in session or session['priorityID'] != 2:
        flash("Access denied. Login as an expert to view this page.")
        return redirect(url_for('main.index'))

        
    #get the item selected
    item = models.ItemAuction.query.filter(
    models.ItemAuction.itemID == itemID
    ).first()
    form=AuthenticateForm()

    
    if form.validate_on_submit():
        action=form.action.data
        if action == "Accept":
            item.authenticity = "accepted"
        elif action == "Reject":
            item.authenticity = "rejected"
        elif action == "Second Opinion":
            item.authenticationRequested == True,
            item.authenticity == "notRequested"
            allocation = models.ExpertAllocation.query.filter(ExpertAllocation.itemID==itemID, ExpertAllocation.userID==userID ).first()
            db.session.delete(allocation)
            flash(f"Item has been taken off your tasks, and an admin will reassign", 'success')
        db.session.commit()
        flash(f"Action recorded", 'success')
        return redirect(url_for('main.expert'))

    return render_template('authenticate.html', title='Authenticate Item', item=item, form=form)

@main.route('/dialogue/<itemID>/<userID>', methods=['GET', 'POST'])
def dialogue(itemID,userID):

    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("You are not logged in!")
        return redirect('/account')

    #get the item the conversation is about
    item = models.ItemAuction.query.filter(
        models.ItemAuction.itemID == itemID
        ).first()

    #getting the current user and user being messaged
    currentUserID = session['userID']
    currentUser=models.User.query.filter(User.userID == currentUserID).first()
    otherUser = models.User.query.filter(User.userID == userID).first()
    currentTime = datetime.utcnow()
    form = MessageForm()


    #find if a conversation already exists
    conversation1 = models.Dialogue.query.filter(models.Dialogue.userID1 == currentUser.userID, models.Dialogue.userID2 == otherUser.userID, models.Dialogue.itemID==itemID).first()
    conversation2 = models.Dialogue.query.filter(models.Dialogue.userID2 == currentUser.userID, models.Dialogue.userID1 == otherUser.userID, models.Dialogue.itemID==itemID).first()
    
    #create a new dialogue if one dosent already exist between the pair
    if conversation1 is None and conversation2 is None:
        newDialogue = models.Dialogue(
            userID1=currentUser.userID,
            userID2=otherUser.userID,
            itemID=itemID)
        db.session.add(newDialogue)
        db.session.commit()
        flash('Dialogue created successfully!', 'success')

    #find the dialogueID of the pair
    conversation1 = models.Dialogue.query.filter(models.Dialogue.userID1 == currentUser.userID,
     models.Dialogue.userID2 == otherUser.userID, models.Dialogue.itemID==itemID).first()
    conversation2 = models.Dialogue.query.filter(models.Dialogue.userID2 == currentUser.userID,
     models.Dialogue.userID1 == otherUser.userID, models.Dialogue.itemID==itemID).first()

    if conversation1 is not None:
        dialogueID = conversation1.dialogueID
    else:
        dialogueID = conversation2.dialogueID
    
    #find the messages between the pair
    messages = models.Message.query.filter(
        models.Message.dialogueID == dialogueID).all()
    
    images = models.DialogueImages.query.filter(
        models.DialogueImages.dialogueID == dialogueID).all()
    

    #add new messgage
    if form.validate_on_submit():
        newMessage = models.Message(
            message=form.message.data,
            dialogueID=dialogueID,
            senderID= currentUser.userID,
            timeSent= currentTime )
        db.session.add(newMessage)

        if form.image.data:
            newImage = models.DialogueImages(
                image = form.image.data,
                dialogueID = dialogueID
            )
            db.session.add(newImage)
        
        db.session.commit()
        flash("Message sent", 'success')
        storeNotification('dialogue', item.itemName, otherUser.userID)

        #TODO: notify user message has been sent

        return redirect(url_for('main.dialogue', itemID=item.itemID, userID=otherUser.userID))

    return render_template('dialogue.html', title='Dialogue', item=item, currentUser=currentUser,
     otherUser=otherUser, messages=messages, form=form, images=images)

@main.route('/search', methods=['GET'])
def search():
    query = request.args.get('q', '') # gets the search query from the request
    print("Saerch query: " + query)
    if query:
        results = ItemAuction.query.filter(ItemAuction.itemName.ilike(f"%{query}%")).all()
        print("Number of results found: " + str(len(results)))
    else:
        results = []

    return render_template("partials/searchResults.html", results=results)


# Flask-Mail code adapted from Flask-Mail documentation available at: https://flask-mail.readthedocs.io/en/latest/ 
@main.route('/processEndedAuctions', methods=['GET'])
def processEndedAuctions():
    # Get auctions that have not been processed yet
    endedAuctions = models.ItemAuction.query.filter(
        models.ItemAuction.endTime <= datetime.utcnow(),
        models.ItemAuction.processed == False
    ).all()

    results = []

    for auction in endedAuctions:
        highestBid = models.Bids.query.filter_by(auctionID=auction.itemID).order_by(models.Bids.price.desc()).first()

        if highestBid:
            winner = models.User.query.filter_by(userID=highestBid.userID).first()
            seller = models.User.query.filter_by(userID=auction.userID).first()
 
            if winner.userID != seller.userID:
 
                currentFees = Fees.query.order_by(Fees.timeConfigured.desc()).first()
 
                if auction.authenticity == "accepted":
                    fee = currentFees.authenticatedItemFee / 100
                else:
                    fee = currentFees.regularItemFee / 100
 
                initial = highestBid.price
                companyInc = initial * fee
 
                newIncome = models.Income(
                    itemID = auction.itemID,
                    feeID = currentFees.feeID,
                    initialAmount = initial,
                    companyIncome = companyInc,
                    customerIncome = initial - companyInc
                )
                db.session.add(newIncome)
                db.session.commit()
                flash("Auction ended - income calculated", 'success')

            # TODO : Encapsulate in tasks.py
            # sendWinningConfirmationEmail(winner, auction)
            # storeWinningBid()

            # Store winning bid
            newWinningBid = models.WinningBid(
                winningUserID = winner.userID,
                bidID = highestBid.bidID
            )
            db.session.add(newWinningBid)
            db.session.commit()
            #send notification to user 
            winningItem = models.ItemAuction.query.filter_by(itemID=highestBid.auctionID).first()
            storeNotification('won', winningItem.itemName, winner.userID)
            # Create message to send to winning user
            message = MailMessage (
                subject="Congratulations! You've won this auction!",
                recipients=[winner.email]
            )
            message.body = f"""
            Dear {winner.uName},

            Congratulations! You've won the auction for the {auction.itemName}.

            Item Details:
            - Name: {auction.itemName}
            - Description: {auction.itemDescription}
            - Final price: £{highestBid.price}

            Kind regards,
            ESlay Team
            """

            mail.send(message)
            results.append({"auctionID": auction.itemID, "winner": winner.uName})

        auction.processed = True

    db.session.commit()

    return jsonify(results)

# code inspired by this resource https://testdriven.io/blog/flask-stripe-tutorial/
@main.route('/card/<itemID>')
def card(itemID):
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    if not item:
        flash("No item selected", "error")
        return redirect(url_for('main.auctions'))
    return render_template('card.html',
                           title='Card Payment',
                           item=item)

@main.route("/config")
def get_publishable_key():
    stripe_config = {"publicKey": 'pk_test_51Qx8iQLpuAfDAL2uOrkvtK3eQT5JOm21UuqCPd1lNkvkIA9gMqkpJT61tdRdKYzQrORimstlt11s9vzoSttRllL600uRc1R7Kv'}
    return jsonify(stripe_config)

@main.route("/create-checkout-session/<itemID>")
def create_checkout_session(itemID):
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    # to automatically get the domain url, gets the codespace name and then creates the link
    # to help with retrieving the codespace name, used chatgpt with the prompt: "how can you retrieve the codespace link name automatically in github for a flask app"
    print(os.getenv('CODESPACE_NAME'))
    domain_url = "https://" + os.getenv('CODESPACE_NAME') + "-5000.app.github.dev/"
    # stripe.api_key = '' # removed for testing

    try:
        checkout_session = stripe.checkout.Session.create(
            success_url=domain_url + "success/" + itemID + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=domain_url + "cancelled/" + itemID,
            payment_method_types=["card"],
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": "gbp",
                        "product_data": {
                            "name": item.itemName,
                            "description": item.itemDescription
                        },
                        "unit_amount": int(item.currentPrice * 100),
                    },
                    "quantity": 1,
                }
            ]
        )
        return jsonify({"sessionId": checkout_session["id"]})
    except Exception as e:
        return jsonify(error=str(e)), 403

@main.route('/cancelled/<itemID>')
def cancelled(itemID):
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    return render_template('cancelled.html', title='Cancelled', item=item)

@main.route('/success/<itemID>')
def success(itemID):
    # check for correct session id?
    # set status to paid
    item = models.ItemAuction.query.filter_by(itemID=itemID).first()
    item.paid = True
    db.session.commit()
    return render_template('success.html', title='Success', item=item)

@main.route('/expertAvailability', methods=['GET', 'POST'])
def displayExpertAvailability():
    form = AvailabilityForm()
    currentDate = datetime.today()  

    # inspired by code from this resource https://stackoverflow.com/questions/18200530/get-the-last-sunday-and-saturdays-date-in-python  
    mondayDate = currentDate - timedelta(days=((currentDate.weekday() - 6) % 7))
    
    first = models.ExpertAvailability.query.first()
    added = ""
    updated = False

    # checks if database currently has incorrect week data, if so resets all data for new week
    all_records = models.ExpertAvailability.query.all()
    if first:
        if first.weekStart != mondayDate.date():
            records = models.ExpertAvailability.query.filter_by(weekStart=mondayDate.date()).all()
            for i in all_records:
                if i not in records:
                    db.session.delete(i)
                    db.session.commit()
                # TODO add notifications here when they work!
                
    availability =  models.ExpertAvailability.query.filter_by(expertID=session['userID']).first()
    if availability:
        added = "You have already submitted availability for this week!"
        updated = True
        user = models.ExpertAvailability.query.filter_by(expertID=session['userID']).first()
    else:
        added = "You still need to upload this weeks availability!"
        updated = False
        # user = None
        availability = models.ExpertAvailability(expertID=session['userID'], weekStart=mondayDate.date())

    if form.validate_on_submit():
        print("form errors", form.errors)
               
        availability.weekStart=mondayDate.date()
        availability.holidayMode=form.holidayMode.data
        availability.availableMonday=form.availableMonday.data
        availability.availableTuesday=form.availableTuesday.data
        availability.availableWednesday=form.availableWednesday.data
        availability.availableThursday=form.availableThursday.data
        availability.availableFriday=form.availableFriday.data
        availability.availableSaturday=form.availableSaturday.data
        availability.availableSunday=form.availableSunday.data

        counter = 0
        for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
            startTimeField = f'availabilityStartTime{day}'
            endTimeField = f'availabilityEndTime{day}'
            if getattr(form, f'available{day}').data == True:
                setattr(availability, f'availabilityStartTime{day}', None)
                setattr(availability, f'availabilityEndTime{day}', None)
            else:
                setattr(availability, f'availabilityStartTime{day}', getattr(form, f'availabilityStartTime{day}').data)
                setattr(availability, f'availabilityEndTime{day}', getattr(form, f'availabilityEndTime{day}').data)
            if getattr(form, f'availabilityStartTime{day}').data:
                print("data exists")
            else:
                counter+=1
        if counter == 7:
            availability.holidayMode = True
            for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
                setattr(availability, f'availabilityStartTime{day}', None)
                setattr(availability, f'availabilityEndTime{day}', None)
        db.session.add(availability)
        db.session.commit()
        flash("Availability was successfully updated!")

    return render_template('expertAvailability.html',
                            form=form,
                            title='Availability',
                            mondayDate=mondayDate.date(),
                            added=added,
                            updated=updated,
                            user=availability)


@main.route("/storeNotification", methods=['GET'])
# storeNotification('outbid', itemID, firstBid.userID)
def storeNotification(type, itemID, userToNotify):
    if type == 'outbid':
        notificationMessage = f"You have been outbid on item {itemID}"
    elif type == 'won':
        notificationMessage = f"You have won item {itemID}"
    elif type == "expertAllocated":
        notificationMessage = f"You have been allocated a new item to authenticate: {itemID}"
    elif type == "dialogue":
        notificationMessage = f"You have a new chat about {itemID}"
        
    notification = Notifications(
        userToNotifyID = userToNotify,
        itemNotification = itemID,
        message = notificationMessage 
        )
    db.session.add(notification)
    db.session.commit()
    #testing
    return(f"Successfully stored notification for type: {type}, item: {itemID}, to user: {userToNotify}")

@main.route("/updateinfo/<userID>", methods=['GET', 'POST'])
def updateinfo(userID):
    form=UpdateForm()
    user=models.User.query.filter_by(userID=userID).first()
    if user:
        if session['userID'] != user.userID:
            flash("You are not authorised to access this page!")
            return redirect('/home')
    else:
        flash("You are not authorised to access this page!")
        return redirect('/home')

    if form.validate_on_submit():
        if models.User.query.filter_by(uName=form.uName.data).first() and user.uName!=form.uName.data:
            flash('This username is already taken. Please choose another one.', 'error')
        elif models.User.query.filter_by(email=form.email.data).first() and user.email!=form.email.data:
            flash('A user with this email already exists.', 'error')
        elif user.uName==form.uName.data and user.email==form.email.data:
            flash('No changes were made!')
        else:
            user.uName = form.uName.data
            user.email = form.email.data
            db.session.commit()
            session['uName'] = user.uName
            session['email'] =  user.email
            flash("Information was successfully updated!")
            return redirect('/account')

    form.uName.data = user.uName
    form.email.data = user.email
    return render_template('updateinfo.html', title='Update Information', form=form, user=user, userID=userID)

@main.route("/confirmpassword/<userID>", methods=['GET', 'POST'])
def confirmpassword(userID):
    form=ChangePasswordForm()
    user=models.User.query.filter_by(userID=userID).first()
    if user:
        if session['userID'] != user.userID:
            flash("You are not authorised to access this page!")
            return redirect('/home')
    else:
        flash("You are not authorised to access this page!")
        return redirect('/home')

    if form.validate_on_submit():
       # check password is correct
        if check_password_hash(user.password, form.confirmPassword.data):
            if form.newPassword.data == form.checkNewPassword.data:
                hashed_password = generate_password_hash(form.newPassword.data)
                user.password = hashed_password
                db.session.commit()
                flash("New password was set!")
                return redirect('/account')
            else:
                flash("New password does not match.", 'error')
        else:
            flash("Old password was entered incorrectly.", 'error')
    
    return render_template('confirmpassword.html', title='Confirm Password', form=form, user=user)

@main.route("/watchedItems", methods=['GET', 'POST'])
def watchedItems():
    user_id = session.get('userID')
    if not user_id:
        flash("You must be logged in to see your watched items.", "error")
        return redirect(url_for('main.account'))

    myItems = []
    if 'userID' in session:
        userID=session['userID']
        currentTime = datetime.utcnow()

        #find all watched items
        myItems = db.session.query(ItemAuction).join(WatchedItems).filter(WatchedItems.userID == userID).all()
        timesList = {}
        d = datetime.now()
        utctime = utc.localize(d)
        time = bst.localize(d)
        if utctime != time:
            for i in myItems:
                timesList[i.itemID] = i.endTime + timedelta(hours=1)
    else:
        flash("User not logged in")
        return redirect(url_for('main.account'))
    return render_template('watchedItems.html', title='Watched Auctions', myItems=myItems, timesList=timesList)

@main.route('/unwatch/<itemID>', methods=['GET', 'POST'])
def unwatch(itemID):
    userID=session['userID']
    if session.get('userID', False):
        print(session['userID'])
    else:
        flash("User not logged in")
        return redirect('/auctions')  


    watchedItem = models.WatchedItems.query.filter_by(userID=userID, itemID=itemID).first()
    db.session.delete(watchedItem)
    db.session.commit()
    flash("This auction has been unwatched", 'success')
    return redirect(url_for('main.watchedItems'))

@main.route('/getNotifications')
def getNotifications():
    #check if the user is logged in
    if 'userID' not in session:
        return jsonify([])
    userNotifications = models.Notifications.query.filter_by(userToNotifyID=session['userID'], sentToUser=False).all()
    notifications = [notification.message for notification in userNotifications]
    for notification in userNotifications:
        notification.sentToUser = True
    db.session.commit()
    return jsonify(notifications)

@main.route("/notificationsPage", methods=['GET', 'POST'])
def notificationsPage():
    if 'userID' not in session:
        return render_template('notifications.html', notifications=[])
    oldNotifications = models.Notifications.query.filter_by(userToNotifyID=session['userID'], readMessage=True).all()
    newNotifications = models.Notifications.query.filter_by(userToNotifyID=session['userID'], readMessage=False ).all()

    for notification in newNotifications:
        notification.readMessage = True
    db.session.commit()
    return render_template('notifications.html',
                            newNotifications=newNotifications,
                            oldNotifications=oldNotifications)

