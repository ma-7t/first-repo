from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from backend.services.loader import ImageLoadError, load_image
from tests.conftest import MakeImage


@pytest.mark.parametrize(
    ("name", "expected_format"),
    [
        ("a.jpg", "JPEG"),
        ("a.jpeg", "JPEG"),
        ("a.png", "PNG"),
        ("a.bmp", "BMP"),
        ("a.gif", "GIF"),
        ("a.webp", "WEBP"),
    ],
)
def test_loads_supported_formats(make_image: MakeImage, name: str, expected_format: str) -> None:
    loaded = load_image(make_image(name))
    assert loaded.format == expected_format
    assert (loaded.width, loaded.height) == (40, 20)
    assert loaded.image.mode == "RGB"
    assert loaded.file_size > 0


def test_accepts_str_path_and_japanese_path(make_image: MakeImage) -> None:
    path = make_image("日本語フォルダ/画像 ファイル.png")
    loaded = load_image(str(path))
    assert loaded.path == path


def test_applies_exif_orientation(make_image: MakeImage) -> None:
    exif = Image.Exif()
    exif[0x0112] = 6  # Orientation: 90° 回転
    path = make_image("rotated.jpg", size=(40, 20), exif=exif)
    loaded = load_image(path)
    assert (loaded.width, loaded.height) == (20, 40)


def test_keeps_alpha_as_rgba(make_image: MakeImage) -> None:
    path = make_image("alpha.png", mode="RGBA", color=(0, 0, 0, 0))
    assert load_image(path).image.mode == "RGBA"


def test_palette_with_transparency_becomes_rgba(make_image: MakeImage) -> None:
    path = make_image("palette.gif", mode="P", color=0, transparency=0)
    assert load_image(path).image.mode == "RGBA"


def test_grayscale_becomes_rgb(make_image: MakeImage) -> None:
    path = make_image("gray.png", mode="L", color=128)
    assert load_image(path).image.mode == "RGB"


def test_animated_gif_uses_first_frame(tmp_path: Path) -> None:
    path = tmp_path / "anim.gif"
    frames = [Image.new("RGB", (10, 10), c) for c in [(255, 0, 0), (0, 0, 255)]]
    frames[0].save(path, save_all=True, append_images=frames[1:])
    loaded = load_image(path)
    assert loaded.image.getpixel((0, 0))[:3] == (255, 0, 0)


def test_image_is_detached_from_file(make_image: MakeImage) -> None:
    path = make_image("detach.png")
    loaded = load_image(path)
    path.unlink()  # 読み込み後にファイルが消えても画像は使える
    assert loaded.image.getpixel((0, 0)) == (255, 0, 0)


def _assert_error(path: Path, code: str) -> None:
    with pytest.raises(ImageLoadError) as excinfo:
        load_image(path)
    assert excinfo.value.code == code


def test_missing_file(tmp_path: Path) -> None:
    _assert_error(tmp_path / "missing.png", "file_not_found")


def test_directory_is_not_a_file(tmp_path: Path) -> None:
    _assert_error(tmp_path, "file_not_found")


def test_not_an_image(tmp_path: Path) -> None:
    path = tmp_path / "fake.jpg"
    path.write_bytes(b"this is not an image")
    _assert_error(path, "unsupported_format")


def test_format_pillow_knows_but_app_does_not_support(make_image: MakeImage) -> None:
    _assert_error(make_image("a.tiff"), "unsupported_format")


def test_truncated_file(make_image: MakeImage) -> None:
    path = make_image("broken.jpg", size=(200, 200))
    data = path.read_bytes()
    path.write_bytes(data[: len(data) // 2])
    _assert_error(path, "decode_error")


def test_too_large(make_image: MakeImage, monkeypatch: pytest.MonkeyPatch) -> None:
    path = make_image("big.png", size=(100, 100))
    # 上限の2倍を超えると DecompressionBombError になる
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 100)
    _assert_error(path, "too_large")
