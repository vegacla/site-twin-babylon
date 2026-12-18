# Contratos JSON para construir y exportar assets

## Regla base

Hay dos JSON distintos:

- `asset-build.json`: fuente de verdad para construir el objeto en Blender.
- `{asset-id}.json`: manifest publicado junto al GLB para que la app lo use.

Blender no debe inventar dimensiones. El script lee `asset-build.json`, construye geometria, exporta `.blend`, `.glb`, `-render.png` y genera el manifest publicado.

## Convencion espacial

```text
unidad: metro
X: ancho / derecha
Y: alto / arriba
Z: largo / frente
handedness: right
```

Dimensiones canonicas:

```json
{
  "width": 1.98,
  "height": 0.3,
  "depth": 3.7
}
```

No usar `length` en manifests publicados. Si una ficha tecnica usa largo, mapearlo a `depth`.

## Estructura de carpetas

```text
public/assets/
  specs/
    catamaran-section.asset-build.json
  catamaran-section/
    catamaran-section.blend
    catamaran-section.glb
    catamaran-section-render.png
    catamaran-section.json
```

## Build Spec

`asset-build.json` describe como construir el objeto. Es editable por humanos.

```json
{
  "schemaVersion": "1.0.0",
  "id": "catamaran-section",
  "name": "Catamaran section",
  "assetTypeId": "catamaran-section",
  "assetBuilder": "walkway-section",
  "spatial": {
    "unit": "meter",
    "upAxis": "Y",
    "forwardAxis": "Z",
    "handedness": "right"
  },
  "dimensionsMeters": {
    "width": 1.98,
    "height": 0.3,
    "depth": 3.7
  },
  "materials": [
    {
      "id": "galvanized-steel",
      "kind": "metal",
      "color": [0.52, 0.54, 0.51, 1],
      "metallic": 0.78,
      "roughness": 0.32
    }
  ],
  "parameters": {
    "mainBeamHeight": 0.12,
    "sideBeamWidth": 0.1,
    "deckThickness": 0.035,
    "crossMemberCount": 5,
    "pontoonCradleOffsetX": 0.62
  },
  "parts": [
    {
      "id": "deck-plate",
      "name": "Antislip deck plate",
      "kind": "plate",
      "quantity": 1,
      "materialId": "galvanized-steel",
      "dimensionsMeters": {
        "width": 1.72,
        "height": 0.035,
        "depth": 3.3
      },
      "transform": {
        "position": [0, 0.14, 0],
        "rotation": [0, 0, 0, 1]
      },
      "physicalRole": {
        "surfaceNormal": "+Y"
      },
      "geometry": {
        "primitive": "box",
        "bevel": 0.006
      }
    }
  ],
  "connectors": [
    {
      "id": "walkway-end-a",
      "name": "Walkway End A",
      "typeId": "walkway-end",
      "position": [0, 0, -1.85],
      "rotation": [0, 1, 0, 0]
    },
    {
      "id": "walkway-end-b",
      "name": "Walkway End B",
      "typeId": "walkway-end",
      "position": [0, 0, 1.85],
      "rotation": [0, 0, 0, 1]
    }
  ],
  "exports": {
    "blend": true,
    "glb": true,
    "thumbnail": true,
    "manifest": true
  }
}
```

Campos minimos:

- `id`: debe calzar con carpeta y nombres de archivo.
- `assetBuilder`: nombre del builder de asset que interpreta `parts` y `parameters`.
- `dimensionsMeters`: dimensiones reales canonicas.
- `parts`: piezas fisicas soldadas o integradas que componen el asset.
- `connectors`: conectores a crear como empties `CONNECTOR__{id}`.
- `parameters`: solo medidas internas necesarias para construir la geometria.

## Partes constructivas

`parts` documenta de que esta hecho el asset sin convertir cada parte en un asset inspeccionable separado.

Ejemplos:

- placa metalica antideslizante;
- perfiles C de acero galvanizado;
- perfiles cuadrados para vigas;
- orejas U soldadas por sus extremos al perfil;
- bujes huecos soldados al perfil;
- cunas de ponton;
- refuerzos.

Contrato minimo de parte:

```json
{
  "id": "side-c-channel-left",
  "name": "Left galvanized C channel",
  "kind": "c-channel",
  "quantity": 1,
  "materialId": "galvanized-steel",
  "dimensionsMeters": {
    "width": 0.1,
    "height": 0.3,
    "depth": 3.7
  },
  "transform": {
    "position": [-0.94, 0, 0],
    "rotation": [0, 0, 0, 1]
  },
  "physicalRole": {
    "longAxis": "Z",
    "openSide": "+X"
  },
  "geometry": {
    "primitive": "c-channel",
    "wallThickness": 0.008,
    "bevel": 0.004
  }
}
```

Reglas:

- `quantity` permite documentar BOM, pero si las posiciones son distintas usar una parte por posicion o `instances`.
- `dimensionsMeters` siempre usa `width`, `height`, `depth`.
- `transform.position` esta en coordenadas locales del asset.
- `transform.rotation` es obligatorio y orienta geometricamente la pieza.
- `physicalRole` es obligatorio para piezas direccionales y documenta intencion fisica: apertura, eje largo, cara de montaje, normal de superficie o eje de agujero.
- `kind` describe funcion fisica; `geometry.primitive` describe como dibujarlo.
- un buje hueco usa `kind: "bushing"` con `geometry.primitive: "hollow-cylinder"`, `outerRadius` e `innerRadius`.
- una oreja U usa `kind: "u-lug"` con `geometry.primitive: "tube-path"`, `tubeRadius`, `points`, `physicalRole.mountFace` y `physicalRole.weldedEndsTo`.
- No crear un asset GLB separado para cada parte soldada salvo que sea inspeccionable como pieza independiente.

## Manifest publicado

`{asset-id}.json` describe el asset ya exportado. Es salida del build.

```json
{
  "schemaVersion": "1.0.0",
  "id": "catamaran-section",
  "name": "Catamaran section",
  "assetTypeId": "catamaran-section",
  "spatial": {
    "unit": "meter",
    "upAxis": "Y",
    "forwardAxis": "Z",
    "handedness": "right"
  },
  "model": {
    "file": "catamaran-section.glb",
    "thumbnail": "catamaran-section-render.png",
    "dimensionsMeters": {
      "width": 1.98,
      "height": 0.3,
      "depth": 3.7
    }
  },
  "connectors": [
    {
      "id": "walkway-end-a",
      "name": "Walkway End A",
      "typeId": "walkway-end",
      "source": "blender-node",
      "transform": {
        "position": [0, 0, -1.85],
        "rotation": [0, 1, 0, 0]
      }
    }
  ],
  "allowedConnections": []
}
```

Campos que no van en el manifest publicado:

- parametros internos de construccion;
- cantidad de travesanos;
- instrucciones de render;
- rutas absolutas;
- datos temporales de Blender.

## Relacion entre ambos

```text
asset-build.json
  -> asset builder
  -> .blend limpio
  -> .glb
  -> -render.png
  -> manifest publicado
```

El manifest publicado puede repetirse desde el build spec, pero no debe ser editado a mano como fuente de medidas.

## Validaciones minimas

Build spec:

- `dimensionsMeters.width`, `height`, `depth` son numeros positivos.
- `spatial` coincide con la convencion canonica.
- cada conector tiene `id`, `typeId`, `position`, `rotation`.
- no hay conectores duplicados.
- `assetBuilder` existe.
- cada parte usa `geometry`, no `builder`.
- cada parte direccional usa `physicalRole`, no `orientation`.

Manifest publicado:

- el GLB existe.
- el PNG existe.
- dimensiones coinciden con el build spec.
- todos los conectores existen como nodos `CONNECTOR__{id}` en el GLB.
- `allowedConnections` referencia conectores propios existentes.

## Decision

Usar `asset-build.json` como fuente de verdad para Blender.

Usar `{asset-id}.json` como contrato publicado para la app.

No mezclar ambos todavia. Mantenerlos separados evita que la app dependa de detalles constructivos y evita que Blender invente medidas.
