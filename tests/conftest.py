from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest
from PIL import Image

MakeImage = Callable[..., Path]


@pytest.fixture
def make_image(tmp_path: Path) -> MakeImage:
    """テスト用の画像ファイルを作るファクトリ。"""

    def _make(
        name: str = "sample.png",
        size: tuple[int, int] = (40, 20),
        mode: str = "RGB",
        color: object = (255, 0, 0),
        **save_kwargs: object,
    ) -> Path:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new(mode, size, color).save(path, **save_kwargs)
        return path

    return _make
