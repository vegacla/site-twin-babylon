# Fondo envolvente y luz solar para una escena marina en Babylon.js

## Objetivo

Este documento define cómo implementar dos sistemas visuales independientes pero coordinados en una escena marina construida con Babylon.js:

1. Un fondo envolvente submarino que elimine la percepción de bordes geométricos en la superficie del agua y simule continuidad visual hacia el horizonte.
2. Un sistema solar que incluya sol visible, luz direccional, absorción con la profundidad, brillo superficial, refracción, haces solares y cáusticas.

La implementación debe integrarse con una escena existente que ya contiene:

- una superficie de agua;
- tres estrategias de extensión del agua;
- un módulo de jaulas;
- redes peceras;
- pasillos;
- cables;
- muertos;
- fondo marino;
- cámara `UniversalCamera`;
- movimiento libre sin gravedad;
- niebla dependiente de la profundidad.

La escena usa la convención:

```text
1 unidad Babylon = 1 metro
nivel del agua = Y 0
profundidad = valores Y negativos
```

El objetivo no es producir una simulación físicamente exacta. El objetivo es obtener una representación coherente, continua, legible y suficientemente liviana para un editor 3D y un visor operacional.

## Separación de responsabilidades

La superficie del agua, el fondo envolvente y el sistema solar no deben implementarse como una sola unidad.

```text
WaterSurface
UnderwaterEnvironment
SunEnvironment
```

### `WaterSurface`

Responsable de representar la lámina de agua, definir el nivel del mar, mostrar ondas y producir reflexión y refracción. Debe funcionar con los modos `module-bounds`, `fixed-large` y `camera-follow`.

No debe simular el horizonte lejano ni controlar la iluminación submarina global.

### `UnderwaterEnvironment`

Responsable de cubrir visualmente todo el campo de visión, evitar que aparezca el `clearColor` detrás del agua, simular continuidad hacia el horizonte, aplicar un degradado submarino y coordinarse con la niebla y la profundidad de la cámara.

No debe tener colisiones, picking ni geometría física asociada al centro.

### `SunEnvironment`

Responsable de definir una única dirección solar, coordinar el disco solar con la `DirectionalLight`, controlar la pérdida de luz por profundidad y alimentar brillo, refracción, rayos y cáusticas.

# Parte I: fondo envolvente submarino

## Problema visual

Una superficie de agua construida como un plano finito siempre tiene límites geométricos. Agrandarla o moverla con la cámara sólo aleja el borde; no lo elimina.

Desde debajo del agua, cuando el borde entra en el campo de visión, aparece una transición brusca entre:

- el color oscuro del plano;
- el color de fondo de la escena;
- la niebla;
- el cielo.

Esto genera una banda o rectángulo visible que rompe la continuidad visual.

## Estrategia

Crear una esfera o cúpula invertida alrededor de la cámara. Debe cubrir todo el campo de visión y renderizarse desde dentro.

La opción recomendada es una esfera o semiesfera invertida porque:

- no presenta esquinas;
- evita bordes rectos;
- funciona al mirar en cualquier dirección;
- permite un degradado vertical;
- puede seguir a la cámara.

## Abstracción propuesta

```ts
interface UnderwaterEnvironment {
  readonly mesh: Mesh;

  update(context: UnderwaterEnvironmentContext): void;
  setEnabled(enabled: boolean): void;
  dispose(): void;
}

interface UnderwaterEnvironmentContext {
  cameraPosition: Vector3;
  waterLevel: number;
  sunDirection: Vector3;
  fogColor: Color3;
  depthFactor: number;
  deltaSeconds: number;
}
```

Configuración:

```ts
interface UnderwaterEnvironmentOptions {
  radius: number;
  waterLevel: number;
  followCameraXZ: boolean;
  followCameraY: boolean;

  surfaceColor: Color3;
  horizonColor: Color3;
  deepColor: Color3;
}
```

## Posición

La cúpula debe seguir a la cámara en X y Z:

```text
dome.position.x = camera.position.x
dome.position.z = camera.position.z
```

La posición vertical debe permanecer inicialmente vinculada al nivel del agua:

```text
dome.position.y = waterLevel
```

No conviene seguir la cámara en Y durante la primera implementación, porque puede destruir la percepción de profundidad.

## Tamaño

El radio debe ser mayor que la distancia final de niebla y que la distancia máxima de visibilidad.

```text
domeRadius >= fogEnd * 2
```

Ejemplo:

```text
fogEnd submarino = 150 m
radio de cúpula = 500 m
```

La geometría puede tener resolución baja o media. El detalle debe provenir del material, no de una esfera densamente subdividida.

## Material

Se recomienda usar un `ShaderMaterial` o `NodeMaterial` no iluminado. El shader debe calcular el color usando:

- dirección vertical del fragmento;
- profundidad de la cámara;
- dirección solar;
- color de niebla;
- posición relativa al horizonte.

## Degradado vertical

Debe haber al menos tres zonas:

```text
zona superior: cercana a la superficie
zona media: horizonte submarino
zona inferior: profundidad
```

Parámetros:

```ts
surfaceColor;
horizonColor;
deepColor;
```

La interpolación debe ser suave. No usar negro absoluto, porque aplana la escena y hace desaparecer cables, redes y muertos.

## Respuesta a la profundidad

Calcular:

```ts
const depth = Math.max(0, waterLevel - camera.position.y);
const depthFactor = clamp(depth / maximumVisualDepth, 0, 1);
const smoothDepth = depthFactor * depthFactor * (3 - 2 * depthFactor);
```

Cerca de la superficie:

- mayor luminosidad;
- más diferencia entre parte superior e inferior;
- mayor influencia solar.

En profundidad media:

- predominio azul-verde;
- menos contraste;
- horizonte más difuso.

Cerca del fondo:

- menor luminosidad;
- menor distancia visual;
- menor diferencia cromática entre zonas.

## Relación con la niebla

El color del horizonte debe aproximarse al color de la niebla distante:

```text
horizonColor ≈ fogColor
```

La cúpula debe estar más lejos que `fogEnd`:

```text
fogEnd < domeRadius
```

La geometría real debe fundirse con la niebla antes de alcanzar visualmente la cúpula.

## Relación con `scene.clearColor`

Bajo el agua:

```text
clearColor ≈ fogColor ≈ color de horizonte distante
```

Esto evita que un píxel no cubierto por la cúpula revele un celeste incompatible.

Sobre el agua, el `clearColor` vuelve gradualmente al color del cielo.

## Relación con la superficie de agua

El fondo envolvente no reemplaza la superficie. La lámina sigue siendo necesaria para:

- reflexión;
- refracción;
- ondas;
- lectura del nivel del mar;
- cruce entre aire y agua.

El fondo debe funcionar con los tres modos:

```ts
type WaterMode = "module-bounds" | "fixed-large" | "camera-follow";
```

## Configuración gráfica

La cúpula debe tener:

```text
colisiones: desactivadas
picking: desactivado
sombras recibidas: desactivadas
sombras proyectadas: desactivadas
rendering group: fondo
```

Debe renderizarse detrás de la geometría real y evitar escribir profundidad de una forma que oculte objetos.

## Resultado esperado

Desde debajo del agua:

- no aparece un rectángulo;
- no aparece el cielo celeste bajo el plano;
- no se percibe el borde de la superficie;
- el horizonte se funde con la niebla;
- la parte superior es más clara;
- la parte inferior es más oscura;
- la dirección solar modifica suavemente la zona superior.

# Parte II: luz solar

## Problema visual

Una `DirectionalLight` sólo ilumina objetos. No crea por sí sola:

- disco solar visible;
- brillo solar sobre el agua;
- refracción;
- absorción por profundidad;
- rayos solares;
- cáusticas.

Todos estos efectos deben derivarse de una fuente solar común.

## Fuente única de verdad

```ts
interface SunState {
  direction: Vector3;
  color: Color3;
  intensity: number;
}
```

La misma dirección debe alimentar:

- `DirectionalLight`;
- disco solar;
- material del agua;
- cúpula submarina;
- rayos;
- cáusticas;
- atenuación por profundidad.

No definir direcciones independientes.

## Abstracción propuesta

```ts
interface SunEnvironment {
  readonly light: DirectionalLight;

  update(context: SunEnvironmentContext): void;
  setDirection(direction: Vector3): void;
  setEnabled(enabled: boolean): void;
  dispose(): void;
}

interface SunEnvironmentContext {
  cameraPosition: Vector3;
  waterLevel: number;
  depthFactor: number;
  deltaSeconds: number;
}
```

Configuración:

```ts
interface SunEnvironmentOptions {
  direction: Vector3;
  color: Color3;
  surfaceIntensity: number;
  deepIntensity: number;

  diskEnabled: boolean;
  diskAngularSize: number;

  causticsEnabled: boolean;
  godRaysEnabled: boolean;
}
```

## Sol visible

Crear un disco emisivo, sprite o esfera pequeña a distancia visual constante.

Debe:

- aparecer en dirección opuesta al vector de iluminación;
- mantener tamaño angular constante;
- no tener colisión;
- no recibir ni proyectar sombras;
- usar material emisivo;
- atenuarse al descender.

Posición conceptual:

```text
sunVisualPosition = cameraPosition - sunDirection * visualDistance
```

La `DirectionalLight` debe usar la misma dirección.

## Luz direccional

Debe controlar:

- sombras;
- iluminación de estructuras;
- contraste;
- componente directa bajo el agua.

Su intensidad debe reducirse gradualmente con la profundidad.

## Absorción por profundidad

Aproximación:

```text
intensity(depth) = surfaceIntensity * exp(-coefficient * depth)
```

Curva inicial sugerida:

```text
0 m     100 %
10 m     80 %
30 m     55 %
60 m     30 %
100 m    15 %
```

La pérdida cromática debe ser diferenciada:

```text
rojo   desaparece primero
verde  se mantiene en profundidad media
azul   domina a mayor profundidad
```

No se exige un modelo físico exacto, pero sí continuidad y coherencia visual.

## Brillo solar sobre el agua

La superficie debe reaccionar al ángulo entre:

- normal del agua;
- dirección del sol;
- dirección de la cámara;
- rugosidad;
- ondas.

No basta con aumentar `specularColor`. Se debe usar un material de agua o shader con normal map, reflexión y brillo especular direccional.

## Refracción

Los objetos vistos a través del agua deben deformarse ligeramente:

- redes;
- cables;
- jaulas;
- pasillos;
- muertos;
- fondo.

La deformación debe ser moderada. El builder debe priorizar legibilidad y precisión visual sobre realismo.

## Rayos solares submarinos

### Implementación liviana

Usar varios conos o planos transparentes:

- orientados según el sol;
- con textura degradada;
- sin colisión;
- con movimiento lento;
- de baja opacidad;
- visibles sólo bajo el agua;
- más intensos cerca de la superficie.

### Implementación avanzada

Usar dispersión volumétrica o postproceso en perfiles de calidad alta.

Los rayos deben disminuir con profundidad, distancia, niebla e intensidad solar. No deben verse como tubos sólidos.

## Cáusticas

La solución liviana recomendada es una textura animada proyectada o aplicada como componente emisivo o multiplicativo.

Debe afectar principalmente:

- fondo marino;
- muertos;
- partes inferiores de jaulas;
- redes;
- cables;
- objetos próximos a la superficie.

Las cáusticas deben:

- moverse lentamente;
- perder contraste con la profundidad;
- desaparecer gradualmente;
- seguir la dirección del sol;
- no afectar indiscriminadamente todos los materiales.

A 100 metros pueden ser muy débiles o inexistentes.

## Transición al cruzar la superficie

Definir una banda, por ejemplo desde `Y +2 m` hasta `Y -3 m`.

Dentro de ella interpolar:

- intensidad solar;
- color solar;
- niebla;
- luz ambiental;
- visibilidad del disco;
- rayos;
- color de fondo;
- brillo de superficie.

No usar condiciones abruptas.

## Coordinación con el fondo envolvente

La zona de la cúpula orientada hacia el sol debe ser ligeramente más clara. El lado opuesto debe ser más oscuro y uniforme.

Esta influencia debe reducirse con la profundidad.

# Estado ambiental central

Calcular una sola estructura por frame:

```ts
interface MarineEnvironmentState {
  depth: number;
  depthFactor: number;
  transitionFactor: number;

  fogColor: Color3;
  fogStart: number;
  fogEnd: number;

  ambientColor: Color3;
  ambientIntensity: number;

  sunColor: Color3;
  sunIntensity: number;

  clearColor: Color4;
}
```

Función:

```ts
function computeMarineEnvironmentState(
  cameraPosition: Vector3,
  waterLevel: number,
): MarineEnvironmentState;
```

Cada subsistema debe consumir el mismo estado. Esto evita curvas y cambios incoherentes entre agua, niebla, cúpula y sol.

# Orden de actualización por frame

1. Obtener la posición de la cámara.
2. Calcular profundidad.
3. Calcular factor de transición.
4. Calcular factor de profundidad.
5. Calcular estado ambiental.
6. Actualizar `WaterSurface`.
7. Actualizar `UnderwaterEnvironment`.
8. Actualizar disco solar.
9. Actualizar `DirectionalLight`.
10. Actualizar niebla.
11. Actualizar `clearColor`.
12. Actualizar rayos.
13. Actualizar cáusticas.
14. Renderizar.

# Modos de calidad

```ts
type MarineVisualQuality = "low" | "medium" | "high";
```

## `low`

- cúpula con degradado simple;
- sin rayos;
- sin cáusticas;
- agua sencilla;
- absorción por profundidad;
- niebla.

## `medium`

- cúpula con influencia solar;
- agua con ondas y refracción simple;
- cáusticas animadas;
- pocos rayos transparentes;
- sombras submarinas reducidas.

## `high`

- shader de agua;
- reflexión y refracción completas;
- dispersión volumétrica;
- cáusticas proyectadas;
- gradiente ambiental avanzado.

El builder debería usar `low` o `medium`. El visor puede usar `medium` o `high`.

# Implementación por etapas

## Etapa 1: eliminar el borde visible

- crear cúpula submarina;
- seguir X y Z de la cámara;
- aplicar degradado vertical;
- sincronizar con `fogColor`;
- sincronizar con `clearColor`.

Criterio: no aparece el rectángulo del borde del agua.

## Etapa 2: transición por profundidad

- calcular profundidad continuamente;
- usar curva suave;
- interpolar niebla, luz, fondo y cruce de superficie.

Criterio: no existen saltos de color o brillo.

## Etapa 3: sol visible

- crear disco solar;
- usar dirección común;
- sincronizar con `DirectionalLight`;
- atenuar con profundidad.

Criterio: el sol visible coincide con la dirección de las sombras.

## Etapa 4: absorción submarina

- reducir intensidad;
- cambiar composición cromática;
- reducir contraste;
- coordinar con luz ambiental.

Criterio: la escena se oscurece y enfría gradualmente.

## Etapa 5: agua refractiva

- añadir normal map;
- ondas;
- refracción;
- brillo solar;
- transición desde abajo.

Criterio: la superficie se percibe como agua y no como un plano coloreado.

## Etapa 6: cáusticas

- textura animada;
- intensidad por profundidad;
- proyección sobre fondo y objetos;
- control por calidad.

Criterio: se percibe luz refractada sin perder legibilidad.

## Etapa 7: rayos solares

- haces sutiles;
- orientación solar;
- atenuación;
- activación por calidad.

Criterio: aportan volumen sin parecer geometría sólida.

# Restricciones

- no modificar la escala física;
- no mover jaulas, cables, muertos ni fondo;
- no añadir colisión a la cúpula;
- no añadir picking a elementos ambientales;
- no usar cambios binarios por profundidad;
- no usar negro absoluto como fondo;
- no usar el borde del plano como horizonte;
- no acoplar el modo de agua con el sistema solar;
- no convertir la cúpula en un cuarto modo de agua;
- no duplicar la dirección solar;
- no modelar cáusticas mediante geometría física;
- no aplicar refracción tan fuerte que afecte el uso técnico del builder.

# Pruebas

## Horizonte

- situar la cámara junto a un muerto;
- mirar hacia el módulo y en dirección opuesta;
- girar 360 grados;
- verificar que no aparece ningún borde rectangular.

## Profundidad

- comenzar cinco metros sobre el agua;
- descender hasta cien metros;
- verificar ausencia de saltos;
- comprobar legibilidad del fondo.

## Sol

- mirar el disco solar;
- comparar con la dirección de las sombras;
- descender;
- comprobar atenuación gradual.

## Superficie

- mirar desde arriba;
- cruzar el agua;
- mirar desde abajo;
- verificar continuidad con la cúpula.

## Rendimiento

- medir FPS con las doce jaulas;
- activar y desactivar cáusticas;
- activar y desactivar rayos;
- comparar perfiles de calidad.

# Resultado esperado

```text
sobre la superficie
- cielo
- disco solar
- brillo sobre el agua
- estructuras visibles

al cruzar la superficie
- transición continua
- deformación moderada
- cambio gradual de color

bajo el agua
- horizonte envolvente
- degradado continuo
- luz solar atenuada
- redes y cables legibles
- ausencia de bordes rectangulares

cerca del fondo
- menor visibilidad
- tonos fríos
- luz solar débil
- cáusticas reducidas
- fondo perceptible
```

La prioridad es mantener coherencia espacial y legibilidad técnica. El sistema ambiental debe reforzar la percepción del volumen de agua sin ocultar la geometría que el usuario necesita inspeccionar.
