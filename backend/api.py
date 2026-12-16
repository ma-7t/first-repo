"""JS（``window.pywebview.api``）に公開する API。

ここでは入出力の変換とエラー処理だけを行い、実処理は ``services`` に任せる。
戻り値は常に ``{"ok": True, "data": ...}`` か
``{"ok": False, "error": {"code": ..., "message": ...}}`` の形にそろえる。
対応する型定義は ``frontend/src/types.ts``。

注意: pywebview は ``_`` で始まらない属性・メソッドをすべて JS に公開するため、
内部用のものは必ず ``_`` で始めること。
"""

from __future__ import annotations

import logging
from typing import Any, Protocol

import webview

from backend.services.encoder import to_preview_data_url
from backend.services.image_store import ImageStore
from backend.services.loader import SUPPORTED_EXTENSIONS, ImageLoadError, load_image

logger = logging.getLogger(__name__)

FILE_TYPES = (
    "画像ファイル ({})".format(";".join(f"*{ext}" for ext in SUPPORTED_EXTENSIONS)),
    "すべてのファイル (*.*)",
)


class _FileDialogWindow(Protocol):
    def create_file_dialog(self, *args: Any, **kwargs: Any) -> Any: ...


def _ok(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data}


def _error(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message": message}}


class Api:
    def __init__(self, store: ImageStore | None = None) -> None:
        self._store = store if store is not None else ImageStore()
        self._window: _FileDialogWindow | None = None
        self._current_id: str | None = None

    def _bind_window(self, window: _FileDialogWindow) -> None:
        """ウィンドウ生成後に呼ぶ（ウィンドウの生成に js_api が必要なため後から渡す）。"""
        self._window = window

    def open_image(self) -> dict[str, Any]:
        """ファイル選択ダイアログを開き、選ばれた画像を読み込む。

        キャンセルされた場合は ``data`` が ``None`` になる。
        """
        if self._window is None:
            return _error("not_ready", "Window is not bound")
        try:
            selected = self._window.create_file_dialog(
                webview.FileDialog.OPEN,
                allow_multiple=False,
                file_types=FILE_TYPES,
            )
        except Exception as e:  # ダイアログ自体の失敗
            logger.exception("Failed to open file dialog")
            return _error("dialog_error", str(e))

        if not selected:
            return _ok(None)
        return self.load_image(selected[0])

    def load_image(self, path: str) -> dict[str, Any]:
        """指定パスの画像を読み込み、メタ情報とプレビューを返す。"""
        try:
            loaded = load_image(path)
            preview = to_preview_data_url(loaded.image)
        except ImageLoadError as e:
            return _error(e.code, e.message)
        except Exception as e:
            logger.exception("Unexpected error while loading %s", path)
            return _error("unknown", str(e))

        # 今は 1 枚表示なので、前の画像は破棄してメモリを解放する
        if self._current_id is not None:
            self._store.remove(self._current_id)
        image_id = self._store.add(loaded)
        self._current_id = image_id

        return _ok(
            {
                "id": image_id,
                "name": loaded.path.name,
                "path": str(loaded.path),
                "format": loaded.format,
                "width": loaded.width,
                "height": loaded.height,
                "fileSize": loaded.file_size,
                "previewSrc": preview,
            }
        )
