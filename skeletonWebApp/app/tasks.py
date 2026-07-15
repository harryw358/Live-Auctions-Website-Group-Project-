from flask import render_template, flash, jsonify, request, url_for, redirect, session
# from app import app, db, admin, models 
from app import db, admin, models, mail
from .forms import UploadForm, LoginForm, SignupForm, BidForm, AuthenticateForm, MessageForm
from werkzeug.security import generate_password_hash, check_password_hash
from flask_admin.contrib.sqla import ModelView
from .models import User, ItemAuction, Bids, ExpertAllocation, Dialogue, Message, db
import datetime
from flask_mail import Message as MailMessage

def determineWinner(auction_id): 
    auction = ItemAuction.query.get(auction_id)

    # Check the auction exists
    if not auction:
        return None

    # Check the auction hasn't ended yet
    if datetime.utcnow() < auction.endTime:
        return None
    
    _winningBid = Bids.query.filter_by(auctionID = auction_id).order_by(Bids.price.desc()).first()
    _winningUser = Bids.query.winningBid.userID
    #store it
    newWinningBid = models.WinningBid(
       winningUserID = _winningUser.userID,
       winningUser= _winningUser
       )

    storeWinner(newWinningBid)


def storeWinner(new):
    print('adding to the database')
    db.session.add(new)
    db.session.commit()
    

def processAuctionEnd(auction_id):
    if not determineWinner(auction_id):
        return 
    else: 
        print('saving winner and auction')
        winner = User.query.get(determineWinner(auction_id))
        auction = ItemAuction.query.get(auction_id)


def endAuction(auction_id):
    print('Ended auction')
    return processAuctionEnd(auction_id)

def sendWinningConfirmationEmail(winner, auction, highestBid):
    message = MailMessage(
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