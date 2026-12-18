# Declarative Blender Asset Builder

## Objetivo principal

Construir una aplicacion capaz de generar assets 3D para Blender desde un DSL procedural declarativo serializado como JSON, evitando codigo ad hoc por objeto.

La meta principal es que una forma nueva, una variante nueva o un activo nuevo se expresen cambiando JSON, no agregando funciones Python especificas como `build_u_pipe()`, `build_railing()` o `build_pontoon()`.

El Python debe implementar solo operadores geometricos generales, validadores, resolucion de referencias, ejecucion en Blender y exportacion. El JSON debe describir el procedimiento completo para construir el activo: partes, operaciones, curvas, barridos, deformaciones, booleans, conectores, reglas, materiales, transformaciones, validaciones y outputs.

El criterio de exito:

```text
Si manana se necesita una U, una S, una espiral, una baranda, un marco tubular,
una placa perforada o una variante de ponton, se cambia el JSON.

Solo se cambia Python cuando falta una operacion geometrica universal,
no cuando aparece un objeto nuevo.
```

El sistema no debe permitir Python arbitrario dentro del manifest. Eso romperia reproducibilidad, seguridad, validacion, versionado y round-trip. El LLM puede generar JSON complejo, pero el interprete ejecuta un vocabulario cerrado y versionado de operaciones.

## Objetivos secundarios

- Generar `.blend`, `.glb`, snapshots y reportes desde Blender CLI sin abrir Blender manualmente.
- Usar el manifest y sus modulos como fuente de verdad; el `.blend` es artefacto generado o edicion temporal importable.
- Separar dominio declarativo, parser, validacion, compilacion, ejecucion Blender y exportacion.
- Revisar assets sin abrir Blender mediante un visor GLB integrado en la app.
- Mostrar geometria, partes, conectores, reglas, validaciones, bounding boxes y metadatos en el visor.
- Permitir ajustes manuales ocasionales en Blender y traducir cambios del `.blend` de vuelta al JSON cuando sea posible.
- Mantener identificadores estables entre manifest, Blender, GLB, snapshots y visor.
- Detectar diferencias entre el asset generado, el `.blend` editado y el asset reconstruido desde el manifest actualizado.
- Aplicar reglas declarativas como "no debe tener piso", "debe ser manifold", "debe estar a escala real" o "debe conservar conectores externos".
- Modularizar todo lo reutilizable: environment, parameter sets, materiales, perfiles, reglas, validaciones, tipos de conectores, output profiles, round-trip policies y definiciones.
- Producir un manifest resuelto antes de ejecutar Blender, para depuracion, reproduccion y contexto completo para el LLM.
- Evitar merges implicitos entre JSON. Los modulos se invocan explicitamente con `use`, `as`, `arguments` y version.
- Mantener un lockfile con version y hash de modulos usados para builds reproducibles.

## Funcionalidades generales||

- Crear proyectos de assets 3D declarativos.
- Registrar modulos reutilizables por proyecto.
- Crear, editar y versionar manifests de assets.
- Generar manifests o parches de manifests con LLM.
- Validar estructura JSON mediante schemas versionados.
- Resolver parametros, expresiones, unidades y referencias.
- Compilar operaciones a un DAG ordenado.
- Ejecutar builds en Blender CLI.
- Crear primitivas, curvas, perfiles, barridos, lofts, revoluciones, booleans, arrays, mirrors, deformaciones, materiales, UVs, normales y jerarquias mediante operadores genericos.
- Crear conectores como entidades semanticas y como objetos inspeccionables en Blender.
- Exportar `.blend`, `.glb`, snapshots, manifest resuelto y reporte de build.
- Visualizar GLB en la app sin abrir Blender.
- Inspeccionar partes y conectores desde el visor.
- Alternar wireframe, transparencia, bounding boxes, ejes, rejilla metrica y vistas ortograficas.
- Mostrar resultados de reglas y validaciones sobre el modelo.
- Comparar versiones: original, editado en Blender y reconstruido desde JSON actualizado.
- Abrir un `.blend` editado mediante Blender CLI en modo inspeccion.
- Extraer snapshot estructurado de la escena Blender.
- Comparar snapshots y generar patches candidatos para el manifest.
- Clasificar cambios como directos, inferidos o fallback de mesh override.
- Verificar round-trip reconstruyendo el asset y comparando contra el `.blend` editado.

## Principio arquitectonico

La app es un compilador/interprete de un lenguaje procedural de modelado 3D en JSON.

```text
Prompt
  -> LLM
  -> Asset manifest JSON
  -> Project context + reusable modules
  -> Resolved manifest
  -> Parser + semantic validator
  -> Operation DAG
  -> Blender CLI executor
  -> .blend + .glb + snapshots + report
  -> Web GLB viewer
```

Round-trip:

```text
.blend editado manualmente
  -> Blender CLI inspector
  -> edited.snapshot.json
  -> diff contra generated.snapshot.json
  -> manifest patch candidates
  -> LLM refina cambios ambiguos
  -> usuario revisa
  -> manifest actualizado
  -> rebuild
  -> comparacion edited vs rebuilt
```

Separacion obligatoria:

```text
Parser, dominio, reglas, expresiones, DAG:
  no importan bpy

Adaptador Blender, builders de operadores, inspector:
  si importan bpy
```

## Vocabulario de operaciones

El nucleo del manifest es `operations`: un DAG de instrucciones geometricas genericas.

Forma comun:

```json
{
  "id": "operation_id",
  "op": "namespace.operation",
  "enabled": true,
  "inputs": {},
  "params": {},
  "transform": {},
  "outputs": {},
  "metadata": {},
  "sync": {}
}
```

Campos:

- `id`: identificador unico dentro del asset.
- `op`: operador generico registrado.
- `inputs`: referencias a resultados anteriores o recursos.
- `params`: configuracion propia de la operacion.
- `transform`: transformacion opcional aplicada al resultado.
- `outputs`: nombres y roles esperados de outputs y selecciones.
- `metadata`: informacion semantica y trazabilidad.
- `sync`: politica round-trip para esta operacion.
- `enabled`: permite desactivar una operacion sin borrarla.

Namespaces iniciales:

```text
primitive.box
primitive.cylinder
primitive.sphere
primitive.cone
primitive.torus
primitive.plane

curve.line
curve.arc
curve.bezier
curve.polyline
curve.rectangle
curve.fromSegments
curve.parametric
curve.join
curve.resample
curve.offset

mesh.create
mesh.fromCurve
mesh.sweep
mesh.extrude
mesh.extrudeBoundary
mesh.revolve
mesh.loft
mesh.bridge
mesh.fillBoundary
mesh.inset
mesh.bevel
mesh.subdivide
mesh.dissolve
mesh.merge
mesh.delete
mesh.fill
mesh.triangulate
mesh.recalculateNormals

boolean.union
boolean.difference
boolean.intersection

transform.translate
transform.rotate
transform.scale
transform.align
transform.apply
transform.setOrigin

deform.bend
deform.twist
deform.taper
deform.alongCurve
deform.lattice

repeat.linear
repeat.radial
repeat.grid
repeat.alongCurve
instance.create

selection.vertices
selection.edges
selection.faces
selection.objects
selection.curvePoints

object.join
object.separate
object.parent
object.rename

collection.create
collection.add

material.assign
uv.unwrap
uv.project
normal.smooth
normal.weighted

connector.create
connector.derive
connector.attach
connector.validate
```

No deben existir operadores por objeto final como `buildU`, `buildRailing`, `buildPontoon`, `buildCage` o `buildWalkway`. Si una secuencia se repite, se extrae como `definition` reusable declarativa, no como builder Python especifico.

## Referencias y expresiones

Todas las referencias deben ser explicitas y resolubles antes de ejecutar Blender.

Ejemplos:

```json
{
  "inputs": {
    "profile": "$resources.profiles.tubeProfile",
    "path": "$operations.u_path.curve",
    "selection": "$operations.walls.selections.bottomBoundary"
  },
  "params": {
    "radius": "$parameters.tube.tubeRadius",
    "diameter": "$parameters.tube.tubeRadius * 2"
  }
}
```

El parser normaliza referencias y expresiones a una representacion interna. No se usa `eval()`. El lenguaje de expresiones debe ser restringido, determinista y sin acceso a IO.

Operaciones suficientes:

```text
+ - * /
min max abs sqrt clamp
sin cos tan
deg rad
vec2 vec3
```

Las expresiones se resuelven antes de Blender cuando sea posible. Si una expresion depende de outputs geometricos, queda como referencia evaluable por una fase posterior controlada.

## Selecciones e identificadores topologicos

Muchas operaciones necesitan actuar sobre partes de una malla. Depender de indices de vertices o caras es fragil porque modificadores y booleans pueden reordenarlos.

Cada operacion puede producir selecciones semanticas:

```json
{
  "id": "walls",
  "op": "mesh.extrudeBoundary",
  "inputs": {
    "boundary": "$operations.footprint.curve"
  },
  "params": {
    "height": "$parameters.height",
    "thickness": "$parameters.wallThickness",
    "capBottom": false,
    "capTop": false
  },
  "outputs": {
    "selections": {
      "wallSurfaces": {
        "semanticRole": "surface.wall"
      },
      "bottomBoundary": {
        "semanticRole": "opening.bottom"
      },
      "topBoundary": {
        "semanticRole": "opening.top"
      }
    }
  }
}
```

Las selecciones pueden crearse por:

- indices, solo como ultimo recurso;
- etiquetas semanticas;
- posicion;
- bounding box;
- normal;
- angulo entre caras;
- material;
- distancia;
- conectividad;
- frontera;
- resultado de otra operacion.

Resultado interno de una operacion:

```python
@dataclass(frozen=True)
class OperationResult:
    object_ref: BlenderObjectRef | None
    curve_ref: BlenderObjectRef | None
    selections: dict[str, SelectionRef]
    metadata: dict[str, Any]
```

## Reglas declarativas

Las reglas expresan propiedades que el resultado debe cumplir o prohibiciones que no deben violarse. No son solo validaciones finales: tambien pueden compilarse a politicas de construccion e invariantes durante el build.

Ejemplo de intencion: "quiero que el objeto no tenga un piso".

Eso puede significar:

- no crear ninguna entidad con rol `surface.floor`;
- mantener abierta la frontera inferior;
- no permitir caras horizontales cubriendo la region inferior;
- impedir que operadores tapen automaticamente aberturas;
- permitir soportes o travesanos inferiores sin que cuenten como piso continuo.

Por eso la regla reusable debe aceptar argumentos concretos del asset.

Archivo `rules/no-floor.rule.json`:

```json
{
  "moduleType": "rule",
  "id": "geometry.no-floor",
  "version": "1.0.0",
  "description": "Impide que una region inferior sea cubierta por una superficie continua.",
  "arguments": {
    "target": {
      "type": "objectReference",
      "required": true
    },
    "bottomBoundary": {
      "type": "selectionReference",
      "required": true
    },
    "region": {
      "type": "regionReference",
      "required": true
    },
    "maximumCoverageRatio": {
      "type": "number",
      "default": 0.02,
      "minimum": 0,
      "maximum": 1
    }
  },
  "constructionPolicies": [
    {
      "policy": "mesh.automaticCapping",
      "target": "$args.target",
      "value": false
    },
    {
      "policy": "topology.preserveBoundary",
      "target": "$args.bottomBoundary",
      "value": true
    }
  ],
  "assertions": [
    {
      "type": "topology.boundaryLoopExists",
      "target": "$args.bottomBoundary",
      "severity": "error"
    },
    {
      "type": "geometry.surfaceCoverage",
      "target": "$args.target",
      "params": {
        "region": "$args.region",
        "maximumCoverageRatio": "$args.maximumCoverageRatio"
      },
      "severity": "error"
    },
    {
      "type": "semantic.roleAbsent",
      "target": "$args.target",
      "params": {
        "role": "surface.floor"
      },
      "severity": "error"
    }
  ]
}
```

Invocacion desde un asset:

```json
{
  "rules": [
    {
      "id": "open_bottom",
      "use": "geometry.no-floor",
      "version": "^1.0.0",
      "arguments": {
        "target": "$operations.result.object",
        "bottomBoundary": "$operations.walls.selections.bottomBoundary",
        "region": "$operations.footprint.region",
        "maximumCoverageRatio": 0.01
      }
    }
  ]
}
```

Reglas y validaciones se diferencian asi:

```text
rules:
  expresan contrato/intencion del asset

validations:
  comprueban tecnicamente una condicion especifica

rule compiler:
  convierte reglas en politicas, invariantes y validaciones ejecutables
```

## Contexto compartido y modulos reutilizables

El proyecto contiene el contexto comun y el catalogo de modulos. El asset no debe copiar materiales, environments, reglas, perfiles o output profiles completos si son reutilizables. Debe referenciarlos.

Tipos de modulos:

```text
environment
parameterSet
material
profile
connectorType
definition
rule
validation
outputProfile
roundTripPolicy
namingPolicy
optimizationProfile
```

Criterio para extraer algo a modulo:

- se usa en mas de un asset;
- tiene version propia;
- tiene validacion propia;
- evoluciona independientemente;
- representa una politica del proyecto;
- tiene parametros configurables;
- debe ser seleccionable por el manifest;
- es util como unidad de contexto para el LLM.

No usar `include` con deep merge implicito. Cada modulo se invoca explicitamente:

```json
{
  "use": "material.galvanized-steel",
  "as": "steel",
  "version": "^1.0.0",
  "arguments": {}
}
```

Precedencia definida:

```text
1. Defaults del motor
2. Environment del proyecto
3. Parameter sets del proyecto
4. Defaults del modulo
5. Argumentos entregados por el asset
6. Overrides explicitos del build
```

Los overrides solo pueden afectar propiedades declaradas como configurables por el modulo.

### Environment

Define unidades, ejes, tolerancias, semilla y convenciones de exportacion.

```json
{
  "moduleType": "environment",
  "id": "glb-babylon",
  "version": "1.0.0",
  "units": {
    "length": "meters",
    "angle": "degrees"
  },
  "coordinateSystem": {
    "upAxis": "Y",
    "forwardAxis": "Z",
    "forwardDirection": "negative",
    "handedness": "left"
  },
  "blender": {
    "workingUpAxis": "Z",
    "workingForwardAxis": "Y",
    "workingHandedness": "right"
  },
  "tolerances": {
    "distance": 0.0001,
    "angleDegrees": 0.01
  },
  "randomSeed": 12345
}
```

El interprete trabaja internamente con un sistema canonico, por ejemplo Blender `Z up`, y aplica conversiones al exportar GLB.

### Parameter sets

Separan definicion de parametros y valores concretos del asset.

`parameters/tubular.parameters.json`:

```json
{
  "moduleType": "parameterSet",
  "id": "tubular",
  "version": "1.0.0",
  "parameters": {
    "tubeRadius": {
      "type": "number",
      "unit": "m",
      "default": 0.05,
      "minimum": 0.001
    },
    "radialSegments": {
      "type": "integer",
      "default": 24,
      "minimum": 8,
      "maximum": 128
    },
    "bendSegments": {
      "type": "integer",
      "default": 32,
      "minimum": 4
    }
  }
}
```

Uso en asset:

```json
{
  "parameterSets": [
    {
      "use": "tubular",
      "as": "tube",
      "arguments": {
        "tubeRadius": 0.075,
        "radialSegments": 32
      }
    }
  ]
}
```

Referencia:

```json
"$parameters.tube.tubeRadius"
```

### Materiales

`materials/galvanized-steel.material.json`:

```json
{
  "moduleType": "material",
  "id": "material.galvanized-steel",
  "version": "1.0.0",
  "model": "pbr-metallic-roughness",
  "properties": {
    "baseColor": [0.42, 0.45, 0.47, 1],
    "metallic": 0.85,
    "roughness": 0.38
  }
}
```

El asset importa el material con alias y luego una operacion lo asigna:

```json
{
  "resources": {
    "materials": [
      {
        "use": "material.galvanized-steel",
        "as": "steel"
      }
    ]
  }
}
```

```json
{
  "id": "assign_steel",
  "op": "material.assign",
  "inputs": {
    "object": "$operations.u_tube.object",
    "material": "$resources.materials.steel"
  }
}
```

### Perfiles

`profiles/circular-tube.profile.json`:

```json
{
  "moduleType": "profile",
  "id": "profile.circular",
  "version": "1.0.0",
  "arguments": {
    "radius": {
      "type": "number",
      "unit": "m",
      "required": true
    },
    "segments": {
      "type": "integer",
      "default": 24
    }
  },
  "geometry": {
    "type": "circle",
    "radius": "$args.radius",
    "segments": "$args.segments"
  }
}
```

Uso:

```json
{
  "resources": {
    "profiles": [
      {
        "use": "profile.circular",
        "as": "tubeProfile",
        "arguments": {
          "radius": "$parameters.tube.tubeRadius",
          "segments": "$parameters.tube.radialSegments"
        }
      }
    ]
  }
}
```

### Tipos de conectores

El tipo reusable define contrato y compatibilidad. La instancia concreta vive en el asset.

`connector-types/tube-end.connector.json`:

```json
{
  "moduleType": "connectorType",
  "id": "connector.tube-end",
  "version": "1.0.0",
  "properties": {
    "diameter": {
      "type": "number",
      "unit": "m",
      "required": true
    }
  },
  "compatibility": {
    "accepts": [
      "connector.tube-end",
      "connector.tube-coupling"
    ]
  },
  "alignment": {
    "position": "match",
    "forward": "opposite",
    "up": "match"
  }
}
```

Instancia:

```json
{
  "id": "left_end",
  "type": "connector.tube-end",
  "owner": "$operations.u_tube.object",
  "placement": {
    "position": "$operations.u_path.startPoint",
    "forward": "$operations.u_path.startTangent",
    "up": [0, 1, 0]
  },
  "properties": {
    "diameter": "$parameters.tube.tubeRadius * 2"
  }
}
```

En Blender, un conector debe representarse como `Empty` con propiedades custom:

```python
empty["stable_id"] = "connector.left_end"
empty["connector_type"] = "connector.tube-end"
empty["owner"] = "part.u_tube"
```

### Definitions

Una `definition` es un subgrafo parametrizado reusable. No es un builder Python.

```json
{
  "moduleType": "definition",
  "id": "definition.vertical-post",
  "version": "1.0.0",
  "arguments": {
    "height": { "type": "number", "unit": "m", "required": true },
    "radius": { "type": "number", "unit": "m", "required": true }
  },
  "operations": [
    {
      "id": "post",
      "op": "primitive.cylinder",
      "params": {
        "radius": "$args.radius",
        "depth": "$args.height",
        "axis": "Z"
      }
    }
  ],
  "result": "$operations.post.object"
}
```

El asset instancia:

```json
{
  "id": "post_01",
  "op": "definition.instance",
  "params": {
    "definition": "definition.vertical-post",
    "arguments": {
      "height": 1.2,
      "radius": 0.025
    }
  }
}
```

### Validations

Validaciones reutilizables pueden agrupar checks tecnicos.

```json
{
  "moduleType": "validation",
  "id": "validation.mesh-quality",
  "version": "1.0.0",
  "assertions": [
    {
      "type": "mesh.nonEmpty",
      "target": "$args.target",
      "severity": "error"
    },
    {
      "type": "mesh.manifold",
      "target": "$args.target",
      "severity": "warning"
    },
    {
      "type": "geometry.realScale",
      "target": "$args.target",
      "severity": "error"
    }
  ]
}
```

### Output profiles

Definen artefactos y configuracion de exportacion.

```json
{
  "moduleType": "outputProfile",
  "id": "production",
  "version": "1.0.0",
  "outputs": {
    "blend": {
      "enabled": true,
      "pathPattern": "generated/{assetId}.blend"
    },
    "glb": {
      "enabled": true,
      "pathPattern": "generated/{assetId}.glb",
      "applyModifiers": true,
      "applyTransforms": true,
      "includeExternalConnectors": true
    },
    "snapshot": {
      "enabled": true,
      "pathPattern": "generated/{assetId}.snapshot.json"
    },
    "report": {
      "enabled": true,
      "pathPattern": "generated/{assetId}.build-report.json"
    },
    "resolvedManifest": {
      "enabled": true,
      "pathPattern": "generated/{assetId}.resolved.manifest.json"
    }
  }
}
```

### Round-trip policies

Controlan que cambios desde Blender se pueden importar al manifest.

```json
{
  "moduleType": "roundTripPolicy",
  "id": "roundtrip.default",
  "version": "1.0.0",
  "defaultSyncMode": "parameterized",
  "unsupportedEditPolicy": "createMeshOverride",
  "requireReview": true,
  "geometryTolerance": 0.001,
  "rotationToleranceDegrees": 0.1,
  "allowedModes": [
    "locked",
    "transformOnly",
    "parameterized",
    "editableControl",
    "topologyTracked",
    "meshOverride"
  ]
}
```

Modos:

- `locked`: no acepta cambios desde Blender.
- `transformOnly`: importa posicion, rotacion y escala.
- `parameterized`: intenta traducir cambios a parametros.
- `editableControl`: extrae curvas, perfiles o cutters de objetos de control.
- `topologyTracked`: admite seguimiento topologico limitado.
- `meshOverride`: conserva geometria editada como recurso externo.

## Estructura del manifest del asset

El manifest del asset debe concentrarse en la receta concreta del activo y referencias a modulos.

Estructura general:

```json
{
  "schemaVersion": "0.4.0",
  "asset": {},
  "environment": {},
  "parameterSets": [],
  "parameters": {},
  "resources": {},
  "definitions": [],
  "intent": {},
  "operations": [],
  "connectors": [],
  "rules": [],
  "validations": [],
  "roundTrip": {},
  "outputProfile": {},
  "scene": {}
}
```

Campos:

- `schemaVersion`: version del lenguaje del manifest.
- `asset`: identidad del asset, no geometria.
- `environment`: normalmente selecciona el environment del proyecto; no redefine convenciones globales salvo override permitido.
- `parameterSets`: imports de sets reutilizables con alias.
- `parameters`: parametros locales especificos del asset.
- `resources`: materiales, perfiles, meshes, imagenes o node groups usados.
- `definitions`: definitions externas a cargar o definitions locales si son especificas.
- `intent`: descripcion semantica para LLM y auditoria.
- `operations`: DAG procedural principal.
- `connectors`: instancias de conectores del activo.
- `rules`: reglas reutilizables invocadas con argumentos.
- `validations`: validaciones adicionales especificas del asset.
- `roundTrip`: politica de sincronizacion para este asset.
- `outputProfile`: perfil de salida.
- `scene`: raiz, colecciones, visibilidad y metadatos.

Ejemplo compacto de U tubular sin builder ad hoc:

```json
{
  "schemaVersion": "0.4.0",
  "asset": {
    "id": "example.u-tube",
    "name": "U-shaped tube",
    "version": "1.0.0"
  },
  "parameterSets": [
    {
      "use": "tubular",
      "as": "tube",
      "arguments": {
        "tubeRadius": 0.075,
        "radialSegments": 32
      }
    }
  ],
  "resources": {
    "profiles": [
      {
        "use": "profile.circular",
        "as": "tubeProfile",
        "arguments": {
          "radius": "$parameters.tube.tubeRadius",
          "segments": "$parameters.tube.radialSegments"
        }
      }
    ],
    "materials": [
      {
        "use": "material.galvanized-steel",
        "as": "steel"
      }
    ]
  },
  "parameters": {
    "width": 2,
    "legLength": 1.5,
    "bendRadius": "$parameters.width / 2"
  },
  "intent": {
    "description": "Tubo en forma de U construido como perfil circular barrido sobre una trayectoria compuesta.",
    "semanticParts": [
      "tube",
      "connector.left_end",
      "connector.right_end"
    ]
  },
  "operations": [
    {
      "id": "left_leg",
      "op": "curve.line",
      "params": {
        "from": ["-$parameters.bendRadius", 0, "$parameters.legLength"],
        "to": ["-$parameters.bendRadius", 0, 0]
      },
      "sync": {
        "mode": "editableControl"
      }
    },
    {
      "id": "bottom_arc",
      "op": "curve.arc",
      "params": {
        "center": [0, 0, 0],
        "radius": "$parameters.bendRadius",
        "plane": "XZ",
        "startAngle": 180,
        "endAngle": 360,
        "segments": "$parameters.tube.bendSegments"
      },
      "sync": {
        "mode": "editableControl"
      }
    },
    {
      "id": "right_leg",
      "op": "curve.line",
      "params": {
        "from": ["$parameters.bendRadius", 0, 0],
        "to": ["$parameters.bendRadius", 0, "$parameters.legLength"]
      },
      "sync": {
        "mode": "editableControl"
      }
    },
    {
      "id": "u_path",
      "op": "curve.join",
      "inputs": {
        "curves": [
          "$operations.left_leg.curve",
          "$operations.bottom_arc.curve",
          "$operations.right_leg.curve"
        ]
      },
      "params": {
        "mergeEndpoints": true,
        "tolerance": 0.0001
      },
      "outputs": {
        "curve": "curve",
        "points": {
          "startPoint": true,
          "endPoint": true,
          "startTangent": true,
          "endTangent": true
        }
      }
    },
    {
      "id": "u_tube",
      "op": "mesh.sweep",
      "inputs": {
        "profile": "$resources.profiles.tubeProfile",
        "path": "$operations.u_path.curve"
      },
      "params": {
        "caps": true,
        "orientation": "minimumTwist"
      },
      "outputs": {
        "object": "object",
        "selections": {
          "startCap": { "semanticRole": "tube.cap.start" },
          "endCap": { "semanticRole": "tube.cap.end" },
          "sideFaces": { "semanticRole": "tube.side" }
        }
      }
    },
    {
      "id": "assign_material",
      "op": "material.assign",
      "inputs": {
        "object": "$operations.u_tube.object",
        "material": "$resources.materials.steel"
      }
    }
  ],
  "connectors": [
    {
      "id": "left_end",
      "type": "connector.tube-end",
      "owner": "$operations.u_tube.object",
      "exposure": "external",
      "placement": {
        "position": "$operations.u_path.startPoint",
        "forward": "$operations.u_path.startTangent",
        "up": [0, 1, 0]
      },
      "properties": {
        "diameter": "$parameters.tube.tubeRadius * 2"
      }
    },
    {
      "id": "right_end",
      "type": "connector.tube-end",
      "owner": "$operations.u_tube.object",
      "exposure": "external",
      "placement": {
        "position": "$operations.u_path.endPoint",
        "forward": "$operations.u_path.endTangent",
        "up": [0, 1, 0]
      },
      "properties": {
        "diameter": "$parameters.tube.tubeRadius * 2"
      }
    }
  ],
  "rules": [
    {
      "id": "manifold_result",
      "use": "geometry.must-be-manifold",
      "arguments": {
        "target": "$operations.u_tube.object"
      }
    }
  ],
  "outputProfile": {
    "use": "production"
  },
  "scene": {
    "root": "$operations.u_tube.object"
  }
}
```

## Estructura del proyecto

Estructura propuesta:

```text
twin-assets-project/
├── project.json
├── project.lock.json
│
├── environments/
│   ├── blender-default.environment.json
│   └── glb-babylon.environment.json
│
├── parameters/
│   ├── modeling.parameters.json
│   ├── tubular.parameters.json
│   └── export.parameters.json
│
├── rules/
│   ├── no-floor.rule.json
│   ├── must-be-manifold.rule.json
│   ├── real-scale.rule.json
│   └── external-connectors.rule.json
│
├── materials/
│   ├── galvanized-steel.material.json
│   └── hdpe-black.material.json
│
├── profiles/
│   ├── circular-tube.profile.json
│   └── rectangular-beam.profile.json
│
├── connector-types/
│   ├── tube-end.connector.json
│   └── mooring-ring.connector.json
│
├── definitions/
│   ├── repeated-posts.definition.json
│   └── tubular-frame.definition.json
│
├── validations/
│   ├── mesh-quality.validation.json
│   └── glb-export.validation.json
│
├── output-profiles/
│   ├── preview.output.json
│   └── production.output.json
│
├── round-trip-policies/
│   ├── default.roundtrip.json
│   └── controls-first.roundtrip.json
│
├── assets/
│   ├── u-tube/
│   │   └── asset.manifest.json
│   └── pontoon/
│       └── asset.manifest.json
│
├── overrides/
│   └── mesh-overrides/
│
└── generated/
```

`project.json`:

```json
{
  "schemaVersion": "0.4.0",
  "project": {
    "id": "salmon-twin-assets",
    "name": "Salmon Twin Assets",
    "version": "1.0.0"
  },
  "environment": {
    "ref": "./environments/glb-babylon.environment.json"
  },
  "parameterSets": {
    "modeling": {
      "ref": "./parameters/modeling.parameters.json"
    },
    "tubular": {
      "ref": "./parameters/tubular.parameters.json"
    },
    "export": {
      "ref": "./parameters/export.parameters.json"
    }
  },
  "catalogs": {
    "rules": "./rules",
    "materials": "./materials",
    "profiles": "./profiles",
    "connectorTypes": "./connector-types",
    "definitions": "./definitions",
    "validations": "./validations",
    "outputProfiles": "./output-profiles",
    "roundTripPolicies": "./round-trip-policies"
  },
  "defaults": {
    "outputProfile": "preview",
    "validationSets": [
      "mesh-quality"
    ],
    "roundTripPolicy": "roundtrip.default"
  }
}
```

`project.lock.json`:

```json
{
  "lockVersion": "1",
  "modules": {
    "geometry.no-floor": {
      "version": "1.0.0",
      "path": "./rules/no-floor.rule.json",
      "sha256": "sha256:..."
    },
    "profile.circular": {
      "version": "1.0.0",
      "path": "./profiles/circular-tube.profile.json",
      "sha256": "sha256:..."
    },
    "material.galvanized-steel": {
      "version": "1.0.0",
      "path": "./materials/galvanized-steel.material.json",
      "sha256": "sha256:..."
    }
  }
}
```

El lockfile evita que un build cambie porque alguien modifico una regla, material o perfil compartido sin actualizar version/hash.

## Manifest resuelto

Antes de ejecutar Blender, el loader produce:

```text
asset.manifest.json
+ project.json
+ modulos referenciados
+ argumentos
+ defaults
+ overrides permitidos
  -> resolved.manifest.json
```

El manifest resuelto debe:

- contener todo lo necesario para ejecutar el build sin volver a resolver catalogos;
- preservar procedencia de cada bloque;
- registrar hashes de modulos y recursos;
- mantener referencias normalizadas;
- servir como input completo para Blender CLI;
- servir como contexto para el LLM;
- permitir comparar builds.

El `.blend` y el `.glb` no reemplazan al manifest resuelto. Son outputs derivados.

## Identificadores estables y procedencia

Cada entidad generada debe llevar IDs estables:

```python
obj["stable_id"] = "part.u_tube"
obj["operation_id"] = "u_tube"
obj["operation_output"] = "object"
obj["manifest_path"] = "operations.u_tube"
obj["generated"] = True
```

Conector:

```python
connector["stable_id"] = "connector.left_end"
connector["connector_type"] = "connector.tube-end"
connector["owner"] = "part.u_tube"
```

Material:

```python
material["stable_id"] = "material.galvanized-steel"
```

Procedencia interna:

```json
{
  "stableId": "part.u_tube",
  "provenance": {
    "operation": "operations.u_tube",
    "output": "object",
    "generatedBy": "mesh.sweep"
  }
}
```

Sin procedencia, el diff puede detectar que algo cambio, pero no puede proponer un parche confiable del manifest.

## Objetos de control y objetos de resultado

El `.blend` generado debe separar controles editables de geometria resultante:

```text
Asset
├── CONTROLS
│   ├── CTRL_u_path
│   ├── CTRL_profile
│   └── CTRL_boolean_cutters
├── GEOMETRY
│   └── RESULT_u_tube
├── CONNECTORS
│   ├── CONN_left_end
│   └── CONN_right_end
└── HELPERS
```

Preferencia de edicion manual:

```text
editar CTRL_u_path
  -> extraer puntos/handles
  -> actualizar operations.u_path.params

evitar editar RESULT_u_tube directamente
  -> si se edita, intentar inferir
  -> si no es posible, crear mesh.override
```

La app puede marcar resultados como no seleccionables cuando convenga:

```python
result.hide_select = True
```

## Visor GLB

El visor integrado evita abrir Blender para revisar cada build. Puede usar Babylon.js.

Debe cargar:

```text
asset.glb
asset.spec.json / resolved.manifest.json
asset.snapshot.json
asset.build-report.json
```

Funciones minimas:

- orbit, pan, zoom;
- camara perspectiva y ortografica;
- vistas frontal, lateral, superior e isometrica;
- rejilla metrica;
- ejes;
- bounding box;
- wireframe;
- transparencia o X-ray;
- ocultar, mostrar y aislar partes;
- seleccion por escena y por arbol;
- inspeccion de transform, dimensiones, material y procedencia;
- visualizacion de conectores como gizmos;
- listado de reglas y validaciones;
- errores y warnings del build report;
- comparacion entre versiones.

Al seleccionar una parte, mostrar:

```text
stableId
operationId
op
position
rotation
scale
dimensions
materials
parent
connectors
rules
validations
meshHash
```

Conectores:

- origen visible;
- eje forward;
- eje up;
- tipo;
- owner;
- compatibilidad;
- propiedades fisicas, por ejemplo diametro o carga maxima.

## Round-trip desde Blender

No se debe pedir al LLM que lea directamente un `.blend`. Primero se extrae un snapshot estructurado con Blender CLI.

Flujo:

```text
1. Build desde manifest.
2. Generar .blend, .glb y generated.snapshot.json.
3. Usuario abre .blend.
4. Usuario mueve, rota o edita controles/partes.
5. Usuario guarda .blend.
6. inspect_blend.py genera edited.snapshot.json.
7. DiffEngine compara baseline vs edited.
8. ManifestPatchGenerator propone cambios.
9. LLM ayuda en cambios ambiguos.
10. Usuario revisa.
11. Se aplica patch al manifest.
12. Se reconstruye.
13. RoundTripVerifier compara edited vs rebuilt.
```

Snapshot:

```json
{
  "objects": [
    {
      "stableId": "part.u_tube",
      "name": "RESULT_u_tube",
      "type": "MESH",
      "parent": null,
      "transform": {
        "position": [0, 0, 0],
        "rotationQuaternion": [0, 0, 0, 1],
        "scale": [1, 1, 1]
      },
      "dimensions": [2, 0.15, 1.5],
      "meshHash": "sha256:...",
      "materials": ["material.galvanized-steel"],
      "modifiers": [],
      "provenance": {
        "operation": "operations.u_tube",
        "output": "object"
      }
    }
  ],
  "connectors": [],
  "materials": []
}
```

Tipos de cambios:

- Directos: transform, parenting, visibilidad, material, nombre semantico, propiedades custom, conectores.
- Inferibles: parametros, dimensiones, radio, longitud, puntos de curva, modificadores.
- Ambiguos: vertices movidos, caras eliminadas, cortes manuales, escultura, booleans aplicados sin cutter.
- Fallback: `mesh.override` o `mesh.import` apuntando a un recurso exportado.

No prometer round-trip perfecto para cualquier edicion. La app debe conservar tres salidas:

```text
traduccion exacta
traduccion inferida
mesh override revisable
```

## Scripts Python y responsabilidades

Estructura sugerida:

```text
asset_builder/
├── cli.py
├── bootstrap.py
│
├── project/
│   ├── project_loader.py
│   ├── module_catalog.py
│   ├── module_resolver.py
│   ├── lockfile.py
│   └── resolved_manifest_writer.py
│
├── manifest/
│   ├── loader.py
│   ├── schema_validator.py
│   ├── parser.py
│   ├── reference_resolver.py
│   ├── expression_resolver.py
│   └── normalizer.py
│
├── domain/
│   ├── asset.py
│   ├── operation.py
│   ├── resource.py
│   ├── connector.py
│   ├── rule.py
│   ├── validation.py
│   ├── transform.py
│   └── errors.py
│
├── compiler/
│   ├── dependency_graph.py
│   ├── operation_dag.py
│   ├── rule_compiler.py
│   ├── validation_plan.py
│   └── build_plan.py
│
├── blender/
│   ├── scene_adapter.py
│   ├── execution_context.py
│   ├── operation_registry.py
│   ├── asset_builder.py
│   ├── metadata.py
│   ├── exporters.py
│   ├── snapshot.py
│   ├── inspector.py
│   ├── operators/
│   │   ├── primitives.py
│   │   ├── curves.py
│   │   ├── mesh_ops.py
│   │   ├── booleans.py
│   │   ├── transforms.py
│   │   ├── deforms.py
│   │   ├── repeat.py
│   │   ├── selections.py
│   │   ├── materials.py
│   │   └── connectors.py
│   └── validations/
│       ├── mesh_quality.py
│       ├── topology.py
│       ├── geometry.py
│       └── connectors.py
│
├── roundtrip/
│   ├── scene_diff.py
│   ├── change_classifier.py
│   ├── parameter_fitter.py
│   ├── manifest_patch.py
│   ├── mesh_override.py
│   └── verifier.py
│
└── reporting/
    ├── build_report.py
    ├── validation_report.py
    └── diff_report.py
```

### `cli.py`

CLI normal fuera de Blender. No importa `bpy`.

Comandos:

```bash
python -m asset_builder.cli validate --project project.json --asset assets/u-tube/asset.manifest.json
python -m asset_builder.cli resolve --project project.json --asset assets/u-tube/asset.manifest.json --output generated/u-tube.resolved.manifest.json
python -m asset_builder.cli compile --project project.json --asset assets/u-tube/asset.manifest.json --output generated/u-tube.build-plan.json
python -m asset_builder.cli diff --baseline generated/u-tube.snapshot.json --edited edited.snapshot.json
python -m asset_builder.cli patch --manifest asset.manifest.json --diff edited.diff.json --output candidate.patch.json
```

Responsabilidades:

- cargar proyecto y asset;
- resolver modulos;
- validar schema y semantica;
- resolver parametros y referencias;
- construir DAG;
- compilar plan;
- generar manifest resuelto;
- generar patches JSON sin abrir Blender.

Limites:

- no crea geometria real;
- no lee `.blend`;
- no exporta GLB;
- no usa `bpy`.

### `bootstrap.py`

Script minimo ejecutado por Blender CLI.

Comando:

```bash
blender --background --factory-startup --python src/asset_builder/bootstrap.py -- \
  build \
  --project ./project.json \
  --asset ./assets/u-tube/asset.manifest.json
```

Responsabilidades:

- leer argumentos despues de `--`;
- configurar `sys.path`;
- cargar manifest resuelto o resolverlo;
- inicializar registry de operadores Blender;
- ejecutar build, inspect o validate-scene;
- retornar codigo de salida.

Limites:

- no contiene logica de modelado;
- no contiene operadores;
- no contiene reglas de dominio.

### `project_loader.py` y `module_resolver.py`

Responsabilidades:

- leer `project.json`;
- ubicar catalogos;
- cargar modulos por `use`;
- validar `moduleType`, `id`, `version`;
- aplicar aliases `as`;
- resolver argumentos;
- impedir deep merge implicito;
- generar manifest resuelto;
- actualizar o verificar lockfile.

Limites:

- no ejecuta operaciones;
- no interpreta geometria Blender.

### `schema_validator.py`

Responsabilidades:

- validar JSON Schema por version;
- validar shape de manifests y modulos;
- validar campos obligatorios, tipos, enums, formatos de IDs.

Limites:

- no resuelve dependencias semanticamente;
- no comprueba si una referencia apunta a una operacion existente salvo que el schema lo permita localmente.

### `expression_resolver.py`

Responsabilidades:

- evaluar expresiones restringidas;
- resolver parametros;
- convertir unidades;
- rechazar funciones no permitidas;
- rechazar acceso a IO, Python runtime o entorno.

Limites:

- no usa `eval`;
- no llama Blender;
- no infiere geometria compleja.

### `reference_resolver.py`

Responsabilidades:

- resolver `$parameters.*`, `$resources.*`, `$operations.*`, `$connectors.*`, `$args.*`;
- detectar referencias inexistentes;
- detectar ciclos;
- normalizar rutas internas;
- preparar dependencias para el DAG.

### `operation_dag.py`

Responsabilidades:

- construir grafo de dependencias;
- ordenar operaciones topologicamente;
- detectar ciclos;
- separar fases: preBuild, build, postBuild, export.

Limites:

- no ejecuta operadores.

### `rule_compiler.py`

Responsabilidades:

- expandir reglas invocadas;
- validar argumentos de reglas;
- generar construction policies;
- generar invariantes duringBuild;
- generar assertions/validations postBuild.

Limites:

- no debe "arreglar" el manifest magicamente;
- no debe introducir operaciones no declaradas salvo que la regla defina explicitamente una politica permitida.

### `operation_registry.py`

Responsabilidades:

- registrar operadores genericos;
- resolver `op` a executor;
- rechazar operadores desconocidos;
- exponer metadata de inputs, params y outputs esperados.

Ejemplo:

```python
registry.register("curve.arc", create_curve_arc)
registry.register("mesh.sweep", mesh_sweep)
registry.register("boolean.difference", boolean_difference)
```

Limites:

- no registrar builders por objeto final;
- no permitir plugins no versionados que cambien comportamiento silenciosamente.

### Operadores Blender

Responsabilidades:

- implementar operaciones universales usando `bpy`, `bmesh`, curvas, modificadores y exportadores;
- crear objetos con nombres estables;
- crear custom properties de procedencia;
- producir `OperationResult`;
- registrar selecciones semanticas cuando aplique;
- respetar policies activas.

Limites:

- no leer prompts;
- no interpretar intencion del usuario;
- no decidir crear una baranda porque el asset se llama baranda;
- no esconder comportamiento ad hoc dentro de nombres genericos.

### `scene_adapter.py`

Wrapper minimo sobre `bpy`.

Responsabilidades:

- reset scene;
- crear colecciones;
- crear empties;
- parentar objetos;
- guardar `.blend`;
- exportar GLB;
- setear metadata;
- buscar objetos por stable ID, no por nombres autogenerados.

### `snapshot.py` e `inspector.py`

Responsabilidades:

- abrir `.blend`;
- extraer objetos, curvas, meshes, materiales, conectores, jerarquias, transformaciones, modifiers y custom properties;
- calcular hashes de malla;
- exportar snapshot JSON determinista.

Limites:

- no intenta traducir cambios a manifest;
- no depende del LLM.

### `scene_diff.py`

Responsabilidades:

- comparar baseline snapshot vs edited snapshot;
- detectar cambios por stable ID;
- clasificar added, removed, moved, rotated, scaled, materialChanged, hierarchyChanged, meshChanged, connectorChanged;
- generar diff determinista.

### `manifest_patch.py`

Responsabilidades:

- convertir cambios directos en JSON Patch;
- proponer cambios inferidos cuando existan bindings claros;
- marcar cambios ambiguos para LLM/revision;
- crear `mesh.override` solo como fallback.

Limites:

- no debe aplicar patches irreversibles sin revision si la politica lo prohibe;
- no debe fingir que una edicion topologica arbitraria es procedural si no hay evidencia.

### `verifier.py`

Responsabilidades:

- reconstruir desde manifest actualizado;
- generar snapshot rebuilt;
- comparar edited vs rebuilt;
- reportar tolerancias, diferencias y estado.

## Limites del sistema

- No garantiza traduccion procedural perfecta de cualquier edicion manual de Blender.
- No elimina la necesidad de agregar Python cuando falta una operacion geometrica universal.
- No debe ejecutar codigo generado por LLM dentro de Blender.
- No debe depender de nombres autogenerados como `Cube.001`.
- No debe hacer deep merge implicito de modulos.
- No debe tratar `.blend` como fuente de verdad permanente.
- No debe esconder objetos especificos como operadores aparentemente genericos.

## Decision final

La app debe perseguir 100% declarativo en la descripcion de assets. El codigo Python existe como runtime del DSL: carga modulos, valida, resuelve, compila, ejecuta operadores genericos en Blender, inspecciona escenas, genera diffs y exporta artefactos.

El valor del sistema no es crear cubos desde JSON. El valor es conservar la intencion constructiva en un lenguaje versionable, modular, validable y sincronizable con Blender:

```text
LLM produce DSL JSON
DSL conserva intencion
Python interpreta operadores genericos
Blender materializa geometria
Viewer inspecciona resultados
Round-trip importa ajustes manuales revisables
```

