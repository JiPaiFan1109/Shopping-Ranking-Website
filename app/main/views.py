from math import ceil

from flask import (
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .. import db
from ..models import Comment, Customer, Merchant, Rating, UploadProduct, User
from ..photos import photo_url, store_photo
from ..ranking import PRIOR_VOTES, ranked_products
from ..seed import DEMO_CUSTOMER, DEMO_MERCHANT
from . import main
from .forms import CommentForm, LoginForm, ProductForm, RegistrationForm


def _identity(key, is_customer):
    user_id = session.get(key)
    if type(user_id) is int:
        user = db.session.get(User, user_id)
        if user and user.is_customer == is_customer:
            return user
    session.pop(key, None)
    return None


@main.before_request
def load_logged_in_user():
    g.user = _identity("user_id", True)
    g.user2 = _identity("user_id2", False)


@main.context_processor
def catalogue_helpers():
    return {"photo_url": photo_url, "prior": PRIOR_VOTES}


def _catalogue(merchant=False, seller=None, default_sort="rank"):
    query = request.args.get("q", "").strip()[:64]
    active_shop = seller or request.args.get("seller", "").strip()[:64]
    sort = request.args.get("sort", default_sort)
    if sort not in {"rank", "new", "average", "price"}:
        sort = default_sort
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = current_app.config["PER_PAGE"]
    shops = db.session.scalars(
        select(User.username)
        .join(UploadProduct, User.id == UploadProduct.merchantId)
        .distinct()
        .order_by(User.username)
    ).all()
    statement = ranked_products(sort)
    if active_shop:
        shop = db.session.scalar(
            select(User).filter_by(username=active_shop, is_customer=False)
        )
        if shop is None:
            abort(404)
        statement = statement.where(UploadProduct.merchantId == shop.id)
    if query:
        statement = statement.where(
            UploadProduct.productName.icontains(query, autoescape=True)
        )
    total = db.session.scalar(
        select(func.count()).select_from(statement.order_by(None).subquery())
    )
    pages = max(1, ceil(total / per_page))
    page = min(pages, page)
    offset = (page - 1) * per_page
    rows = db.session.execute(statement.offset(offset).limit(per_page)).all()
    return render_template(
        "index.html",
        products=rows,
        shops=shops,
        seller=active_shop,
        query=query,
        sort=sort,
        merchant=merchant,
        total=total,
        page=page,
        pages=pages,
        offset=offset,
    )


@main.get("/")
def index():
    return _catalogue()


@main.get("/shop")
def shop():
    return _catalogue(default_sort="new")


@main.get("/merchantIndex")
def merchantIndex():
    if not g.user2:
        return redirect(url_for(".loginAndRegister2"))
    return _catalogue(merchant=True, seller=g.user2.username, default_sort="new")


@main.get("/merchantShop")
def merchantShop():
    return _catalogue(merchant=True)


@main.get("/merchant/<string:merchantName>")
def merchant(merchantName):
    return _catalogue(seller=merchantName)


@main.get("/merchant2/<string:merchantName>")
def merchant2(merchantName):
    return _catalogue(merchant=True, seller=merchantName)


def _after_login(customer):
    product_id = request.args.get("product", type=int)
    if (
        customer
        and product_id
        and 0 < product_id <= 2**31 - 1
        and db.session.get(UploadProduct, product_id)
    ):
        return redirect(url_for(".product", id=product_id, _anchor="reviews"))
    return redirect(url_for(".index" if customer else ".merchantIndex"))


def _sign_in(customer):
    signup = (
        "registrationSubmit" in request.form
        if request.method == "POST"
        else request.args.get("mode") == "register"
    )
    form = RegistrationForm() if signup else LoginForm()
    endpoint = ".loginAndRegister" if customer else ".loginAndRegister2"
    if form.validate_on_submit():
        name = form.username.data
        if signup:
            user = User(
                username=name, password=form.password.data, is_customer=customer
            )
            try:
                db.session.add(user)
                db.session.flush()
                account = (
                    Customer(customerId=str(user.id))
                    if customer
                    else Merchant(merchantId=str(user.id))
                )
                db.session.add(account)
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                form.username.errors.append("该用户名已被使用，请换一个。")
            else:
                current_app.logger.info(
                    "registration role=%s", "customer" if customer else "merchant"
                )
                flash("注册成功，请登录。")
                return redirect(
                    url_for(endpoint, product=request.args.get("product", type=int))
                )
        else:
            user = db.session.scalar(
                select(User).filter_by(username=name, is_customer=customer)
            )
            if user and user.verify_password(form.password.data):
                session["user_id" if customer else "user_id2"] = user.id
                current_app.logger.info(
                    "login role=%s", "customer" if customer else "merchant"
                )
                return _after_login(customer)
            form.password.errors.append("用户名、密码或所选身份不正确。")
    return render_template(
        "account.html",
        form=form,
        signup=signup,
        merchant=not customer,
        endpoint=endpoint,
        return_product=request.args.get("product", type=int),
    )


@main.route("/login&register", methods=["GET", "POST"])
def loginAndRegister():
    return _sign_in(True)


@main.route("/login&register2", methods=["GET", "POST"])
def loginAndRegister2():
    return _sign_in(False)


@main.post("/demo/<role>")
def demo_login(role):
    if not current_app.config.get("DEMO") or role not in ("customer", "merchant"):
        abort(404)
    customer = role == "customer"
    user = db.one_or_404(
        select(User).filter_by(
            username=DEMO_CUSTOMER if customer else DEMO_MERCHANT, is_customer=customer
        )
    )
    session["user_id" if customer else "user_id2"] = user.id
    return _after_login(customer)


@main.post("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for(".index"))


@main.post("/logout2")
def logout2():
    session.pop("user_id2", None)
    return redirect(url_for(".index"))


@main.get("/photos/<filename>")
def photo(filename):
    return send_from_directory(current_app.config["PRODUCT_UPLOAD_FOLDER"], filename)


@main.route("/upload", methods=["GET", "POST"])
def upload():
    if not g.user2:
        return redirect(url_for(".loginAndRegister2"))
    form = ProductForm()
    if form.validate_on_submit():
        try:
            path = store_photo(form.productPhoto.data)
        except ValueError as error:
            form.productPhoto.errors.append(str(error))
        except OSError:
            current_app.logger.error("photo storage unavailable")
            form.productPhoto.errors.append("暂时无法保存图片，请稍后再试。")
        else:
            product = UploadProduct(
                productPhoto=path.name,
                merchantId=g.user2.id,
                productName=form.productName.data,
                price=form.price.data,
                description=form.description.data,
            )
            try:
                db.session.add(product)
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                path.unlink(missing_ok=True)  # Only the new, uncommitted upload.
                flash("商品暂时无法保存，请稍后重试。")
            else:
                current_app.logger.info("product published id=%d", product.id)
                flash("商品已上架。")
                return redirect(url_for(".merchantProduct", id=product.id))
    return render_template("upload.html", form=form, merchant=True)


def _detail(id, merchant=False, visitor=False):
    row = db.session.execute(
        ranked_products().where(UploadProduct.id == id)
    ).one_or_none()
    if not row:
        abort(404)
    item, average, votes, score = row
    customer = g.user if not (merchant or visitor) else None
    own = db.session.get(Rating, (customer.id, id)) if customer else None
    form = CommentForm()
    if request.method == "POST":
        if not customer:
            abort(403)
        if form.validate_on_submit():
            stars = form.stars.data
            body = form.body.data
            if not body and not stars:
                form.body.errors.append("请给商品打分或写下评价。")
            else:
                if stars:
                    if own is None:
                        own = Rating(user_id=customer.id, product_id=id)
                        db.session.add(own)
                    own.stars = int(stars)
                if body:
                    db.session.add(
                        Comment(body=body, product_id=id, user_id=customer.id)
                    )
                try:
                    db.session.commit()
                except IntegrityError:
                    db.session.rollback()
                    flash("这条评分刚刚更新过，请刷新后重试。")
                else:
                    current_app.logger.info("review saved product=%d", id)
                    flash("评价已保存。")
                return redirect(url_for(".product", id=id, _anchor="reviews"))
    elif own:
        form.stars.data = str(own.stars)
    page = min(max(request.args.get("page", 1, type=int), 1), 100_000)
    reviews = db.paginate(
        select(Comment)
        .filter_by(product_id=id)
        .order_by(Comment.timestamp.desc(), Comment.id.desc()),
        page=page,
        per_page=current_app.config["COMMENTS_PER_PAGE"],
        error_out=False,
    )
    distribution = dict(
        db.session.execute(
            select(Rating.stars, func.count())
            .where(Rating.product_id == id)
            .group_by(Rating.stars)
        ).all()
    )
    return render_template(
        "product.html",
        product=item,
        average=average,
        votes=votes,
        score=score,
        form=form,
        reviews=reviews,
        customer=customer,
        merchant=merchant,
        distribution=distribution,
        own=own,
    )


@main.route("/product/<int:id>", methods=["GET", "POST"])
def product(id):
    return _detail(id)


@main.get("/visitorProduct/<int:id>")
def visitorProduct(id):
    return _detail(id, visitor=True)


@main.get("/merchantProduct/<int:id>")
def merchantProduct(id):
    return _detail(id, merchant=True)
