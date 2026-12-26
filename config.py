import os
import secrets


class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///goodbuy.sqlite"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
    MAX_FORM_MEMORY_SIZE = 512 * 1024
    PER_PAGE = 12
    COMMENTS_PER_PAGE = 5
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    @staticmethod
    def init_app(app):
        app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"


class DemoConfig(Config):
    DEMO = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///demo.sqlite"


class ProductionConfig(Config):
    SESSION_COOKIE_SECURE = True

    @staticmethod
    def init_app(app):
        if not os.environ.get("SECRET_KEY"):
            raise RuntimeError("Set SECRET_KEY before starting production mode")
        app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
        if os.environ.get("DATABASE_URL"):
            app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]


config = {
    "default": Config,
    "development": Config,
    "testing": TestingConfig,
    "demo": DemoConfig,
    "production": ProductionConfig,
}
