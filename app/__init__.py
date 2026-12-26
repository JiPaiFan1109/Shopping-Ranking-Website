from pathlib import Path

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect

from config import config
from GoodBuyLogging.logger import configure_logging

db = SQLAlchemy()
csrf = CSRFProtect()


def create_app(config_name="default", overrides=None):
    app = Flask(__name__)
    settings = config[config_name]
    app.config.from_object(settings)
    settings.init_app(app)
    app.config["PRODUCT_UPLOAD_FOLDER"] = str(Path(app.instance_path) / "products")
    if overrides:
        app.config.update(overrides)
    if not app.testing:
        Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)
    configure_logging(app)

    from .main import main
    from .seed import seed_demo

    app.register_blueprint(main)

    @app.errorhandler(CSRFError)
    def expired_form(error):
        return render_template(
            "error.html", message="表单已过期，请刷新页面后再提交。"
        ), 400

    @app.errorhandler(413)
    def file_too_large(error):
        return render_template(
            "error.html", message="上传内容过大，请选择小于 8 MB 的照片。"
        ), 413

    @app.errorhandler(404)
    def missing(error):
        return render_template("error.html", message="没有找到这个商品或页面。"), 404

    with app.app_context():
        db.create_all()
        if app.config.get("DEMO"):
            seed_demo()
    return app
