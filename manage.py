import os
import logging
import logging.config

from app import create_app, db
from app.models import User, Role, Permission, Customer, Merchant, UploadProduct

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

# 将对象自动导入flask shell中
@app.shell_context_processor
def make_shell_context():
    return dict(app=app, db=db, User=User, UploadProduct=UploadProduct, Role=Role, Permission=Permission, Customer=Customer, Merchant=Merchant)



logging.config.fileConfig('logging.conf')

# create logger
logging.basicConfig(filename='example.log', encoding='utf-8', level=logging.DEBUG)

logging.debug('debug message')
logging.info('info message')
logging.warning('warn message')
logging.error('error message')
logging.critical('critical message')

if __name__ == '__main__':
    app.run(debug=True)