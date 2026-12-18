# Plan de modelado Blender para componentes de modulo

## Fuentes leidas

- `docs/markdown/module-3d-construction.md`
- `docs/markdown/modules.md`
- `docs/twin-assets-design.md`
- `docs/mooring-elements.md`
- `docs/module-visibilization-issue.md`
- scripts Python en `public/assets`

## Criterios base

- Unidad Blender: metros, `scale_length = 1.0`.
- Un asset fisico por carpeta bajo `public/assets/{asset-name}` para que calce con el toolbar actual.
- Salidas por asset: `{asset-name}.blend`, `{asset-name}.glb`, `{asset-name}-render.png`.
- Export GLB con `export_format="GLB"` y `export_extras=True` cuando existan conectores o metadata.
- Conectores como empties `CONNECTOR__{id}` con custom props `typeId` y `name`.
- Origen local estable por asset; no aplicar escala raiz distinta de `1,1,1`.
- Materiales simples: acero galvanizado, PE rotomoldeado, goma vulcanizada, red sintetica.
- El modulo completo no se modela como GLB unico; se ensambla despues por JSON/editor.
- Paso intermedio actual para usar un GLB desde el toolbar: crear `{asset-name}.glb` y `{asset-name}-render.png`; el discovery lo carga automaticamente.

## Ticket 1: Crear helper minimo para scripts de modulo

Tarea: crear `public/assets/_blender_helpers.py` con helpers repetidos: `reset_scene`, `material`, `connector`, `cube`, `cylinder`, `curve_tube`, `look_at`, `export_asset`.

Validacion del ticket: un script nuevo puede importar helpers, crear un objeto, guardar `.blend`, exportar `.glb` y renderizar `.png`.

- [x] Hecho
- [ ] No hecho

## Ticket 2: Modelar `pontoon-750l` y `pontoon-900l`

Tarea: crear dos pontones PE rotomoldeado con cuerpo rectangular redondeado, ranuras/cunas visibles y conectores:

- `wedge-track-left`
- `wedge-track-right`
- `top-seat`
- `center-of-buoyancy`

Validacion del ticket: ambos GLB estan en metros, tienen conectores exportados y render PNG transparente para toolbar.

- [x] Hecho
- [ ] No hecho

## Ticket 3: Modelar secciones metalicas base

Tarea: crear scripts separados para:

- `catamaran-section`
- `i-section`
- `outrigger-section`

Cada seccion debe incluir marco lateral galvanizado, vigas principales, travesanos, piso grating simple, cunas para pontones, placas/orejas soldadas y sockets de baranda.

Conectores minimos:

- `walkway-end-a`
- `walkway-end-b`
- `pontoon-seat-*`
- `coupling-axis-*`
- `post-socket-*`
- `mooring-seat-*` cuando aplique

Validacion del ticket: cada GLB representa una pieza soldada reutilizable, no un modulo completo.

- [x] Hecho
- [ ] No hecho

## Ticket 4: Modelar acople torsional como conjunto inspeccionable

Tarea: crear assets individuales:

- `bolt-m27`
- `nut-m27`
- `locking-bracket`
- `torsion-coupling-vulcanized-insert`
- `coupling-pipe`
- `t-bracket`

Luego crear un ensamblaje de referencia `torsion-coupling` solo para preview, manteniendo las piezas individuales como assets inspeccionables.

Conectores minimos:

- `section-a-coupling-axis`
- `section-b-coupling-axis`
- `bolt-axis`
- `nut-side`
- `bracket-seat`

Validacion del ticket: el acople no queda reducido a un cilindro unico.

- [x] Hecho
- [ ] No hecho

## Ticket 5: Modelar punto de fondeo de alta carga

Tarea: crear `heavy-load-mooring-point` como oreja/placa soldable integrada a la seccion metalica, con geometria apta para carga de referencia de 210 kN.

Conectores:

- `weld-seat`
- `shackle-eye`
- `load-axis`

Validacion del ticket: el asset incluye cara/asiento de soldadura y ojo alineado para grillete.

- [x] Hecho
- [ ] No hecho

## Ticket 6: Modelar barandas y accesorios

Tarea: crear:

- `railing-post`
- `railing-tube`
- `net-hook`
- `lamp-post-socket` solo si se necesita en el modulo visible

Dimensiones base: baranda de 1.0 m de alto. Los hooks deben poder apuntar arriba, abajo o ambos si se requiere variante.

Conectores:

- `post-socket`
- `rail-top`
- `rail-mid`
- `net-hook-seat`

Validacion del ticket: postes y tubos se conectan sin duplicar barandas completas por cada seccion.

- [x] Hecho
- [ ] No hecho

## Ticket 7: Modelar red liviana

Tarea: crear `net-panel-side` y `net-panel-bottom` como malla o plano texturizado liviano, separados de la estructura rigida.

Conectores:

- `net-attachment-*`

Validacion del ticket: la red no usa tubos Babylon legacy como estructura real.

- [x] Hecho
- [ ] No hecho

## Ticket 8: Crear manifests iniciales

Tarea: para cada asset publicado, crear `{asset-name}.json` junto al GLB con:

- `schemaVersion`
- `id`
- `name`
- `assetTypeId`
- convencion espacial
- dimensiones medidas/declaradas
- conectores importados desde Blender
- reglas de compatibilidad basicas

Validacion del ticket: `asset.glb + asset.json` bastan para cargar el activo en el editor de twin-assets.

- [x] Hecho
- [ ] No hecho

## Ticket 9: Registrar assets en toolbar por discovery

Tarea: asegurar que cada asset nuevo tenga GLB y PNG para que `/__asset-catalog/discover` lo agregue al toolbar.

Contrato actual del toolbar:

- `id`: nombre de carpeta y archivo base.
- `url`: `/assets/{id}/{id}.glb`.
- `thumbnail`: `/assets/{id}/{id}-render.png`.
- `label`: se genera desde el `id` reemplazando guiones por espacios.

Nota: la app no lee todavia `{asset-name}.json` para poblar el toolbar; el discovery de carpetas con GLB + PNG es la fuente de verdad.

Validacion del ticket: cada asset nuevo aparece en el toolbar, carga su GLB al hacer click y muestra thumbnail si existe `{asset-name}-render.png`.

- [x] Hecho
- [ ] No hecho

## Ticket 10: Crear ensamblaje JSON de modulo de referencia

Tarea: crear `public/assets/assemblies/module-system-reference.json` con instancias de secciones, pontones, acoples, barandas, fondeo y redes.

Regla: cada instancia debe tener `instanceId` unico y `assetType` separado.

Validacion del ticket: el ensamblaje no hardcodea geometria; solo referencia assets y transformaciones.

- [x] Hecho
- [ ] No hecho

## Ticket 11: Validacion visual y tecnica

Tarea: generar renders PNG para toolbar y revisar:

- escala metrica plausible;
- origen local;
- conectores visibles/importables;
- materiales simples;
- nombres de objetos legibles;
- mallas visibles aptas para registro en agua/reflexion/refraccion;
- ausencia de colliders/helpers exportados como geometria visible.

Validacion del ticket: cada asset abre en Blender, exporta GLB, renderiza PNG y puede ser inspeccionado por el flujo de `twin-assets`.

- [x] Hecho
- [ ] No hecho

## Fuera de alcance

- Calculo estructural.
- Simulacion fisica de torsion, flotacion o cargas.
- LOD automatico.
- Ensamblaje final hardcodeado en Babylon.
- Modelar soldaduras como piezas inspeccionables, salvo requerimiento explicito.
