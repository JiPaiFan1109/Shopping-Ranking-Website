from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, FileAllowed
from wtforms import StringField, PasswordField, FileField, BooleanField, SubmitField, TextAreaField, FloatField
from wtforms.validators import DataRequired, Length, Regexp, EqualTo, NumberRange
from wtforms import ValidationError

from ..models import User

# LoginForm For Both Customer and Merchant
class LoginForm(FlaskForm):
    username = StringField(label='UserName', render_kw={'placeholder': 'Username'}, validators=[DataRequired(message='Name please.')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'}, validators=[DataRequired(message='Password please.')])
    loginSubmit = SubmitField(label='Submit')

    def validate_username(self, field): # Method to query in the database to validate the username input
        if not User.query.filter_by(username=field.data).first():
            raise ValidationError('This Username Is Not Exist.')

# RegistrationForm For Both Customer and Merchant
class RegistrationForm(FlaskForm):
    username = StringField(label='Username', render_kw={'placeholder': 'Username'},
                           validators=[DataRequired(message='The Username Can Not be Empty.'),
                                       Length(min=3, max=15, message='The Username Length Should be From 3 To 15.'),
                                       Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0, message='Username Must Have Only Letters, Dots or Underscores.')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'},
                             validators=[DataRequired(message='Please Enter Your Password please.'),
                                         Length(min=6, max=15, message='The Password Length Should be From 6 To 15.'),
                                         EqualTo('password2', message='Password Must Match.')])
    password2 = PasswordField(label='Confirm Password', render_kw={'placeholder': 'Confirm password'},
                              validators=[DataRequired(message='Please Enter the Password Again.')])
    registrationSubmit = SubmitField(label='Register')


    def validate_username(self, field): # Method to query in the database to validate the username input
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username Already in Use.')

# ProductForm For Merchant Uploading the Product and Relevant Information
class ProductForm(FlaskForm):
    productPhoto = FileField(label='Product Photo', render_kw={'placeholder': 'Product Photo'},
                             validators=[FileRequired(message='Upload the Product Photo please.'),
                                         FileAllowed(['jpg', 'jpeg', 'png', 'gif'], message='The Photo Suffix Should be One of JPG, JPEG, PNG and GIF.')])
    productName = StringField(label='ProductName', render_kw={'placeholder': 'Product Name'}, validators=[DataRequired(message='Enter the ProductName please.'), Length(min=1, max=64)])
    price = FloatField(label='ProductPrice', render_kw={'placeholder': 'Product Price'}, validators=[DataRequired(message='Enter the ProductPrice please.'), NumberRange(min=0, max=None, message='Please Enter a Positive Number.')])
    description = TextAreaField(label='Description', render_kw={'placeholder': 'Product Description'}, validators=[DataRequired(message='Enter the Description to This Product please.')])
    submit = SubmitField('Submit')

# CommentForm For Customer Posting the Comment
class CommentForm(FlaskForm):
	body = StringField('', render_kw={'placeholder': 'Enter your comment......'}, validators=[DataRequired()])
	submit = SubmitField('Submit')