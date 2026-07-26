import {
  Color3,
  Color4,
} from "@babylonjs/core";

export interface MarineEnvironmentConfig {
  waterSurfaceY: number;
  maxTransitionDepth: number;

  surfaceFogColor: Color3;
  surfaceFogStart: number;
  surfaceFogEnd: number;

  surfaceAmbientDiffuse: Color3;
  surfaceAmbientGroundColor: Color3;
  surfaceAmbientIntensity: number;

  surfaceSunColor: Color3;
  surfaceSunIntensity: number;
  surfaceShadowBlurKernel: number;

  deepFogColor: Color3;
  deepFogStart: number;
  deepFogEnd: number;

  deepAmbientDiffuse: Color3;
  deepAmbientGroundColor: Color3;
  deepAmbientIntensity: number;

  deepSunColor: Color3;
  deepSunIntensity: number;
  deepShadowBlurKernel: number;

  domeTopSurface: Color3;
  domeHorizonSurface: Color3;
  domeDeepSurface: Color3;

  domeTopDeep: Color3;
  domeHorizonDeep: Color3;
  domeDeepDeep: Color3;
}

const defaultMarineEnvironmentConfig: MarineEnvironmentConfig =
  {
    waterSurfaceY: 0,
    maxTransitionDepth: 100,

    surfaceFogColor: new Color3(0.48, 0.72, 0.92),
    surfaceFogStart: 220,
    surfaceFogEnd: 520,

    surfaceAmbientDiffuse: new Color3(1, 1, 1),
    surfaceAmbientGroundColor: new Color3(0.07, 0.12, 0.16),
    surfaceAmbientIntensity: 0.72,

    surfaceSunColor: new Color3(1, 0.96, 0.84),
    surfaceSunIntensity: 1.25,
    surfaceShadowBlurKernel: 16,

    deepFogColor: new Color3(0.01, 0.11, 0.17),
    deepFogStart: 25,
    deepFogEnd: 240,

    deepAmbientDiffuse: new Color3(0.25, 0.4, 0.55),
    deepAmbientGroundColor: new Color3(0.01, 0.04, 0.08),
    deepAmbientIntensity: 0.38,

    deepSunColor: new Color3(0.45, 0.65, 0.8),
    deepSunIntensity: 0.28,
    deepShadowBlurKernel: 32,

    domeTopSurface: new Color3(0.1, 0.4, 0.62),
    domeHorizonSurface: new Color3(0.04, 0.25, 0.45),
    domeDeepSurface: new Color3(0.02, 0.16, 0.32),

    domeTopDeep: new Color3(0.01, 0.08, 0.18),
    domeHorizonDeep: new Color3(0.008, 0.06, 0.14),
    domeDeepDeep: new Color3(0.004, 0.03, 0.08),
  };

export default defaultMarineEnvironmentConfig;
