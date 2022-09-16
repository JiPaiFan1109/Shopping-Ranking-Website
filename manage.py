import os

from app import create_app, db
from app.models import Customer, Merchant

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

# 将对象自动导入flask shell中
@app.shell_context_processor
def make_shell_context():
    return dict(app = app, db = db, Customer=Customer, Merchant=Merchant)

if __name__ == '__main__':
    app.run()