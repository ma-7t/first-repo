import type { ApiError } from "./types";

const ERROR_MESSAGES: Record<ApiError["code"], string> = {
  file_not_found: "ファイルが見つかりません。",
  unsupported_format: "対応していない形式です（JPEG / PNG / BMP / GIF / WebP に対応）。",
  decode_error: "画像を読み込めませんでした。ファイルが壊れている可能性があります。",
  too_large: "画像が大きすぎるため開けません。",
  dialog_error: "ファイル選択ダイアログを開けませんでした。",
  not_ready: "アプリの準備ができていません。もう一度お試しください。",
  unknown: "予期しないエラーが発生しました。",
};

export function errorMessage(error: ApiError): string {
  return ERROR_MESSAGES[error.code] ?? ERROR_MESSAGES.unknown;
}

export function formatFileSize(bytes: number): string {
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit++;
  }
  return unit === 0 ? `${value} ${units[unit]}` : `${value.toFixed(1)} ${units[unit]}`;
}
