"""Deterministic generated-image validation, not authorization or declassification."""

from __future__ import annotations

import hashlib
import io
import os
import stat
from pathlib import Path
from typing import Any

from PIL import Image

MAX_IMAGE_BYTES = 4 * 1024 * 1024  # Matches the native inline renderer.
MAX_IMAGE_PIXELS = 4096 * 4096


def verify_generated_image(
    path: Path,
    *,
    output_dir: Path,
    width: int,
    height: int,
) -> dict[str, Any]:
    """Decode bounded PNG bytes from the configured output root; fail closed.

    A verification result attests only to these bytes. It grants no read/write
    capability, clears no labels, and does not judge subject matter or quality.
    """
    root = output_dir.expanduser().resolve()
    candidate = path.expanduser().absolute()
    if not candidate.is_relative_to(root):
        raise ValueError("generated image is outside the configured output directory")
    if candidate.suffix.lower() != ".png":
        raise ValueError("generated image must be a PNG")
    if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
        raise ValueError("generated image dimensions exceed the display limit")
    # The relative-path guard above guarantees that root is an ancestor, so
    # this loop always reaches the explicit break rather than exhausting.
    for component in (candidate, *candidate.parents):  # pragma: no branch
        if component == root:
            break
        if component.is_symlink():
            raise ValueError("generated image path contains a symlink")
    if not candidate.resolve().is_relative_to(root):
        raise ValueError("generated image resolves outside the configured output directory")
    # O_NONBLOCK avoids blocking on a substituted FIFO; fstat checks the opened
    # descriptor, not a previous pathname stat. Read only the bounded bytes.
    fd = os.open(candidate, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("generated image is not a regular file")
        if not 0 < info.st_size <= MAX_IMAGE_BYTES:
            raise ValueError("generated image byte size exceeds the display limit")
        data = source.read(MAX_IMAGE_BYTES + 1)
    if len(data) != info.st_size or len(data) > MAX_IMAGE_BYTES:
        raise ValueError("generated image changed during verification")
    with Image.open(io.BytesIO(data)) as image:
        if image.format != "PNG" or image.size != (width, height):
            raise ValueError("generated image format or dimensions do not match the request")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("generated image must contain exactly one frame")
        image.verify()
    with Image.open(io.BytesIO(data)) as image:
        image.load()  # Structural verification alone is not a full decode.
    return {
        "ok": True,
        "format": "PNG",
        "width": width,
        "height": height,
        "size_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
