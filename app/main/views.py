import functools

from flask import flash, render_template, session, redirect, url_for, request, make_response, g
from werkzeug.security import check_password_hash, generate_password_hash

from . import main
from .. import db
from ..models import User
from .forms import LoginForm, RegistrationForm

@main.route('/', methods=['GET', 'POST'])
def index():
    return render_template("index.html")

def login_required(view):
    # 限制必须登录才能访问的页面装饰器
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('main.login'))
        return view(**kwargs)
    return wrapped_view

@main.route('/login', methods=['GET', 'POST'])
def login():
    loginForm = LoginForm()
    if loginForm.validate_on_submit():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and user.verify_password(loginForm.password.data):
            session.clear()
            session['user_id'] = user.id
            return redirect(url_for('index'))
        flash('Invalid username or password.')
    return render_template('login.html', loginForm=loginForm)

@main.route('/register', methods=['GET', 'POST'])
def register():
    registrationForm = RegistrationForm()
    if registrationForm.validate_on_submit():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data)
        db.session.add(user)
        db.session.commit()
        session.clear()
        flash("You can now login.")
        return redirect(url_for(main.login))
    return render_template('register.html', registrationForm=registrationForm)

@main.route('/logout')
@login_required
def logout():
    # 注销
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('index'))


@main.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = main.User.query.get(int(user_id))



def current_user() -> User:
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = main.User.query.get(int(user_id))
    return g.user

