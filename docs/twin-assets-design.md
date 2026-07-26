# twin-assets

## 1. Objetivo

`twin-assets` es una aplicación web para convertir modelos físicos creados en Blender y exportados como GLB en activos digitales conectables.

Cada activo debe conservar sus dimensiones reales en unidades métricas y declarar explícitamente:

- cuáles son sus conectores propios;
- dónde están ubicados esos conectores;
- cómo están orientados;
- qué tipos de conectores externos acepta;
- qué tipos de activos pueden conectarse mediante cada conector;
- qué archivo GLB y qué manifiesto describen el activo publicado.

La responsabilidad principal de la aplicación no es construir módulos, jaulas ni centros completos. Su responsabilidad es definir correctamente activos físicos individuales y sus interfaces de conexión.

El resultado autoritativo de cada activo será:

```text
asset.glb
asset.json
```

Donde:

- `asset.glb` contiene la representación visual;
- `asset.json` contiene identidad, dimensiones, convenciones espaciales, conectores y reglas de compatibilidad.

---

## 2. Alcance funcional

La aplicación debe permitir:

1. crear un activo;
2. importar un archivo GLB;
3. validar que el archivo sea técnicamente utilizable;
4. comprobar que el modelo se encuentre en escala métrica real;
5. inspeccionar el modelo en un editor 3D;
6. importar conectores definidos previamente en Blender;
7. crear conectores manualmente sobre el modelo;
8. posicionar y orientar conectores;
9. asignar tipos técnicos a los conectores;
10. declarar qué conectores externos acepta cada conector propio;
11. declarar qué tipos de activos pueden conectarse;
12. probar visualmente dos conectores;
13. validar el activo;
14. publicar el GLB y su manifiesto.

---

## 3. Fuera de alcance inicial

El MVP no debe resolver todavía:

- simulación física;
- resistencia mecánica;
- cálculo estructural;
- deformación de redes;
- generación procedural de cabos o cadenas;
- composición persistente de centros;
- detección avanzada de colisiones;
- optimización automática compleja;
- LOD automático;
- edición de mallas;
- reparación automática de modelos mal escalados.

La aplicación debe detectar problemas de escala, orientación o estructura, pero no debe asumir que puede corregir con precisión un modelo técnicamente incorrecto.

---

## 4. Convenciones espaciales

Todos los activos deben respetar la misma convención:

```text
unidad: metro
eje vertical: Y
frente canónico: +Z
derecha: +X
handedness: right-handed
escala raíz: [1, 1, 1]
rotación raíz: [0, 0, 0, 1]
```

La regla fundamental es:

```text
1 unidad del GLB = 1 metro
```

El modelo debe venir desde Blender con sus medidas reales.

La aplicación debe calcular sus dimensiones finales y compararlas con las dimensiones declaradas por el usuario.

---

## 5. Flujo principal

```text
crear activo
    ↓
importar GLB
    ↓
inspeccionar estructura
    ↓
validar escala y orientación
    ↓
detectar conectores de Blender
    ↓
editar o crear conectores
    ↓
definir compatibilidades
    ↓
probar conexiones
    ↓
validar activo
    ↓
publicar asset.glb + asset.json
```

---

# 6. Arquitectura

## 6.1 Estilo arquitectónico

La aplicación debe separar claramente:

```text
interfaces
application
domain
infrastructure
```

Dependencias permitidas:

```text
interfaces ───────→ application
application ──────→ domain
infrastructure ───→ domain
infrastructure ───→ application ports
domain ───────────→ nada externo
```

El dominio no debe depender de:

- React;
- Three.js;
- TanStack Start;
- SQLite;
- Drizzle;
- filesystem;
- APIs HTTP;
- glTF Transform.

---

## 6.2 Estructura propuesta

```text
twin-assets/
├── apps/
│   └── web/
│       └── src/
│           ├── routes/
│           ├── features/
│           ├── server/
│           └── app/
│
├── packages/
│   ├── domain/
│   │   └── src/
│   │       ├── assets/
│   │       ├── connectors/
│   │       ├── compatibility/
│   │       ├── spatial/
│   │       ├── validation/
│   │       └── publication/
│   │
│   ├── application/
│   │   └── src/
│   │       ├── commands/
│   │       ├── queries/
│   │       ├── services/
│   │       ├── ports/
│   │       └── dto/
│   │
│   ├── contracts/
│   │   └── src/
│   │       ├── schemas/
│   │       ├── api/
│   │       └── manifests/
│   │
│   ├── three-editor/
│   │   └── src/
│   │       ├── scene/
│   │       ├── connectors/
│   │       ├── selection/
│   │       ├── transforms/
│   │       └── previews/
│   │
│   ├── gltf/
│   │   └── src/
│   │       ├── inspect/
│   │       ├── import-connectors/
│   │       ├── validate/
│   │       └── export/
│   │
│   ├── persistence/
│   │   └── src/
│   │       ├── sqlite/
│   │       ├── filesystem/
│   │       └── repositories/
│   │
│   └── shared/
│       └── src/
│
├── storage/
├── fixtures/
└── tooling/
```

---

# 7. Modelo de dominio

## 7.1 Entidad `Asset`

`Asset` representa un activo físico digital.

```ts
type AssetId = string
type AssetTypeId = string
type ConnectorId = string
type ConnectorTypeId = string
```

```ts
class Asset {
  private connectors: ConnectorDefinition[]
  private connectionRules: AllowedConnection[]

  constructor(
    readonly id: AssetId,
    private identity: AssetIdentity,
    private typeId: AssetTypeId,
    private sourceModel: SourceModel | null,
    private spatial: SpatialConvention,
    connectors: ConnectorDefinition[],
    connectionRules: AllowedConnection[],
    private status: AssetStatus,
  ) {
    this.connectors = [...connectors]
    this.connectionRules = [...connectionRules]
  }

  getConnectors(): readonly ConnectorDefinition[] {
    return this.connectors
  }

  getConnectionRules(): readonly AllowedConnection[] {
    return this.connectionRules
  }

  addConnector(connector: ConnectorDefinition): void {
    assertUniqueConnectorId(this.connectors, connector.id)
    this.connectors.push(connector)
  }

  updateConnector(connector: ConnectorDefinition): void {
    replaceConnector(this.connectors, connector)
  }

  removeConnector(connectorId: ConnectorId): void {
    assertConnectorHasNoRules(connectorId, this.connectionRules)
    this.connectors = this.connectors.filter(
      connector => connector.id !== connectorId,
    )
  }

  allowConnection(rule: AllowedConnection): void {
    assertConnectionRuleReferencesOwnConnector(rule, this.connectors)
    assertUniqueConnectionRule(this.connectionRules, rule)
    this.connectionRules.push(rule)
  }

  markValidated(): void {
    this.status = "validated"
  }

  markPublished(): void {
    if (this.status !== "validated") {
      throw new Error("Asset must be validated before publication")
    }

    this.status = "published"
  }
}
```

La clase debe proteger invariantes, pero no debe contener lógica de renderizado, persistencia ni lectura de archivos.

---

## 7.2 Identidad del activo

```ts
interface AssetIdentity {
  name: string
  description: string | null
  manufacturer: string | null
  model: string | null
}
```

---

## 7.3 Estado del activo

```ts
type AssetStatus =
  | "draft"
  | "model-imported"
  | "configured"
  | "validated"
  | "published"
```

---

## 7.4 Modelo fuente

```ts
interface SourceModel {
  originalFileName: string
  storagePath: string
  checksum: string
  byteSize: number
  dimensionsMeters: Dimensions3D
  statistics: ModelStatistics
}
```

```ts
interface Dimensions3D {
  width: number
  height: number
  depth: number
}
```

```ts
interface ModelStatistics {
  sceneCount: number
  nodeCount: number
  meshCount: number
  primitiveCount: number
  materialCount: number
  textureCount: number
  triangleCount: number
}
```

---

# 8. Modelo de conectores

## 8.1 Conector propio

Un conector representa una interfaz física presente en el activo.

```ts
interface ConnectorDefinition {
  id: ConnectorId
  name: string
  typeId: ConnectorTypeId
  transform: LocalTransform
  source: ConnectorSource
}
```

```ts
type ConnectorSource =
  | "blender-node"
  | "surface-pick"
  | "manual"
  | "generated"
```

---

## 8.2 Transformación local

```ts
interface LocalTransform {
  position: Vector3Tuple
  rotation: QuaternionTuple
}
```

```ts
type Vector3Tuple = readonly [number, number, number]
type QuaternionTuple = readonly [number, number, number, number]
```

La transformación siempre debe expresarse respecto de la raíz local del activo.

Nunca debe persistirse la transformación global de la escena del editor.

---

## 8.3 Convención de orientación

Cada conector debe utilizar:

```text
+Z = dirección de salida o acoplamiento
+Y = orientación superior
+X = dirección lateral
```

Esta convención permite alinear dos conectores de manera determinista.

---

## 8.4 Tipo de conector

```ts
interface ConnectorType {
  id: ConnectorTypeId
  name: string
  description: string | null
}
```

Ejemplos:

```text
walkway-end
walkway-mount
railing-mount
mooring-eye
shackle-bow
shackle-pin
rope-terminal
chain-terminal
net-attachment
equipment-mount
```

El tipo expresa la función física del conector.

No debe confundirse con el nombre local del conector.

---

# 9. Compatibilidad

## 9.1 Regla concreta de conexión

```ts
interface AllowedConnection {
  ownConnectorId: ConnectorId
  externalAssetTypeId: AssetTypeId
  externalConnectorTypeId: ConnectorTypeId
}
```

La regla significa:

```text
este conector propio
puede conectarse con
un activo externo de este tipo
mediante un conector externo de este tipo
```

Ejemplo:

```json
{
  "ownConnectorId": "left-end",
  "externalAssetTypeId": "floating-ring",
  "externalConnectorTypeId": "walkway-mount"
}
```

---

## 9.2 Compatibilidad global entre tipos

Puede existir además un catálogo general:

```ts
interface ConnectorCompatibility {
  typeA: ConnectorTypeId
  typeB: ConnectorTypeId
  bidirectional: boolean
}
```

La compatibilidad global define relaciones normalmente válidas.

Las reglas del activo pueden restringirlas todavía más.

---

## 9.3 Resultado de compatibilidad

```ts
type CompatibilityResult =
  | {
      compatible: true
      rule: AllowedConnection
    }
  | {
      compatible: false
      reason:
        | "own-connector-not-found"
        | "external-asset-type-not-allowed"
        | "external-connector-type-not-allowed"
        | "connector-types-incompatible"
    }
```

---

# 10. Value objects

## 10.1 `SpatialConvention`

```ts
interface SpatialConvention {
  unit: "meter"
  upAxis: "Y"
  forwardAxis: "Z"
  handedness: "right"
}
```

Debe existir una única convención canónica compartida por toda la plataforma.

---

## 10.2 `AssetDimensions`

```ts
class AssetDimensions {
  constructor(
    readonly width: number,
    readonly height: number,
    readonly depth: number,
  ) {
    assertPositiveFinite(width, "width")
    assertPositiveFinite(height, "height")
    assertPositiveFinite(depth, "depth")
  }
}
```

---

## 10.3 `ConnectorTransform`

```ts
class ConnectorTransform {
  constructor(
    readonly position: Vector3Tuple,
    readonly rotation: QuaternionTuple,
  ) {
    assertFiniteVector3(position)
    assertNormalizedQuaternion(rotation)
  }
}
```

---

# 11. Funciones puras del dominio

Las operaciones matemáticas y de validación deben implementarse como funciones puras.

## 11.1 Validar vectores

```ts
function isFiniteVector3(value: Vector3Tuple): boolean {
  return value.every(Number.isFinite)
}
```

---

## 11.2 Validar quaternion

```ts
function quaternionLength(
  quaternion: QuaternionTuple,
): number {
  const [x, y, z, w] = quaternion

  return Math.sqrt(
    x * x +
    y * y +
    z * z +
    w * w,
  )
}
```

```ts
function isNormalizedQuaternion(
  quaternion: QuaternionTuple,
  epsilon = 1e-5,
): boolean {
  return Math.abs(quaternionLength(quaternion) - 1) <= epsilon
}
```

---

## 11.3 Buscar conector

```ts
function findConnector(
  connectors: readonly ConnectorDefinition[],
  connectorId: ConnectorId,
): ConnectorDefinition | null {
  return connectors.find(
    connector => connector.id === connectorId,
  ) ?? null
}
```

---

## 11.4 Validar compatibilidad

```ts
function evaluateConnectionCompatibility(
  ownConnector: ConnectorDefinition,
  externalAssetTypeId: AssetTypeId,
  externalConnector: ConnectorDefinition,
  rules: readonly AllowedConnection[],
  globalCompatibilities: readonly ConnectorCompatibility[],
): CompatibilityResult {
  const assetRule = rules.find(rule =>
    rule.ownConnectorId === ownConnector.id &&
    rule.externalAssetTypeId === externalAssetTypeId &&
    rule.externalConnectorTypeId === externalConnector.typeId
  )

  if (!assetRule) {
    return {
      compatible: false,
      reason: "external-connector-type-not-allowed",
    }
  }

  const globallyCompatible = globalCompatibilities.some(rule =>
    connectorTypesMatch(
      ownConnector.typeId,
      externalConnector.typeId,
      rule,
    )
  )

  if (!globallyCompatible) {
    return {
      compatible: false,
      reason: "connector-types-incompatible",
    }
  }

  return {
    compatible: true,
    rule: assetRule,
  }
}
```

---

## 11.5 Detectar IDs duplicados

```ts
function findDuplicateConnectorIds(
  connectors: readonly ConnectorDefinition[],
): ConnectorId[] {
  const seen = new Set<ConnectorId>()
  const duplicates = new Set<ConnectorId>()

  for (const connector of connectors) {
    if (seen.has(connector.id)) {
      duplicates.add(connector.id)
    }

    seen.add(connector.id)
  }

  return [...duplicates]
}
```

---

## 11.6 Validar referencias

```ts
function findBrokenConnectionRules(
  connectors: readonly ConnectorDefinition[],
  rules: readonly AllowedConnection[],
): AllowedConnection[] {
  const connectorIds = new Set(
    connectors.map(connector => connector.id),
  )

  return rules.filter(
    rule => !connectorIds.has(rule.ownConnectorId),
  )
}
```

---

## 11.7 Comparar dimensiones

```ts
interface DimensionDifference {
  axis: "width" | "height" | "depth"
  expected: number
  measured: number
  absoluteDifference: number
  relativeDifference: number
}
```

```ts
function compareDimensions(
  expected: Dimensions3D,
  measured: Dimensions3D,
): DimensionDifference[] {
  return (["width", "height", "depth"] as const).map(axis => {
    const absoluteDifference = Math.abs(
      expected[axis] - measured[axis],
    )

    return {
      axis,
      expected: expected[axis],
      measured: measured[axis],
      absoluteDifference,
      relativeDifference:
        absoluteDifference / expected[axis],
    }
  })
}
```

---

## 11.8 Validar plausibilidad métrica

```ts
function validateMetricDimensions(
  dimensions: Dimensions3D,
  limits: {
    minimumMeters: number
    maximumMeters: number
  },
): ValidationIssue[] {
  const issues: ValidationIssue[] = []

  for (const [axis, value] of Object.entries(dimensions)) {
    if (!Number.isFinite(value) || value <= 0) {
      issues.push({
        code: "invalid-dimension",
        severity: "error",
        path: `dimensions.${axis}`,
        message: "Dimension must be a positive finite number",
      })
      continue
    }

    if (
      value < limits.minimumMeters ||
      value > limits.maximumMeters
    ) {
      issues.push({
        code: "suspicious-dimension",
        severity: "warning",
        path: `dimensions.${axis}`,
        message: "Dimension is outside the configured expected range",
      })
    }
  }

  return issues
}
```

---

# 12. Alineación de conectores

## 12.1 Objetivo

La aplicación debe poder previsualizar cómo quedaría un activo externo al conectar uno de sus conectores con un conector propio.

La transformación conceptual es:

```text
world(assetB)
=
world(connectorA)
× matingRotation
× inverse(local(connectorB))
```

---

## 12.2 Función pura conceptual

La matemática debe estar desacoplada de Three.js.

```ts
interface Matrix4Value {
  elements: readonly number[]
}
```

```ts
function calculateAssetConnectionTransform(
  targetConnectorWorld: Matrix4Value,
  sourceConnectorLocal: Matrix4Value,
  matingRotation: Matrix4Value,
  math: MatrixMath,
): Matrix4Value {
  return math.multiply(
    math.multiply(
      targetConnectorWorld,
      matingRotation,
    ),
    math.inverse(sourceConnectorLocal),
  )
}
```

```ts
interface MatrixMath {
  multiply(
    left: Matrix4Value,
    right: Matrix4Value,
  ): Matrix4Value

  inverse(matrix: Matrix4Value): Matrix4Value
}
```

Three.js debe actuar solamente como adaptador de matrices.

---

## 12.3 Giro de acoplamiento

Si ambos conectores usan `+Z` como dirección de salida, al conectarlos deben quedar enfrentados:

```text
forwardA = -forwardB
upA ≈ upB
```

Normalmente esto requiere una rotación de 180 grados sobre el eje vertical local.

La aplicación debe encapsular esta regla y no dispersar matrices manuales por los componentes React.

---

# 13. Validación del activo

## 13.1 Modelo de validación

```ts
interface ValidationIssue {
  code: string
  severity: "error" | "warning"
  path: string | null
  message: string
  context?: Record<string, unknown>
}
```

```ts
interface AssetValidationReport {
  valid: boolean
  issues: ValidationIssue[]
}
```

---

## 13.2 Validadores

```ts
interface AssetValidator {
  validate(asset: AssetSnapshot): ValidationIssue[]
}
```

Validadores recomendados:

```text
SourceModelValidator
SpatialConventionValidator
DimensionsValidator
ConnectorIdValidator
ConnectorTransformValidator
ConnectorTypeValidator
ConnectionRuleValidator
PublicationValidator
```

---

## 13.3 Composición de validadores

```ts
function validateAsset(
  asset: AssetSnapshot,
  validators: readonly AssetValidator[],
): AssetValidationReport {
  const issues = validators.flatMap(
    validator => validator.validate(asset),
  )

  return {
    valid: issues.every(
      issue => issue.severity !== "error",
    ),
    issues,
  }
}
```

---

# 14. Casos de uso

Los casos de uso pertenecen a la capa `application`.

## 14.1 Crear activo

```ts
interface CreateAssetCommand {
  name: string
  typeId: AssetTypeId
  description?: string
}
```

```ts
class CreateAsset {
  constructor(
    private readonly assets: AssetRepository,
    private readonly ids: IdGenerator,
  ) {}

  async execute(command: CreateAssetCommand): Promise<AssetId> {
    const asset = createDraftAsset(
      this.ids.next(),
      command,
    )

    await this.assets.save(asset)

    return asset.id
  }
}
```

---

## 14.2 Importar GLB

```ts
interface ImportGlbCommand {
  assetId: AssetId
  temporaryFilePath: string
  originalFileName: string
}
```

```ts
class ImportGlb {
  constructor(
    private readonly assets: AssetRepository,
    private readonly modelStorage: ModelStorage,
    private readonly inspector: GltfInspector,
  ) {}

  async execute(command: ImportGlbCommand): Promise<void> {
    const asset = await this.assets.getRequired(command.assetId)

    const storedModel = await this.modelStorage.store(
      command.temporaryFilePath,
      command.originalFileName,
    )

    const inspection = await this.inspector.inspect(
      storedModel.path,
    )

    asset.setSourceModel(
      mapInspectionToSourceModel(storedModel, inspection),
    )

    await this.assets.save(asset)
  }
}
```

---

## 14.3 Importar conectores desde Blender

```ts
interface ImportedConnector {
  nodeName: string
  transform: LocalTransform
}
```

```ts
interface ConnectorNodeImporter {
  importFromModel(
    modelPath: string,
  ): Promise<ImportedConnector[]>
}
```

Convención recomendada:

```text
CONNECTOR__{connector-id}
```

Ejemplo:

```text
CONNECTOR__left-end
CONNECTOR__right-end
CONNECTOR__mooring-eye-01
```

---

## 14.4 Crear conector manual

```ts
interface AddConnectorCommand {
  assetId: AssetId
  connector: ConnectorDefinition
}
```

```ts
class AddConnector {
  constructor(
    private readonly assets: AssetRepository,
  ) {}

  async execute(command: AddConnectorCommand): Promise<void> {
    const asset = await this.assets.getRequired(command.assetId)

    asset.addConnector(command.connector)

    await this.assets.save(asset)
  }
}
```

---

## 14.5 Definir conexión permitida

```ts
interface AllowConnectionCommand {
  assetId: AssetId
  rule: AllowedConnection
}
```

```ts
class AllowConnection {
  constructor(
    private readonly assets: AssetRepository,
    private readonly assetTypes: AssetTypeCatalog,
    private readonly connectorTypes: ConnectorTypeCatalog,
  ) {}

  async execute(
    command: AllowConnectionCommand,
  ): Promise<void> {
    const asset = await this.assets.getRequired(command.assetId)

    await assertExternalTypesExist(
      command.rule,
      this.assetTypes,
      this.connectorTypes,
    )

    asset.allowConnection(command.rule)

    await this.assets.save(asset)
  }
}
```

---

## 14.6 Validar activo

```ts
class ValidateAsset {
  constructor(
    private readonly assets: AssetRepository,
    private readonly validators: readonly AssetValidator[],
  ) {}

  async execute(assetId: AssetId): Promise<AssetValidationReport> {
    const asset = await this.assets.getRequired(assetId)

    const report = validateAsset(
      asset.toSnapshot(),
      this.validators,
    )

    if (report.valid) {
      asset.markValidated()
      await this.assets.save(asset)
    }

    return report
  }
}
```

---

## 14.7 Publicar activo

```ts
class PublishAsset {
  constructor(
    private readonly assets: AssetRepository,
    private readonly publisher: AssetPublisher,
  ) {}

  async execute(assetId: AssetId): Promise<PublishedAsset> {
    const asset = await this.assets.getRequired(assetId)

    const published = await this.publisher.publish(
      asset.toSnapshot(),
    )

    asset.markPublished()
    await this.assets.save(asset)

    return published
  }
}
```

---

# 15. Puertos de aplicación

## 15.1 Repositorio de activos

```ts
interface AssetRepository {
  getById(id: AssetId): Promise<Asset | null>
  getRequired(id: AssetId): Promise<Asset>
  save(asset: Asset): Promise<void>
  delete(id: AssetId): Promise<void>
}
```

---

## 15.2 Almacenamiento de modelos

```ts
interface ModelStorage {
  store(
    sourcePath: string,
    originalFileName: string,
  ): Promise<StoredModel>

  getPath(reference: string): Promise<string>

  delete(reference: string): Promise<void>
}
```

---

## 15.3 Inspector glTF

```ts
interface GltfInspector {
  inspect(modelPath: string): Promise<GltfInspection>
}
```

---

## 15.4 Publicador

```ts
interface AssetPublisher {
  publish(
    asset: AssetSnapshot,
  ): Promise<PublishedAsset>
}
```

---

## 15.5 Catálogos

```ts
interface AssetTypeCatalog {
  exists(typeId: AssetTypeId): Promise<boolean>
  list(): Promise<AssetTypeDefinition[]>
}
```

```ts
interface ConnectorTypeCatalog {
  exists(typeId: ConnectorTypeId): Promise<boolean>
  list(): Promise<ConnectorType[]>
}
```

---

# 16. Adaptadores de infraestructura

## 16.1 SQLite

SQLite debe almacenar:

- identidad del activo;
- tipo;
- estado;
- referencia al GLB;
- dimensiones;
- conectores;
- reglas de conexión;
- validaciones;
- publicación.

No debe almacenar el GLB como BLOB.

---

## 16.2 Filesystem

Estructura propuesta:

```text
storage/
└── assets/
    └── {asset-id}/
        ├── source/
        │   └── original.glb
        ├── workspace/
        │   ├── inspection.json
        │   └── thumbnail.webp
        └── published/
            ├── asset.glb
            └── asset.json
```

---

## 16.3 Three.js

Three.js debe encargarse de:

- cargar y visualizar GLB;
- raycasting;
- mostrar ejes;
- mostrar conectores;
- manipular gizmos;
- calcular matrices de preview;
- representar una conexión de prueba.

No debe contener reglas de negocio.

---

# 17. Editor 3D

## 17.1 Componentes principales

```text
AssetEditor
├── ModelViewport
├── SceneToolbar
├── HierarchyPanel
├── ConnectorList
├── ConnectorInspector
├── CompatibilityEditor
├── DimensionsPanel
├── ValidationPanel
└── ConnectionPreview
```

---

## 17.2 Estado del editor

El estado efímero del editor puede manejarse con Zustand.

```ts
interface AssetEditorState {
  selectedNodeId: string | null
  selectedConnectorId: ConnectorId | null
  tool: EditorTool
  transformMode: "translate" | "rotate"
  snapMode: SnapMode
  showGrid: boolean
  showBounds: boolean
  showConnectorAxes: boolean
}
```

No debe duplicar el activo completo como estado paralelo no sincronizado.

TanStack Query debe mantener el estado persistido del servidor.

Zustand debe mantener solamente la interacción temporal del editor.

---

## 17.3 Herramientas de creación de conectores

### Desde Blender

Se detectan nodos con nombres reservados.

### Mediante raycasting

El usuario selecciona un punto sobre la geometría.

### Mediante coordenadas

El usuario introduce posición y rotación exactas.

### Desde origen de nodo

Se reutiliza la transformación de un nodo existente.

### Mediante duplicación o espejo

Se crea un nuevo conector a partir de otro.

---

## 17.4 Snapping

```ts
type SnapMode =
  | "none"
  | "surface"
  | "vertex"
  | "edge-center"
  | "face-center"
  | "node-origin"
  | "bounds-center"
```

El snapping es una herramienta del editor.

El resultado final siempre debe persistirse como una transformación local explícita.

---

# 18. Contratos JSON

## 18.1 Manifiesto publicado

```ts
interface AssetManifest {
  schemaVersion: string

  id: AssetId
  name: string
  assetTypeId: AssetTypeId

  spatial: SpatialConvention

  model: {
    file: string
    checksum: string
    dimensionsMeters: Dimensions3D
  }

  connectors: ConnectorDefinition[]

  allowedConnections: AllowedConnection[]
}
```

---

## 18.2 Ejemplo

```json
{
  "schemaVersion": "1.0.0",
  "id": "walkway-standard-1200",
  "name": "Pasillo estándar 1,2 m",
  "assetTypeId": "walkway",
  "spatial": {
    "unit": "meter",
    "upAxis": "Y",
    "forwardAxis": "Z",
    "handedness": "right"
  },
  "model": {
    "file": "asset.glb",
    "checksum": "sha256:...",
    "dimensionsMeters": {
      "width": 1.2,
      "height": 0.25,
      "depth": 3
    }
  },
  "connectors": [
    {
      "id": "left-end",
      "name": "Extremo izquierdo",
      "typeId": "walkway-end",
      "source": "blender-node",
      "transform": {
        "position": [-0.6, 0, 0],
        "rotation": [0, 0, 0, 1]
      }
    }
  ],
  "allowedConnections": [
    {
      "ownConnectorId": "left-end",
      "externalAssetTypeId": "floating-ring",
      "externalConnectorTypeId": "walkway-mount"
    }
  ]
}
```

---

# 19. Esquemas Zod

Los contratos de entrada y salida deben validarse con Zod.

```ts
const vector3Schema = z.tuple([
  z.number().finite(),
  z.number().finite(),
  z.number().finite(),
])
```

```ts
const quaternionSchema = z
  .tuple([
    z.number().finite(),
    z.number().finite(),
    z.number().finite(),
    z.number().finite(),
  ])
  .refine(isNormalizedQuaternion, {
    message: "Quaternion must be normalized",
  })
```

```ts
const connectorDefinitionSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  typeId: z.string().min(1),
  source: z.enum([
    "blender-node",
    "surface-pick",
    "manual",
    "generated",
  ]),
  transform: z.object({
    position: vector3Schema,
    rotation: quaternionSchema,
  }),
})
```

---

# 20. Diseño de API

## Consultas

```text
GET /api/assets
GET /api/assets/:assetId
GET /api/assets/:assetId/connectors
GET /api/asset-types
GET /api/connector-types
GET /api/assets/:assetId/validation
```

## Comandos

```text
POST   /api/assets
POST   /api/assets/:assetId/model
POST   /api/assets/:assetId/connectors
PATCH  /api/assets/:assetId/connectors/:connectorId
DELETE /api/assets/:assetId/connectors/:connectorId
POST   /api/assets/:assetId/connection-rules
DELETE /api/assets/:assetId/connection-rules/:ruleId
POST   /api/assets/:assetId/validate
POST   /api/assets/:assetId/publish
```

---

# 21. Pruebas

## 21.1 Unitarias

Probar funciones puras:

- normalización de quaternion;
- detección de IDs duplicados;
- validación de reglas;
- comparación de dimensiones;
- compatibilidad;
- serialización;
- cálculo de transformaciones;
- validación de convenciones espaciales.

---

## 21.2 Dominio

Probar invariantes:

- no agregar dos conectores con el mismo ID;
- no eliminar un conector utilizado por una regla;
- no publicar un activo no validado;
- no crear una regla hacia un conector propio inexistente;
- no aceptar transformaciones no finitas;
- no aceptar quaternions inválidos.

---

## 21.3 Integración

Probar:

- almacenamiento de GLB;
- inspección glTF;
- importación de nodos de Blender;
- persistencia SQLite;
- publicación de `asset.json`;
- copia de `asset.glb`;
- recarga completa del activo.

---

## 21.4 End-to-end

Flujo mínimo:

```text
crear activo
→ importar GLB
→ crear conector
→ definir compatibilidad
→ validar
→ publicar
```

---

# 22. Stack recomendado

## Aplicación

- TypeScript
- React
- TanStack Start
- TanStack Router
- TanStack Query
- Zustand
- Zod
- React Hook Form
- Tailwind CSS
- shadcn/ui

## Editor 3D

- Three.js
- React Three Fiber
- `@react-three/drei`
- `GLTFLoader`
- `TransformControls`
- `Raycaster`

## Procesamiento

- glTF Transform
- glTF Validator
- Sharp para thumbnails

## Persistencia

- SQLite
- Drizzle ORM
- filesystem
- S3 compatible opcional para publicación

## Pruebas

- Vitest
- Playwright

---

# 23. Principios de diseño

1. El GLB es la representación visual, no toda la definición del activo.
2. El activo publicado es `asset.glb + asset.json`.
3. Todos los conectores se almacenan en coordenadas locales.
4. Todos los conectores comparten la misma convención de ejes.
5. La compatibilidad debe declarar activo externo y conector externo.
6. Las matemáticas deben implementarse como funciones puras.
7. Three.js debe actuar como adaptador visual.
8. El dominio no debe depender de frameworks.
9. Blender es responsable de las medidas reales.
10. La aplicación valida; no intenta adivinar escalas incorrectas.
11. Los componentes React no deben contener reglas de negocio.
12. Los casos de uso coordinan dominio e infraestructura.
13. Los repositorios y servicios externos deben depender de interfaces.
14. La publicación exige una validación completa.
15. El manifiesto debe estar versionado.

---

# 24. Definición final

`twin-assets` es un editor y publicador de activos físicos digitales conectables.

Recibe un GLB creado en Blender con medidas reales, permite definir conectores locales y sus reglas de compatibilidad, valida la consistencia espacial del activo y publica una representación visual acompañada de un manifiesto tipado.

Su núcleo de dominio está compuesto por:

```text
Asset
ConnectorDefinition
ConnectorType
AllowedConnection
SpatialConvention
AssetValidationReport
AssetManifest
```

Sus operaciones principales son:

```text
CreateAsset
ImportGlb
ImportConnectorsFromBlender
AddConnector
UpdateConnector
RemoveConnector
AllowConnection
ValidateAsset
PreviewConnection
PublishAsset
```

La aplicación no compone centros ni simula física. Define correctamente las piezas que otros sistemas podrán ensamblar.
