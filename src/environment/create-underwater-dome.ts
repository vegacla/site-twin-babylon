import {
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
} from "@babylonjs/core";

export interface UnderwaterDomeResult {
  mesh: Mesh;
  material: StandardMaterial;
}

export function createUnderwaterDome(
  scene: Scene,
  radius = 600,
): UnderwaterDomeResult {
  const mesh = MeshBuilder.CreateSphere(
    "underwater-dome",
    {
      diameter: radius * 2,
      segments: 48,
      sideOrientation: Mesh.DEFAULTSIDE,
    },
    scene,
  );

  mesh.position.y = 0;
  mesh.isPickable = false;
  mesh.checkCollisions = false;
  mesh.receiveShadows = false;

  const material = new StandardMaterial(
    "dome-material",
    scene,
  );

  material.disableLighting = true;
  material.backFaceCulling = true;

  mesh.material = material;

  return { mesh, material };
}
