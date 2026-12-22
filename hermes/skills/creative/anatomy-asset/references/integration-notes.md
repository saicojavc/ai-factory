# Usar el kit desde fuera de Claude Code (Hermes, scripts propios)

Notas de integración del kit `kit/iso-kit.mjs` + `kit/asset.mjs`. Los ejemplos del repo compilan sin
dependencias (`node examples/<x>/build.mjs`, Node ≥ 20.10), así que se pueden copiar como plantilla.

## Contrato de las funciones (lo que rompe primero)

- `assetSvg({ body, … })` espera **una cadena**. Si le pasas una función (`body` en vez de `body()`)
  devuelve un SVG válido y **vacío**, sin error. Si el SVG sale en blanco, mira eso antes que nada.
- `solidSvg(paths, opts)` espera el objeto que devuelve `extrude()`/`slabOf()` (`{fill, shades[], top,
  outline, crease…}`), **no** una cadena de path. Pasarle `k.pathOf(...)` lanza
  `Cannot read properties of undefined (reading 'forEach')`.
- Para rellenar una forma plana (un ojo de cerradura, un agujero) emite el path a mano con las clases
  del kit: `<path class="iso-shade" data-shade="0" d="…"/>`, o `fill` explícito si necesitas tinta.
- `fitProjection(puntos, W, H, {pad, azimuth, elevation})`; pásale las esquinas de los extremos
  (`k.boxCorners(plan, z0, z1)`) o el objeto sale descentrado.

## Tema y color

- El **tema claro del kit es casi blanco** (`face #f8f7f6`, `top #ffffff`): sobre papel desaparece.
  Sustituye los tokens **en línea sobre el propio `<svg>`**:
  `<svg style="--anatomy-face:#EFE9DC;--anatomy-top:#FAF7F0;--anatomy-shade-0:#A2977F;…">`.
- Un `<style>` añadido al final del SVG **no gana la cascada** (y con `CDATA` dentro de HTML inline
  puede no aplicarse nunca). En línea sí: se hereda a todos los hijos y gana a cualquier hoja.
- `accentCss` solo declara variables en los grupos `.ac-*`; las formas leen `--anatomy-face/top/shade-*`.
  Para una pieza de color, envuélvela en `<g style="--anatomy-face:#A8442A;--anatomy-top:#B4553A;…">`.
- Rampa que funciona sobre papel: caras `#EFE9DC`/`#FAF7F0`, laterales `#A2977F → #E0D8C6`, aristas
  `#14110F`, y un solo acento.

## Apilar capas en isométrico

Una plataforma tapa la de abajo. Con elevación `E`, una cubierta de fondo `D` proyecta `D·sin(E)` en
pantalla, y un hueco vertical `G` separa `G·cos(E)`. Para que se vean los módulos de la capa inferior:

```
G · cos(E)  >  D · sin(E) + h · cos(E)      // h = altura de los módulos
```

A 30° de elevación eso es **G ≈ 0,9 × D**. Por debajo, las capas se funden en una cuña y solo se ve la
de arriba: es el fallo clásico de esta técnica. Si no caben huecos tan grandes, mejor **una planta**
(todo sobre una base) que una torre.

## Lo que este kit no hace

No dibuja trazos a mano ni bocetos: eso es otra clase de trabajo (ver la skill `hand-drawn-svg`).
