# Plan de autoload de assets

## Objetivo

Permitir que la app descubra assets publicados y los muestre en el toolbar sin editar `src/editor/asset-catalog.ts` por cada GLB nuevo.

## Estado actual

- El toolbar carga assets con `loadEditorAssets()` desde `src/editor/asset-catalog.ts`.
- `asset-catalog.ts` intenta cargar `/__asset-catalog/discover`.
- Si el discovery falla, el toolbar queda vacio y muestra estado de error.
- Cada entrada apunta a `/assets/{id}/{id}.glb`.
- El thumbnail esperado es `/assets/{id}/{id}-render.png`.
- El discovery falla un asset si no tiene GLB y PNG.
- Los errores de discovery se escriben en `logs/assets-autoload.log`.

## Ticket 1: Crear discovery de assets

Tarea: crear endpoint Vite `/__asset-catalog/discover` que escanee `public/assets`.

Reglas:

- Ignorar `public/assets/assemblies`.
- Aceptar solo carpetas con `{id}.glb` y `{id}-render.png`.
- Excluir assets incompletos.
- Escribir faltantes en `logs/assets-autoload.log`.

Validacion del ticket: el endpoint devuelve solo assets completos y registra en archivo los assets incompletos.

- [x] Hecho
- [ ] No hecho

## Ticket 2: Cargar catalogo desde la app

Tarea: cambiar `src/editor/asset-catalog.ts` para exponer `loadEditorAssets()`.

Reglas:

- Intentar cargar `/__asset-catalog/discover`.
- Validar campos minimos `id`, `label` y `url`.
- Exigir `thumbnail`.
- No usar fallback fijo: si falla el fetch o el JSON es invalido, fallar visiblemente para probar discovery.

Validacion del ticket: con discovery valido, el toolbar usa sus entradas; si falla el endpoint, el toolbar no muestra assets.

- [x] Hecho
- [ ] No hecho

## Ticket 3: Inicializar toolbar de forma asincrona

Tarea: cambiar `AssemblyEditor` para crear `AssetToolbar` despues de resolver `loadEditorAssets()`.

Validacion del ticket: la app no rompe durante el arranque y el toolbar aparece cuando termina la carga del catalogo.

- [x] Hecho
- [ ] No hecho

## Ticket 4: Mantener colocacion de assets sin cambios

Tarea: asegurar que `AssetPlacementTool` siga usando `asset.url` y que no dependa del manifest para colocar el GLB.

Validacion del ticket: hacer click en un asset del catalogo carga el GLB, permite previsualizarlo y colocarlo en escena.

- [x] Hecho
- [ ] No hecho

## Ticket 5: Usar manifest solo como metadata opcional

Tarea: conservar `manifest` como campo opcional para futuras reglas de conectores, dimensiones y compatibilidad.

Validacion del ticket: un asset sin `manifest` sigue funcionando en el toolbar.

- [ ] Hecho
- [x] No hecho

## Fuera de alcance

- Escaneo automatico del filesystem desde el browser.
- Generar `catalog.json` en runtime.
- Validar GLB completo antes de mostrarlo.
- Cambiar el formato de ensamblajes.
