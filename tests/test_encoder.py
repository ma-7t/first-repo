from __future__ import annotations

import base64
import io

from PIL import Image

from backend.services.encoder import to_preview_data_url


def _decode(data_url: str) -> tuple[str, Image.Image]:
    header, payload = data_url.split(",", 1)
    return header, Image.open(io.BytesIO(base64.b64decode(payload)))


def test_rgb_is_encoded_as_jpeg() -> None:
    header, decoded = _decode(to_preview_data_url(Image.new("RGB", (30, 10))))
    assert header == "data:image/jpeg;base64"
    assert decoded.format == "JPEG"
    assert decoded.size == (30, 10)


def test_rgba_is_encoded_as_png() -> None:
    header, decoded = _decode(to_preview_data_url(Image.new("RGBA", (30, 10))))
    assert header == "data:image/png;base64"
    assert decoded.mode == "RGBA"


def test_downscales_keeping_aspect_ratio() -> None:
    _, decoded = _decode(to_preview_data_url(Image.new("RGB", (400, 100)), max_side=100))
    assert decoded.size == (100, 25)


def test_does_not_upscale_or_modify_original() -> None:
    original = Image.new("RGB", (400, 100))
    _, decoded = _decode(to_preview_data_url(original, max_side=1000))
    assert decoded.size == (400, 100)
    to_preview_data_url(original, max_side=10)
    assert original.size == (400, 100)
