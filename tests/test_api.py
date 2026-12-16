from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.api import FILE_TYPES, Api
from backend.services.image_store import ImageStore
from tests.conftest import MakeImage


class FakeWindow:
    def __init__(self, result: Any) -> None:
        self.result = result
        self.calls: list[dict[str, Any]] = []

    def create_file_dialog(self, *args: Any, **kwargs: Any) -> Any:
        self.calls.append({"args": args, "kwargs": kwargs})
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def test_load_image_returns_info_and_preview(make_image: MakeImage) -> None:
    path = make_image("photo.jpg", size=(40, 20))
    result = Api().load_image(str(path))

    assert result["ok"] is True
    data = result["data"]
    assert data["name"] == "photo.jpg"
    assert data["path"] == str(path)
    assert data["format"] == "JPEG"
    assert (data["width"], data["height"]) == (40, 20)
    assert data["fileSize"] == path.stat().st_size
    assert data["previewSrc"].startswith("data:image/jpeg;base64,")
    json.dumps(result)  # JS に渡せる（JSON 化できる）こと


def test_load_image_error_is_structured(tmp_path: Path) -> None:
    result = Api().load_image(str(tmp_path / "missing.png"))
    assert result["ok"] is False
    assert result["error"]["code"] == "file_not_found"
    assert result["error"]["message"]


def test_loading_new_image_releases_previous(make_image: MakeImage) -> None:
    store = ImageStore()
    api = Api(store)
    first = api.load_image(str(make_image("1.png")))["data"]["id"]
    second = api.load_image(str(make_image("2.png")))["data"]["id"]
    assert store.get(first) is None
    assert store.get(second) is not None
    assert len(store) == 1


def test_failed_load_keeps_current_image(make_image: MakeImage, tmp_path: Path) -> None:
    store = ImageStore()
    api = Api(store)
    current = api.load_image(str(make_image("1.png")))["data"]["id"]
    api.load_image(str(tmp_path / "missing.png"))
    assert store.get(current) is not None


def test_open_image_uses_dialog(make_image: MakeImage) -> None:
    path = make_image("picked.png")
    window = FakeWindow((str(path),))
    api = Api()
    api._bind_window(window)

    result = api.open_image()
    assert result["ok"] is True
    assert result["data"]["name"] == "picked.png"
    assert window.calls[0]["kwargs"]["file_types"] == FILE_TYPES


def test_open_image_cancelled() -> None:
    api = Api()
    api._bind_window(FakeWindow(None))
    assert api.open_image() == {"ok": True, "data": None}


def test_open_image_dialog_failure() -> None:
    api = Api()
    api._bind_window(FakeWindow(RuntimeError("boom")))
    result = api.open_image()
    assert result["ok"] is False
    assert result["error"]["code"] == "dialog_error"


def test_open_image_before_window_bound() -> None:
    assert Api().open_image()["error"]["code"] == "not_ready"


def test_file_types_are_valid_for_pywebview() -> None:
    from webview.util import parse_file_type

    for file_type in FILE_TYPES:
        parse_file_type(file_type)  # 不正なら ValueError


def test_only_public_api_is_exposed_to_js() -> None:
    public = {name for name in dir(Api()) if not name.startswith("_")}
    assert public == {"open_image", "load_image"}
