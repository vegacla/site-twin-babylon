import {
  Color3,
  Color4,
  DynamicTexture,
  Engine,
  Scene,
  StandardMaterial,
  Texture,
  Vector3,
} from "@babylonjs/core";

import { CameraController } from "../camera/create-camera-controller";

import { calculateModuleLayout } from "../module/module-layout";
import {
  defaultModuleConfig,
} from "../module/module-config";
import { buildModule } from "../module/build-module";

import {
  createWaterSurface,
  createWaterMaterial,
} from "../water/create-water-surface";
import type { WaterSurface } from "../water/water-surface";

import { createLighting } from "../environment/create-lighting";
import { createSky } from "../environment/create-sky";
import { createUnderwaterDome } from "../environment/create-underwater-dome";
import {
  MarineEnvironmentController,
} from "../environment/marine-environment-controller";
import defaultMarineEnvironmentConfig from "../environment/environment-config";

import { createMooringSystem } from "../mooring/create-mooring-system";
import { defaultMooringConfig } from "../mooring/mooring-config";

import { createFlatSeabed } from "../terrain/create-flat-seabed";

import { loadSiteTwinAssets } from "../assets/load-site-twin-assets";
import { AssemblyEditor } from "../editor/assembly-editor";

import { createStandardMaterial } from "../rendering/material-factory";
import { registerMesh } from "../rendering/render-registration";
import type { RenderingServices } from "../rendering/render-registration";

export interface BabylonApp {
  start(): void;
  dispose(): void;
}

export function createApp(
  canvas: HTMLCanvasElement,
): BabylonApp {
  const engine = new Engine(canvas, true, {
    adaptToDeviceRatio: true,
    preserveDrawingBuffer: false,
    stencil: true,
  });

  const scene = new Scene(engine);

  scene.useRightHandedSystem = true;
  scene.collisionsEnabled = true;
  scene.gravity = Vector3.Zero();

  scene.clearColor = new Color4(0.48, 0.72, 0.92, 1);
  scene.fogMode = Scene.FOGMODE_LINEAR;
  scene.fogColor.copyFromFloats(0.48, 0.72, 0.92);
  scene.fogStart = 220;
  scene.fogEnd = 520;

  /*
   * Layout del módulo.
   */

  const layout = calculateModuleLayout(
    defaultModuleConfig,
  );

  const seabedY = -100;
  const worldMargin =
    defaultMooringConfig.anchorDistance + 250;

  /*
   * Textura de red procedural.
   */

  const netTextureSize = 64;

  const netTexture = new DynamicTexture(
    "net-base-texture",
    { width: netTextureSize, height: netTextureSize },
    scene,
    false,
  );

  const netCtx = netTexture.getContext();

  netCtx.clearRect(
    0,
    0,
    netTextureSize,
    netTextureSize,
  );

  netCtx.strokeStyle = "rgba(235, 250, 255, 1)";
  netCtx.lineWidth = 16;

  netCtx.beginPath();

  netCtx.moveTo(netTextureSize / 2, 0);
  netCtx.lineTo(netTextureSize / 2, netTextureSize);
  netCtx.moveTo(0, netTextureSize / 2);
  netCtx.lineTo(netTextureSize, netTextureSize / 2);

  netCtx.stroke();

  netTexture.hasAlpha = true;
  netTexture.wrapU = Texture.WRAP_ADDRESSMODE;
  netTexture.wrapV = Texture.WRAP_ADDRESSMODE;
  netTexture.updateSamplingMode(
    Texture.NEAREST_SAMPLINGMODE,
  );

  netTexture.update();

  /*
   * Cámara.
   */

  const cameraController = new CameraController(
    canvas,
    scene,
    layout,
  );

  const camera = cameraController.camera;

  /*
   * Iluminación.
   */

  const lighting = createLighting(scene);

  /*
   * Cielo.
   */

  const sky = createSky(
    scene,
    lighting.sunDirection,
  );

  /*
   * Domo submarino.
   */

  const dome = createUnderwaterDome(scene);

  /*
   * Materiales.
   */

  const walkwayMaterial = createStandardMaterial(
    "walkway-material",
    new Color3(0.27, 0.3, 0.32),
    scene,
  );

  walkwayMaterial.specularColor = new Color3(
    0.38,
    0.38,
    0.38,
  );

  walkwayMaterial.specularPower = 48;

  const cageFrameMaterial = createStandardMaterial(
    "cage-frame-material",
    new Color3(0.95, 0.45, 0.04),
    scene,
  );

  const markerMaterial = createStandardMaterial(
    "marker-material",
    new Color3(0.95, 0.72, 0.05),
    scene,
  );

  /*
   * Agua.
   */

  const waterMat = createWaterMaterial(scene);

  const waterBounds = {
    width: layout.width + worldMargin * 2,
    length: layout.length + worldMargin * 2,
  };

  const waterSurface: WaterSurface =
    createWaterSurface({
      scene,
      material: waterMat,
      mode: "camera-follow",
      bounds: waterBounds,
      size: Math.max(
        waterBounds.width,
        waterBounds.length,
      ),
    });

  /*
   * Render services.
   */

  const rendering: RenderingServices = {
    shadows: lighting.shadows,
    waterMaterial: waterMat,
  };

  let assemblyEditor: AssemblyEditor | null = null;

  void loadSiteTwinAssets(scene, layout, rendering).then(
    (assembly) => {
      if (disposed) return;
      assemblyEditor = new AssemblyEditor(
        scene,
        assembly,
        camera,
        canvas,
      );
    },
  );

  /*
   * Fondo marino.
   */

  const seabed = createFlatSeabed({
    scene,
    layout,
    depth: seabedY,
    margin: worldMargin,
  });

  registerMesh(seabed.seabed, {
    water: "refraction",
    collisions: true,
    shadows: true,
  }, rendering);

  /*
   * Módulo (pasillos, jaulas, markers).
   */

  const moduleAssembly = buildModule({
    scene,
    layout,
    materials: {
      walkway: walkwayMaterial,
      cageFrame: cageFrameMaterial,
      marker: markerMaterial,
    },
    netTexture,
    shadows: lighting.shadows,
    thickness: 0.45,
  });

  for (const mesh of moduleAssembly.meshes) {
    if (
      mesh.isVisible &&
      !mesh.name.includes("-net") &&
      !mesh.name.includes("-rope")
    ) {
      registerMesh(mesh, {
        water: "refraction",
      }, rendering);
    }
  }

  /*
   * Sistema de fondeo.
   */

  const deadweightMaterial = createStandardMaterial(
    "deadweight-material",
    new Color3(0.22, 0.22, 0.24),
    scene,
  );

  deadweightMaterial.specularColor = new Color3(
    0.05,
    0.05,
    0.06,
  );

  deadweightMaterial.specularPower = 16;

  const cableMaterial = new StandardMaterial(
    "cable-material",
    scene,
  );

  cableMaterial.diffuseColor = new Color3(
    0.85,
    0.35,
    0.12,
  );

  cableMaterial.specularColor = new Color3(
    0.15,
    0.08,
    0.05,
  );

  cableMaterial.specularPower = 24;

  const mooring = createMooringSystem({
    scene,
    layout,
    seabedY,
    deadweightMaterial,
    cableMaterial,
    config: defaultMooringConfig,
  });

  for (const dw of mooring.deadweights) {
    registerMesh(dw, {
      shadows: true,
      collisions: true,
    }, rendering);
  }

  for (const c of mooring.cables) {
    registerMesh(c, {
      collisions: false,
      pickable: false,
    }, rendering);
  }

  /*
   * Controlador ambiental.
   */

  const environmentController =
    new MarineEnvironmentController({
      scene,
      ambient: lighting.ambient,
      sun: lighting.sun,
      shadows: lighting.shadows,
      sky,
      dome,
      water: waterMat,
      config: defaultMarineEnvironmentConfig,
    });

  /*
   * Loop de render.
   */

  scene.onBeforeRenderObservable.add(() => {
    const deltaSeconds =
      engine.getDeltaTime() / 1000;

    cameraController.update(deltaSeconds);
    waterSurface.update(camera, deltaSeconds);
    environmentController.update(
      camera.position,
    );
  });

  engine.runRenderLoop(() => {
    scene.render();
  });

  function handleResize(): void {
    engine.resize();
  }

  window.addEventListener("resize", handleResize);

  let disposed = false;

  return {
    start(): void {
      if (disposed) return;
      engine.runRenderLoop(() => scene.render());
    },

    dispose(): void {
      if (disposed) return;
      disposed = true;

      window.removeEventListener(
        "resize",
        handleResize,
      );

      cameraController.dispose();
      assemblyEditor?.dispose();
      waterSurface.dispose();
      environmentController.dispose();
      scene.dispose();
      engine.dispose();
    },
  };
}
