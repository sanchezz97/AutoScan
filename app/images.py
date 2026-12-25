import base64
import io
import uuid

from PIL import Image, ImageOps

from app import config

ALLOWED_FORMATS = ["JPEG", "PNG", "WEBP"]


class InvalidImage(ValueError):
    pass


def upload_path(filename):
    return config.DATA_DIR / "uploads" / filename


def save_image(data):
    if len(data) > config.MAX_IMAGE_BYTES:
        raise InvalidImage("La foto supera el tamaño máximo de 10 MB")

    try:
        with Image.open(io.BytesIO(data), formats=ALLOWED_FORMATS) as original:
            # Aplicar la orientación antes de perder el EXIF
            image = ImageOps.exif_transpose(original).convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise InvalidImage("El archivo no es una foto JPG, PNG o WebP válida") from error

    image.thumbnail((config.MAX_IMAGE_SIDE, config.MAX_IMAGE_SIDE))

    filename = f"{uuid.uuid4().hex}.jpg"
    path = upload_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "JPEG", quality=85)
    return filename


def delete_images(filenames):
    for filename in filenames:
        upload_path(filename).unlink(missing_ok=True)


def to_data_url(filename):
    encoded = base64.b64encode(upload_path(filename).read_bytes()).decode()
    return f"data:image/jpeg;base64,{encoded}"
