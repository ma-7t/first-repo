"""画像ファイルの読み込みと正規化。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

# Pillow が返すフォーマット名 -> 対応拡張子
SUPPORTED_FORMATS: dict[str, tuple[str, ...]] = {
    "JPEG": (".jpg", ".jpeg"),
    "PNG": (".png",),
    "BMP": (".bmp",),
    "GIF": (".gif",),
    "WEBP": (".webp",),
}

SUPPORTED_EXTENSIONS: tuple[str, ...] = tuple(
    ext for exts in SUPPORTED_FORMATS.values() for ext in exts
)


class ImageLoadError(Exception):
    """画像を読み込めなかったことを表す例外。``code`` は UI へそのまま渡す。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class LoadedImage:
    """読み込み済みの画像と、そのメタ情報。

    ``image`` は EXIF の回転を反映し、RGB または RGBA に正規化済み。
    """

    path: Path
    format: str
    image: Image.Image
    file_size: int

    @property
    def width(self) -> int:
        return self.image.width

    @property
    def height(self) -> int:
        return self.image.height


def load_image(path: str | Path) -> LoadedImage:
    """画像ファイルを読み込み、表示・処理しやすい形に正規化して返す。

    Raises:
        ImageLoadError: ファイルが無い・非対応形式・壊れている等の場合。
    """
    path = Path(path)
    if not path.is_file():
        raise ImageLoadError("file_not_found", f"File not found: {path}")

    try:
        with Image.open(path) as opened:
            fmt = opened.format or ""
            if fmt not in SUPPORTED_FORMATS:
                raise ImageLoadError("unsupported_format", f"Unsupported format: {fmt}")
            opened.load()  # アニメーション GIF/WebP は先頭フレームが読み込まれる
            # exif_transpose はファイルから切り離されたコピーを返す
            image = ImageOps.exif_transpose(opened)
            image = _normalize_mode(image)
    except ImageLoadError:
        raise
    except UnidentifiedImageError as e:
        raise ImageLoadError("unsupported_format", str(e)) from e
    except Image.DecompressionBombError as e:
        raise ImageLoadError("too_large", str(e)) from e
    except (OSError, SyntaxError, ValueError) as e:
        # 途中で切れたファイルなど
        raise ImageLoadError("decode_error", str(e)) from e

    return LoadedImage(path=path, format=fmt, image=image, file_size=path.stat().st_size)


def _normalize_mode(image: Image.Image) -> Image.Image:
    """色モードを RGB（透過があれば RGBA）に揃える。"""
    has_alpha = image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info
    target = "RGBA" if has_alpha else "RGB"
    if image.mode == target:
        return image
    return image.convert(target)
