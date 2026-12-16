"""アプリのエントリポイント。

    uv run python -m backend.main          # ビルド済みの UI（frontend/dist）を表示
    uv run python -m backend.main --dev    # Vite の開発サーバーを表示（npm run dev を先に起動）
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import webview

from backend.api import Api

APP_TITLE = "Image Viewer"
DEV_SERVER_URL = "http://localhost:5173"
DIST_INDEX = Path(__file__).resolve().parent.parent / "frontend" / "dist" / "index.html"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument(
        "--dev",
        action="store_true",
        help=f"Vite の開発サーバー（{DEV_SERVER_URL}）を表示し、開発者ツールを有効にする",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.dev else logging.INFO)

    if args.dev:
        url = DEV_SERVER_URL
    else:
        if not DIST_INDEX.is_file():
            print(
                f"UI のビルド成果物が見つかりません: {DIST_INDEX}\n"
                "frontend ディレクトリで `npm run build` を実行してください。",
                file=sys.stderr,
            )
            return 1
        url = str(DIST_INDEX)  # ローカルパスは pywebview 内蔵の HTTP サーバーで配信される

    api = Api()
    window = webview.create_window(
        APP_TITLE,
        url,
        js_api=api,
        width=1200,
        height=800,
        min_size=(640, 480),
    )
    api._bind_window(window)
    webview.start(debug=args.dev)
    return 0


if __name__ == "__main__":
    sys.exit(main())
