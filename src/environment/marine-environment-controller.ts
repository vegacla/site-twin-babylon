import {
  Color3,
  DirectionalLight,
  HemisphericLight,
  Scene,
  ShadowGenerator,
  Vector3,
} from "@babylonjs/core";

import { WaterMaterial } from "@babylonjs/materials";
import { SkyMaterial } from "@babylonjs/materials";

import type { MarineEnvironmentConfig } from "./environment-config";
import { computeMarineState } from "./marine-environment-state";
import type { UnderwaterDomeResult } from "./create-underwater-dome";
import type { SkyResult } from "./create-sky";

export interface EnvironmentDependencies {
  scene: Scene;
  ambient: HemisphericLight;
  sun: DirectionalLight;
  shadows: ShadowGenerator;
  sky: SkyResult;
  dome: UnderwaterDomeResult;
  water: WaterMaterial;
  config: MarineEnvironmentConfig;
}

export class MarineEnvironmentController {
  private readonly scene: Scene;
  private readonly ambient: HemisphericLight;
  private readonly sun: DirectionalLight;
  private readonly shadows: ShadowGenerator;
  private readonly sky: SkyResult;
  private readonly dome: UnderwaterDomeResult;
  private readonly water: WaterMaterial;
  private readonly config: MarineEnvironmentConfig;

  constructor(deps: EnvironmentDependencies) {
    this.scene = deps.scene;
    this.ambient = deps.ambient;
    this.sun = deps.sun;
    this.shadows = deps.shadows;
    this.sky = deps.sky;
    this.dome = deps.dome;
    this.water = deps.water;
    this.config = deps.config;
  }

  update(cameraPosition: Vector3): void {
    const state = computeMarineState(
      cameraPosition,
      this.config,
    );

    /*
     * Cúpula: seguir cámara en X y Z.
     */

    this.dome.mesh.position.x =
      cameraPosition.x;

    this.dome.mesh.position.z =
      cameraPosition.z;

    this.dome.material.diffuseColor =
      state.domeHorizonColor;

    /*
     * Cielo: opacidad según profundidad.
     */

    this.sky.material.luminance =
      1.1 * (1 - state.depthFactor);

    /*
     * Niebla.
     */

    this.scene.fogColor = state.fogColor;
    this.scene.fogStart = state.fogStart;
    this.scene.fogEnd = state.fogEnd;

    this.scene.clearColor = state.clearColor;

    /*
     * Luz ambiental.
     */

    this.ambient.diffuse = state.ambientDiffuse;

    this.ambient.groundColor =
      state.ambientGroundColor;

    this.ambient.intensity =
      state.ambientIntensity;

    /*
     * Sol: intensidad y color absorbidos con profundidad.
     */

    this.sun.intensity = state.sunIntensity;
    this.sun.diffuse = state.sunColor;

    /*
     * Sombras.
     */

    this.shadows.blurKernel =
      state.shadowBlurKernel;

    /*
     * Agua.
     */

    this.water.waterColor.copyFrom(
      Color3.Lerp(
        new Color3(0.02, 0.26, 0.4),
        new Color3(0.004, 0.05, 0.11),
        state.depthFactor,
      ),
    );

    this.water.colorBlendFactor =
      0.28 + 0.52 * state.depthFactor;
  }

  dispose(): void {
    this.sky.mesh.dispose();
    this.sky.material.dispose();
    this.dome.mesh.dispose();
    this.dome.material.dispose();
  }
}
