# Editor de ensamblajes en pantalla

## Ticket 1: Plan de trabajo

Tarea: documentar el plan de implementación del editor.

Validación: existe `docs/plan/assembly-editor-tickets.md` con tickets, tarea y validación.

Estado: cerrado.

## Ticket 2: Exponer instancias editables del ensamblaje

Tarea: modificar el loader para retornar las instancias cargadas y una copia editable del JSON base.

Validación: `pnpm build` pasa y `loadSiteTwinAssets` puede recibir el resultado del ensamblaje.

Estado: cerrado.

## Ticket 3: Selección y gizmos

Tarea: crear un editor en pantalla con `GizmoManager` para seleccionar instancias y mover/rotar/escalar.

Validación: `pnpm build` pasa y el editor permite alternar posición, rotación y escala.

Estado: cerrado.

## Ticket 4: Panel de transformaciones

Tarea: mostrar el objeto seleccionado y sus valores `position`, `rotation` y `scale`.

Validación: al seleccionar y mover un objeto, el panel refleja los valores actuales.

Estado: cerrado.

## Ticket 5: Exportar JSON

Tarea: agregar botón para copiar/descargar el JSON actualizado del ensamblaje.

Validación: el JSON exportado contiene los cambios de transformación de las instancias editadas.

Estado: cerrado.
