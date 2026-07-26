import {
  Mesh,
  MeshBuilder,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  Vector3,
} from "@babylonjs/core";

import type { ModuleLayout } from "./module-layout";

const waterClearance = 0.05;

export interface WalkwayOptions {
  scene: Scene;
  layout: ModuleLayout;
  material: StandardMaterial;
  thickness: number;
  shadows: ShadowGenerator;
}

export function createAllWalkways(
  options: WalkwayOptions,
): Mesh[] {
  const {
    scene,
    layout,
    material,
    thickness,
    shadows,
  } = options;

  const meshes: Mesh[] = [];

  for (const def of layout.walkwayDefinitions) {
    const walkway = MeshBuilder.CreateBox(
      def.name,
      {
        width: def.width,
        height: thickness,
        depth: def.length,
      },
      scene,
    );

    walkway.position = new Vector3(
      def.x,
      thickness / 2 + waterClearance,
      def.z,
    );

    walkway.material = material;
    walkway.checkCollisions = true;
    walkway.receiveShadows = true;

    shadows.addShadowCaster(walkway);

    meshes.push(walkway);
  }

  return meshes;
}
