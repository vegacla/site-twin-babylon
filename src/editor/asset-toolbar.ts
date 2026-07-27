import type { EditorAsset } from "./asset-catalog";

export class AssetToolbar {
  readonly element: HTMLDivElement;

  constructor(
    assets: EditorAsset[],
    onSelect: (asset: EditorAsset) => void,
  ) {
    this.element = document.createElement("div");
    this.element.id = "asset-toolbar";

    for (const asset of assets) {
      const button = document.createElement("button");
      button.type = "button";
      button.title = asset.label;
      button.className = "asset-toolbar-item";

      if (asset.thumbnail) {
        const img = document.createElement("img");
        img.src = asset.thumbnail;
        img.alt = asset.label;
        button.appendChild(img);
      } else {
        const fallback = document.createElement("span");
        fallback.className = "asset-toolbar-fallback";
        fallback.textContent = asset.label.slice(0, 2);
        button.appendChild(fallback);
      }

      button.addEventListener("click", () => {
        onSelect(asset);
      });

      this.element.appendChild(button);
    }
  }

  dispose(): void {
    this.element.remove();
  }
}
