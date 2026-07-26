import {
  Color3,
  DynamicTexture,
  Mesh,
  MeshBuilder,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  Vector3,
} from "@babylonjs/core";

import type { ModuleLayout } from "./module-layout";
import { createAllWalkways } from "./build-walkways";
import { createAllCages } from "./build-cages";

const waterClearance = 0.05;

export interface ModuleMaterials {
  walkway: StandardMaterial;
  cageFrame: StandardMaterial;
  marker: StandardMaterial;
}

export interface BuildModuleOptions {
  scene: Scene;
  layout: ModuleLayout;
  materials: ModuleMaterials;
  netTexture: DynamicTexture;
  shadows: ShadowGenerator;
  thickness: number;
}

export interface BuildModuleResult {
  meshes: Mesh[];
}

export function buildModule(
  options: BuildModuleOptions,
): BuildModuleResult {
  const {
    scene,
    layout,
    materials,
    netTexture,
    shadows,
    thickness,
  } = options;

  const meshes: Mesh[] = [];

  meshes.push(...createAllWalkways({
    scene,
    layout,
    material: materials.walkway,
    thickness,
    shadows,
  }));

  const cageAssembly = createAllCages({
    scene,
    layout,
    cageMaterial: materials.cageFrame,
    netTexture,
    shadows,
  });

  for (const cage of cageAssembly.cages) {
    meshes.push(...cage.meshes);
  }

  /*
   * Indicadores de extremos del pasillo principal.
   */

  const markerMat = materials.marker;

  function makeMarker(
    name: string,
    z: number,
  ): Mesh {
    const marker = MeshBuilder.CreateCylinder(
      name,
      {
        height: 2.2,
        diameter: 0.45,
        tessellation: 12,
      },
      scene,
    );

    marker.position = new Vector3(
      0,
      1.1 + waterClearance,
      z,
    );
    marker.material = markerMat;
    marker.checkCollisions = true;

    shadows.addShadowCaster(marker);

    return marker;
  }

  meshes.push(makeMarker(
    "north-marker",
    layout.minZ + 1.25,
  ));

  meshes.push(makeMarker(
    "south-marker",
    layout.maxZ - 1.25,
  ));

  return { meshes };
}
