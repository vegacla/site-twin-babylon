# Cambios al diseño anterior para aprovechar las capacidades nativas de Babylon.js

## Propósito

Este documento modifica el diseño definido en `fondo-envolvente-y-luz-solar-babylon.md`.

El objetivo es evitar implementar desde cero efectos que Babylon.js ya proporciona. La nueva estrategia consiste en:

- usar `WaterMaterial` para la superficie;
- usar `SkyMaterial` o un skybox para el cielo y el sol visible;
- usar `DirectionalLight` para la iluminación solar;
- usar `VolumetricLightScatteringPostProcess` cuando se requieran rayos de luz;
- usar niebla, materiales de fondo y postprocesos existentes;
- mantener código propio únicamente para coordinar la profundidad, el cruce de la superficie y el ambiente submarino.

Babylon.js proporciona estos componentes por separado, pero no ofrece un sistema submarino integral que los coordine automáticamente. Por tanto, se conserva una abstracción propia de alto nivel, pero sus implementaciones deben envolver capacidades existentes del motor en lugar de reemplazarlas.

---

## 1. Cambio conceptual principal

### Diseño anterior

El diseño anterior podía interpretarse como la creación manual de:

- superficie de agua;
- reflejos;
- refracción;
- cielo;
- sol;
- rayos solares;
- fondo ambiental;
- absorción por profundidad;
- cáusticas.

### Diseño corregido

La responsabilidad se divide así:

```text
Babylon.js
├── WaterMaterial
├── SkyMaterial o skybox
├── DirectionalLight
├── ShadowGenerator
├── Scene fog
├── BackgroundMaterial
├── VolumetricLightScatteringPostProcess
├── ImageProcessingConfiguration
└── NodeMaterial / ShaderMaterial cuando sea necesario

Código propio
├── MarineEnvironmentController
├── cálculo de profundidad
├── transición aire/agua
├── selección de modos
├── sincronización de parámetros
├── fondo submarino específico
└── cáusticas, sólo si se requieren
```

El código propio debe actuar como coordinador.

---

## 2. Dependencias

El proyecto ya usa:

```text
@babylonjs/core
```

Para usar los materiales adicionales se debe agregar:

```powershell
pnpm add @babylonjs/materials
```

Los materiales `WaterMaterial` y `SkyMaterial` pertenecen a esa biblioteca adicional. Babylon documenta `WaterMaterial` como un material avanzado que requiere al menos una textura de relieve para renderizar el agua correctamente. `SkyMaterial` genera un cielo dinámico sin depender de una textura de skybox.

Importaciones previstas:

```ts
import { WaterMaterial, SkyMaterial } from "@babylonjs/materials";
```

Los demás componentes permanecen en `@babylonjs/core`.

---

# Parte I: superficie del agua

## 3. Reemplazar `StandardMaterial` por `WaterMaterial`

### Eliminar como implementación principal

Debe dejar de usarse un `StandardMaterial` transparente como material principal de la superficie:

```ts
const waterMaterial = new StandardMaterial("water-material", scene);
```

Ese material puede producir:

- una lámina coloreada;
- transparencia;
- brillo especular básico;

pero no resuelve adecuadamente:

- ondas;
- reflexión;
- refracción;
- deformación óptica;
- color cercano y lejano.

### Usar `WaterMaterial`

La superficie debe usar `WaterMaterial`.

Responsabilidades que se delegan a Babylon:

- animación de ondas;
- normal map;
- reflexión;
- refracción;
- mezcla de color;
- brillo superficial;
- deformación visual.

Responsabilidades que siguen siendo propias:

- decidir el modo geométrico del agua;
- tamaño del plano;
- seguimiento de cámara;
- nivel del agua;
- lista de mallas reflejadas o refractadas;
- ajustes por calidad;
- transición submarina.

---

## 4. Mantener los tres modos geométricos

Los tres modos existentes siguen siendo válidos:

```ts
type WaterMode = "module-bounds" | "fixed-large" | "camera-follow";
```

No deben mezclarse con el tipo de material.

La abstracción debe separar:

```text
estrategia geométrica
material y apariencia
```

Ejemplo conceptual:

```ts
interface WaterSurface {
  readonly mesh: Mesh;

  update(camera: UniversalCamera): void;
  dispose(): void;
}
```

Las tres implementaciones pueden compartir la misma instancia de `WaterMaterial`.

### `module-bounds`

- plano fijo;
- tamaño calculado a partir del módulo;
- conserva el comportamiento inicial;
- útil para pruebas de límites;
- su borde puede ser visible.

### `fixed-large`

- plano fijo de gran extensión;
- apropiado cuando el área operativa está acotada;
- el borde se aleja, pero no desaparece.

### `camera-follow`

- plano moderado;
- sigue la cámara en X y Z;
- mantiene Y en el nivel del agua;
- evita alcanzar físicamente el borde durante navegación normal;
- recomendado para la escena actual.

---

## 5. Lista de render de reflexión y refracción

`WaterMaterial` no debe incluir indiscriminadamente todas las mallas.

Se debe decidir qué elementos participan.

### Candidatos para refracción

- redes;
- cables;
- muertos;
- fondo marino;
- partes sumergidas de las jaulas;
- objetos bajo el agua.

### Candidatos para reflexión

- pasillos;
- estructuras sobre la superficie;
- cielo;
- elementos flotantes;
- objetos que sobresalen del agua.

No se deben incluir:

- colliders invisibles;
- cúpula submarina;
- helpers;
- gizmos;
- marcadores de edición;
- HUD;
- elementos no visibles.

Debe existir una función central para registrar mallas:

```ts
registerWaterRenderable(mesh, {
  reflection: true,
  refraction: true,
});
```

Esto evita repartir llamadas directas por todo `main.ts`.

---

## 6. Textura de relieve

`WaterMaterial` necesita una textura de relieve o bump map.

Debe representar ondas pequeñas y continuas, no olas oceánicas exageradas.

Requisitos:

- textura repetible;
- escala coherente con metros;
- movimiento lento;
- deformación moderada;
- sin afectar la precisión visual del builder.

El agua del builder debe priorizar legibilidad.

No debe distorsionar en exceso:

- cables;
- conectores;
- redes;
- medidas;
- puntos de selección.

---

# Parte II: cielo y sol visible

## 7. Usar `SkyMaterial` o skybox

El fondo aéreo no debe depender exclusivamente de:

```ts
scene.clearColor;
```

Se debe crear un cielo real mediante una de estas opciones.

### Opción A: `SkyMaterial`

Recomendada para esta etapa.

Ventajas:

- cielo procedural;
- sin imágenes externas;
- parámetros de turbidez e inclinación solar;
- posición solar configurable;
- transición más coherente con una luz direccional.

### Opción B: skybox

Adecuada si existe:

- textura HDR;
- cubemap;
- fotografía panorámica;
- entorno real del centro.

Para el prototipo actual, usar `SkyMaterial`.

---

## 8. Fuente solar única

Debe existir una única definición solar:

```ts
interface SunState {
  direction: Vector3;
  color: Color3;
  intensity: number;
}
```

De ella deben derivarse:

- `DirectionalLight.direction`;
- posición visual del sol;
- parámetros de `SkyMaterial`;
- brillo del agua;
- dirección de rayos volumétricos;
- dirección de cáusticas;
- iluminación del fondo submarino.

No se deben mantener direcciones solares independientes.

---

## 9. `DirectionalLight`

Se conserva `DirectionalLight` como fuente principal.

Babylon resuelve:

- iluminación direccional;
- sombras;
- interacción con materiales;
- integración con `ShadowGenerator`.

El controlador propio debe modificar gradualmente:

- intensidad;
- color;
- contribución submarina.

La luz no debe apagarse mediante un cambio binario al cruzar Y = 0.

---

## 10. Sol visible

Hay dos alternativas nativas.

### Sol integrado en `SkyMaterial`

Usar la configuración del material para representar la posición solar en el cielo.

Es la opción más sencilla cuando el sol sólo debe verse sobre la superficie.

### Malla emisiva para efectos adicionales

Crear una esfera o disco emisivo únicamente cuando sea necesario:

- aplicar dispersión volumétrica;
- controlar el halo;
- usar un postproceso asociado a una malla fuente;
- ocultarlo bajo el agua de forma independiente.

La posición debe derivarse de la misma dirección de la luz.

---

# Parte III: rayos solares

## 11. Usar `VolumetricLightScatteringPostProcess`

El diseño anterior planteaba la posibilidad de crear conos o planos transparentes.

Esa solución puede conservarse como modo de muy bajo costo, pero el modo nativo preferido es:

```text
VolumetricLightScatteringPostProcess
```

Babylon lo implementa como un postproceso asociado a:

- una cámara;
- una malla que actúa como fuente;
- parámetros de muestreo;
- intensidad y decaimiento.

Debe activarse sólo cuando:

- la calidad visual lo permita;
- el sol sea visible;
- el usuario esté bajo el agua o cerca de la superficie;
- aporte valor visual.

No debe estar siempre activo en el builder.

---

## 12. Perfiles de calidad

```ts
type MarineVisualQuality = "low" | "medium" | "high";
```

### `low`

- sin dispersión volumétrica;
- sin cáusticas;
- `WaterMaterial` con ajustes simples;
- cielo procedural;
- niebla;
- fondo submarino simple.

### `medium`

- `WaterMaterial`;
- cielo procedural;
- dispersión volumétrica limitada;
- fondo submarino con degradado;
- cáusticas simples opcionales.

### `high`

- más muestras volumétricas;
- reflexión y refracción más completas;
- mejor textura de ondas;
- cáusticas avanzadas;
- postprocesamiento adicional.

El modo por defecto del builder debe ser `medium` o `low`.

---

# Parte IV: fondo envolvente submarino

## 13. Qué se conserva del diseño anterior

Babylon dispone de skyboxes y materiales ambientales, pero no incluye un componente listo llamado, por ejemplo:

```text
UnderwaterEnvironment
```

que coordine automáticamente:

- nivel del agua;
- profundidad de cámara;
- horizonte submarino;
- degradado;
- color de niebla;
- absorción;
- sol;
- transición aire/agua.

Por tanto, esta parte sigue siendo propia.

---

## 14. Reutilizar primitivas nativas

La implementación debe usar componentes existentes:

- `MeshBuilder.CreateSphere` o `CreateBox`;
- `BackgroundMaterial`, `NodeMaterial` o `ShaderMaterial`;
- `Scene.fogMode`;
- `scene.clearColor`;
- `ImageProcessingConfiguration` cuando sea necesario.

No se debe crear un sistema de render independiente.

---

## 15. Alternativas para el fondo submarino

### Opción inicial: esfera invertida y `BackgroundMaterial`

Adecuada para:

- color uniforme;
- fondo simple;
- bajo costo;
- ocultar el borde del agua.

Limitación:

- un degradado complejo según profundidad y dirección solar puede requerir una textura o material personalizado.

### Opción intermedia: esfera invertida con textura de degradado

- textura vertical;
- tonos superiores, de horizonte y profundos;
- actualización simple;
- costo bajo.

### Opción recomendada a mediano plazo: `NodeMaterial`

Usar `NodeMaterial` cuando se necesite:

- degradado procedural;
- influencia solar;
- variación por profundidad;
- color dependiente de la dirección;
- mezcla con niebla.

No es necesario escribir todo el shader manualmente.

---

## 16. Sincronización obligatoria

El fondo submarino debe usar el mismo estado ambiental que:

- la niebla;
- el `clearColor`;
- la luz solar;
- el agua;
- el postproceso volumétrico.

Debe cumplirse aproximadamente:

```text
color de horizonte
≈ fogColor distante
≈ clearColor submarino
```

Esto elimina bandas y discontinuidades.

---

# Parte V: absorción por profundidad

## 17. Mantener un controlador propio

Babylon no conoce el significado de Y = 0 como nivel del mar de esta aplicación.

Se necesita un controlador propio:

```ts
class MarineEnvironmentController {
  update(camera: UniversalCamera, deltaSeconds: number): void;
}
```

Debe calcular:

- profundidad;
- factor aire/agua;
- factor de profundidad;
- colores;
- intensidades;
- niebla;
- exposición;
- activación de efectos.

---

## 18. Estado ambiental compartido

```ts
interface MarineEnvironmentState {
  depth: number;
  underwaterFactor: number;
  depthFactor: number;

  fogColor: Color3;
  fogStart: number;
  fogEnd: number;

  ambientColor: Color3;
  ambientIntensity: number;

  sunColor: Color3;
  sunIntensity: number;

  clearColor: Color4;

  volumetricIntensity: number;
  causticsIntensity: number;
}
```

El controlador debe calcular esta estructura una vez por frame.

Después debe aplicarse a componentes nativos.

---

## 19. Propiedades que debe actualizar

### Escena

- `scene.fogColor`;
- `scene.fogStart`;
- `scene.fogEnd`;
- `scene.clearColor`.

### Luz ambiental

- intensidad;
- color;
- color de suelo.

### Luz solar

- intensidad;
- color;
- dirección si cambia la hora.

### Agua

- colores;
- intensidad de ondas;
- parámetros visuales que dependan del modo.

### Fondo submarino

- degradado;
- intensidad solar;
- color distante.

### Dispersión volumétrica

- exposición;
- densidad;
- peso;
- decaimiento;
- activación.

### Procesamiento de imagen

Opcionalmente:

- exposición;
- contraste;
- tonemapping;
- color grading.

---

## 20. Curvas, no condiciones binarias

Debe eliminarse cualquier lógica similar a:

```ts
if (underwater) {
  // valores submarinos
} else {
  // valores aéreos
}
```

Puede conservarse una condición sólo para activar o desactivar componentes que no admitan intensidad cero de forma eficiente, pero los valores visuales deben interpolarse.

Ejemplo de banda de transición:

```text
Y +2 m  completamente aéreo
Y  0 m  cruce
Y -3 m  completamente submarino
```

---

# Parte VI: cáusticas

## 21. Qué no proporciona Babylon como solución integral

Babylon proporciona materiales, texturas, proyectores y shaders, pero no una solución general automática de cáusticas submarinas ligada a `WaterMaterial`.

Por tanto, las cáusticas siguen siendo una extensión propia.

---

## 22. Implementación recomendada

Primera versión:

- textura animada;
- aplicada sólo a objetos seleccionados;
- intensidad dependiente de profundidad;
- desactivable por perfil;
- sin simulación física.

Posibles mecanismos:

- textura emisiva animada;
- textura proyectada;
- `NodeMaterial`;
- plugin de material;
- material personalizado.

Debe evitarse modificar cada material de dominio de forma irreversible.

Conviene crear una interfaz:

```ts
interface CausticsController {
  register(mesh: Mesh): void;
  unregister(mesh: Mesh): void;
  update(state: MarineEnvironmentState): void;
  dispose(): void;
}
```

---

# Parte VII: arquitectura revisada

## 23. Componentes finales

```text
MarineEnvironmentController
├── calcula MarineEnvironmentState
├── coordina profundidad
└── aplica transiciones

WaterSurface
├── ModuleBoundsWaterSurface
├── FixedLargeWaterSurface
└── CameraFollowWaterSurface
        │
        └── todas usan WaterMaterial

SkyEnvironment
├── SkyMaterial
├── configuración solar
└── cielo aéreo

UnderwaterBackground
├── esfera invertida
├── BackgroundMaterial o NodeMaterial
└── sincronización con niebla y sol

SunEnvironment
├── DirectionalLight
├── sol visual
├── ShadowGenerator
└── VolumetricLightScatteringPostProcess

CausticsController
└── opcional
```

---

## 24. Qué debe eliminarse del diseño anterior

Eliminar como responsabilidad propia:

- shader manual para ondas básicas;
- reflexión manual;
- refracción manual;
- brillo especular solar manual;
- cielo procedural hecho desde cero;
- sistema volumétrico construido con geometría como primera opción;
- lógica solar duplicada.

---

## 25. Qué debe conservarse

Conservar:

- tres modos geométricos del agua;
- fondo submarino envolvente;
- cálculo propio de profundidad;
- transición gradual;
- estado ambiental central;
- sincronización de niebla;
- sincronización de `clearColor`;
- perfiles de calidad;
- cáusticas opcionales;
- separación entre builder y viewer.

---

# Plan de migración desde `main.ts`

## 26. Fase 1: instalar y usar materiales nativos

1. Instalar `@babylonjs/materials`.
2. Importar `WaterMaterial`.
3. Importar `SkyMaterial`.
4. Mantener temporalmente todas las clases y funciones en `main.ts`.
5. Reemplazar el material actual de agua.
6. Configurar bump map.
7. Registrar las mallas de reflexión y refracción.
8. Verificar los tres modos de agua.

## 27. Fase 2: cielo y sol

1. Crear una malla de cielo.
2. Aplicar `SkyMaterial`.
3. Definir una dirección solar central.
4. Sincronizar `SkyMaterial` y `DirectionalLight`.
5. Verificar que sol y sombras coincidan.
6. Mantener el `clearColor` sólo como respaldo.

## 28. Fase 3: fondo submarino

1. Crear esfera invertida.
2. Aplicar `BackgroundMaterial` o una textura de degradado.
3. Seguir la cámara en X y Z.
4. Desactivar colisiones, picking y sombras.
5. Sincronizar con niebla.
6. Sincronizar con `clearColor`.
7. Confirmar que desaparezca el borde rectangular.

## 29. Fase 4: controlador ambiental

1. Crear `MarineEnvironmentState`.
2. Crear función de cálculo de profundidad.
3. Crear transición suave aire/agua.
4. Reemplazar cambios binarios.
5. Actualizar niebla.
6. Actualizar luces.
7. Actualizar fondo.
8. Actualizar agua.
9. Actualizar exposición.

## 30. Fase 5: volumetría

1. Crear malla visual del sol si es necesaria.
2. Agregar `VolumetricLightScatteringPostProcess`.
3. Activarlo sólo en perfiles adecuados.
4. Reducir intensidad con profundidad.
5. Medir costo.

## 31. Fase 6: cáusticas

1. Implementar textura animada.
2. Registrar mallas afectadas.
3. Atenuar con profundidad.
4. Desactivar en calidad baja.
5. Verificar legibilidad.

## 32. Fase 7: extracción desde `main.ts`

Después de validar el comportamiento:

```text
src/
├── main.ts
├── environment/
│   ├── marine-environment-controller.ts
│   ├── marine-environment-state.ts
│   ├── sun-environment.ts
│   ├── sky-environment.ts
│   ├── underwater-background.ts
│   └── caustics-controller.ts
└── water/
    ├── water-surface.ts
    ├── module-bounds-water-surface.ts
    ├── fixed-large-water-surface.ts
    ├── camera-follow-water-surface.ts
    └── create-water-material.ts
```

`main.ts` debe limitarse finalmente a:

- crear engine;
- crear escena;
- crear cámara;
- construir el centro;
- construir sistemas ambientales;
- conectar el ciclo de actualización;
- iniciar render;
- liberar recursos.

---

# Criterios de aceptación

La migración se considera correcta cuando:

- el agua usa `WaterMaterial`;
- las ondas no se implementan manualmente;
- la reflexión y refracción provienen del material de Babylon;
- el cielo usa `SkyMaterial` o skybox;
- la dirección solar es única;
- la luz y el sol visible coinciden;
- el borde rectangular del agua no aparece;
- el fondo submarino se funde con la niebla;
- no existen cambios abruptos al cruzar la superficie;
- la intensidad solar disminuye gradualmente;
- los efectos volumétricos pueden desactivarse;
- los tres modos geométricos del agua continúan funcionando;
- el rendimiento sigue siendo adecuado para doce jaulas y su sistema de fondeo.

---

# Decisión final

Babylon.js debe encargarse de los efectos genéricos de renderizado.

El proyecto sólo debe implementar la lógica que pertenece al dominio marino:

- nivel del agua;
- profundidad;
- transición ambiental;
- selección de calidad;
- coordinación de sistemas;
- horizonte submarino;
- reglas de legibilidad del builder.

La solución no consiste en reemplazar las abstracciones anteriores, sino en cambiar sus implementaciones para que actúen como adaptadores y coordinadores de capacidades nativas de Babylon.js.
