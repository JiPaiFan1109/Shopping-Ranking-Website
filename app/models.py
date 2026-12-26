from datetime import UTC, datetime

from werkzeug.security import check_password_hash, generate_password_hash

from . import db


def utcnow():
    return datetime.now(UTC).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "Users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_customer = db.Column(db.Boolean, nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("Roles.id"))

    @property
    def password(self):
        raise AttributeError("Passwords cannot be read")

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        return bool(self.password_hash) and check_password_hash(
            self.password_hash, password
        )


# Keep the original tables readable. Authorization only uses User.is_customer.
class Role(db.Model):
    __tablename__ = "Roles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)


class Customer(db.Model):
    __tablename__ = "Customers"
    id = db.Column(db.Integer, primary_key=True)
    customerId = db.Column(db.String(64), unique=True, index=True)


class Merchant(db.Model):
    __tablename__ = "Merchants"
    id = db.Column(db.Integer, primary_key=True)
    merchantId = db.Column(db.String(64), unique=True, index=True)


class UploadProduct(db.Model):
    __tablename__ = "UploadProducts"
    id = db.Column(db.Integer, primary_key=True)
    productPhoto = db.Column(db.String(128), nullable=False)
    merchantId = db.Column(
        db.Integer, db.ForeignKey("Users.id"), nullable=False, index=True
    )
    productName = db.Column(db.String(64), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text, nullable=False)
    merchant = db.relationship(User, lazy="joined")


class Comment(db.Model):
    __tablename__ = "Comments"
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text, nullable=False)
    # Existing rows may contain rendered HTML. Render escaped plain text instead.
    body_html = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, index=True, default=utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("Users.id"), nullable=False)
    product_id = db.Column(
        db.Integer, db.ForeignKey("UploadProducts.id"), nullable=False, index=True
    )
    author = db.relationship(User, lazy="joined")


class Rating(db.Model):
    __tablename__ = "Ratings"
    user_id = db.Column(db.Integer, db.ForeignKey("Users.id"), primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("UploadProducts.id"), primary_key=True, index=True
    )
    stars = db.Column(db.Integer, nullable=False)
    __table_args__ = (db.CheckConstraint("stars BETWEEN 1 AND 5", name="valid_stars"),)
