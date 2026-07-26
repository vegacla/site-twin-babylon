import {
  Color3,
  StandardMaterial,
} from "@babylonjs/core";

export function createStandardMaterial(
  name: string,
  color: Color3,
  scene: import("@babylonjs/core").Scene,
): StandardMaterial {
  const mat = new StandardMaterial(name, scene);

  mat.diffuseColor = color;

  mat.specularColor = new Color3(
    0.08,
    0.08,
    0.08,
  );

  return mat;
}
