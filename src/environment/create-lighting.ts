import {
  DirectionalLight,
  HemisphericLight,
  Scene,
  ShadowGenerator,
  Vector3,
} from "@babylonjs/core";

export interface LightingResult {
  ambient: HemisphericLight;
  sun: DirectionalLight;
  shadows: ShadowGenerator;
  sunDirection: Vector3;
}

export function createLighting(
  scene: Scene,
): LightingResult {
  const ambient = new HemisphericLight(
    "ambient",
    new Vector3(0, 1, 0),
    scene,
  );

  ambient.intensity = 0.72;
  ambient.groundColor.copyFromFloats(
    0.07,
    0.12,
    0.16,
  );

  const sunDirection = new Vector3(
    -0.45,
    -1,
    0.35,
  );

  sunDirection.normalize();

  const sun = new DirectionalLight(
    "sun",
    sunDirection,
    scene,
  );

  sun.position = sunDirection.scale(200);
  sun.intensity = 1.25;

  const shadows = new ShadowGenerator(
    2048,
    sun,
  );

  shadows.useBlurExponentialShadowMap = true;
  shadows.blurKernel = 16;

  return {
    ambient,
    sun,
    shadows,
    sunDirection,
  };
}
