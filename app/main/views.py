import os
import random
import functools
from datetime import datetime

from flask import flash, render_template, session, redirect, url_for, request, g, current_app

from . import main
from .. import db
from ..models import User, UploadProduct, Merchant, Customer, Comment, Role
from .forms import LoginForm, RegistrationForm, ProductForm, CommentForm
from GoodBuyLogging.logger import get_logger

# Init the logger object in order to use in routes logic
logger = get_logger(__name__)

# Decorator specifically for the customer account login required
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            logger.error('Fail to Enter the Page Caused by No Customer Account Log In.')
            # If there is no customer account login, the page will redirect to the customer login&register page
            return redirect(url_for('main.loginAndRegister'))
        return view(**kwargs)
    return wrapped_view

# Decorator specifically for the merchant account login required
def login_required2(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user2 is None:
            logger.error('Fail to Enter the Page Caused by No Merchant Account Log In.')
            # If there is no merchant account login, the page will redirect to the merchant login&register page
            return redirect(url_for('main.loginAndRegister2'))
        return view(**kwargs)
    return wrapped_view

# Decorator to get the user_id(customer) and user_id2(merchant) stored in session to make sure the statue of two client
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

# the index page for customer
@main.route('/', methods=['GET', 'POST'])
def index():
    photoPosition = []
    merchantName = []
    productName = []
    description = []
    product = UploadProduct.query.order_by(UploadProduct.id).all()
    # Do the search in database to get relevant information about products aiming to show in index page
    for position in UploadProduct.query.with_entities(UploadProduct.productPhoto).order_by(UploadProduct.id).all():
        photoPosition.append(position[0])
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).order_by(UploadProduct.id).all():
        merchantName.append(getNameById(merchantId[0]))
    for name in UploadProduct.query.with_entities(UploadProduct.productName).order_by(UploadProduct.id).all():
        productName.append(name[0])
    for text in UploadProduct.query.with_entities(UploadProduct.description).order_by(UploadProduct.id).all():
        description.append(text[0])
    logger.info('User Enter the Index Page')
    return render_template("index.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product)

# the index page for merchant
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
    logger.info('User enter the MerchantIndex Page.')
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

# the login&register page for customer
@main.route('/login&register', methods=['GET', 'POST'])
def loginAndRegister():
    loginForm = LoginForm()
    registrationForm = RegistrationForm()
    logger.info('User Enter the Login&Register Page.')
    if loginForm.loginSubmit.data and loginForm.validate():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and user.is_customer and user.verify_password(loginForm.password.data) :
            session['user_id'] = user.id # Store the information to the variable in session to change the customer client statue
            flash("Successfully Enter")
            logger.info(f'Customer {loginForm.username.data} Log In.')
            return redirect(url_for('main.index'))
        flash('Invalid Username or Password.')
        logger.warning('Customer Fail to Connect Caused by Invalid Username or Password.')
    if registrationForm.registrationSubmit.data and registrationForm.validate():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data,
                    is_customer=True) # the is_customer attribute of user is set to be True to distinguish
        db.session.add(user)
        db.session.commit()

        # Store the customer information in customer table
        registeredCustomer = User.query.filter_by(username=registrationForm.username.data).first()
        customer = Customer(customerId=registeredCustomer.id)
        db.session.add(customer)
        db.session.commit()

        flash("You Can Now Login.")
        logger.info(f'New Customer {registrationForm.username.data} Register In.')
    logger.warning('New Customer Fail to Register in Caused by Invalid Input.')
    return render_template('login&register.html', loginForm=loginForm, registrationForm=registrationForm)

# the login&register page for merchant
@main.route('/login&register2', methods=['GET', 'POST'])
def loginAndRegister2():
    loginForm = LoginForm()
    registrationForm = RegistrationForm()
    logger.info('User Enter the Login&Register2 Page.')
    if loginForm.loginSubmit.data and loginForm.validate():
        user = User.query.filter_by(username=loginForm.username.data).first()
        if user is not None and not user.is_customer and user.verify_password(loginForm.password.data):
            session['user_id2'] = user.id # Store the information to the variable in session to change the merchant client statue
            flash("Successfully Enter")
            logger.info(f'Merchant {loginForm.username.data} Log In.')
            return redirect(url_for('main.merchantIndex'))
        flash('Invalid Username or Password.')
        logger.warning('Merchant Fail to Connect Caused by Invalid Username or Password.')
    if registrationForm.registrationSubmit.data and registrationForm.validate():
        user = User(username=registrationForm.username.data,
                    password=registrationForm.password.data,
                    is_customer=False) # the is_customer attribute of user is set to be False to distinguish
        db.session.add(user)
        db.session.commit()

        # Store the merchant information in merchant table
        registeredMerchant = User.query.filter_by(username=registrationForm.username.data).first()
        merchant = Merchant(merchantId=registeredMerchant.id)
        db.session.add(merchant)
        db.session.commit()

        flash("You Can Now Login.")
        logger.info(f'New Merchant {registrationForm.username.data} Register In.')
    logger.warning('New Merchant Fail to Register in Caused by Invalid Input.')
    return render_template('login&register2.html', loginForm=loginForm, registrationForm=registrationForm)


@main.route('/logout')
@login_required
def logout():
    logger.info(f"Customer {getNameById(session.get('user_id'))} Log Out")
    session["user_id"] = None # the user_id variable in session is set to be None to change the statue to visitor and no login for customer client
    flash('You Have Logged Out.')
    return redirect(url_for('main.index'))

@main.route('/logout2')
@login_required2
def logout2():
    logger.info(f"Merchant {getNameById(session.get('user_id2'))} Log Out")
    session["user_id2"] = None # the user_id2 variable in session is set to be None to change the statue to visitor and no login for merchant client
    flash('You Have Logged Out.')
    return redirect(url_for('main.merchantIndex'))

# the page which shows all products uploaded by all registered merchant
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
    logger.info('User Enter the Shop Page.')
    return render_template("shop.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product, orderedMerchantName=orderedMerchantName)

@main.route('/merchantShop')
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
    logger.info('User Enter the MerchantShop Page.')
    return render_template("merchantShop.html",
                           photoPosition=photoPosition, merchantName=merchantName, productName=productName, description=description,
                           products=product, orderedMerchantName=orderedMerchantName)

# the page specifically for merchants to upload relevant information about their products
@main.route('/upload', methods=['GET', 'POST'])
@login_required2
def upload():
    productForm = ProductForm()
    if productForm.validate_on_submit():
        fileName = productForm.productPhoto.data.filename  # get the name of input file
        # product a random number using random module
        random_num = random.randint(0, 100)
        # f.filename.rsplit('.', 1)[1] the extension of the file
        fileName = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + str(random_num) + "." + fileName.rsplit('.', 1)[1]
        absolutePath = current_app.config['PRODUCT_UPLOAD_FOLDER']  # 获取当前项目的文件路径
        relativePath = '../static/products/'
        # if the path is not exist, set this path to store
        if not os.path.exists(absolutePath):
            os.makedirs(absolutePath)
        productForm.productPhoto.data.save(os.path.join(absolutePath, fileName))  # Save the photo
        newProduct = UploadProduct(productPhoto=relativePath+fileName,
                                   merchantId=session.get('user_id2'),
                                   productName=productForm.productName.data,
                                   price=productForm.price.data,
                                   description=productForm.description.data)
        db.session.add(newProduct)
        db.session.commit()
        flash('You Have Successfully Upload A New Product Information.')
        logger.info(f"Merchant {getNameById(session.get('user_id2'))} Successfully Upload A New Product.")
        return redirect(url_for('main.index'))
    logger.info(f"Merchant {getNameById(session.get('user_id2'))} Fail to Upload Caused by Invalid Submit.")
    return render_template("upload.html", productForm=productForm)

# the dynamic routing for showing each product in one page
@main.route('/product/<int:id>', methods=['GET', 'POST'])
def product(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    commentForm = CommentForm()
    logger.info('User Enter the ')
    if commentForm.validate_on_submit():
        comment = Comment(body=commentForm.body.data,
                          user_id=session.get('user_id'),
                          product_id=id)
        db.session.add(comment)
        db.session.commit()
        flash('Your comment has been published')
        logger.info(f"Customer {getNameById(session.get('user_id'))} Successfully Post A Comment to Product {id} of Merchant {merchantName}")
        return redirect(url_for('.product', id=chosenProduct.id, page=-1))
    logger.info(f"Customer {getNameById(session.get('user_id'))} Fail to Post the Comment Caused by Invalid Submit.")
    page = request.args.get('page', 1, type=int)
    if page == -1:
        page = (chosenProduct.comments.count() - 1) // \
               current_app.config['FLASKY_COMMENTS_PER_PAGE'] + 1
    pagination = chosenProduct.comments.order_by(Comment.timestamp.desc()).paginate(
        page, per_page=current_app.config['FLASKY_COMMENTS_PER_PAGE'],
        error_out=False)
    comments = pagination.items
    return render_template('product.html', product=[chosenProduct], merchantName=merchantName,
                           commentForm=commentForm, comments=comments, pagination=pagination, userName=getNameById(session.get('user_id')))

# the product page specifically for visitor which can not post comment on it
@main.route('/visitorProduct/<int:id>', methods=['GET', 'POST'])
def visitorProduct(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    page = request.args.get('page', 1, type=int)
    if page == -1:
        page = (chosenProduct.comments.count() - 1) // \
               current_app.config['FLASKY_COMMENTS_PER_PAGE'] + 1
    pagination = chosenProduct.comments.order_by(Comment.timestamp.desc()).paginate(
        page, per_page=current_app.config['FLASKY_COMMENTS_PER_PAGE'],
        error_out=False)
    comments = pagination.items
    return render_template('visitorProduct.html', product=[chosenProduct], merchantName=merchantName, comments=comments, pagination=pagination)


@main.route('/merchantProduct/<int:id>')
def merchantProduct(id):
    chosenProduct = UploadProduct.query.get_or_404(id)
    merchantName = getNameById(chosenProduct.merchantId)
    page = request.args.get('page', 1, type=int)
    if page == -1:
        page = (chosenProduct.comments.count() - 1) // \
               current_app.config['FLASKY_COMMENTS_PER_PAGE'] + 1
    pagination = chosenProduct.comments.order_by(Comment.timestamp.desc()).paginate(
        page, per_page=current_app.config['FLASKY_COMMENTS_PER_PAGE'],
        error_out=False)
    comments = pagination.items
    logger.info('User Enter the MerchantProduct Page.')
    return render_template('merchantProduct.html', product=[chosenProduct], merchantName=merchantName, comments=comments, pagination=pagination)

# the page using dynamic routing which can show all products of specific merchant
@main.route('/merchant/<string:merchantName>')
def merchant(merchantName):
    chosenMerchantId = getIdByName(merchantName)
    products = UploadProduct.query.filter_by(merchantId=chosenMerchantId).all()
    orderedMerchantName = []
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))
    logger.info('User Enter the Merchant Page.')
    return render_template('merchant.html', products=products, merchantName=merchantName, orderedMerchantName=orderedMerchantName)

@main.route('/merchant2/<string:merchantName>')
def merchant2(merchantName):
    chosenMerchantId = getIdByName(merchantName)
    products = UploadProduct.query.filter_by(merchantId=chosenMerchantId).all()
    orderedMerchantName = []
    for merchantId in UploadProduct.query.with_entities(UploadProduct.merchantId).distinct().all():
        orderedMerchantName.append(getNameById(merchantId[0]))
    logger.info('User Enter the Merchant2 Page.')
    return render_template('merchant2.html', products=products, merchantName=merchantName, orderedMerchantName=orderedMerchantName)


@main.route('/getTheme', methods=['GET'])
def getTheme():
    with open('app/static/css/theme.txt', "r") as css_object:
        css_string = css_object.read()
        css_object.close()
    return css_string

# function to delete all information in database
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
    logger.warning('User Empty the DataBase.')
    return redirect(url_for('main.index'))


# Two supporting function to simplify the expression which can be used through the whole file
def getNameById(Id):
    return User.query.filter_by(id=Id).with_entities(User.username).first()[0]

def getIdByName(Name):
    return User.query.filter_by(username=Name).with_entities(User.id).first()[0]
