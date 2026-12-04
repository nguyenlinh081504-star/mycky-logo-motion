"""Checked, Unicode-safe OpenCV raster I/O (including Windows paths)."""
from pathlib import Path
import cv2
import numpy as np


def read_image(path):
    path = Path(path)
    buf = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    img = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED) if buf.size else None
    if img is None:
        raise ValueError(f'Cannot decode image: {path}')
    if img.dtype != np.uint8 or img.ndim not in (2, 3) or (img.ndim == 3 and img.shape[2] not in (3, 4)):
        raise ValueError('Only 8-bit grayscale, BGR, or BGRA sources are supported; convert explicitly first')
    return img


def write_image(path, image):
    path = Path(path)
    try:
        ok, encoded = cv2.imencode(path.suffix, image)
    except cv2.error as exc:
        raise OSError(f'Cannot encode image: {path}') from exc
    if not ok:
        raise OSError(f'Image encoding failed: {path}')
    payload = encoded.tobytes()
    with path.open('wb') as stream:
        if stream.write(payload) != len(payload):
            raise OSError(f'Incomplete image write: {path}')
    return path
