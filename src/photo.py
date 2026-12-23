"""Photo preparation shared by the app and the evaluation, so both send Gemini the same kind of image."""

import base64
from io import BytesIO

from PIL import Image, ImageOps

from src.schemas.readings import PHOTO_MAX_SIDE


def load_upright(photo: bytes) -> Image.Image:
    """Apply the phone's rotation flag and limit the size."""
    image = ImageOps.exif_transpose(Image.open(BytesIO(photo))).convert("RGB")
    image.thumbnail((PHOTO_MAX_SIDE, PHOTO_MAX_SIDE))
    return image


def to_jpeg(image: Image.Image) -> bytes:
    """Encode from pixels only, which drops the location and other data the phone stored."""
    clean = Image.new("RGB", image.size)
    clean.paste(image)
    buffer = BytesIO()
    clean.save(buffer, "JPEG", quality=95)
    return buffer.getvalue()


def to_base64(photo: bytes) -> str:
    return base64.b64encode(photo).decode("ascii")
