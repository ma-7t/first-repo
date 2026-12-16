// backend/api.py の戻り値と対応する型定義。

export type ApiErrorCode =
  | "file_not_found"
  | "unsupported_format"
  | "decode_error"
  | "too_large"
  | "dialog_error"
  | "not_ready"
  | "unknown";

export interface ApiError {
  code: ApiErrorCode;
  message: string;
}

export type Result<T> = { ok: true; data: T } | { ok: false; error: ApiError };

export interface ImageInfo {
  id: string;
  name: string;
  path: string;
  format: string;
  width: number;
  height: number;
  fileSize: number;
  /** 表示用に縮小・エンコードされた data URL */
  previewSrc: string;
}

/** Python 側で公開されているメソッド（window.pywebview.api） */
export interface PywebviewApi {
  /** ファイル選択ダイアログを開く。キャンセル時は data が null */
  open_image(): Promise<Result<ImageInfo | null>>;
  load_image(path: string): Promise<Result<ImageInfo>>;
}

declare global {
  interface Window {
    pywebview?: { api: PywebviewApi };
  }
}
