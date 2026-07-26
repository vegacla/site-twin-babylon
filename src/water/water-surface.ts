import {
  Mesh,
  Scene,
  UniversalCamera,
  Vector3,
} from "@babylonjs/core";

export interface WaterSurface {
  readonly mesh: Mesh;

  update(camera: UniversalCamera, deltaSeconds: number): void;
  dispose(): void;
}

export type WaterMode =
  | "module-bounds"
  | "fixed-large"
  | "camera-follow";

export interface WaterBounds {
  width: number;
  length: number;
}

export interface WaterSurfaceOptions {
  scene: Scene;
  material: import("@babylonjs/materials").WaterMaterial;
  mode: WaterMode;
  waterLevel?: number;
  bounds?: WaterBounds;
  size?: number;
  margin?: number;
  step?: number;
}
