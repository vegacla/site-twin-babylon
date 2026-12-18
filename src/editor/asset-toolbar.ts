import type { EditorAsset } from "./asset-catalog";

export class AssetToolbar {
  readonly element: HTMLDivElement;
  private assets: EditorAsset[] = [];

  constructor(
    assets: EditorAsset[],
    private readonly onSelect: (asset: EditorAsset) => void,
  ) {
    this.element = document.createElement("div");
    this.element.id = "asset-toolbar";
    this.setAssets(assets);
  }

  setLoading(): void {
    this.element.replaceChildren();
    const fallback = document.createElement("span");
    fallback.className = "asset-toolbar-fallback";
    fallback.textContent = "...";
    this.element.appendChild(fallback);
  }

  setAssets(assets: EditorAsset[]): void {
    this.assets = assets;
    this.element.replaceChildren();

    if (this.assets.length === 0) {
      const fallback = document.createElement("span");
      fallback.className = "asset-toolbar-fallback";
      fallback.textContent = "0";
      this.element.appendChild(fallback);
      return;
    }

    for (const asset of assets) {
      const button = document.createElement("button");
      button.type = "button";
      button.title = asset.label;
      button.className = "asset-toolbar-item";

      const img = document.createElement("img");
      img.src = asset.thumbnail;
      img.alt = asset.label;
      button.appendChild(img);

      button.addEventListener("click", () => {
        this.onSelect(asset);
      });

      this.element.appendChild(button);
    }
  }

  dispose(): void {
    this.element.remove();
  }
}
