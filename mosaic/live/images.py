"""Decode reviewed raster formats only. Return fresh PNGs without embedded metadata."""

import base64
from io import BytesIO

from PIL import Image, ImageOps

from .catalog import stopped
from .eligibility import image_formats

labels: tuple[str, ...] = (
    "T-shirt/top", "Trouser", "Pullover", "Dress", "Coat",
    "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot",
)


def thumbnail(pixels: bytes) -> str:
    if len(pixels) != 784:
        raise stopped("The number of pixels does not match Fashion-MNIST.")
    output: BytesIO = BytesIO()
    with Image.frombytes("L", (28, 28), pixels) as image:
        image.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")


def from_viewer(raw: bytes) -> str:
    with Image.open(BytesIO(raw), formats=["PNG", "JPEG"]) as image:
        if image.size != (28, 28) or image.mode != "L" or getattr(image, "is_animated", False):
            raise stopped("Unexpected image dimensions or format.")
        return thumbnail(image.tobytes())



def shape_preview(raw: bytes) -> str:
    output: BytesIO = BytesIO()
    with Image.open(BytesIO(raw), formats=["JPEG", "PNG"]) as image:
        if image.size != (224, 224) or image.mode != "RGB" or getattr(image, "is_animated", False):
            raise stopped("Unexpected synthetic image dimensions or format.")
        with Image.frombytes("RGB", image.size, image.tobytes()) as clean:
            clean.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")


class image_rejected(stopped):
    """Only these public reasons may be shown on an individual thumbnail."""


def listed_thumbnail(raw: bytes, path: str) -> tuple[str, int, int]:
    """Decode one static raster and export only its oriented pixels."""
    expected: str | None = image_formats.get(path.rsplit(".", 1)[-1].lower())
    if not expected:
        raise stopped("Unsupported image format.")
    output: BytesIO = BytesIO()
    with Image.open(BytesIO(raw), formats=[expected]) as image:
        if not 0 < image.width * image.height <= 1_048_576:
            raise image_rejected("Outside the 1,048,576 pixel limit")
        if getattr(image, "is_animated", False):
            raise image_rejected("Animated images are unsupported")
        if image.format != expected or image.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "CMYK"):
            raise image_rejected("Unsupported image format")
        with ImageOps.exif_transpose(image) as oriented:
            width: int = oriented.width
            height: int = oriented.height
            mode: str = "RGBA" if "A" in oriented.getbands() or "transparency" in oriented.info else "RGB"
            with oriented.convert(mode) as pixels:
                pixels.thumbnail((320, 320), Image.Resampling.LANCZOS)
                with Image.frombytes(mode, pixels.size, pixels.tobytes()) as clean:
                    clean.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii"), width, height


def prompt_preview(raw: bytes) -> tuple[str, int, int]:
    output: BytesIO = BytesIO()
    with Image.open(BytesIO(raw), formats=["PNG"]) as image:
        width: int = image.width
        height: int = image.height
        if (width * height > 1_048_576 or image.mode not in ("RGB", "RGBA")
                or getattr(image, "is_animated", False)):
            raise stopped("Unexpected image dimensions or format.")
        image.thumbnail((320, 320), Image.Resampling.LANCZOS)
        with Image.frombytes(image.mode, image.size, image.tobytes()) as clean:
            clean.save(output, format="PNG")
    return base64.b64encode(output.getvalue()).decode("ascii"), width, height
