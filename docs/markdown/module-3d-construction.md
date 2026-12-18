# Module 3D Construction Notes

Objetivo: describir un modulo de jaulas metalicas para convertirlo a assets 3D reutilizables e inspeccionables. Las jaulas Babylon actuales son solo referencia legacy de navegacion.

## 1. Principio de Modelado

No modelar el modulo completo como un solo GLB.

Modelar piezas fisicas reutilizables:

- secciones metalicas de pasillo;
- pontones;
- acoples torsionales;
- pernos/pasadores;
- soportes y orejas;
- barandas/postes;
- redes colgantes.

Cada GLB representa un tipo de pieza. Cada pieza instalada en un modulo debe tener un `instanceId` unico para inspeccion.

## 2. Tipos de Secciones

El sistema ScaleAQ/Nordic-Viking usa secciones modulares:

- `catamaran-section`: seccion flotante principal.
- `i-section`: seccion intermedia transversal o longitudinal.
- `outrigger-section`: seccion exterior/lateral de apoyo.

Estas secciones forman configuraciones de una o dos filas de jaulas.

## 3. Seccion de Pasillo

Una seccion de pasillo debe modelarse como subconjunto soldado:

- marco lateral galvanizado;
- vigas principales;
- travesanos internos;
- piso tipo grating o plancha perforada antideslizante;
- guias/cunas para pontones;
- bujes o alojamientos de acople;
- placas/orejas soldadas;
- puntos para postes/barandas;
- puntos de izaje o amarre si existen.

No separar soldaduras como objetos inspeccionables salvo que se requiera inspeccion de soldadura.

## 4. Pontones

Los pontones son piezas separadas:

- material: PE rotomoldeado;
- relleno: poliestireno;
- volumen usual: `750 L` o `900 L`;
- montaje: presionados en guias tipo cuna/cuna-cuna de la seccion metalica;
- no van apernados.

Assets sugeridos:

- `pontoon-750l.glb`
- `pontoon-900l.glb`

Conectores:

- `wedge-track-left`
- `wedge-track-right`
- `top-seat`
- `center-of-buoyancy`

## 5. Acople Torsional

El acople entre secciones no debe simplificarse como un cilindro unico. Debe modelarse como conjunto:

- `bolt-m27`
- `nut-m27`
- `locking-bracket`
- `torsion-coupling-vulcanized-insert`
- `coupling-pipe`
- `t-bracket`

Funcion: permitir movimiento entre secciones y reducir cargas sin friccion acero-acero directa.

Conectores minimos:

- `section-a-coupling-axis`
- `section-b-coupling-axis`
- `bolt-axis`
- `nut-side`
- `bracket-seat`

## 6. Puntos de Fondeo

El modulo debe incluir puntos de fondeo de alta carga.

Dato de referencia: hasta `210 kN` por punto de fondeo.

Asset sugerido:

- `heavy-load-mooring-point.glb`

Conectores:

- `weld-seat`
- `shackle-eye`
- `load-axis`

La oreja o punto de fondeo debe ir soldado o integrado a la seccion metalica, no flotando.

## 7. Barandas y Postes

Altura de referencia: `1000 mm`.

Modelar como piezas separadas:

- `railing-post.glb`
- `railing-tube.glb`
- `net-hook.glb`
- `lamp-post-socket.glb` si aplica

Conectores:

- `post-socket-*`
- `rail-top`
- `rail-mid`
- `net-hook-seat`

## 8. Redes

La red no es estructura rigida.

Modelar como componente separado:

- laterales colgantes;
- fondo;
- puntos de suspension en pasillo/marco;
- posible textura o malla liviana.

No usar los tubos Babylon legacy como estructura real de jaula.

## 9. Jerarquia Recomendada

```text
module
  section instances
    catamaran-section
    i-section
    outrigger-section
  pontoon instances
  coupling instances
  railing instances
  mooring-point instances
  net instances
```

## 10. Identificacion para Inspeccion

Separar `assetType` de `instanceId`.

Ejemplo:

```json
{
  "instanceId": "module-01-main-walkway-section-004-coupling-a-bolt",
  "assetType": "bolt-m27",
  "asset": "/assets/module-system/bolt-m27/bolt-m27.glb",
  "metadata": {
    "module": "module-01",
    "section": "main-walkway-section-004",
    "component": "coupling-a",
    "inspectionCode": "M01-MW-S004-CA-BOLT"
  }
}
```

## 11. Primer Set de Assets

Crear primero:

1. `catamaran-section`
2. `i-section`
3. `outrigger-section`
4. `pontoon-750l`
5. `pontoon-900l`
6. `torsion-coupling`
7. `bolt-m27`
8. `nut-m27`
9. `locking-bracket`
10. `coupling-pipe`
11. `t-bracket`
12. `heavy-load-mooring-point`
13. `railing-post`
14. `railing-tube`
15. `net-hook`

## 12. Regla para Blender

Cada asset debe exportarse con:

- origen coherente;
- escala real en metros;
- materiales simples;
- conectores vacios nombrados;
- metadata si Blender/exportador lo permite;
- GLB individual;
- PNG render para toolbar.

El ensamblaje final debe hacerse por JSON/editor, no hardcodeado.
