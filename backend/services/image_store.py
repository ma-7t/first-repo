"""読み込んだ元画像を ID で保持するストア。

表示用のプレビューとは別に元画像を保持しておくことで、将来の画像処理を
「元画像 + 処理のリスト」から非破壊に再適用できるようにする。
"""

from __future__ import annotations

import threading
import uuid

from backend.services.loader import LoadedImage


class ImageStore:
    def __init__(self) -> None:
        self._images: dict[str, LoadedImage] = {}
        # pywebview の js_api はリクエストごとに別スレッドで呼ばれるため
        self._lock = threading.Lock()

    def add(self, image: LoadedImage) -> str:
        image_id = uuid.uuid4().hex
        with self._lock:
            self._images[image_id] = image
        return image_id

    def get(self, image_id: str) -> LoadedImage | None:
        with self._lock:
            return self._images.get(image_id)

    def remove(self, image_id: str) -> None:
        with self._lock:
            self._images.pop(image_id, None)

    def __len__(self) -> int:
        with self._lock:
            return len(self._images)
