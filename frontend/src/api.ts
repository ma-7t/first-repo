import type { PywebviewApi } from "./types";

/**
 * pywebview の API が使えるようになるまで待つ。
 * pywebview の外（通常のブラウザ）で開かれた場合は timeoutMs 後に reject する。
 */
export function waitForApi(timeoutMs = 5000): Promise<PywebviewApi> {
  return new Promise((resolve, reject) => {
    if (window.pywebview?.api) {
      resolve(window.pywebview.api);
      return;
    }

    const timer = window.setTimeout(() => {
      window.removeEventListener("pywebviewready", onReady);
      reject(new Error("pywebview API is not available"));
    }, timeoutMs);

    function onReady(): void {
      window.clearTimeout(timer);
      if (window.pywebview?.api) {
        resolve(window.pywebview.api);
      } else {
        reject(new Error("pywebview API is not available"));
      }
    }

    window.addEventListener("pywebviewready", onReady, { once: true });
  });
}
