import "@babylonjs/loaders/glTF";

import {
  Mesh,
  Quaternion,
  Scene,
  SceneLoader,
  TransformNode,
  Vector3,
} from "@babylonjs/core";

import { registerMesh } from "../rendering/render-registration";
import type { RenderingServices } from "../rendering/render-registration";

type Vector3Tuple = readonly [number, number, number];
type StretchAxis = "x" | "y" | "z";

export interface AssemblyInstanceSpec {
  id: string;
  asset: string;
  position?: Vector3Tuple;
  rotation?: Vector3Tuple;
  scale?: number | Vector3Tuple;
}

export interface AssemblyConnectionSpec {
  from: readonly [instanceId: string, connectorId: string];
  to: readonly [instanceId: string, connectorId: string];
  alignRotation?: boolean;
  offset?: Vector3Tuple;
}

export interface AssemblySpanSpec {
  instance: string;
  startConnector?: string;
  endConnector?: string;
  from: readonly [instanceId: string, connectorId: string];
  to: readonly [instanceId: string, connectorId: string];
  stretchAxis?: StretchAxis;
  alignRotation?: boolean;
  startOffset?: Vector3Tuple;
  endOffset?: Vector3Tuple;
}

export interface AssemblyRepeatedSpanSpec {
  id: string;
  asset: string;
  from: readonly [instanceId: string, connectorId: string];
  to: readonly [instanceId: string, connectorId: string];
  startConnector?: string;
  endConnector?: string;
  rotation?: Vector3Tuple;
}

export interface AssetAssemblySpec {
  instances: AssemblyInstanceSpec[];
  connections?: AssemblyConnectionSpec[];
  spans?: AssemblySpanSpec[];
  repeatedSpans?: AssemblyRepeatedSpanSpec[];
}

export interface LoadedAssemblyInstance {
  root: TransformNode;
  connectors: Map<string, TransformNode>;
}

export interface LoadedAssetAssembly {
  spec: AssetAssemblySpec;
  origin: Vector3;
  instances: Map<string, LoadedAssemblyInstance>;
}

function vectorFromTuple(
  value: Vector3Tuple | undefined,
): Vector3 {
  return value
    ? new Vector3(value[0], value[1], value[2])
    : Vector3.Zero();
}

function isVector3Tuple(
  value: number | Vector3Tuple | undefined,
): value is Vector3Tuple {
  return Array.isArray(value);
}

function connectorIdFromNodeName(name: string): string | null {
  return name.startsWith("CONNECTOR__")
    ? name.slice("CONNECTOR__".length)
    : null;
}

function worldRotationOf(node: TransformNode): Quaternion {
  const scale = Vector3.Zero();
  const rotation = Quaternion.Identity();
  const position = Vector3.Zero();

  node.computeWorldMatrix(true).decompose(
    scale,
    rotation,
    position,
  );

  return rotation.normalize();
}

async function loadAssemblyInstance(
  scene: Scene,
  rendering: RenderingServices,
  spec: AssemblyInstanceSpec,
  origin: Vector3,
): Promise<LoadedAssemblyInstance> {
  const loaded = await SceneLoader.ImportMeshAsync(
    "",
    spec.asset,
    "",
    scene,
  );

  const root = new TransformNode(spec.id, scene);

  root.position = origin.add(vectorFromTuple(spec.position));

  const rotation = vectorFromTuple(spec.rotation);
  root.rotation.set(rotation.x, rotation.y, rotation.z);

  if (isVector3Tuple(spec.scale)) {
    root.scaling.copyFrom(vectorFromTuple(spec.scale));
  } else if (spec.scale !== undefined) {
    root.scaling.setAll(spec.scale);
  }

  const connectors = new Map<string, TransformNode>();

  for (const node of loaded.transformNodes) {
    if (!node.parent) {
      node.parent = root;
    }

    const connectorId = connectorIdFromNodeName(node.name);
    if (connectorId) {
      connectors.set(connectorId, node);
    }
  }

  for (const mesh of loaded.meshes) {
    if (!mesh.parent) {
      mesh.parent = root;
    }

    const connectorId = connectorIdFromNodeName(mesh.name);
    if (connectorId) {
      connectors.set(connectorId, mesh);
    }

    if (mesh instanceof Mesh) {
      registerMesh(mesh, {
        shadows: true,
        collisions: true,
      }, rendering);
    }
  }

  root.computeWorldMatrix(true);

  return { root, connectors };
}

function getRequiredInstance(
  instances: Map<string, LoadedAssemblyInstance>,
  instanceId: string,
): LoadedAssemblyInstance {
  const instance = instances.get(instanceId);

  if (!instance) {
    throw new Error(`Assembly instance not found: ${instanceId}`);
  }

  return instance;
}

function getRequiredConnector(
  instance: LoadedAssemblyInstance,
  instanceId: string,
  connectorId: string,
): TransformNode {
  const connector = instance.connectors.get(connectorId);

  if (!connector) {
    throw new Error(
      `Connector not found: ${instanceId}.${connectorId}`,
    );
  }

  return connector;
}

function applyConnection(
  instances: Map<string, LoadedAssemblyInstance>,
  connection: AssemblyConnectionSpec,
): void {
  const [fromInstanceId, fromConnectorId] = connection.from;
  const [toInstanceId, toConnectorId] = connection.to;

  const fromInstance = getRequiredInstance(
    instances,
    fromInstanceId,
  );
  const toInstance = getRequiredInstance(
    instances,
    toInstanceId,
  );

  const fromConnector = getRequiredConnector(
    fromInstance,
    fromInstanceId,
    fromConnectorId,
  );
  const toConnector = getRequiredConnector(
    toInstance,
    toInstanceId,
    toConnectorId,
  );

  fromConnector.computeWorldMatrix(true);
  toConnector.computeWorldMatrix(true);

  if (connection.alignRotation !== false) {
    const fromRotation = worldRotationOf(fromConnector);
    const toRotation = worldRotationOf(toConnector);
    const rootRotation = worldRotationOf(toInstance.root);
    const deltaRotation = fromRotation.multiply(
      toRotation.invert(),
    );

    toInstance.root.rotationQuaternion =
      deltaRotation.multiply(rootRotation);
    toInstance.root.computeWorldMatrix(true);
    toConnector.computeWorldMatrix(true);
  }

  const delta = fromConnector
    .getAbsolutePosition()
    .add(vectorFromTuple(connection.offset))
    .subtract(toConnector.getAbsolutePosition());

  toInstance.root.position.addInPlace(delta);
  toInstance.root.computeWorldMatrix(true);
}

function scaleAxis(
  root: TransformNode,
  axis: StretchAxis,
  ratio: number,
): void {
  if (axis === "x") {
    root.scaling.x *= ratio;
  } else if (axis === "y") {
    root.scaling.y *= ratio;
  } else {
    root.scaling.z *= ratio;
  }
}

function alignVector(
  root: TransformNode,
  from: Vector3,
  to: Vector3,
): void {
  const deltaRotation = Quaternion.Identity();

  Quaternion.FromUnitVectorsToRef(
    from.normalize(),
    to.normalize(),
    deltaRotation,
  );

  root.rotationQuaternion = deltaRotation.multiply(
    worldRotationOf(root),
  );
  root.computeWorldMatrix(true);
}

function applySpan(
  instances: Map<string, LoadedAssemblyInstance>,
  span: AssemblySpanSpec,
): void {
  const spanInstance = getRequiredInstance(instances, span.instance);
  const startConnector = getRequiredConnector(
    spanInstance,
    span.instance,
    span.startConnector ?? "start",
  );
  const endConnector = getRequiredConnector(
    spanInstance,
    span.instance,
    span.endConnector ?? "end",
  );

  const [fromInstanceId, fromConnectorId] = span.from;
  const [toInstanceId, toConnectorId] = span.to;
  const fromConnector = getRequiredConnector(
    getRequiredInstance(instances, fromInstanceId),
    fromInstanceId,
    fromConnectorId,
  );
  const toConnector = getRequiredConnector(
    getRequiredInstance(instances, toInstanceId),
    toInstanceId,
    toConnectorId,
  );

  spanInstance.root.computeWorldMatrix(true);
  startConnector.computeWorldMatrix(true);
  endConnector.computeWorldMatrix(true);
  fromConnector.computeWorldMatrix(true);
  toConnector.computeWorldMatrix(true);

  const targetStart = fromConnector
    .getAbsolutePosition()
    .add(vectorFromTuple(span.startOffset));
  const targetEnd = toConnector
    .getAbsolutePosition()
    .add(vectorFromTuple(span.endOffset));
  const targetVector = targetEnd.subtract(targetStart);
  const currentVector = endConnector
    .getAbsolutePosition()
    .subtract(startConnector.getAbsolutePosition());
  const currentLength = currentVector.length();
  const targetLength = targetVector.length();

  if (currentLength === 0 || targetLength === 0) {
    return;
  }

  scaleAxis(
    spanInstance.root,
    span.stretchAxis ?? "z",
    targetLength / currentLength,
  );
  spanInstance.root.computeWorldMatrix(true);
  startConnector.computeWorldMatrix(true);
  endConnector.computeWorldMatrix(true);

  if (span.alignRotation !== false) {
    alignVector(
      spanInstance.root,
      endConnector
        .getAbsolutePosition()
        .subtract(startConnector.getAbsolutePosition()),
      targetVector,
    );
    startConnector.computeWorldMatrix(true);
  }

  spanInstance.root.position.addInPlace(
    targetStart.subtract(startConnector.getAbsolutePosition()),
  );
  spanInstance.root.computeWorldMatrix(true);
}

async function applyRepeatedSpan(
  scene: Scene,
  rendering: RenderingServices,
  instances: Map<string, LoadedAssemblyInstance>,
  span: AssemblyRepeatedSpanSpec,
): Promise<void> {
  const [fromInstanceId, fromConnectorId] = span.from;
  const [toInstanceId, toConnectorId] = span.to;
  const fromConnector = getRequiredConnector(
    getRequiredInstance(instances, fromInstanceId),
    fromInstanceId,
    fromConnectorId,
  );
  const toConnector = getRequiredConnector(
    getRequiredInstance(instances, toInstanceId),
    toInstanceId,
    toConnectorId,
  );
  const targetStart = fromConnector.getAbsolutePosition();
  const targetEnd = toConnector.getAbsolutePosition();
  const targetVector = targetEnd.subtract(targetStart);
  const targetLength = targetVector.length();

  if (targetLength === 0) {
    return;
  }

  const segment = await loadAssemblyInstance(
    scene,
    rendering,
    {
      id: `${span.id}-01`,
      asset: span.asset,
      rotation: span.rotation,
    },
    Vector3.Zero(),
  );
  const startConnector = getRequiredConnector(
    segment,
    segment.root.name,
    span.startConnector ?? "start",
  );
  const endConnector = getRequiredConnector(
    segment,
    segment.root.name,
    span.endConnector ?? "end",
  );
  const segmentVector = endConnector
    .getAbsolutePosition()
    .subtract(startConnector.getAbsolutePosition());
  const segmentLength = segmentVector.length();

  if (segmentLength === 0) {
    return;
  }

  const count = Math.max(1, Math.ceil(targetLength / segmentLength));
  const direction = targetVector.normalize();
  const step = targetLength / count;

  for (let index = 0; index < count; index += 1) {
    const current = index === 0
      ? segment
      : await loadAssemblyInstance(
        scene,
        rendering,
        {
          id: `${span.id}-${String(index + 1).padStart(2, "0")}`,
          asset: span.asset,
          rotation: span.rotation,
        },
        Vector3.Zero(),
      );
    const currentStart = getRequiredConnector(
      current,
      current.root.name,
      span.startConnector ?? "start",
    );
    const currentEnd = getRequiredConnector(
      current,
      current.root.name,
      span.endConnector ?? "end",
    );

    alignVector(
      current.root,
      currentEnd
        .getAbsolutePosition()
        .subtract(currentStart.getAbsolutePosition()),
      targetVector,
    );
    currentStart.computeWorldMatrix(true);
    current.root.position.addInPlace(
      targetStart
        .add(direction.scale(index * step))
        .subtract(currentStart.getAbsolutePosition()),
    );
    current.root.computeWorldMatrix(true);
  }
}

export async function loadAssetAssembly(
  scene: Scene,
  rendering: RenderingServices,
  assembly: AssetAssemblySpec,
  origin = Vector3.Zero(),
): Promise<LoadedAssetAssembly> {
  const instances = new Map<string, LoadedAssemblyInstance>();

  for (const instanceSpec of assembly.instances) {
    instances.set(
      instanceSpec.id,
      await loadAssemblyInstance(
        scene,
        rendering,
        instanceSpec,
        origin,
      ),
    );
  }

  for (const connection of assembly.connections ?? []) {
    applyConnection(instances, connection);
  }

  for (const span of assembly.spans ?? []) {
    applySpan(instances, span);
  }

  for (const span of assembly.repeatedSpans ?? []) {
    await applyRepeatedSpan(scene, rendering, instances, span);
  }

  return {
    spec: assembly,
    origin,
    instances,
  };
}

export async function loadAssetAssemblyFromUrl(
  scene: Scene,
  rendering: RenderingServices,
  url: string,
  origin = Vector3.Zero(),
): Promise<LoadedAssetAssembly> {
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(
      `Failed to load assembly ${url}: ${response.status}`,
    );
  }

  const assembly = (await response.json()) as AssetAssemblySpec;

  return loadAssetAssembly(scene, rendering, assembly, origin);
}
