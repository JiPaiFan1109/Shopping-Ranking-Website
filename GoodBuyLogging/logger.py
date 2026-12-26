"""Rotate local logs and avoid stacking handlers when creating multiple apps."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(app):
    if app.testing:
        return
    path = Path(app.instance_path) / "GoodBuy.log"
    if any(getattr(h, "baseFilename", None) == str(path) for h in app.logger.handlers):
        return
    handler = RotatingFileHandler(
        path, maxBytes=1_000_000, backupCount=3, encoding="utf-8", delay=True
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)
