import shutil
from pathlib import Path


def unique_destination(path: Path, separator: str = "_") -> Path:
    candidate = path
    counter = 1
    while candidate.exists():
        stem = f"{path.stem}{separator}{counter}"
        candidate = path.with_name(f"{stem}{path.suffix}")
        counter += 1
    return candidate


def copy_or_move_path(src: Path, dst: Path, move: bool) -> None:
    if src == dst:
        return
    if dst.exists():
        if dst.is_dir():
            shutil.rmtree(dst)
        else:
            dst.unlink()
    if move:
        shutil.move(str(src), str(dst))
    elif src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)


def delete_path(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()
