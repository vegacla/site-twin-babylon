El módulo metálico aparece al inicio y luego desaparece cuando WaterMaterial termina de activar sus renderizados de reflexión y refracción.

La causa probable es que las estructuras visibles cercanas a la superficie no están registradas correctamente en el sistema de render del agua, o coinciden exactamente con el plano en Y = 0, produciendo problemas de composición y profundidad.

La corrección consiste en:

registrar pasillos, marcos y demás estructuras visibles en las listas del agua;
excluir colliders y helpers;
separar ligeramente las estructuras del plano de agua;
revisar orden de renderizado, profundidad y transparencia;
centralizar ese registro como parte del contrato de cada asset.

Pasos para solucionarlo:

Confirmar que la desaparición ocurre cuando WaterMaterial termina de inicializar sus render targets, no por colisiones, cámara o niebla.
Identificar todas las mallas visibles que intersectan, cruzan o quedan próximas al nivel del agua.
Separar esas mallas en tres grupos:
elementos que deben reflejarse;
elementos que deben refractarse;
elementos que deben participar en ambos.
Registrar explícitamente pasillos, marcos metálicos, tuberías, boyas y cualquier estructura visible cercana a la superficie en las listas de render del agua.
No registrar colliders invisibles, helpers, gizmos, cielo, cúpula submarina ni la propia malla de agua.
Revisar que el registro ocurra después de crear cada malla y antes de que comience el render loop.
Evitar que la lógica de registro quede dispersa. Centralizarla en un servicio o registro de renderizado del agua.
Hacer que cada builder o fábrica de activos devuelva las mallas visibles creadas, para que el sistema de agua pueda registrarlas sin depender de nombres concretos.
Verificar que los pasillos metálicos no coincidan exactamente con Y = 0.
Elevar ligeramente los pasillos y marcos flotantes para evitar z-fighting o conflictos de profundidad con la superficie.
Mantener la base de los pasillos unos centímetros sobre el agua, sin alterar su escala física de forma significativa.
Revisar el orden de renderizado de agua, cielo, cúpula y estructuras.
Asegurarse de que el agua no renderice por encima de todo mediante un renderingGroupId incorrecto.
Mantener la superficie en un grupo compatible con los objetos opacos y transparentes que la rodean.
Revisar que los materiales metálicos sigan siendo opacos y no estén usando accidentalmente alpha, transparencia o mezcla.
Verificar que ninguna rutina ambiental cambie visibility, isVisible, alpha, layerMask o renderingGroupId de las estructuras durante los primeros frames.
Comprobar que la cúpula submarina no escriba profundidad de manera que tape las mallas del módulo.
Si la cúpula usa un material de fondo, desactivar su escritura de profundidad o ubicarla en un grupo de fondo.
Revisar que el cielo tampoco escriba profundidad delante de las estructuras.
Confirmar que la cámara y las mallas comparten la misma layerMask.
Añadir una prueba temporal que desactive WaterMaterial.
Si el módulo deja de desaparecer al desactivar el agua, confirmar que el problema está en la composición de reflexión/refracción o en el orden de renderizado.
Añadir una segunda prueba temporal con un material de agua simple y opaco.
Comparar ambos resultados para aislar si el fallo proviene del render target del agua o de la intersección geométrica con Y = 0.
Registrar primero sólo un pasillo y un marco en el agua.
Confirmar que permanecen visibles después de la inicialización.
Extender el registro al resto de estructuras visibles.
Verificar que las mallas registradas no se dupliquen en las listas del agua.
Mantener una única fuente de verdad para las mallas que participan en reflexión y refracción.
Añadir una validación de desarrollo que detecte mallas visibles cercanas a la superficie que no estén registradas.
Probar la escena:
desde arriba;
justo sobre la superficie;
cruzando el agua;
desde abajo;
durante los primeros segundos de carga.
Confirmar que el módulo no desaparezca al terminar la compilación de shaders o la creación de render targets.
Medir rendimiento después de registrar todas las mallas.
Si el costo aumenta demasiado, registrar ensamblajes o mallas agrupadas en vez de piezas muy pequeñas.
Mantener fuera del agua cualquier representación sólo técnica o de edición.
Documentar en la arquitectura que todo asset visible debe declarar su participación en:
sombras;
reflexión;
refracción;
colisiones;
picking.
Tratar ese registro como parte del contrato de creación del asset, no como una corrección posterior.
