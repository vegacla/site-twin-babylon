import {
  Color3,
  DynamicTexture,
  Mesh,
  MeshBuilder,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  Texture,
  TransformNode,
  Vector3,
} from "@babylonjs/core";

import type { CageDefinition, ModuleLayout } from "./module-layout";

export interface CageAssembly {
  root: TransformNode;
  cages: {
    root: TransformNode;
    definition: CageDefinition;
    meshes: Mesh[];
  }[];
}

export interface CageBuildOptions {
  scene: Scene;
  layout: ModuleLayout;
  cageMaterial: StandardMaterial;
  netTexture: DynamicTexture;
  shadows: ShadowGenerator;
}

/*
 * Red procedural — textura base.
 */

const visibleNetSpacingMeters = 2;
const visibleNetColor = new Color3(0.92, 0.98, 1);
const waterClearance = 0.05;

function createNetMaterial(
  name: string,
  horizontalMeters: number,
  verticalMeters: number,
  netTexture: DynamicTexture,
  scene: Scene,
): StandardMaterial {
  const wallTex = netTexture.clone();
  wallTex.hasAlpha = true;
  wallTex.wrapU = Texture.WRAP_ADDRESSMODE;
  wallTex.wrapV = Texture.WRAP_ADDRESSMODE;

  const visualOpening = 1;

  wallTex.uScale = horizontalMeters / visualOpening;
  wallTex.vScale = verticalMeters / visualOpening;
  wallTex.updateSamplingMode(
    Texture.NEAREST_SAMPLINGMODE,
  );

  const mat = new StandardMaterial(
    `${name}-material`,
    scene,
  );

  mat.diffuseTexture = wallTex;
  mat.opacityTexture = wallTex;
  mat.useAlphaFromDiffuseTexture = true;
  mat.transparencyMode =
    StandardMaterial.MATERIAL_ALPHATEST;
  mat.alphaCutOff = 0.35;
  mat.alpha = 1;
  mat.diffuseColor.copyFromFloats(0.75, 0.86, 0.9);
  mat.emissiveColor.copyFromFloats(0.55, 0.72, 0.78);
  mat.backFaceCulling = false;
  mat.twoSidedLighting = true;
  mat.specularColor.copyFromFloats(0, 0, 0);

  return mat;
}

function createTubeBetween(
  name: string,
  start: Vector3,
  end: Vector3,
  diameter: number,
  material: StandardMaterial,
  scene: Scene,
  shadows: ShadowGenerator,
): Mesh {
  const tube = MeshBuilder.CreateTube(
    name,
    {
      path: [start, end],
      radius: diameter / 2,
      tessellation: 12,
      cap: Mesh.CAP_ALL,
    },
    scene,
  );

  tube.material = material;
  tube.checkCollisions = true;
  tube.receiveShadows = true;

  shadows.addShadowCaster(tube);

  return tube;
}

function createInvisibleCollider(
  name: string,
  position: Vector3,
  width: number,
  height: number,
  depth: number,
  scene: Scene,
): Mesh {
  const collider = MeshBuilder.CreateBox(
    name,
    { width, height, depth },
    scene,
  );

  collider.position = position;
  collider.isVisible = false;
  collider.isPickable = false;
  collider.checkCollisions = true;

  return collider;
}

function createVerticalNet(
  name: string,
  width: number,
  height: number,
  position: Vector3,
  rotationY: number,
  netTexture: DynamicTexture,
  scene: Scene,
  parent: TransformNode,
): Mesh[] {
  const net = MeshBuilder.CreatePlane(
    name,
    {
      width,
      height,
      sideOrientation: Mesh.DOUBLESIDE,
    },
    scene,
  );

  net.position = position;
  net.rotation.y = rotationY;
  net.material = createNetMaterial(
    name,
    width,
    height,
    netTexture,
    scene,
  );

  net.isVisible = false;
  net.isPickable = true;
  net.checkCollisions = false;
  net.parent = parent;

  const lines: Vector3[][] = [];

  for (
    let x = -width / 2;
    x <= width / 2;
    x += visibleNetSpacingMeters
  ) {
    lines.push([
      new Vector3(x, -height / 2, 0),
      new Vector3(x, height / 2, 0),
    ]);
  }

  for (
    let y = -height / 2;
    y <= height / 2;
    y += visibleNetSpacingMeters
  ) {
    lines.push([
      new Vector3(-width / 2, y, 0),
      new Vector3(width / 2, y, 0),
    ]);
  }

  const visibleNet = MeshBuilder.CreateLineSystem(
    `${name}-visible-lines`,
    { lines, useVertexAlpha: false },
    scene,
  );

  visibleNet.position = position;
  visibleNet.rotation.y = rotationY;
  visibleNet.color = visibleNetColor;
  visibleNet.isPickable = false;
  visibleNet.parent = parent;

  return [net, visibleNet];
}

export function createAllCages(
  options: CageBuildOptions,
): CageAssembly {
  const {
    scene,
    layout,
    cageMaterial,
    netTexture,
    shadows,
  } = options;

  const moduleConfig = {
    width: 40,
    length: 40,
    depth: 20,
  };

  const root = new TransformNode(
    "cages-root",
    scene,
  );

  const cages: CageAssembly["cages"] = [];

  for (const def of layout.cageDefinitions) {
    const cageRoot = new TransformNode(
      `cage-root-${def.id}`,
      scene,
    );

    cageRoot.parent = root;

    const halfW = moduleConfig.width / 2;
    const halfL = moduleConfig.length / 2;
    const depth = moduleConfig.depth;

    const frameY = 0.15 + waterClearance;
    const netTopY = -0.15;
    const netBottomY = -depth;
    const netMiddleY = (netTopY + netBottomY) / 2;
    const netHeight = netTopY - netBottomY;

    const nw = new Vector3(-halfW, frameY, -halfL);
    const ne = new Vector3(halfW, frameY, -halfL);
    const se = new Vector3(halfW, frameY, halfL);
    const sw = new Vector3(-halfW, frameY, halfL);

    const meshes: Mesh[] = [];

    /*
     * Marco flotante superior.
     */

    meshes.push(
      createTubeBetween(
        `${def.id}-frame-n`,
        nw,
        ne,
        0.45,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-frame-e`,
        ne,
        se,
        0.45,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-frame-s`,
        se,
        sw,
        0.45,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-frame-w`,
        sw,
        nw,
        0.45,
        cageMaterial,
        scene,
        shadows,
      ),
    );

    /*
     * Redes verticales y colliders.
     */

    meshes.push(
      ...createVerticalNet(
        `${def.id}-net-n`,
        moduleConfig.width,
        netHeight,
        new Vector3(0, netMiddleY, -halfL),
        0,
        netTexture,
        scene,
        cageRoot,
      ),
      createInvisibleCollider(
        `${def.id}-coll-n`,
        new Vector3(0, netMiddleY, -halfL),
        moduleConfig.width,
        netHeight,
        0.16,
        scene,
      ),
      ...createVerticalNet(
        `${def.id}-net-s`,
        moduleConfig.width,
        netHeight,
        new Vector3(0, netMiddleY, halfL),
        0,
        netTexture,
        scene,
        cageRoot,
      ),
      createInvisibleCollider(
        `${def.id}-coll-s`,
        new Vector3(0, netMiddleY, halfL),
        moduleConfig.width,
        netHeight,
        0.16,
        scene,
      ),
      ...createVerticalNet(
        `${def.id}-net-w`,
        moduleConfig.length,
        netHeight,
        new Vector3(-halfW, netMiddleY, 0),
        Math.PI / 2,
        netTexture,
        scene,
        cageRoot,
      ),
      createInvisibleCollider(
        `${def.id}-coll-w`,
        new Vector3(-halfW, netMiddleY, 0),
        0.16,
        netHeight,
        moduleConfig.length,
        scene,
      ),
      ...createVerticalNet(
        `${def.id}-net-e`,
        moduleConfig.length,
        netHeight,
        new Vector3(halfW, netMiddleY, 0),
        Math.PI / 2,
        netTexture,
        scene,
        cageRoot,
      ),
      createInvisibleCollider(
        `${def.id}-coll-e`,
        new Vector3(halfW, netMiddleY, 0),
        0.16,
        netHeight,
        moduleConfig.length,
        scene,
      ),
    );

    /*
     * Fondo horizontal de la red.
     */

    const bottomNetMat = createNetMaterial(
      `${def.id}-net-bottom`,
      moduleConfig.width,
      moduleConfig.length,
      netTexture,
      scene,
    );

    const bottomNet = MeshBuilder.CreateGround(
      `${def.id}-net-bottom`,
      {
        width: moduleConfig.width,
        height: moduleConfig.length,
        subdivisions: 1,
      },
      scene,
    );

    bottomNet.position = new Vector3(
      0,
      netBottomY,
      0,
    );

    bottomNet.material = bottomNetMat;
    bottomNet.isVisible = false;
    bottomNet.isPickable = true;
    bottomNet.checkCollisions = false;

    const bottomLines: Vector3[][] = [];

    for (
      let x = -halfW;
      x <= halfW;
      x += visibleNetSpacingMeters
    ) {
      bottomLines.push([
        new Vector3(x, 0, -halfL),
        new Vector3(x, 0, halfL),
      ]);
    }

    for (
      let z = -halfL;
      z <= halfL;
      z += visibleNetSpacingMeters
    ) {
      bottomLines.push([
        new Vector3(-halfW, 0, z),
        new Vector3(halfW, 0, z),
      ]);
    }

    const visibleBottom =
      MeshBuilder.CreateLineSystem(
        `${def.id}-net-bottom-lines`,
        {
          lines: bottomLines,
          useVertexAlpha: false,
        },
        scene,
      );

    visibleBottom.position =
      bottomNet.position;

    visibleBottom.color = visibleNetColor;
    visibleBottom.isPickable = false;
    visibleBottom.parent = cageRoot;

    meshes.push(bottomNet);
    meshes.push(visibleBottom);

    meshes.push(
      createInvisibleCollider(
        `${def.id}-coll-bottom`,
        new Vector3(0, netBottomY, 0),
        moduleConfig.width,
        0.16,
        moduleConfig.length,
        scene,
      ),
    );

    /*
     * Cabos verticales.
     */

    const bnw = new Vector3(
      -halfW,
      netBottomY,
      -halfL,
    );

    const bne = new Vector3(
      halfW,
      netBottomY,
      -halfL,
    );

    const bse = new Vector3(
      halfW,
      netBottomY,
      halfL,
    );

    const bsw = new Vector3(
      -halfW,
      netBottomY,
      halfL,
    );

    meshes.push(
      createTubeBetween(
        `${def.id}-rope-nw`,
        nw,
        bnw,
        0.09,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-rope-ne`,
        ne,
        bne,
        0.09,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-rope-se`,
        se,
        bse,
        0.09,
        cageMaterial,
        scene,
        shadows,
      ),
      createTubeBetween(
        `${def.id}-rope-sw`,
        sw,
        bsw,
        0.09,
        cageMaterial,
        scene,
        shadows,
      ),
    );

    /*
     * Asignar parent al TransformNode.
     */

    for (const mesh of meshes) {
      mesh.parent = cageRoot;
    }

    cageRoot.position = new Vector3(
      def.center.x,
      0,
      def.center.z,
    );

    cages.push({
      root: cageRoot,
      definition: def,
      meshes,
    });
  }

  return { root, cages };
}
