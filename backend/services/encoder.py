"""UI に渡す表示用データ（プレビュー）の生成。

画像を UI へ渡す方式はこのモジュールに閉じ込める。将来プレビューの更新が
頻繁・大量になった場合は、ここをローカル HTTP 配信などに差し替える。
"""

from __future__ import annotations

import base64
import io

from PIL import Image

PREVIEW_MAX_SIDE = 2048
JPEG_QUALITY = 90


def to_preview_data_url(image: Image.Image, max_side: int = PREVIEW_MAX_SIDE) -> str:
    """長辺を ``max_side`` 以下に縮小し、data URL にエンコードする。

    透過のある画像は PNG、それ以外は JPEG にする。
    """
    preview = image.copy()
    preview.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

    if preview.mode == "RGBA":
        fmt, mime, options = "PNG", "image/png", {}
    else:
        if preview.mode != "RGB":
            preview = preview.convert("RGB")
        fmt, mime, options = "JPEG", "image/jpeg", {"quality": JPEG_QUALITY}

    buffer = io.BytesIO()
    preview.save(buffer, format=fmt, **options)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:{mime};base64,{encoded}"
