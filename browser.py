from pathlib import Path

from image_ops import is_image


def visible_entries(current_dir: Path, show_hidden: bool, hide_non_images: bool) -> list[Path]:
    entries = []
    for path in current_dir.iterdir():
        if not show_hidden and path.name.startswith("."):
            continue
        if hide_non_images and path.is_file() and not is_image(path):
            continue
        entries.append(path)
    return sorted(entries, key=lambda p: (not p.is_dir(), p.name.lower()))
