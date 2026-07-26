import "@babylonjs/loaders/glTF";

import {
  Mesh,
  Scene,
  SceneLoader,
  TransformNode,
  Vector3,
} from "@babylonjs/core";

import type { ModuleLayout } from "../module/module-layout";
import { registerMesh } from "../rendering/render-registration";
import type { RenderingServices } from "../rendering/render-registration";
import { loadAssetAssemblyFromUrl } from "../assembly/load-asset-assembly";

interface SiteTwinAsset {
  name: string;
  url: string;
  position: Vector3;
  scale?: number;
  rotationY?: number;
  skipMeshNames?: string[];
}

async function loadAsset(
  scene: Scene,
  rendering: RenderingServices,
  asset: SiteTwinAsset,
): Promise<void> {
  const loaded = await SceneLoader.ImportMeshAsync(
    "",
    asset.url,
    "",
    scene,
  );

  const root = new TransformNode(asset.name, scene);

  root.position = asset.position;
  root.rotation.y = asset.rotationY ?? 0;

  if (asset.scale !== undefined) {
    root.scaling.setAll(asset.scale);
  }

  for (const mesh of loaded.meshes) {
    if (asset.skipMeshNames?.includes(mesh.name)) {
      mesh.dispose();
      continue;
    }

    if (!mesh.parent) {
      mesh.parent = root;
    }

    if (mesh instanceof Mesh) {
      registerMesh(mesh, {
        shadows: true,
        collisions: true,
      }, rendering);
    }
  }
}

export async function loadSiteTwinAssets(
  scene: Scene,
  layout: ModuleLayout,
  rendering: RenderingServices,
): Promise<void> {
  const headZ = layout.minZ;

  await Promise.all([
    loadAsset(scene, rendering, {
      name: "site-twin-ponton",
      url: "/assets/ponton/ponton.glb",
      position: new Vector3(0, 0, headZ - 60),
      rotationY: Math.PI / 2,
      skipMeshNames: ["Agua"],
    }),
    loadAsset(scene, rendering, {
      name: "site-twin-flotador",
      url: "/assets/flotador/flotador.glb",
      position: new Vector3(-12, 0, headZ - 5),
    }),
    loadAsset(scene, rendering, {
      name: "site-twin-boya",
      url: "/assets/boya/boya.glb",
      position: new Vector3(12, 0, headZ - 8),
    }),
    loadAssetAssemblyFromUrl(
      scene,
      rendering,
      "/assets/assemblies/boya-contrapeso.json",
      new Vector3(22, 0, headZ - 8),
    ),
  ]);
}
