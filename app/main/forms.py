from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Regexp, EqualTo
from wtforms import ValidationError

from ..models import User, Customer, Merchant

class LoginForm(FlaskForm):
    username = StringField('UserName', render_kw={'placeholder': 'Username'}, validators=[DataRequired(message='Enter the Name please'), Length(1, 64)])
    password = PasswordField('Password', render_kw={'placeholder': 'Password'}, validators=[DataRequired(message='Password please')])
    submit = SubmitField('Submit')

class RegistrationForm(FlaskForm):
    username = StringField('Username', render_kw={'placeholder': 'Username'},
                           validators=[DataRequired(message='The Username can not be empty.'),
                                       Length(min=3, max=15, message='The username length should be from 3 to 15.'),
                                       Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0, message='Username must have only letters, dots or underscores.')])
    password = PasswordField('Password', render_kw={'placeholder': 'Password'},
                             validators=[DataRequired(),
                                         Length(min=6, max=15, message='The password length should be from 6 to 15.'),
                                         EqualTo('password2', message='Password must match.')])
    password2 = PasswordField('Confirm Password', render_kw={'placeholder': 'Confirm password'}, validators=[DataRequired(message='Please enter the password again.')])
    submit = SubmitField('Register')


    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Username already in use')

class ProductForm(FlaskForm):
    productName = StringField('ProductName', validators=[DataRequired(message='Enter the ProductName please'), Length(1, 64)])
    description = TextAreaField('Description', validators=[DataRequired(message='Enter the Description to This Product please')])
    submit = SubmitField('Submit')


class CustomerLoginForm(FlaskForm):
    customerName = StringField('CustomerName', validators=[DataRequired(message='Enter Name please'), Length(1, 64)])
    password = PasswordField('Password', validators=[DataRequired(message='Password please')])
    submit = SubmitField('Customer Log in')

class MerchantLoginForm(FlaskForm):
    merchantName = StringField('MerchantName', validators=[DataRequired(message='Enter Name please'), Length(1, 64)])
    password = PasswordField('Password', validators=[DataRequired(message='Password please')])
    submit = SubmitField('Merchant Log in')

class CustomerRegisterForm(FlaskForm):
    customerName = StringField('CustomerName', validators=[
        DataRequired(), Length(1,64),
        Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
               'The CustomerName must have only letters, numbers, dots or underscores.')
    ])
    password = PasswordField('Password', validators=[DataRequired(), EqualTo('password2', message='Passwords must match.')])
    password2 = PasswordField('Confirm Password', validators=[DataRequired()])
    submit = SubmitField('Customer Register')

    def validate_customerName(self, field):
        if Customer.query.filter_by(customerName=field.data).first():
            raise ValidationError('CustomerName already in use.')

class MerchantRegisterForm(FlaskForm):
    merchantName = StringField('MerchantName', validators=[
        DataRequired(), Length(1, 64),
        Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
               'The MerchantName must have only letters, numbers, dots or underscores.')
    ])
    password = PasswordField('Password', validators=[DataRequired(), EqualTo('password2', message='Passwords must match.')])
    password2 = PasswordField('Confirm Password', validators=[DataRequired()])
    submit = SubmitField('Merchant Register')

    def validate_merchantName(self, field):
        if Merchant.query.filter_by(merchantName=field.data).first():
            raise ValidationError('MerchantName already in use')



