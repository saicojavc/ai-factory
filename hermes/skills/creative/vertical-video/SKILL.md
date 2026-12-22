---
name: vertical-video
description: Generate 9:16 tech videos from a JSON script.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [video, tiktok, reels, shorts, ffmpeg, tts]
    category: creative
    requires_toolsets: [terminal, file]
---

# Vertical video lab (~/video-lab)

## When to Use

- Jorge quiere un vídeo vertical (TikTok/Reels/Shorts) de un tema técnico.
- Pide variaciones, versiones en inglés o lotes de varios vídeos cortos.

## Comando

```bash
cd ~/video-lab && .venv/bin/python make_video.py scripts/<slug>.json
# → out/<slug>.mp4 (1080x1920, h264+aac) + out/<slug>.json con duración y escenas
```

`--no-voice` para maquetar sin audio. `--keep` conserva fotogramas intermedios.

## Guion

JSON con `slug`, `label`, `handle`, `voice`, `rate`, `brand{accent,bg}` y `scenes[]`.
Cada escena: `text` (titular en pantalla), `sub`, `say` (narración), `code` opcional,
`code_size`, `size`, `steps: 3`.

La duración la manda el audio real (`edge-tts` + `pad`), nunca una cifra inventada: por eso
el vídeo siempre cuadra con la voz.

Voces: `es-US-AlonsoNeural`, `es-US-PalomaNeural`, `es-ES-AlvaroNeural`, `es-MX-JorgeNeural`;
para alcance global `en-US-AndrewMultilingualNeural` / `en-US-AvaMultilingualNeural` (leen
español con acento nativo). Ver todas con `.venv/bin/edge-tts --list-voices`.

## Presentador humano (bust.py) y tarjetas de producto (cards2.py)

`bust.py` dibuja un presentador humano cortado por el pecho. Poses: `idle`, `present`, `open`,
`shrug`, `thumbs`. Paletas: `presenter` (azul), `presenter_warm` (piel oscura, suéter rojo),
`presenter_mustard`, `presenter_grey`. Parpadeo y respiración automáticos por tiempo.

`cards2.py`: `dashboard` (KPIs que cuentan + gráfica), `youtube` (canal con vídeos), `phone_ui`
(app con lista), `terminal` (comandos que se escriben). Se piden con `card.kind`; `CARD_HEIGHTS`
en `presenter.py` fija la altura de cada tipo y la tarjeta se centra en la zona de contenido.

Layout: `theme: "editorial"` (crema, Anton display, IBM Plex Mono, rojo y amarillo semánticos)
+ `layout: "presenter"`: `chapter` en mono, `text_lines` con la segunda línea en rojo, tarjeta en
el medio y personaje abajo a la derecha **a escala ~1,42**, con la tarjeta apoyada abajo para que
no quede un hueco muerto entre tarjeta y cabeza. Por encima de ~1,7 el conjunto se ve exagerado y
tapa la línea inferior del dashboard.

## El personaje tiene que actuar, no posar

Jorge rechaza el presentador que "simplemente está ahí en la esquina sin hacer nada". Un
personaje quieto se percibe como decoración rota aunque el vídeo esté bien montado.

Lo mínimo en CADA escena:

1. **Entrar** deslizando desde fuera del cuadro (~0,45 s, ease-out).
2. **Subir el brazo a la pose** interpolando desde `idle` (0,55 s), no aparecer en la pose final.
3. **Gesticular solo si el gesto llega.** Un brazo que apunta pero no alcanza el dato es peor
   que ninguno: a escala de esquina la mano se queda a media pantalla del contenido y se lee
   como decoración. Con el busto a ~1,4 y la tarjeta centrada, el ancla útil es **la mirada**:
   mover las pupilas hacia el contenido y dejar el brazo colgando. La IK del brazo solo cuando
   el personaje sea grande y esté pegado al dato.
4. **Reaccionar**: cabeceo cuando la tarjeta aparece (t≈0,62) y segundo rebote cuando el número
   termina de contar (t≈1,55).
5. Respirar y parpadear siempre.

Escena sin tarjeta → no pases `aim`, deja la pose sin apuntar.

Máximo **dos rondas** de rediseño sobre el mismo personaje; ver «Cuándo quitar al presentador».

## Diseño del personaje: SVG propio (`svgchar.py`) y el techo de las primitivas

Un humano dibujado con círculos y líneas tiene techo de clip-art (contorno grueso, sin sombras,
proporciones de juguete). Cuando Jorge rechaza el diseño, **no itere a ciegas cinco veces**:
genera 2-3 variantes en una hoja (`variants.py`) y plantea las salidas con su coste.

Camino elegido: **SVG con Bézier propias** (`svgchar.py`), el único que se acerca a una
ilustración profesional. `"mascot": "svg"` en la escena activa ese presentador; las variantes de
pose salen de sus argumentos (`arm_angle`, `arm_len`, `expression`, `glasses`). El método lo marca
la skill `svg-character-design` (brief → silueta → capas → render → crítica → corrección); carga su
propio `references/anatomy-and-proportions.md` con `skill_view` cuando haya que ajustar anatomía.

Tres reglas que ahorran rondas enteras:

- **La caché de rasterizado va por hash del SVG, no por parámetros.** Con clave por parámetros el
  PNG de la iteración anterior se reutiliza aunque el dibujo haya cambiado, y la crítica se hace
  sobre un render que ya no corresponde al código: parece que el personaje no reacciona a los
  arreglos.
- **La rotación en SVG es horaria y a 0° el brazo cuelga**, así que el ángulo para apuntar a un
  objetivo (dx, dy) es `atan2(-dx, dy)`. Con `atan2(dx, dy)` apunta al lado contrario y cruza la
  cara.
- **El pivote del brazo va dentro de la silueta del hombro.** Un pivote fuera del torso deja el
  brazo flotando con un hueco visible.

Geometría, construcción del busto y colocación en el cuadro: `references/character-design.md`.

## Cuándo quitar al presentador

Jorge ha rechazado el humano de esquina más de una vez, con motivos distintos: primero el diseño,
luego que «solo está ahí sin hacer nada», luego que está exagerado. No es un defecto de dibujo
pendiente: un personaje pequeño y quieto no aporta a un vídeo de datos, y uno grande se come el
contenido. Más rondas de Bézier no cambian eso.

**Regla: dos rondas de rediseño por personaje.** Si la segunda no convence, para y plantea las
salidas con su coste en vez de seguir puliendo:

1. **Quitarlo** y cargar el peso en el movimiento de los datos (contadores, barras, marcado del
   dato clave). Opción por defecto para contenido de datos.
2. **Mascota de bloques sobre tarjeta de papel** (`layout: "paper"`): es la que eligió. La
   geometría de cubos se lee intencional y no hay cara que juzgar.
3. **Personaje con esqueleto real** (Rive/Lottie) si tiene que ser la marca personal. Cambia de
   herramienta: ya no es Pillow.

Si se queda el humano, dos condiciones para que no parezca pegado: la tarjeta se apoya abajo
(`CARD_BOTTOM + 70 - box_h`, solo cuando `mascot == "svg"`) y el personaje mira el contenido con
las pupilas en vez de señalar al aire.

## Estilo que Jorge SÍ aceptó: tarjeta de papel + mascota de bloques (`layout: "paper"`)

Después de rechazar al humano de esquina, el estilo que le gustó es el de @modo.claude:
papel crema, kicker mono, titular en sans pesada con **la palabra clave en serif itálica
coral**, y un **gato de bloques (voxel) sobre un disco naranja**. Archivos: `voxel.py`
(render de cajas), `mascot.py` (modelo), `paper.py` (layout). Fuentes: `Poppins-Bold`,
`InstrumentSerif-Italic` en `fonts/` (`fonts.get("sans"|"serif_it"|"mono"|"sans_reg", px)`).

Guion:

```json
{"layout": "paper", "kicker": "claude code",
 "text_lines": [{"text": "No es un", "accent": "chatbot", "size": 96, "pill": false}],
 "say_short": "Sabe abrir tu proyecto", "say": "...", "mascot": "cat"}
```

`accent` sale en serif itálica; `pill: true` pone la píldora coral detrás. Titular y kicker
entran centrados arriba, el disco con el gato en `H*0.60`.

Reglas del render de bloques (cada una costó una ronda):

- **`Model.box()` usa índices de rejilla inclusivos**: `box(0, 0, ...)` es UN voxel. Si se pasan
  aristas (x0..x1 como bordes), todos los cubos salen de ancho cero y el render es una línea.
- **Pintar por cajas, no por voxels.** Voxel a voxel, las caras interiores de cubos vecinos se
  cuelan según el orden y la silueta sale en dientes de sierra. Una caja = un cuboide con tres
  caras visibles; los detalles (ojos, nariz, pecho) son **calcos** planos sobre la cara frontal.
- **La elevación es el ajuste que más cambia el resultado**: `H2 = 0.5*unit` (isométrico clásico)
  hace que el bloque parezca una torre inclinada; `H2 ≈ 0.2*unit` deja el frente dominante y se
  parece al referente.
- Culling por normal (`normal · n <= 0` se descarta) y orden por `centro · n` ascendente.
- Poses = transformaciones del modelo (`bob`, `tail`, `blink`), cacheadas con `lru_cache` (~40 ms
  por render de cajas).
- El fondo de papel es un radial calculado a 96x170 y escalado con BICUBIC: dibujar el degradado
  a tamaño final deja bandas visibles.
- **Los fondos de texto se miden con `d.textbbox((x, y), texto, font=f)`, nunca a ojo.** La
  píldora de la palabra acentuada se calculaba con padding fijo sobre la línea base y pisaba la
  palabra anterior y la línea de arriba; con la caja real del glifo + padding, encaja siempre,
  también cuando cambia el tamaño o la fuente itálica.

## Sincronía con la voz (obligatoria)

Un layout fijo nueve segundos seguidos se percibe como un cartel, no como un vídeo: **la
escena tiene que cambiar cuando cambia lo que se dice**. `speech.py` pide el audio a `edge_tts`
por API y captura los `WordBoundary`:

```python
edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")  # el default es SentenceBoundary
```

Con `boundary` por defecto **no llega ninguna palabra** (0 marcas) y todo el sistema de beats
se queda mudo sin dar error. Los offsets vienen en unidades de 100 ns: dividir entre 1e7.

Enganche en el guion: cada escena lleva `beats: [{cue: "abre", prop: "folder", label: "tu
proyecto"}]`. `cue` es una palabra que se pronuncia; en cuanto aparece en los tiempos del TTS se
cambia el pictograma y el muñeco da un salto. Si no se ha pronunciado ninguna todavía, se
muestra el primero desde 0,75 s (si no, media escena se queda con un lado vacío).

Piezas en `paper.py`: `_tokens()` empareja los tokens del guion con los tiempos —los
`WordBoundary` llegan **sin puntuación**, así que el subtítulo saldría «chatbot Abre»—; `_cue()`
busca por prefijo; `_caption()` revela la frase actual palabra a palabra.

Efecto práctico: 5 escenas de 6 s con 1-2 pictogramas cada una se leen mucho más vivas que 3 de
9 s con el mismo encuadre.

## Muñequito animado (character.py)

`visual.kind = "mascot"` con `mascot` (android|claude), `action` (idle walk type shrug celebrate
carry point sad), `prop` (phone|blocks|laptop|check), `items` y `lines`. Las poses se interpolan
con smoothstep y el prop tiene su propia animación (spinner, bloques que caen, código tecleado).

Antes de grabar, `python contact_sheet.py` genera `out/poses.png` con las 8 poses para revisarlas.

Reglas que hacen que se lea: extremidades más oscuras y delante del torso, contorno en cabeza y
torso, ángulos definidos "hacia fuera" y espejados por lado, `base_y` es la cadera (reservar
~102 unidades de pierna). Los props van a la derecha del personaje, nunca en su mano.

Aviso de marca: el robot es un dibujo original inspirado en el estilo Android, y la criatura
coral no es el logo de Anthropic. Para uso personal vale; como imagen de marca, no.

## Visuales animados (mitad inferior)

`visual.kind`: `counter` (número que sube), `bars` (barras escalonadas), `code` (código que se
escribe con cursor), `spark` (línea progresiva con nota), `pulse` (ecualizador de relleno).
Todos con easing ease-out y dibujados fotograma a fotograma a 30 fps: ~23 s de render para
30 s de vídeo (966 fotogramas JPEG q88 → ffmpeg).

El panel se dimensiona al contenido y **todo el bloque se centra en la zona segura**. Anclarlo
arriba deja la mitad inferior vacía y el vídeo parece un póster.

## Revisar un vídeo ya hecho (ajeno o propio)

Cuando Jorge manda un mp4 con «revísame esto», la revisión se hace con datos, no a ojo. Sin visión se lee
todo con OCR de fotogramas y audio (ver skill `screenshot-ocr` para los modelos y los reintentos).

1. **Transcribir con tiempos**: `ffmpeg -i v.mp4 -vn -ac 1 -ar 16000 a.wav` y
   `whisper a.wav --model base --language es --output_format srt`. El `.txt` no trae marcas; el `.srt`
   sitúa cada frase y es lo que permite comparar voz y escena.
2. **Fotogramas cada 2,5 s y hoja de contacto 2×2** (`fps=1/2.5`, `scale=360:-1`, pegar cuatro en 720×1280)
   y OCR por hoja pidiendo el texto de cada panel. Una hoja se lee mejor que cuatro imágenes sueltas y da
   el contenido de todas las escenas del vídeo.
3. **Comprobar los datos, no solo la forma**: si el vídeo cita un repo, una cifra o un autor, se confirma
   contra la API (`api.github.com/repos/<org>/<repo>` → `stargazers_count`, `created_at`) o la fuente
   primaria. Las cifras envejecen: lo grabado hace semanas ya puede ser falso, y un número desactualizado en
   pantalla compite con el que dice la voz.
4. **Sincronía**: cruzar los tiempos del `.srt` con los cortes; si una frase cae sobre la escena siguiente, o
   un contador se queda en «--» mientras la voz lo está diciendo, es el fallo que él percibe como cartel.
5. **Zonas seguras**: el CTA y los rótulos no pueden caer en el 20 % inferior ni en la columna derecha.
6. **Duración por característica**: lo que vende (una simulación, un ATS, un número) no puede durar dos
   segundos mientras una anécdota ocupa cuatro.
7. **Fotograma 1 en mudo**: si el gancho solo está narrado, está mal.
8. **Lo que falta en el guion**: gratis/MIT, «corre en tu máquina» (privacidad), los comandos concretos. Si
   ninguna de las tres está, es la mitad del argumento.

## Reglas de formato (el diseño ya las aplica)

- Zonas seguras 250 px arriba / 340 abajo: ahí va la UI de TikTok.
- 25-35 s por vídeo; una sola idea por vídeo.
- El primer fotograma debe funcionar en mudo (gancho escrito, no solo narrado).
- Reparto de `steps`: 20 % titular · 24 % titular+subtítulo · 56 % con código.

## Pitfalls

- **Un solo render a la vez.** Dos `make_video.py` en paralelo escriben el mismo `out/<slug>.mp4`:
  el que acaba último manda, y las notificaciones de proceso llegan desordenadas, así que no se
  sabe qué fichero se entregó. Antes de enviar, comprobar `stat -c '%y %s'` del mp4 y sacar un
  fotograma del conflicto (`ffmpeg -ss <t>`) para verificar que el arreglo está dentro.
- En el `filter_complex` de audio, el input 0 es el vídeo mudo: el audio i-ésimo es `[i+1:a]`.
  Confundirlo da "Stream specifier ':a' matches no streams".
- El halo del fondo se genera con máscara radial; pegar un rectángulo con blend deja un parche visible.
- No truncar el titular palabra a palabra: se lee como texto roto. El titular entra completo y
  lo que aparece por etapas es el subtítulo y el visual.
- Los paneles se dimensionan por tipo (`needed` en `render_frame`); si añades un visual nuevo,
  añade su altura ahí o saldrá con 380 px y contenido desbordado.
- `edge-tts` necesita red; si falla, `--no-voice` sigue produciendo el vídeo (`seconds` por escena).
- Hay dos motores de personaje: `character.py` (criatura de cuerpo entero, para planos con
  acción) y `bust.py` (presentador de busto, para `layout: presenter`). Remotion o Manim solo
  hacen falta si se busca 3D o motion graphics muy elaborados; para esto no.
- Un brazo resuelto por IK sin limitar la distancia al 90 % del alcance sale recto y parece un
  maniquí; limita `d` o el gesto se vuelve robótico.
- Una mano con palma pero sin dedos se lee como muñón. Dibuja dedos gruesos con punta redonda.
- No publica en ninguna plataforma: el upload es manual o vía API aprobada.
