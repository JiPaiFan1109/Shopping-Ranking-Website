import os
import random
import functools
from datetime import datetime

from flask import flash, render_template, session, redirect, url_for, request, make_response, g, current_app

from . import main
from .. import db
from ..models import User, UploadProduct, Merchant, Customer, Comment, Role
from .forms import LoginForm, RegistrationForm, ProductForm, CommentForm


def login_required(view):
    # 限制必须登录才能访问的页面装饰器
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('main.loginAndRegister'))
        return view(**kwargs)
    return wrapped_view

def login_required2(view):
    # 限制必须登录才能访问的页面装饰器
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user2 is None:
            return redirect(url_for('main.loginAndRegister2'))
        return view(**kwargs)
    return wrapped_view

@main.before_app_request
def load_logged_in_user():
    user_id  = session.get('user_id')
    user_id2 = session.get('user_id2')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(int(user_id))

    if user_id2 is None:
        g.user2 = None
    else:
        g.user2 = User.query.get(int(user_id2))


@main.route('/', methods=['GET', 'POST'])
def index():
    photoPosition = []
    merchantName = []
    productName = []
    description = []
    product = UploadProduct.query.order_by(UploadProduct.id).all()
    for position in UploadProduct.query.with_entities(UploadProduct.productPhoto).order_by(UploadProduct.id).all():
        photoPosition.append(position[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).order_by(UploadProduct.id).all():
        merchantName.append(getNameById(merchantId[0]))
    for name in UploadProduct.query.with_entities(UploadProduct.productName).order_by(UploadProduct.id).all():
        productName.append(name[0])
    for text in UploadProduct.query.with_entities(UploadProduct.description).order_by(UploadProduct.id).all():
        description.append(text[0])
    return render_template("index.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product)

@main.route('/merchantIndex', methods=['GET', 'POST'])
def merchantIndex():
    photoPosition = []
    merchantName = []
    productName = []
    description = []
    product = UploadProduct.query.order_by(UploadProduct.id).all()
    for position in UploadProduct.query.with_entities(UploadProduct.productPhoto).order_by(UploadProduct.id).all():
        photoPosition.append(position[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).order_by(UploadProduct.id).all():
        merchantName.append(getNameById(merchantId[0]))
    for name in UploadProduct.query.with_entities(UploadProduct.productName).order_by(UploadProduct.id).all():
        productName.append(name[0])
    for text in UploadProduct.query.with_entities(UploadProduct.description).order_by(UploadProduct.id).all():
        description.append(text[0])
    return render_template("merchantIndex.html", photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product)

# @main.route('/login', methods=['GET', 'POST'])
# def login():
#     loginForm = LoginForm()
#     if loginForm.validate_on_submit():
#         user = User.query.filter_by(username=loginForm.username.data).first()
#         if user is not None and user.verify_password(loginForm.password.data):
#             session.clear()
#             session['user_id'] = user.id
#             return redirect(url_for('main.index'))
#         flash('Invalid username or password.')
#     return render_template('login.html', loginForm=loginForm)

# @main.route('/register', methods=['GET', 'POST'])
# def register():
#     registrationForm = RegistrationForm()
#     if registrationForm.validate_on_submit():
#         user = User(username=registrationForm.username.data,
#                     password=registrationForm.password.data)
#         db.session.add(user)
#         db.session.commit()
#         session.clear()
#         flash("You Can Now Login.")
#         return redirect(url_for('main.login'))
#     return render_template('register.html', registrationForm=registrationForm)

@main.route('/login&register', methods=['GET', 'POST'])
def loginAndRegister():
    loginForm = LoginForm()
    registrationForm = RegistrationForm()
    if loginForm.loginSubmit.data and loginForm.validate():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and user.is_customer and user.verify_password(loginForm.password.data) :
            session['user_id'] = user.id
            flash("Successfully Enter")
            return redirect(url_for('main.index'))
        flash('Invalid Username or Password.')
    if registrationForm.registrationSubmit.data and registrationForm.validate():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data,
                    is_customer=True)
        db.session.add(user)
        db.session.commit()

        registeredCustomer = User.query.filter_by(username=registrationForm.username.data).first()
        customer = Customer(customerId=registeredCustomer.id)
        db.session.add(customer)
        db.session.commit()
        flash("You Can Now Login.")
    return render_template('login&register.html', loginForm=loginForm, registrationForm=registrationForm)

@main.route('/login&register2', methods=['GET', 'POST'])
def loginAndRegister2():
    loginForm = LoginForm()
    registrationForm = RegistrationForm()
    if loginForm.loginSubmit.data and loginForm.validate():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and not user.is_customer and user.verify_password(loginForm.password.data):
            session['user_id2'] = user.id
            flash("Successfully Enter")
            return redirect(url_for('main.merchantIndex'))
        flash('Invalid Username or Password.')
    if registrationForm.registrationSubmit.data and registrationForm.validate():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data,
                    is_customer=False)
        db.session.add(user)
        db.session.commit()

        registeredMerchant = User.query.filter_by(username=registrationForm.username.data).first()
        merchant = Merchant(merchantId=registeredMerchant.id)
        db.session.add(merchant)
        db.session.commit()

        flash("You Can Now Login.")
    return render_template('login&register2.html', loginForm=loginForm, registrationForm=registrationForm)


@main.route('/logout')
@login_required
def logout():
    session["user_id"] = None
    flash('You Have Logged Out.')
    return redirect(url_for('main.index'))

@main.route('/logout2')
@login_required2
def logout2():
    session["user_id2"] = None
    flash('You Have Logged Out.')
    return redirect(url_for('main.merchantIndex'))

@main.route('/shop')
def shop():
    photoPosition = []
    merchantName = []
    productName = []
    description = []
    orderedMerchantName = []
    product = UploadProduct.query.order_by(UploadProduct.id).all()
    for position in UploadProduct.query.with_entities(UploadProduct.productPhoto).order_by(UploadProduct.id).all():
        photoPosition.append(position[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).order_by(UploadProduct.id).all():
        merchantName.append(getNameById(merchantId[0]))
    for name in UploadProduct.query.with_entities(UploadProduct.productName).order_by(UploadProduct.id).all():
        productName.append(name[0])
    for text in UploadProduct.query.with_entities(UploadProduct.description).order_by(UploadProduct.id).all():
        description.append(text[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))

    return render_template("shop.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product, orderedMerchantName=orderedMerchantName)

@main.route('/mShop')
def merchantShop():
    photoPosition = []
    merchantName = []
    productName = []
    description = []
    orderedMerchantName = []
    product = UploadProduct.query.order_by(UploadProduct.id).all()
    for position in UploadProduct.query.with_entities(UploadProduct.productPhoto).order_by(UploadProduct.id).all():
        photoPosition.append(position[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).order_by(UploadProduct.id).all():
        merchantName.append(getNameById(merchantId[0]))
    for name in UploadProduct.query.with_entities(UploadProduct.productName).order_by(UploadProduct.id).all():
        productName.append(name[0])
    for text in UploadProduct.query.with_entities(UploadProduct.description).order_by(UploadProduct.id).all():
        description.append(text[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))

    return render_template("mShop.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product, orderedMerchantName=orderedMerchantName)

@main.route('/upload', methods=['GET', 'POST'])
@login_required2
def upload():
    productForm = ProductForm()
    if productForm.validate_on_submit():
        fileName = productForm.productPhoto.data.filename  # 获取传入的文件名
        # 生成随机数
        random_num = random.randint(0, 100)
        # f.filename.rsplit('.', 1)[1] 获取文件的后缀
        fileName = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + str(random_num) + "." + fileName.rsplit('.', 1)[1]
        absolutePath = current_app.config['PRODUCT_UPLOAD_FOLDER']  # 获取当前项目的文件路径
        relativePath = '../static/products/'
        # 如果文件夹不存在，就创建文件夹
        if not os.path.exists(absolutePath):
            os.makedirs(absolutePath)
        productForm.productPhoto.data.save(os.path.join(absolutePath, fileName))  # 保存文件
        newProduct = UploadProduct(productPhoto=relativePath+fileName,
                                   merchantId=session.get('user_id2'),
                                   productName=productForm.productName.data,
                                   price=productForm.price.data,
                                   description=productForm.description.data)
        db.session.add(newProduct)
        db.session.commit()
        flash('You Have Successfully Upload A New Product Information.')
        return redirect(url_for('main.index'))
    return render_template("upload.html", productForm=productForm)

@main.route('/product/<int:id>', methods=['GET', 'POST'])
def product(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    commentForm = CommentForm()
    user_id = session.get('user.id')
    if commentForm.validate_on_submit():
        comment = Comment(body=commentForm.body.data,
                          user_id=user_id,
                          product_id=id)
        db.session.add(comment)
        db.session.commit()
        flash('Your comment has been published')
        return redirect(url_for('.post', id=chosenProduct.id, page=-1))
    page = request.args.get('page', 1, type=int)
    if page == -1:
        page = (chosenProduct.comments.count() - 1) // \
               current_app.config['FLASKY_COMMENTS_PER_PAGE'] + 1
    pagination = chosenProduct.comments.order_by(Comment.timestamp.desc()).paginate(
        page, per_page=current_app.config['FLASKY_COMMENTS_PER_PAGE'],
        error_out=False)
    comments = pagination.items
    return render_template('product.html', product=[chosenProduct], merchantName=merchantName,
                           commentForm=commentForm, comments=comments, pagination=pagination,
                           currentUserName=getNameById(user_id))


@main.route('/uProduct/<int:id>', methods=['GET', 'POST'])
def uProduct(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    commentForm = CommentForm()
    return render_template('uProduct.html', product=[chosenProduct], merchantName=merchantName)

@main.route('/mProduct/<int:id>')
def merchantProduct(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    return render_template('mProduct.html', product=[chosenProduct], merchantName=merchantName)

@main.route('/merchant/<string:merchantName>')
def merchant(merchantName):
    chosenMerchantId = getIdByName(merchantName)
    products = UploadProduct.query.filter_by(merchantId=chosenMerchantId).all()
    orderedMerchantName = []
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))
    return render_template('merchant.html', products=products, merchantName=merchantName, orderedMerchantName=orderedMerchantName)

@main.route('/merchantShop/<string:merchantName>')
def merchant2(merchantName):
    chosenMerchantId = getIdByName(merchantName)
    products = UploadProduct.query.filter_by(merchantId=chosenMerchantId).all()
    orderedMerchantName = []
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))
    return render_template('merchantShop.html', products=products, merchantName=merchantName, orderedMerchantName=orderedMerchantName)


@main.route('/getTheme', methods=['GET'])
def getTheme():
    with open('app/static/css/theme.txt', "r") as css_object:
        css_string = css_object.read()
        css_object.close()
    return css_string


@main.route('/deleteAll')
def deleteAll():
    comments = Comment.query.all()
    for comment in comments:
        db.session.delete(comment)

    customers = Customer.query.all()
    for customer in customers:
        db.session.delete(customer)

    merchants = Merchant.query.all()
    for merchant in merchants:
        db.session.delete(merchant)

    roles = Role.query.all()
    for role in roles:
        db.session.delete(role)

    UploadProducts = UploadProduct.query.all()
    for uploadProduct in UploadProducts:
        db.session.delete(uploadProduct)

    users = User.query.all()
    for user in users:
        db.session.delete(user)
    db.session.commit()


def getNameById(Id):
    return User.query.filter_by(id=Id).with_entities(User.username).first()[0]

def getIdByName(Name):
    return User.query.filter_by(username=Name).with_entities(User.id).first()[0]