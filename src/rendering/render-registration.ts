import { Mesh, ShadowGenerator } from "@babylonjs/core";
import type { RenderTargetTexture } from "@babylonjs/core";

import type { WaterMaterial } from "@babylonjs/materials";

export type WaterRenderTarget =
  | "refraction"
  | "reflection"
  | "both";

export interface RenderRegistration {
  shadows?: boolean;
  water?: WaterRenderTarget;
  waterRefraction?: boolean;
  collisions?: boolean;
  pickable?: boolean;
}

export interface RenderingServices {
  shadows: ShadowGenerator;
  waterMaterial: WaterMaterial;
}

function addToRenderList(
  texture: RenderTargetTexture | null,
  mesh: Mesh,
): void {
  const renderList = texture?.renderList;

  if (!renderList || renderList.includes(mesh)) {
    return;
  }

  renderList.push(mesh);
}

export function registerMesh(
  mesh: Mesh,
  registration: RenderRegistration,
  services: RenderingServices,
): Mesh {
  if (registration.shadows) {
    services.shadows.addShadowCaster(mesh);
    mesh.receiveShadows = true;
  }

  const water =
    registration.water ??
    (registration.waterRefraction ? "both" : undefined);

  if (water === "both") {
    services.waterMaterial.addToRenderList(mesh);
  } else if (water === "refraction") {
    addToRenderList(
      services.waterMaterial.refractionTexture,
      mesh,
    );
  } else if (water === "reflection") {
    addToRenderList(
      services.waterMaterial.reflectionTexture,
      mesh,
    );
  }

  if (registration.collisions !== undefined) {
    mesh.checkCollisions = registration.collisions;
  }

  if (registration.pickable !== undefined) {
    mesh.isPickable = registration.pickable;
  }

  return mesh;
}
