from pathlib import Path
from uuid import uuid4

from flask import current_app, url_for
from PIL import Image, ImageOps, UnidentifiedImageError


def store_photo(upload):
    """Decode and re-encode the actual pixels, ignoring the client's filename."""
    try:
        with Image.open(upload.stream, formats=("JPEG", "PNG", "WEBP")) as image:
            if image.width * image.height > 16_000_000:
                raise ValueError("请使用 1600 万像素以内的照片。")
            image.thumbnail((1400, 1400))
            clean = ImageOps.exif_transpose(image).convert("RGB")
            clean.info.clear()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError):
        raise ValueError(
            "无法读取这张照片，请换一张有效的 PNG、JPEG 或 WebP 图片。"
        ) from None
    folder = Path(current_app.config["PRODUCT_UPLOAD_FOLDER"])
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{uuid4().hex}.webp"
    clean.save(path, "WEBP", quality=88)
    return path


def photo_url(photo):
    if not photo:
        return None
    if photo.startswith("../static/products/"):
        return url_for("static", filename="products/" + Path(photo).name)
    return url_for("main.photo", filename=Path(photo).name)
