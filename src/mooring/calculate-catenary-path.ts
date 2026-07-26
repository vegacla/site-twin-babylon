import { Vector3 } from "@babylonjs/core";

export function calculateCablePath(
  start: Vector3,
  end: Vector3,
  sag: number,
  segments: number,
): Vector3[] {
  const path: Vector3[] = [];

  for (let i = 0; i <= segments; i += 1) {
    const t = i / segments;
    const x =
      start.x + (end.x - start.x) * t;
    const z =
      start.z + (end.z - start.z) * t;
    const straightY =
      start.y + (end.y - start.y) * t;
    const sagOffset =
      sag * 4 * t * (1 - t);
    const y = straightY - sagOffset;

    path.push(new Vector3(x, y, z));
  }

  return path;
}
