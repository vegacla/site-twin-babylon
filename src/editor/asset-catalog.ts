export interface EditorAsset {
  id: string;
  label: string;
  url: string;
  thumbnail: string;
}

function isEditorAsset(value: unknown): value is EditorAsset {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const asset = value as Record<string, unknown>;

  return typeof asset.id === "string" &&
    typeof asset.label === "string" &&
    typeof asset.url === "string" &&
    typeof asset.thumbnail === "string";
}

export async function loadEditorAssets(): Promise<EditorAsset[]> {
  const response = await fetch("/__asset-catalog/discover");

  if (!response.ok) {
    throw new Error(`Asset discovery failed: ${response.status}`);
  }

  const assets = await response.json() as unknown;

  if (!Array.isArray(assets) || !assets.every(isEditorAsset)) {
    throw new Error("Invalid asset discovery response");
  }

  return assets;
}
