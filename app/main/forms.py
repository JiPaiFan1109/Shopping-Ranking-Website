from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, FileAllowed
from wtforms import StringField, PasswordField, FileField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Regexp, EqualTo
from wtforms import ValidationError

from ..models import User, Customer, Merchant

class LoginForm(FlaskForm):
    username = StringField(label='UserName', render_kw={'placeholder': 'Username'}, validators=[DataRequired(message='Name please')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'}, validators=[DataRequired(message='Password please')])
    loginSubmit = SubmitField(label='Submit')

    def validate_username(self, field):
        if not User.query.filter_by(username=field.data).first():
            raise ValidationError('This Username Is Not Exist.')

class LoginForm2(FlaskForm):
    username = StringField(label='UserName', render_kw={'placeholder': 'Username'}, validators=[DataRequired(message='Name please')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'}, validators=[DataRequired(message='Password please')])
    loginSubmit = SubmitField(label='Submit')

    def validate_username(self, field):
        if not User.query.filter_by(username=field.data).first():
            raise ValidationError('This Username Is Not Exist.')

class RegistrationForm(FlaskForm):
    username = StringField(label='Username', render_kw={'placeholder': 'Username'},
                           validators=[DataRequired(message='The Username Can Not be Empty.'),
                                       Length(min=3, max=15, message='The Username Length Should be From 3 To 15.'),
                                       Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0, message='Username Must Have Only Letters, Dots or Underscores.')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'},
                             validators=[DataRequired(message='Please Enter Your Password please'),
                                         Length(min=6, max=15, message='The Password Length Should be From 6 To 15.'),
                                         EqualTo('password2', message='Password Must Match.')])
    password2 = PasswordField(label='Confirm Password', render_kw={'placeholder': 'Confirm password'},
                              validators=[DataRequired(message='Please Enter the Password Again.')])
    registrationSubmit = SubmitField(label='Register')


    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already in use')

class RegistrationForm2(FlaskForm):
    username = StringField(label='Username', render_kw={'placeholder': 'Username'},
                           validators=[DataRequired(message='The Username Can Not be Empty.'),
                                       Length(min=3, max=15, message='The Username Length Should be From 3 To 15.'),
                                       Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0, message='Username Must Have Only Letters, Dots or Underscores.')])
    password = PasswordField(label='Password', render_kw={'placeholder': 'Password'},
                             validators=[DataRequired(message='Please Enter Your Password please'),
                                         Length(min=6, max=15, message='The Password Length Should be From 6 To 15.'),
                                         EqualTo('password2', message='Password Must Match.')])
    password2 = PasswordField(label='Confirm Password', render_kw={'placeholder': 'Confirm password'},
                              validators=[DataRequired(message='Please Enter the Password Again.')])
    registrationSubmit = SubmitField(label='Register')


    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already in use')

class ProductForm(FlaskForm):
    productPhoto = FileField(label='Product Photo',
                             validators=[FileRequired(message='Upload the Product Photo please'),
                                         FileAllowed(['jpg', 'jpeg', 'png', 'gif'], message='The Photo Suffix Should be One of JPG, JPEG, PNG and GIF.')])
    productName = StringField(label='ProductName', validators=[DataRequired(message='Enter the ProductName please'), Length(min=1, max=64)])
    description = TextAreaField(label='Description', validators=[DataRequired(message='Enter the Description to This Product please')])
    submit = SubmitField('Submit')


# class CustomerLoginForm(FlaskForm):
#     customerName = StringField('CustomerName', validators=[DataRequired(message='Enter Name please'), Length(1, 64)])
#     password = PasswordField('Password', validators=[DataRequired(message='Password please')])
#     submit = SubmitField('Customer Log in')
#
# class MerchantLoginForm(FlaskForm):
#     merchantName = StringField('MerchantName', validators=[DataRequired(message='Enter Name please'), Length(1, 64)])
#     password = PasswordField('Password', validators=[DataRequired(message='Password please')])
#     submit = SubmitField('Merchant Log in')
#
# class CustomerRegisterForm(FlaskForm):
#     customerName = StringField('CustomerName', validators=[
#         DataRequired(), Length(1,64),
#         Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
#                'The CustomerName must have only letters, numbers, dots or underscores.')
#     ])
#     password = PasswordField('Password', validators=[DataRequired(), EqualTo('password2', message='Passwords must match.')])
#     password2 = PasswordField('Confirm Password', validators=[DataRequired()])
#     submit = SubmitField('Customer Register')
#
#     def validate_customerName(self, field):
#         if Customer.query.filter_by(customerName=field.data).first():
#             raise ValidationError('CustomerName already in use.')
#
# class MerchantRegisterForm(FlaskForm):
#     merchantName = StringField('MerchantName', validators=[
#         DataRequired(), Length(1, 64),
#         Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
#                'The MerchantName must have only letters, numbers, dots or underscores.')
#     ])
#     password = PasswordField('Password', validators=[DataRequired(), EqualTo('password2', message='Passwords must match.')])
#     password2 = PasswordField('Confirm Password', validators=[DataRequired()])
#     submit = SubmitField('Merchant Register')
#
#     def validate_merchantName(self, field):
#         if Merchant.query.filter_by(merchantName=field.data).first():
#             raise ValidationError('MerchantName already in use')



