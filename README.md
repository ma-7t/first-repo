# first-repo

チュートリアル用リポジトリ。

## Image Viewer

画像を表示する Windows 向けデスクトップアプリ。UI は Web（TypeScript + Vite）、処理は Python（Pillow）で、
[pywebview](https://pywebview.flowrl.com/)（Edge WebView2）でひとつのウィンドウにまとめている。

対応形式: JPEG / PNG / BMP / GIF（先頭フレーム）/ WebP

### 必要なもの

- Windows 10 / 11（Microsoft Edge WebView2 Runtime。通常はプリインストール済み）
- [uv](https://docs.astral.sh/uv/)（Python 3.12 は uv が自動で用意する）
- Node.js 20.19 以上 または 22.12 以上

### セットアップ

```powershell
uv sync
cd frontend
npm install
npm run build
cd ..
```

### 起動

```powershell
uv run python -m backend.main
```

### 開発時（UI の変更を即時反映）

ターミナルを 2 つ使う。

```powershell
# 1つ目: Vite の開発サーバー
cd frontend
npm run dev
```

```powershell
# 2つ目: アプリ（開発サーバーを表示し、右クリックから開発者ツールを使える）
uv run python -m backend.main --dev
```

### テスト・チェック

```powershell
uv run pytest
cd frontend
npm run typecheck
```

### 構成

```
backend/
  main.py              起動（ウィンドウ生成）
  api.py               JS に公開する API（入出力の変換とエラー処理のみ）
  services/
    loader.py          読み込み・EXIF 回転補正・色モードの正規化
    image_store.py     元画像を ID で保持
    encoder.py         表示用プレビュー（縮小 + data URL）の生成
frontend/
  src/
    main.ts            画面の制御
    api.ts             pywebview API の待ち受け
    types.ts           API の型定義（backend/api.py と対応）
    format.ts          表示用の文言・フォーマット
tests/                 Python 側の単体テスト
```

API の戻り値は `{ ok: true, data }` / `{ ok: false, error: { code, message } }` に統一している。
API を追加・変更するときは `backend/api.py` と `frontend/src/types.ts` の両方を更新すること。

### 今後の拡張の方針

- 画像処理は `backend/processing/` に追加し、`ImageStore` が保持する元画像に
  「処理のリスト」を適用して、結果を `encoder.py` でプレビュー化する（元画像は変更しない）。
- 画像の受け渡し方式は `encoder.py` に閉じているため、プレビュー更新が重くなったら
  ここをローカル HTTP 配信などに差し替える。
