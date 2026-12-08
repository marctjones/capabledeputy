from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest
from PIL import Image

from capabledeputy import image_verification as verification


@pytest.fixture
def png(tmp_path: Path) -> Path:
    path = tmp_path / "image.png"
    Image.new("RGB", (64, 64), "red").save(path)
    return path


def verify(path: Path, root: Path, width: int = 64, height: int = 64) -> dict:
    return verification.verify_generated_image(path, output_dir=root, width=width, height=height)


def test_valid_png_attests_to_decoded_bytes(png: Path) -> None:
    result = verify(png, png.parent)
    assert result == {
        "ok": True,
        "format": "PNG",
        "width": 64,
        "height": 64,
        "size_bytes": png.stat().st_size,
        "sha256": hashlib.sha256(png.read_bytes()).hexdigest(),
    }


def test_nested_png(png: Path) -> None:
    nested = png.parent / "nested"
    nested.mkdir()
    target = nested / "image.png"
    png.rename(target)
    assert verify(target, nested.parent)["ok"]


def test_outside_root(png: Path) -> None:
    with pytest.raises(ValueError, match="outside"):
        verify(png, png.parent / "other")


def test_dotdot_escape(png: Path) -> None:
    root = png.parent / "output"
    root.mkdir()
    with pytest.raises(ValueError, match="resolves outside"):
        verify(root / ".." / png.name, root)


def test_extension(png: Path) -> None:
    renamed = png.with_suffix(".jpg")
    png.rename(renamed)
    with pytest.raises(ValueError, match="must be a PNG"):
        verify(renamed, renamed.parent)


@pytest.mark.parametrize(("width", "height"), [(0, 64), (64, -1), (8192, 8192)])
def test_unbounded_dimensions(png: Path, width: int, height: int) -> None:
    with pytest.raises(ValueError, match="dimensions exceed"):
        verify(png, png.parent, width, height)


def test_symlink(png: Path) -> None:
    link = png.parent / "link.png"
    link.symlink_to(png)
    with pytest.raises(ValueError, match="symlink"):
        verify(link, png.parent)


def test_parent_symlink(png: Path) -> None:
    link = png.parent / "linked"
    link.symlink_to(png.parent, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        verify(link / png.name, png.parent)


def test_missing(png: Path) -> None:
    with pytest.raises(FileNotFoundError):
        verify(png.parent / "missing.png", png.parent)


def test_fifo_is_rejected_without_blocking(tmp_path: Path) -> None:
    path = tmp_path / "fifo.png"
    os.mkfifo(path)
    with pytest.raises(ValueError, match="regular file"):
        verify(path, tmp_path)


def test_empty(png: Path) -> None:
    png.write_bytes(b"")
    with pytest.raises(ValueError, match="byte size"):
        verify(png, png.parent)


def test_oversized(png: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verification, "MAX_IMAGE_BYTES", 16)
    with pytest.raises(ValueError, match="byte size"):
        verify(png, png.parent)


def test_changed_size(png: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real_fstat = os.fstat

    def changed(fd: int) -> os.stat_result:
        fields = list(real_fstat(fd))
        fields[6] += 1
        return os.stat_result(fields)

    monkeypatch.setattr(verification.os, "fstat", changed)
    with pytest.raises(ValueError, match="changed during"):
        verify(png, png.parent)


def test_wrong_dimensions(png: Path) -> None:
    with pytest.raises(ValueError, match="do not match"):
        verify(png, png.parent, 128, 128)


def test_jpeg_with_png_extension(png: Path) -> None:
    Image.new("RGB", (64, 64)).save(png, format="JPEG")
    with pytest.raises(ValueError, match="do not match"):
        verify(png, png.parent)


def test_corrupt(png: Path) -> None:
    png.write_bytes(png.read_bytes()[:50])
    with pytest.raises(OSError):
        verify(png, png.parent)


def test_multiple_frames(png: Path) -> None:
    Image.new("RGB", (64, 64), "red").save(
        png,
        save_all=True,
        append_images=[Image.new("RGB", (64, 64), "blue")],
        duration=100,
    )
    with pytest.raises(ValueError, match="one frame"):
        verify(png, png.parent)
