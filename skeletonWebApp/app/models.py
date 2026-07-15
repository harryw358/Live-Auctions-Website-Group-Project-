from app import db
from datetime import datetime

class ItemAuction(db.Model):
    itemID = db.Column(db.Integer, nullable = False, primary_key=True, autoincrement=True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'))
    itemName = db.Column(db.String, nullable = False)
    itemType = db.Column(db.String, nullable = False)
    itemDescription =  db.Column(db.String, nullable = False)
    authenticity = db.Column(db.String, nullable = False)
    authenticationRequested = db.Column(db.Boolean, default=False, nullable=False)
    image = db.Column(db.String, nullable = False)
    startTime = db.Column(db.DateTime, nullable = False)
    endTime =  db.Column(db.DateTime, nullable = False)
    minPrice = db.Column(db.Float, nullable = False)
    currentPrice = db.Column(db.Float, nullable = False)
    bids = db.relationship('Bids', backref = 'itemAuction', lazy = 'dynamic')
    processed = db.Column(db.Boolean, default=False)
    paid = db.Column(db.Boolean, default=False)

    assignedExpertID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable = True)

class User(db.Model):
    userID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uName = db.Column(db.String, index=True, nullable = False, unique=True)
    password = db.Column(db.String, nullable = False)
    priorityID = db.Column(db.Integer, nullable = False)
    email = db.Column(db.String, unique=True)
    auctions = db.relationship('ItemAuction', backref = 'user', lazy = 'dynamic', foreign_keys=[ItemAuction.userID])
    bids = db.relationship('Bids', backref = 'user', lazy = 'dynamic')
    hasTwoFactorAuthEnabled = db.Column(db.Boolean, default=False)
    hasLoggedInBefore = db.Column(db.Boolean, default=False)

class Bids(db.Model):
    bidID = db.Column(db.Integer, nullable = False, primary_key = True, autoincrement = True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable = False)
    auctionID = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'), nullable = False)
    price = db.Column(db.Float, nullable = False)
    bidTime = db.Column(db.DateTime, nullable = False)

class ExpertAllocation(db.Model):
    allocationID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    itemID = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'), nullable=False)
    user = db.relationship('User', backref='expert_allocations')
    item = db.relationship('ItemAuction', backref='expert_allocations')
    allocationTime = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

class Dialogue(db.Model):
    dialogueID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    userID1 = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    userID2 = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    itemID = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'), nullable=False) 
    user1 = db.relationship('User', foreign_keys=[userID1], backref=db.backref('dialogueUser1', lazy='dynamic'), lazy='joined')
    user2 = db.relationship('User', foreign_keys=[userID2], backref=db.backref('dialogueUser2', lazy='dynamic'), lazy='joined')
    item = db.relationship('ItemAuction', backref=db.backref('dialogues', lazy='dynamic'))

class DialogueImages(db.Model):
    imageID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    image = db.Column(db.String, nullable=False)
    dialogueID = db.Column(db.Integer, db.ForeignKey('dialogue.dialogueID'), nullable=False)
    dialogue = db.relationship('Dialogue', backref=db.backref('images', lazy='dynamic'))

class Message(db.Model):
    messageID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    dialogueID = db.Column(db.Integer, db.ForeignKey('dialogue.dialogueID'), nullable=False)
    senderID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    message = db.Column(db.String, nullable=False)
    timeSent = db.Column(db.DateTime, nullable=False)
    dialogue = db.relationship('Dialogue', backref=db.backref('messages', lazy='dynamic'))
    sender = db.relationship('User', backref=db.backref('sent_messages', lazy='dynamic'))

class ExpertAvailability(db.Model): 
    availabilityID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    expertID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    availabilityStartTimeMonday = db.Column(db.Time)
    availabilityEndTimeMonday = db.Column(db.Time) 
    availabilityStartTimeTuesday = db.Column(db.Time)
    availabilityEndTimeTuesday = db.Column(db.Time)
    availabilityStartTimeWednesday = db.Column(db.Time)
    availabilityEndTimeWednesday = db.Column(db.Time) 
    availabilityStartTimeThursday = db.Column(db.Time)
    availabilityEndTimeThursday = db.Column(db.Time)
    availabilityStartTimeFriday = db.Column(db.Time)
    availabilityEndTimeFriday = db.Column(db.Time) 
    availabilityStartTimeSaturday = db.Column(db.Time)
    availabilityEndTimeSaturday = db.Column(db.Time)
    availabilityStartTimeSunday = db.Column(db.Time)
    availabilityEndTimeSunday = db.Column(db.Time)
    availableMonday = db.Column(db.Boolean, default=True)
    availableTuesday = db.Column(db.Boolean, default=True)
    availableWednesday = db.Column(db.Boolean, default=True)
    availableThursday = db.Column(db.Boolean, default=True)
    availableFriday = db.Column(db.Boolean, default=True)
    availableSaturday = db.Column(db.Boolean, default=True)
    availableSunday = db.Column(db.Boolean, default=True)
    weekStart = db.Column(db.Date, nullable=False ,default=datetime.now().date())
    holidayMode = db.Column(db.Boolean, default=False)
    user = db.relationship('User', backref = db.backref('expert_availabilities', lazy = 'dynamic'))

class WinningBid(db.Model):
    winningBidID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    winningUserID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    winningUser = db.relationship('User', backref = db.backref('winning_bids', lazy='dynamic'))
    bidID = db.Column(db.Integer, db.ForeignKey('bids.bidID'), nullable=False)
    bid = db.relationship('Bids', backref = db.backref('winning_bid', lazy='dynamic'))


class Notifications(db.Model):
    notificationID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    userToNotifyID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    itemNotification = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'), nullable=False)
    message = db.Column(db.String, nullable=False)
    sentToUser = db.Column(db.Boolean, default=False)
    readMessage = db.Column(db.Boolean, default=False)

class Expertise(db.Model):
    expertiseID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    expertiseTopic = db.Column(db.String, nullable=False)
    user = db.relationship('User', foreign_keys=[userID], backref=db.backref('expertise', lazy='dynamic'), lazy='joined')


class PriorityRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    requestedPriority = db.Column(db.Integer, nullable=False) 
    user = db.relationship('User', backref='priority_requests', lazy=True)

class WatchedItems(db.Model):
    watchID = db.Column(db.Integer, nullable=False, primary_key=True, autoincrement=True)
    userID = db.Column(db.Integer, db.ForeignKey('user.userID'), nullable=False)
    itemID = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'), nullable=False)
    user = db.relationship('User', backref='watched_items')
    item = db.relationship('ItemAuction', backref='watched_items')

class Fees(db.Model):
    feeID = db.Column(db.Integer, nullable=False, primary_key=True)
    userID = db.Column(db.Integer, nullable=True)
    timeConfigured = db.Column(db.DateTime, nullable=False)
    regularItemFee = db.Column(db.Float, nullable=False)
    authenticatedItemFee = db.Column(db.Float, nullable=False)

class Income(db.Model):
    incomeID = db.Column(db.Integer, nullable=False, primary_key=True)
    itemID = db.Column(db.Integer, db.ForeignKey('item_auction.itemID'))
    feeID = db.Column(db.Integer, db.ForeignKey('fees.feeID'))
    initialAmount = db.Column(db.Float, nullable=False)
    customerIncome = db.Column(db.Float, nullable=False)
    companyIncome = db.Column(db.Float, nullable=False)
    items = db.relationship('ItemAuction', backref = 'income')
    fees = db.relationship('Fees', backref = 'income')
