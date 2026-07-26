import {
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
} from "@babylonjs/core";

import type { ModuleLayout } from "../module/module-layout";

export interface FlatSeabedResult {
  seabed: Mesh;
  moduleReference: Mesh;
}

export interface FlatSeabedOptions {
  scene: Scene;
  layout: ModuleLayout;
  depth: number;
  margin?: number;
  material?: StandardMaterial;
}

export function createFlatSeabed(
  options: FlatSeabedOptions,
): FlatSeabedResult {
  const {
    scene,
    layout,
    depth,
    margin = 400,
    material,
  } = options;

  const mat =
    material ??
    new StandardMaterial(
      "seabed-material",
      scene,
    );

  if (!material) {
    mat.diffuseColor = new Color3(
      0.17,
      0.21,
      0.14,
    );

    mat.specularColor = new Color3(
      0.08,
      0.08,
      0.08,
    );
  }

  const seabed = MeshBuilder.CreateGround(
    "seabed",
    {
      width: layout.width + margin * 2,
      height: layout.length + margin * 2,
      subdivisions: 1,
    },
    scene,
  );

  seabed.position.y = depth;
  seabed.material = mat;
  seabed.receiveShadows = true;
  seabed.checkCollisions = true;

  /*
   * Pizarra de referencia.
   */

  const refMat = new StandardMaterial(
    "module-reference-material",
    scene,
  );

  refMat.diffuseColor = new Color3(
    0.22,
    0.28,
    0.2,
  );

  refMat.alpha = 0.45;
  refMat.specularColor = Color3.Black();

  const moduleReference =
    MeshBuilder.CreateGround(
      "module-reference",
      {
        width: layout.width,
        height: layout.length,
        subdivisions: 1,
      },
      scene,
    );

  moduleReference.position.y = depth + 0.05;
  moduleReference.isPickable = false;
  moduleReference.material = refMat;

  return { seabed, moduleReference };
}
