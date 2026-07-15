from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, HiddenField, SubmitField, BooleanField, TimeField
from wtforms.validators import Length, EqualTo, Email, DataRequired, NumberRange, Optional
from datetime import datetime

class SignupForm(FlaskForm):
    uName = StringField('uName', validators=[DataRequired(),Length(max=100)])
    email = StringField('email', validators=[DataRequired(), Email(message="Please enter a valid email address.")])
    desiredPriority = SelectField('Desired Level', choices=[
        ('', 'Choose Priority'),
        ('1', 'Customer'),  
        ('2', 'Expert'),    
        ('3', 'Manager')      
    ], validators=[DataRequired(message="Please select a desired role.")])
    password = PasswordField('password', validators=[DataRequired(),Length(min=6, max=100)])
    checkPassword = PasswordField('checkPassword', validators=[DataRequired(), EqualTo('password', message='Passwords must match.')])

class LoginForm(FlaskForm):
    email = StringField('email', validators=[DataRequired(),Length(max=100), Email()])
    password = PasswordField('password', validators=[DataRequired(),Length(max=100)])
from wtforms import DateField, StringField, IntegerField, PasswordField, DateTimeField, FloatField
from wtforms.validators import DataRequired, Email
from datetime import datetime

class UploadForm(FlaskForm):
    itemName = StringField('Item Name', validators=[DataRequired()])
    itemType = SelectField('Item Type', choices =[
        ('Collectables'),
        ('Electronics'),  
        ('Fashion'),
        ('Jewellery'),
        ('Toys'),
        ('Literature'),
        ('Health & Beauty')
    ], validators=[DataRequired()])
    itemDescription = StringField('Item Description', validators=[DataRequired()])
    image = StringField('Image', validators=[DataRequired(), Length(max=1000)])
    endTime = StringField('End date/time', validators=[DataRequired()])
    minPrice = FloatField('Minimum Price', validators=[DataRequired(), NumberRange(min=0.5, max=10000)])
    authenticate = BooleanField('Request Authentication')

class BidForm(FlaskForm):
    price = FloatField('Bid Price', validators=[DataRequired(), NumberRange(min=0.5, max=10000)])

class AuthenticateForm(FlaskForm):
    action = SelectField('Action', choices=[
        ('Choose action'),
        ('Accept'),  
        ('Reject'),
        ('Second Opinion')      
    ], validators=[DataRequired(message="Please select an action.")])

class MessageForm(FlaskForm):
    message = StringField('Message', validators=[DataRequired()])
    image = StringField('Image')

class AvailabilityForm(FlaskForm):
    availabilityStartTimeMonday = TimeField('Start Time Monday')
    availabilityEndTimeMonday = TimeField('End Time Monday')
    availabilityStartTimeTuesday = TimeField('Start Time Tuesday')
    availabilityEndTimeTuesday = TimeField('End Time Tuesday')
    availabilityStartTimeWednesday = TimeField('Start Time Wednesday')
    availabilityEndTimeWednesday = TimeField('End Time Wednesday')
    availabilityStartTimeThursday = TimeField('Start Time Thursday')
    availabilityEndTimeThursday = TimeField('End Time Thursday')
    availabilityStartTimeFriday = TimeField('Start Time Friday')
    availabilityEndTimeFriday = TimeField('End Time Friday')
    availabilityStartTimeSaturday = TimeField('Start Time Saturday')
    availabilityEndTimeSaturday= TimeField('End Time Saturday')
    availabilityStartTimeSunday = TimeField('Start Time Sunday')
    availabilityEndTimeSunday = TimeField('End Time Sunday')
    availableMonday = BooleanField('Available Monday')
    availableTuesday = BooleanField('Available Tuesday')
    availableWednesday = BooleanField('Available Wednesday')
    availableThursday = BooleanField('Available Thursday')
    availableFriday = BooleanField('Available Friday')
    availableSaturday= BooleanField('Available Saturday')
    availableSunday = BooleanField('Available Sunday')
    holidayMode = BooleanField('Holiday Mode')

    image = StringField('Image')
    
class ExpertiseForm(FlaskForm):
    itemExpertise = SelectField('Item Expertise', choices =[
        ('Collectables'),
        ('Electronics'),  
        ('Fashion'),
        ('Jewellery'),
        ('Toys'),
        ('Literature'),
        ('Health & Beauty')
    ], validators=[DataRequired()])
    

class UpdateForm(FlaskForm):
    uName = StringField('uName', validators=[Length(max=100)])
    email = StringField('email', validators=[Email(message="Please enter a valid email address.")])

class ChangePasswordForm(FlaskForm):
    confirmPassword = PasswordField('password', validators=[DataRequired(),Length(min=6, max=100)])
    newPassword = PasswordField('password', validators=[DataRequired(),Length(min=6, max=100)])
    checkNewPassword = PasswordField('password', validators=[DataRequired(),Length(min=6, max=100)])

class EnableTwoFactorAuthForm(FlaskForm):
    submit = SubmitField("Enable 2FA")

class VerifyTwoFactorAuthForm(FlaskForm):
    oneTimePasscode = StringField("Enter the 6-digit code", validators=[DataRequired(), Length(min=1, max=6)])
    submit = SubmitField("Verify")

class FeesForm(FlaskForm):
    regularItemFee = FloatField('Regular item percentage fee', validators=[DataRequired(), NumberRange(min=0.0, max=100.0)])
    authenticatedItemFee = FloatField('Authenticated item percentage fee', validators=[DataRequired(), NumberRange(min=0.0, max=100.0)])