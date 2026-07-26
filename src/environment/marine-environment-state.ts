import {
  Color3,
  Color4,
  Vector3,
} from "@babylonjs/core";

import type { MarineEnvironmentConfig } from "./environment-config";

export interface MarineEnvironmentState {
  depth: number;
  depthFactor: number;

  fogColor: Color3;
  fogStart: number;
  fogEnd: number;

  ambientDiffuse: Color3;
  ambientGroundColor: Color3;
  ambientIntensity: number;

  sunIntensity: number;
  sunColor: Color3;

  shadowBlurKernel: number;

  clearColor: Color4;

  domeTopColor: Color3;
  domeHorizonColor: Color3;
  domeDeepColor: Color3;
}

function smoothFactor(raw: number): number {
  return raw * raw * (3 - 2 * raw);
}

export function computeMarineState(
  cameraPos: Vector3,
  config: MarineEnvironmentConfig,
): MarineEnvironmentState {
  const depth = Math.max(
    0,
    config.waterSurfaceY - cameraPos.y,
  );

  const rawDepthFactor = Math.min(
    depth / config.maxTransitionDepth,
    1,
  );

  const t = smoothFactor(rawDepthFactor);

  return {
    depth,
    depthFactor: t,

    fogColor: Color3.Lerp(
      config.surfaceFogColor,
      config.deepFogColor,
      t,
    ),

    fogStart:
      config.surfaceFogStart +
      (config.deepFogStart -
        config.surfaceFogStart) *
        t,

    fogEnd:
      config.surfaceFogEnd +
      (config.deepFogEnd -
        config.surfaceFogEnd) *
        t,

    ambientDiffuse: Color3.Lerp(
      config.surfaceAmbientDiffuse,
      config.deepAmbientDiffuse,
      t,
    ),

    ambientGroundColor: Color3.Lerp(
      config.surfaceAmbientGroundColor,
      config.deepAmbientGroundColor,
      t,
    ),

    ambientIntensity:
      config.surfaceAmbientIntensity +
      (config.deepAmbientIntensity -
        config.surfaceAmbientIntensity) *
        t,

    sunColor: Color3.Lerp(
      config.surfaceSunColor,
      config.deepSunColor,
      t,
    ),

    sunIntensity:
      config.surfaceSunIntensity +
      (config.deepSunIntensity -
        config.surfaceSunIntensity) *
        t,

    shadowBlurKernel:
      config.surfaceShadowBlurKernel +
      (config.deepShadowBlurKernel -
        config.surfaceShadowBlurKernel) *
        t,

    clearColor: new Color4(
      ...Color3.Lerp(
        config.surfaceFogColor,
        config.deepFogColor,
        t,
      ).asArray(),
      1,
    ),

    domeTopColor: Color3.Lerp(
      config.domeTopSurface,
      config.domeTopDeep,
      t,
    ),

    domeHorizonColor: Color3.Lerp(
      config.domeHorizonSurface,
      config.domeHorizonDeep,
      t,
    ),

    domeDeepColor: Color3.Lerp(
      config.domeDeepSurface,
      config.domeDeepDeep,
      t,
    ),
  };
}
