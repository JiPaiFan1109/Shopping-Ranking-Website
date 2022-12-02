import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = '9e82d216207c469aa01902049ae8c3b8'
    PRODUCT_UPLOAD_FOLDER = os.getcwd() + '\\app\\static\\products'
    FLASKY_ADMIN_A = 'Li Luyi'
    FLASKY_ADMIN_B = 'Li Biyao'
    FLASKY_COMMENTS_PER_PAGE = 5
    MAX_CONTENT_LENGTH = 16 * 1000 * 1000
    LOG_PATH = 'GoodBuyLogging'
    LOG_FILE = 'GoodBuy.log'

    @staticmethod
    def init_app(app):
        pass


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = \
        "sqlite:///" + os.path.join(basedir, 'data.sqlite')


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = \
        "sqlite:///" + os.path.join(basedir, "data.sqlite")


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = \
        "sqlite:///" + os.path.join(basedir, "data.sqlite")


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,

    'default': DevelopmentConfig
}
