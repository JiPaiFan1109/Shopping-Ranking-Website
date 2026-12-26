import io
import re

import pytest
from PIL import Image
from sqlalchemy import func, select

from app import create_app, db
from app.models import Comment, Rating, UploadProduct, User
from app.ranking import ranked_products
from app.seed import seed_demo


@pytest.fixture
def app(tmp_path):
    instance = create_app(
        "testing",
        {
            "WTF_CSRF_ENABLED": False,
            "PRODUCT_UPLOAD_FOLDER": str(tmp_path),
            "SECRET_KEY": "testing",
        },
    )
    with instance.app_context():
        seed_demo()
    return instance


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, username, merchant=False):
    with client.application.app_context():
        user = db.session.scalar(select(User).filter_by(username=username))
        user_id = user.id
    with client.session_transaction() as s:
        s["user_id2" if merchant else "user_id"] = user_id


def test_empty_first_launch_is_isolated(tmp_path):
    app = create_app("testing", {"PRODUCT_UPLOAD_FOLDER": str(tmp_path)})
    client = app.test_client()
    assert "还没有上架" in client.get("/").text
    assert client.get("/product/101").status_code == 404
    assert client.get("/merchant/missing").status_code == 404
    assert client.get("/deleteAll").status_code == 404
    assert client.post("/deleteAll").status_code == 404
    assert client.get("/logout").status_code == 405
    assert client.post("/logout").status_code == 400


def test_rank_formula_and_sample_size(app):
    with app.app_context():
        products = db.session.execute(ranked_products()).all()
        assert [row[0].id for row in products] == [1, 4, 2, 3, 5, 6]
        assert products[0].average == pytest.approx(39 / 8)
        assert float(products[0].score) == pytest.approx((39 + 5 * (109 / 24)) / 13)
        assert products[-1].votes == 0 and products[-1].score is None
        raw = db.session.execute(ranked_products("average")).all()
        assert raw[0][0].id == 4 and raw[0].votes == 1
        assert db.session.execute(ranked_products("price")).first()[0].id == 5
        assert db.session.execute(ranked_products("new")).first()[0].id == 6


def test_tie_breaker_and_unrated_order(app):
    with app.app_context():
        # New products with the same score and voter count use stable IDs.
        ids = []
        for i in range(2):
            p = UploadProduct(
                productPhoto="sample:0",
                productName=str(i),
                merchantId=1,
                price=20,
                description="test",
            )
            db.session.add(p)
            db.session.flush()
            db.session.add(Rating(product_id=p.id, user_id=4, stars=4))
            ids.append(p.id)
        db.session.commit()
        assert [
            row[0].id
            for row in db.session.execute(
                ranked_products().where(UploadProduct.id.in_(ids))
            )
        ] == ids


def test_roles_are_independent_and_registration_is_atomic(client, app):
    for username, suffix in (("river", ""), ("store", "2")):
        endpoint = "/login&register" + suffix
        data = {"username": username, "password": "test-only-123"}
        registration = dict(**data, password2=data["password"], registrationSubmit="1")
        assert client.post(endpoint, data=registration).status_code == 302
        assert "已被使用" in client.post(endpoint, data=registration).text
        assert client.post(endpoint, data=data).status_code == 302
    with client.session_transaction() as s:
        assert s["user_id"] != s["user_id2"]
    with app.app_context():
        assert db.session.scalar(
            select(User).filter_by(username="river")
        ).verify_password("test-only-123")
    assert client.get("/upload").status_code == 200
    client.post("/logout")
    assert client.get("/upload").status_code == 200
    assert client.post("/product/1", data={"body": "no customer"}).status_code == 403
    client.post("/logout2")
    assert client.get("/upload").status_code == 302


def test_guest_merchant_and_invalid_role_cannot_review(client):
    assert client.get("/visitorProduct/1").status_code == 200
    assert client.post("/product/1", data={"stars": "5"}).status_code == 403
    assert client.get("/upload").status_code == 302
    login(client, "山间行旅", merchant=True)
    assert client.post("/product/1", data={"stars": "5"}).status_code == 403
    login(client, "山间行旅")  # Stale role in a session is not sufficient.
    assert client.post("/product/1", data={"stars": "5"}).status_code == 403
    assert client.post("/demo/merchant").status_code == 404


def test_correct_role_and_valid_csrf_are_required(app, client):
    app.config["WTF_CSRF_ENABLED"] = True
    login(client, "林晓")
    html = client.get("/product/1").text
    assert client.post("/product/1", data={"stars": "4"}).status_code == 400
    token = re.search(r'name="csrf_token"[^>]+value="([^"]+)"', html)[1]
    assert (
        client.post("/product/1", data={"stars": "4", "csrf_token": token}).status_code
        == 302
    )


def test_edit_rating_and_add_comments_independently(client, app):
    login(client, "林晓")
    for stars in ("5", "2"):
        response = client.post(
            "/product/6", data={"stars": stars, "body": "notes " + stars}
        )
        assert response.status_code == 302
    assert client.post("/product/6", data={"body": "<b>new</b>"}).status_code == 302
    assert "&lt;b&gt;new&lt;/b&gt;" in client.get("/product/6").text
    for invalid in (
        {"stars": "6"},
        {"stars": "-1"},
        {"body": "  "},
        {"body": "a" * 1001},
    ):
        assert client.post("/product/6", data=invalid).status_code == 200
    with app.app_context():
        result = db.session.execute(
            ranked_products().where(UploadProduct.id == 6)
        ).one()
        assert result.votes == 1 and result.average == 2
        assert (
            db.session.scalar(
                select(func.count()).select_from(Comment).where(Comment.product_id == 6)
            )
            == 3
        )


def test_filters_and_stable_pagination(client, app):
    assert "没有符合条件" in client.get("/?q=%25").text
    filtered = client.get("/?q=托特包").text
    assert "原色帆布托特包" in filtered and "复古麂皮" not in filtered
    assert "4.75" in client.get("/?seller=山间行旅").text
    assert "日常研究所" in client.get("/merchant/日常研究所").text
    app.config["PER_PAGE"] = 2
    assert "复古麂皮" in client.get("/?page=2").text
    assert client.get("/?page=bad").status_code == 200
    assert client.get("/?page=999").status_code == 200


def product_data(image=b"not an image", price="12.30"):
    return {
        "productPhoto": (io.BytesIO(image), "test.png"),
        "productName": "新商品",
        "description": "new product",
        "price": price,
    }


def test_store_only_decoded_photos(client, app, tmp_path):
    login(client, "山间行旅", merchant=True)
    invalid = client.post("/upload", data=product_data())
    assert "无法读取" in invalid.text
    assert list(tmp_path.iterdir()) == []
    photo = io.BytesIO()
    Image.new("RGB", (12, 8), "blue").save(photo, "PNG")
    response = client.post("/upload", data=product_data(photo.getvalue()))
    assert response.status_code == 302
    image = next(tmp_path.iterdir())
    assert image.suffix == ".webp"
    assert client.get("/photos/" + image.name).mimetype == "image/webp"
    with app.app_context():
        stored = db.session.scalar(
            select(UploadProduct).filter_by(productName="新商品")
        )
        assert str(stored.price) == "12.30"
        assert stored.merchant.username == "山间行旅"


@pytest.mark.parametrize(
    "price", ["-1", "0", "NaN", "Infinity", "123.456", "100000000"]
)
def test_price_limits(client, price, tmp_path):
    login(client, "山间行旅", merchant=True)
    assert client.post("/upload", data=product_data(price=price)).status_code == 200
    assert list(tmp_path.iterdir()) == []


def test_demo_only_and_repeated_seed(tmp_path):
    app = create_app(
        "testing",
        {
            "DEMO": True,
            "WTF_CSRF_ENABLED": False,
            "PRODUCT_UPLOAD_FOLDER": str(tmp_path),
        },
    )
    with app.app_context():
        seed_demo()
        assert db.session.scalar(select(func.count()).select_from(UploadProduct)) == 6
    client = app.test_client()
    assert client.post("/demo/merchant").status_code == 302
    assert "/demo/customer?product=2" in client.get("/login&register?product=2").text
    assert client.post("/demo/customer?product=2").location == "/product/2#reviews"
    assert client.get("/upload").status_code == 200
    assert client.post("/product/1", data={"stars": "3"}).status_code == 302
