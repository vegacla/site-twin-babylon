import {
  Mesh,
  MeshBuilder,
  Scene,
  Vector3,
} from "@babylonjs/core";

import { SkyMaterial } from "@babylonjs/materials";

export interface SkyResult {
  mesh: Mesh;
  material: SkyMaterial;
}

export function createSky(
  scene: Scene,
  sunDirection: Vector3,
): SkyResult {
  const mesh = MeshBuilder.CreateBox(
    "sky",
    { size: 5000 },
    scene,
  );

  const material = new SkyMaterial(
    "sky-material",
    scene,
  );

  material.inclination = Math.acos(
    Math.max(0, Math.min(1, -sunDirection.y)),
  );

  material.azimuth = Math.atan2(
    -sunDirection.x,
    -sunDirection.z,
  );

  material.turbidity = 6;
  material.luminance = 1.1;
  material.rayleigh = 1.8;
  material.mieCoefficient = 0.005;
  material.mieDirectionalG = 0.8;

  mesh.material = material;
  mesh.isPickable = false;
  mesh.checkCollisions = false;
  mesh.infiniteDistance = true;

  return { mesh, material };
}
