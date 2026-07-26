import { Vector3 } from "@babylonjs/core";

import type { ModuleConfig } from "./module-config";

export interface Position2D {
  x: number;
  z: number;
}

export interface CageDefinition {
  id: string;
  column: number;
  row: number;
  center: Position2D;
}

export interface WalkwayDefinition {
  name: string;
  x: number;
  z: number;
  width: number;
  length: number;
}

export interface ModuleLayout {
  width: number;
  length: number;
  minZ: number;
  maxZ: number;

  halfWidth: number;
  halfLength: number;

  cageDefinitions: CageDefinition[];
  walkwayDefinitions: WalkwayDefinition[];

  corners: Vector3[];
}

export function calculateModuleLayout(
  config: ModuleConfig,
): ModuleLayout {
  const {
    cages: c,
    walkways: w,
  } = config;

  const cageAreaWidth =
    c.columns * c.width +
    (c.columns - 1) * w.mainWidth;

  const totalWidth =
    cageAreaWidth + w.perimeterWidth * 2;

  const cageAreaLength =
    c.rows * c.length +
    (c.rows - 1) * w.secondaryWidth;

  const totalLength =
    cageAreaLength + w.perimeterWidth * 2;

  const rowPitch = c.length + w.secondaryWidth;
  const minZ = -totalLength / 2;
  const maxZ = totalLength / 2;

  /*
   * Definiciones de jaulas.
   */

  const cageDefinitions: CageDefinition[] = [];

  for (let col = 0; col < c.columns; col += 1) {
    const x =
      -cageAreaWidth / 2 +
      c.width / 2 +
      col * (c.width + w.mainWidth);

    for (let row = 0; row < c.rows; row += 1) {
      const z =
        minZ +
        w.perimeterWidth +
        c.length / 2 +
        row * rowPitch;

      cageDefinitions.push({
        id: `cage-${col}-${row}`,
        column: col,
        row,
        center: { x, z },
      });
    }
  }

  /*
   * Definiciones de pasillos.
   */

  const walkwayDefinitions: WalkwayDefinition[] = [];

  const perimeterX =
    cageAreaWidth / 2 +
    w.perimeterWidth / 2;

  walkwayDefinitions.push({
    name: "main-walkway",
    x: 0,
    z: 0,
    width: w.mainWidth,
    length: totalLength,
  });

  walkwayDefinitions.push({
    name: "left-perimeter-walkway",
    x: -perimeterX,
    z: 0,
    width: w.perimeterWidth,
    length: totalLength,
  });

  walkwayDefinitions.push({
    name: "right-perimeter-walkway",
    x: perimeterX,
    z: 0,
    width: w.perimeterWidth,
    length: totalLength,
  });

  walkwayDefinitions.push({
    name: "north-perimeter-walkway",
    x: 0,
    z: minZ + w.perimeterWidth / 2,
    width: totalWidth,
    length: w.perimeterWidth,
  });

  walkwayDefinitions.push({
    name: "south-perimeter-walkway",
    x: 0,
    z: maxZ - w.perimeterWidth / 2,
    width: totalWidth,
    length: w.perimeterWidth,
  });

  for (let i = 0; i < c.rows - 1; i += 1) {
    const z =
      minZ +
      w.perimeterWidth +
      c.length +
      w.secondaryWidth / 2 +
      i * rowPitch;

    walkwayDefinitions.push({
      name: `secondary-walkway-${i + 1}`,
      x: 0,
      z,
      width: totalWidth,
      length: w.secondaryWidth,
    });
  }

  /*
   * Cuatro esquinas del módulo (y = 0).
   */

  const halfW = totalWidth / 2;
  const halfL = totalLength / 2;

  const corners = [
    new Vector3(-halfW, 0, -halfL),
    new Vector3(halfW, 0, -halfL),
    new Vector3(halfW, 0, halfL),
    new Vector3(-halfW, 0, halfL),
  ];

  return {
    width: totalWidth,
    length: totalLength,
    minZ,
    maxZ,
    halfWidth: halfW,
    halfLength: halfL,
    cageDefinitions,
    walkwayDefinitions,
    corners,
  };
}
