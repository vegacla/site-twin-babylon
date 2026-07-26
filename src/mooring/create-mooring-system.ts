import {
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
  Vector3,
} from "@babylonjs/core";

import type { ModuleLayout } from "../module/module-layout";
import type { MooringConfig } from "./mooring-config";
import { calculateCablePath } from "./calculate-catenary-path";

export interface MooringResult {
  deadweights: Mesh[];
  cables: Mesh[];
}

export interface MooringOptions {
  scene: Scene;
  layout: ModuleLayout;
  seabedY: number;
  deadweightMaterial: StandardMaterial;
  cableMaterial: StandardMaterial;
  config: MooringConfig;
}

export function createMooringSystem(
  options: MooringOptions,
): MooringResult {
  const {
    scene,
    layout,
    seabedY,
    deadweightMaterial,
    cableMaterial,
    config,
  } = options;

  const deadweightTopY =
    seabedY + config.deadweight.height;

  const cornerLabels = ["NW", "NE", "SE", "SW"];
  const deadweights: Mesh[] = [];
  const cables: Mesh[] = [];

  for (let i = 0; i < layout.corners.length; i += 1) {
    const corner = layout.corners[i];
    const label = cornerLabels[i];

    /*
     * Dirección diagonal hacia afuera desde la esquina.
     */

    const dir = corner
      .clone()
      .normalize();

    const deadweightCenter = new Vector3(
      corner.x +
        dir.x * config.anchorDistance,
      seabedY +
        config.deadweight.height / 2,
      corner.z +
        dir.z * config.anchorDistance,
    );

    const deadweightTop = new Vector3(
      deadweightCenter.x,
      deadweightTopY,
      deadweightCenter.z,
    );

    const deadweight = MeshBuilder.CreateBox(
      `deadweight-${label}`,
      {
        width: config.deadweight.width,
        height: config.deadweight.height,
        depth: config.deadweight.length,
      },
      scene,
    );

    deadweight.position = deadweightCenter;
    deadweight.material = deadweightMaterial;
    deadweight.checkCollisions = true;
    deadweight.receiveShadows = true;

    deadweights.push(deadweight);

    const cablePath = calculateCablePath(
      corner,
      deadweightTop,
      config.cable.sag,
      config.cable.segments,
    );

    const cable = MeshBuilder.CreateTube(
      `cable-${label}`,
      {
        path: cablePath,
        radius: config.cable.diameter / 2,
        tessellation: 10,
        cap: Mesh.CAP_ALL,
      },
      scene,
    );

    cable.material = cableMaterial;
    cable.checkCollisions = false;
    cable.isPickable = false;

    cables.push(cable);
  }

  return { deadweights, cables };
}
