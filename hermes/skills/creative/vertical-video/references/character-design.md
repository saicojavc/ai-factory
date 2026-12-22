# Dibujar un personaje con primitivas (sin assets)

Notas para `bust.py` (humano de busto) y `character.py` (criatura de cuerpo entero): cómo
construir, cómo animar y dónde está el techo.

## Cinemática: el brazo apunta a un objetivo

Un gesto solo se lee si termina donde está el dato. Con ángulos fijos el brazo queda cerca de
la tarjeta por casualidad; con IK queda exactamente encima.

```
d = min(|T-S|, (l1+l2)*0.9)      # 0.9 fuerza codo doblado
base = atan2(T.x-S.x, T.y-S.y)   # 0 = abajo, positivo hacia +x
cosA = (d² + l1² - l2²) / (2*d*l1)
θ1 = base ± acos(cosA)           # el signo elige hacia dónde dobla el codo
codo = S + l1*(sin θ1, cos θ1)
mano = S + d*(sin base, cos base)
```

Dos detalles que marcan la diferencia:

- **Limitar d a 0.9 del alcance**: si el objetivo está lejos, el brazo se estira recto y parece
  un maniquí. Con la limitación el codo siempre queda doblado.
- **Elegir el signo del codo hacia fuera**: si dobla hacia dentro, el antebrazo cruza el torso.

## Anatomía mínima que evita el look de juguete

- **Silueta del torso**: hombros como elipse ancha (≈1.9 cabezas de ancho) + pecho rectangular.
  Un rectángulo redondeado lee como saco; un trapecio, como camiseta colgada.
- **Manos**: palma + cuatro dedos gruesos (líneas con punta redonda) + pulgar. Una palma sola
  parece un muñón; un dedo fino sobre círculo, un palito con piruleta. El dedo que indica va
  en la dirección del objetivo y un poco más largo que el resto.
- **Pelo por capas**: masa trasera → casquete superior → flequillo delantero → patillas. El
  flequillo son dos lóbulos con **relleno central**: sin él queda una muesca en V en la coronilla.
- **Separadores**: sombra bajo la barbilla, puño en tono más oscuro, antebrazo más oscuro que
  el brazo. Sin ellos todo es una mancha del mismo color.
- **Cuello de camiseta discreto**: una banda blanca ancha se lee como collarín.
- **Proporción**: cabeza ≈ 0.5 del ancho de hombros. Si la cabeza manda, el cuerpo parece tabla.

## Recorte y escala

- El busto se dibuja con la cadera fuera del cuadro (`base_y = H + 40`): las piernas no existen
  y no hay que animarlas.
- Escala del presentador ≈ 1,42× a 1080×1920. A 1,7-1,8 se ve exagerado y tapa el contenido;
  a 1,2 parece un icono.
- El handle/watermark va abajo a la izquierda: abajo a la derecha vive el personaje.

## Ritmo de actuación (por escena)

| t | qué pasa |
|---|---|
| 0 – 0.45 | entra deslizando desde fuera (ease-out) |
| 0.22 – 0.77 | el brazo sube: lerp `idle → pose` (smoothstep) |
| 0.62 | la tarjeta aparece → cabeceo (sin(π·k), ~0,4 s) |
| 1.55 | el dato termina de contar → segundo rebote |
| siempre | respiración (±3 px, seno lento) y parpadeo cada ~4 s |

Sin estos golpes el personaje parece una calcomanía, aunque la pose sea correcta.

## El techo, dicho claro

Con primitivas y contorno grueso el resultado es clip-art: correcto, legible y con techo. Para
acercarse a una ilustración profesional solo hay tres caminos:

1. **SVG con Bézier propias** — mismo pipeline (guardar el SVG o rasterizarlo), formas suaves,
   contornos finos. Es el único que alcanza el look de referencia. Coste alto.
2. **Pack de ilustración con licencia** (unDraw, Open Peeps, Storyset) — calidad inmediata,
   poses fijas y licencia que hay que revisar antes de monetizar.
3. **Criatura mascota** — un robot o un bicho tolera la geometría simple porque se lee como
   intencional; además diferencia del presentador humano genérico que usan todos.

Decisión práctica: si el personaje es la marca personal, camino 1; si solo explica, camino 3.

## Presentador en SVG (`svgchar.py`) — camino 1, implementado

Busto con Bézier en `viewBox` 0 0 512 512, rasterizado con cairosvg a PNG RGBA y compuesto sobre
el fotograma con `alpha_composite`.

### Construcción que sí lee como persona

- **Hombros casi planos, esquinas redondeadas y una muesca para el cuello.** Un arco que sube
  desde el pecho hasta el centro (cúpula) lee como campana o poncho; los hombros reales son una
  línea ancha que baja un poco hacia los brazos.
- **Cuello corto en trapecio, dibujado ANTES del torso**, para que el suéter le tape la base. Un
  rectángulo largo encima del torso parece una losa.
- **Pelo como casquete que cubre la coronilla** más un mechón de raya encima. Solo con flequillo
  lateral queda una calva del lado opuesto.
- **Los ojos tienen que caber dentro de las lentes**: lente 70×52, ojo rx 17 ry 19. Si el ojo
  toca el borde del cristal el conjunto falla aunque cada pieza esté bien.
- **Mano manopla**: palma redonda + un dedo corto y grueso saliendo del borde. Un dedo fino con
  un círculo en la punta es una piruleta.
- Contorno en azul marino muy oscuro (no negro puro) a 4-6 px sobre 512.

### Articulación del brazo

El brazo es un `<g id="arm-front" transform="translate(pivote) rotate(ángulo) scale(largo)">` con
el hombro como origen y la mano al final. Para apuntar a `(tx, ty)`:

```
px, py = ox + 132*escala, oy + 366*escala     # pivote en coordenadas de fotograma
ang  = degrees(atan2(-(tx-px), ty-py))        # 0° = brazo colgando, horario positivo
largo = clamp(dist/(152*escala), 0.85, 1.15)
```

El signo negativo en x es obligatorio: con `atan2(dx, dy)` el brazo gira al lado contrario y cruza
la cara. El pivote (132, 366) cae dentro del hombro del suéter; moverlo hacia fuera deja el brazo
flotando con un hueco.

### Colocación en el fotograma 1080×1920

```
escala = 1.42
ox = W - 300*escala - 150     # 150 px de aire; con 60 la cabeza toca el borde derecho
oy = H - 512*escala + 44      # el pecho muere en el borde inferior
hx, hy = ox + 256*escala, oy + 170*escala   # centro de la cabeza, para calcular la mirada
```

Si subes la escala, baja `ox` en la misma proporción o la cabeza se sale por la derecha.

**Hueco muerto:** si la tarjeta se centra en su banda y el personaje va abajo queda un vacío de
~250 px entre tarjeta y cabeza, y el personaje parece pegado en una esquina vacía. Con presentador,
apoya la tarjeta abajo (`CARD_BOTTOM + 70 - box_h`, solo cuando `mascot == "svg"`) y deja que la
cabeza entre justo debajo.

## Mirada en vez de brazo (personaje pequeño)

Con el busto a ~1,4 y la tarjeta en el centro, el brazo no llega al dato: cualquier ángulo deja la
mano en el aire y el gesto se lee falso. Lo que conecta al personaje con el contenido es la mirada.

- `look=(dx, dy)` traslada iris, pupila y brillos dentro de la esclerótica; recorta a ±4,5 / ±4 px
  sobre 512 o la pupila se sale del blanco.
- Dirección: `(centro_tarjeta - centro_cabeza) / (420, 500)`, saturada a [-1, 1].
- Cabeceo de aparición: `7 * sin(π · clamp((t-0.12)/0.7))` sumado a `oy`.
- `line_scale`: multiplica todos los `stroke-width` del SVG (0,82 va bien) con una regex sobre el
  SVG generado. El contorno grueso es lo que hace que el personaje grite por encima del titular.

## Lo que este personaje no resuelve

Se lee como persona y aun así Jorge no lo quiere en pantalla: sin función, un busto en la esquina
es decoración. Antes de otra ronda de dibujo, plantea si el vídeo mejora con él; en contenido de
datos la respuesta por defecto es quitarlo y animar el contenido.
