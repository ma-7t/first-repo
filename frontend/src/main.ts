import "./style.css";
import { waitForApi } from "./api";
import { errorMessage, formatFileSize } from "./format";
import type { ImageInfo, PywebviewApi } from "./types";

function getElement<T extends HTMLElement>(id: string): T {
  const element = document.getElementById(id);
  if (!element) throw new Error(`#${id} not found`);
  return element as T;
}

const openButton = getElement<HTMLButtonElement>("open-button");
const imageInfo = getElement<HTMLDListElement>("image-info");
const infoName = getElement("info-name");
const infoDimensions = getElement("info-dimensions");
const infoFormat = getElement("info-format");
const infoFileSize = getElement("info-file-size");
const errorBanner = getElement("error-banner");
const errorMessageText = getElement("error-message");
const errorClose = getElement<HTMLButtonElement>("error-close");
const placeholder = getElement("placeholder");
const preview = getElement<HTMLImageElement>("preview");

function showError(message: string): void {
  errorMessageText.textContent = message;
  errorBanner.hidden = false;
}

function hideError(): void {
  errorBanner.hidden = true;
}

function showImage(image: ImageInfo): void {
  preview.src = image.previewSrc;
  preview.alt = image.name;
  preview.hidden = false;
  placeholder.hidden = true;

  infoName.textContent = image.name;
  infoName.title = image.path;
  infoDimensions.textContent = `${image.width} × ${image.height} px`;
  infoFormat.textContent = image.format;
  infoFileSize.textContent = formatFileSize(image.fileSize);
  imageInfo.hidden = false;
  document.title = `${image.name} - Image Viewer`;
}

async function openImage(api: PywebviewApi): Promise<void> {
  openButton.disabled = true;
  try {
    const result = await api.open_image();
    if (!result.ok) {
      showError(errorMessage(result.error));
      return;
    }
    if (result.data === null) return; // キャンセル
    hideError();
    showImage(result.data);
  } catch (e) {
    console.error(e);
    showError(errorMessage({ code: "unknown", message: String(e) }));
  } finally {
    openButton.disabled = false;
  }
}

errorClose.addEventListener("click", hideError);

waitForApi()
  .then((api) => {
    placeholder.textContent = "「画像を開く」から画像を選択してください";
    openButton.disabled = false;
    openButton.addEventListener("click", () => void openImage(api));
  })
  .catch((e: unknown) => {
    console.error(e);
    placeholder.textContent =
      "Python 側と接続できませんでした。`uv run python -m backend.main` から起動してください。";
  });
