from . import db

class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    customerName = db.Column(db.String(64), unique=True, index = True)

    def __repr__(self):
        return '<Customer %r>' % self.customerName

class Merchant(db.Model):
    __tablename__ = 'merchants'
    id = db.Column(db.Integer, primary_key=True)
    merchantName = db.Column(db.String(64), unique=True, index = True)

    def __repr__(self):
        return '<Merchant %r>' % self.merchantName