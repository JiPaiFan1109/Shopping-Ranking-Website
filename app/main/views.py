import os
import random
import functools
from datetime import datetime

from flask import flash, render_template, session, redirect, url_for, request, make_response, g, current_app
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename, send_from_directory

from . import main
from .. import db
from ..models import User, Permission, UploadProduct
from .forms import LoginForm, RegistrationForm, ProductForm

def login_required(view):
    # 限制必须登录才能访问的页面装饰器
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('main.login'))
        return view(**kwargs)
    return wrapped_view

@main.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(int(user_id))

@main.route('/', methods=['GET', 'POST'])
def index():
    return render_template("index.html", Permission=Permission)

@main.route('/login&register', methods=['GET', 'POST'])
def loginAndRegister():
    loginForm = LoginForm()
    registrationForm = RegistrationForm()
    if loginForm.validate_on_submit():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and user.verify_password(loginForm.password.data):
            session.clear()
            session['user_id'] = user.id
            return redirect(url_for('main.index'))
        flash('Invalid username or password.')
    if registrationForm.validate_on_submit():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data)
        db.session.add(user)
        db.session.commit()
        session.clear()
        flash("You can now login.")
        return redirect(url_for('main.login'))
    return render_template('login&register.html', loginForm=loginForm, registrationForm=registrationForm)

@main.route('/login', methods=['GET', 'POST'])
def login():
    loginForm = LoginForm()
    if loginForm.validate_on_submit():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and user.verify_password(loginForm.password.data):
            session.clear()
            session['user_id'] = user.id
            return redirect(url_for('main.index'))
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
        return redirect(url_for('main.login'))
    return render_template('register.html', registrationForm=registrationForm)

@main.route('/logout')
@login_required
def logout():
    # 注销
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('main.index'))

@main.route('/shop')
def shop():
    return render_template("shop.html")

@main.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    productForm = ProductForm()
    if request.method == 'POST':
        # check if the post request has the file part
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        # If the user does not select a file, the browser submits an
        # empty file without a filename.
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            # 获取安全的文件名 正常文件名
            filename = secure_filename(file.filename)

            # 生成随机数
            random_num = random.randint(0, 100)
            # f.filename.rsplit('.', 1)[1] 获取文件的后缀
            filename = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + str(random_num) + "." + filename.rsplit('.', 1)[1]
            file_path = current_app.config['PRODUCT_UPLOAD_FOLDER']

            # 如果文件夹不存在，就创建文件夹
            if not os.path.exists(file_path):
                os.makedirs(file_path)

            file.save(os.path.join(file_path, filename))
            # if productForm.validate_on_submit():
            #     uploadProduct = UploadProduct(productPhoto=file_path+"/"+filename,
            #                                   productName=productForm.productName.data,
            #                                   description=productForm.description.data)
            #     db.session.add(uploadProduct)
            #     db.session.commit()
            # return redirect(url_for('tuchuang.download_file', name=filename))
            product = UploadProduct(productPhoto=file_path+"/"+filename)
            db.session.add(product)
            db.session.commit()
    return render_template("upload.html", productForm=productForm)

def allowed_file(filename):                                          # 检查上传图片是否在可上传图片允许列表
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

# main.add_url_rule("/download/<name>", endpoint="dowwnload_file", build_only=True)
@main.route('/download/<name>')
def download_file(name):
    return send_from_directory(current_app.config["PRODUCT_UPLOAD_FOLDER"], name)

def current_user() -> User:
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(int(user_id))
    return g.user

