import {
  Camera,
  Mesh,
  PointerEventTypes,
  Scene,
  SceneLoader,
  TransformNode,
  Vector3,
} from "@babylonjs/core";

import type { EditorAsset } from "./asset-catalog";

export interface PlacedAsset {
  id: string;
  asset: EditorAsset;
  root: TransformNode;
}

export class AssetPlacementTool {
  private preview: PlacedAsset | null = null;
  private nextId = 1;
  private readonly pointerObserver;
  private readonly renderObserver;

  constructor(
    private readonly scene: Scene,
    private readonly camera: Camera,
    private readonly onPlace: (asset: PlacedAsset) => void,
  ) {
    this.pointerObserver =
      scene.onPointerObservable.add((event) => {
        if (!this.preview) return;

        if (
          event.type === PointerEventTypes.POINTERMOVE
        ) {
          this.movePreview();
        }

        if (
          event.type === PointerEventTypes.POINTERPICK
        ) {
          this.placePreview();
        }
      });

    this.renderObserver =
      scene.onBeforeRenderObservable.add(() => {
        if (this.preview) {
          this.movePreview();
        }
      });
  }

  dispose(): void {
    this.preview?.root.dispose();
    this.scene.onPointerObservable.remove(
      this.pointerObserver,
    );
    this.scene.onBeforeRenderObservable.remove(
      this.renderObserver,
    );
  }

  async start(asset: EditorAsset): Promise<void> {
    this.preview?.root.dispose();

    const loaded = await SceneLoader.ImportMeshAsync(
      "",
      asset.url,
      "",
      this.scene,
    );
    const root = new TransformNode(
      `${asset.id}-${String(this.nextId).padStart(2, "0")}`,
      this.scene,
    );

    for (const node of loaded.transformNodes) {
      if (!node.parent) {
        node.parent = root;
      }
    }

    for (const mesh of loaded.meshes) {
      if (!mesh.parent) {
        mesh.parent = root;
      }

      if (mesh instanceof Mesh) {
        mesh.isPickable = false;
      }
    }

    this.preview = {
      id: root.name,
      asset,
      root,
    };
    this.movePreview();
  }

  private placePreview(): void {
    if (!this.preview) return;

    for (const mesh of this.preview.root.getChildMeshes()) {
      mesh.isPickable = true;
    }

    this.onPlace(this.preview);
    this.preview = null;
    this.nextId += 1;
  }

  private movePreview(): void {
    if (!this.preview) return;

    this.preview.root.position.copyFrom(
      this.pickScenePoint() ?? this.pointInFrontOfCamera(),
    );
  }

  private pickScenePoint(): Vector3 | null {
    const pick = this.scene.pick(
      this.scene.pointerX,
      this.scene.pointerY,
      (mesh) => !this.preview?.root
        .getChildMeshes()
        .includes(mesh),
    );

    return pick?.hit && pick.pickedPoint
      ? pick.pickedPoint
      : null;
  }

  private pointInFrontOfCamera(): Vector3 {
    const ray = this.camera.getForwardRay(8);
    return ray.origin.add(ray.direction.scale(8));
  }
}
