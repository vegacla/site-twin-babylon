import {
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  Texture,
  UniversalCamera,
  Vector2,
} from "@babylonjs/core";

import { WaterMaterial } from "@babylonjs/materials";

import type {
  WaterSurface,
  WaterSurfaceOptions,
} from "./water-surface";

function createWaterBumpTexture(
  scene: Scene,
  size: number,
): Texture {
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;

  const ctx = canvas.getContext("2d");

  if (!ctx) {
    throw new Error("No se pudo crear canvas 2D");
  }

  const imageData = ctx.createImageData(size, size);

  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      const v = Math.floor(
        ((Math.sin(x * 0.37 + y * 0.61) * 0.5 + 0.5) *
          200 +
          28),
      );

      const idx = (y * size + x) * 4;
      imageData.data[idx] = v;
      imageData.data[idx + 1] = v;
      imageData.data[idx + 2] = v;
      imageData.data[idx + 3] = 255;
    }
  }

  ctx.putImageData(imageData, 0, 0);

  return new Texture(
    canvas.toDataURL(),
    scene,
    false,
    false,
    Texture.NEAREST_SAMPLINGMODE,
  );
}

export function createWaterMaterial(
  scene: Scene,
): WaterMaterial {
  const bumpTexture = createWaterBumpTexture(scene, 128);

  const mat = new WaterMaterial("water-material", scene);

  mat.bumpTexture = bumpTexture;
  mat.windForce = 3;
  mat.waveLength = 0.6;
  mat.windDirection = new Vector2(0.4, -0.3);
  mat.waterColor = new Color3(0.02, 0.26, 0.4);
  mat.colorBlendFactor = 0.28;
  mat.backFaceCulling = false;

  return mat;
}

function buildMesh(
  name: string,
  scene: Scene,
  level: number,
  width: number,
  length: number,
  material: import("@babylonjs/core").Material,
): Mesh {
  const mesh = MeshBuilder.CreateGround(
    name,
    { width, height: length, subdivisions: 1 },
    scene,
  );

  mesh.position.y = level;
  mesh.isPickable = false;
  mesh.checkCollisions = false;
  mesh.material = material;

  return mesh;
}

export function createWaterSurface(
  options: WaterSurfaceOptions,
): WaterSurface {
  const {
    scene,
    material,
    mode,
    waterLevel = 0,
    bounds = { width: 200, length: 200 },
    size = 3000,
    margin = 400,
    step = 40,
  } = options;

  switch (mode) {
    case "fixed-large": {
      const mesh = buildMesh(
        "water-fixed-large",
        scene,
        waterLevel,
        size,
        size,
        material,
      );

      return {
        mesh,
        update: () => {},
        dispose: () => mesh.dispose(),
      };
    }

    case "camera-follow": {
      const mesh = buildMesh(
        "water-camera-follow",
        scene,
        waterLevel,
        size,
        size,
        material,
      );

      let lastX = 0;
      let lastZ = 0;

      return {
        mesh,

        update(camera: UniversalCamera) {
          const snappedX =
            Math.round(camera.position.x / step) * step;
          const snappedZ =
            Math.round(camera.position.z / step) * step;

          if (snappedX !== lastX || snappedZ !== lastZ) {
            mesh.position.x = snappedX;
            mesh.position.z = snappedZ;
            lastX = snappedX;
            lastZ = snappedZ;
          }
        },

        dispose: () => mesh.dispose(),
      };
    }

    case "module-bounds":
    default: {
      const width = bounds.width + margin * 2;
      const length = bounds.length + margin * 2;

      const mesh = buildMesh(
        "water-module-bounds",
        scene,
        waterLevel,
        width,
        length,
        material,
      );

      return {
        mesh,
        update: () => {},
        dispose: () => mesh.dispose(),
      };
    }
  }
}
