from pathlib import Path

from PIL import Image


IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".gif",
    ".tif",
    ".tiff",
    ".webp",
    ".pbm",
    ".pgm",
    ".ppm",
    ".xbm",
    ".xpm",
}


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTENSIONS


def is_animated_gif(path: Path) -> bool:
    if path.suffix.lower() != ".gif":
        return False
    try:
        with Image.open(path) as img:
            return getattr(img, "is_animated", False) and getattr(img, "n_frames", 1) > 1
    except Exception:
        return False


def file_size_text(path: Path) -> str:
    size = path.stat().st_size
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    if size >= 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size} B"


def image_properties(path: Path) -> str:
    if not is_image(path):
        return ""
    try:
        with Image.open(path) as img:
            mode_bits = {"1": 1, "L": 8, "P": 8, "RGB": 24, "RGBA": 32}.get(img.mode, "")
            fmt = (img.format or path.suffix[1:]).lower()
            bit_text = f"{mode_bits} " if mode_bits else ""
            return f"{img.width}x{img.height}x{bit_text}{fmt}"
    except Exception:
        return ""


def rotate_image(path: Path, degrees: int) -> None:
    with Image.open(path) as img:
        img.rotate(-degrees, expand=True).save(path)


def flip_image(path: Path, direction: str) -> None:
    method = Image.Transpose.FLIP_LEFT_RIGHT if direction == "horizontal" else Image.Transpose.FLIP_TOP_BOTTOM
    with Image.open(path) as img:
        img.transpose(method).save(path)


def convert_image(path: Path, output: Path, fmt: str) -> None:
    with Image.open(path) as img:
        if fmt == "JPEG" and img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.save(output, fmt)
