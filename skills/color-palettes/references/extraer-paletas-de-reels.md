# Sacar la paleta de un reel o de una captura

Cuando llega una paleta en vídeo (Instagram, TikTok, YouTube) o en una imagen, el objetivo no es
«guardar los colores»: es tener los hex exactos y el análisis de contraste. Sin hex no se puede
construir; sin contraste no se puede decidir.

## 1. Bajar el vídeo

`yt-dlp` en un venv propio, no el binario del release: el ejecutable suelto pasa del límite de
tamaño que el gateway puede escanear antes de lanzarlo.

```bash
cd ~/.hermes/cache/scratch
/usr/bin/python3 -m venv ytvenv && ./ytvenv/bin/pip -q install yt-dlp
./ytvenv/bin/yt-dlp --no-warnings --no-playlist -o "%(id)s.%(ext)s" \
  -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" "https://www.instagram.com/reel/<ID>/"
```

`cache/scratch` se vacía a las 24 h: si el venv ya no está, se recrea en 30 s. Los reels de paletas
suelen pesar 1-6 MB; no hace falta recomprimir.

## 2. Situar las tarjetas, no leer el vídeo entero

En estos reels la paleta aparece como una **pila de tarjetas** con nombre y hex en el lateral, y
abajo una maqueta de interfaz con la paleta aplicada. Lo que interesa es la pila.

```bash
# un fotograma por segundo para ver la estructura
ffmpeg -v error -i reel.mp4 -vf "fps=1,scale=320:-1" fr/%03d.jpg
```

Se montan 9 fotogramas en una rejilla y se miran de una vez para localizar en qué franja aparece la
pila y en qué zona del encuadre está (normalmente el tercio derecho, desde arriba hasta media altura).

## 3. Recortar la pila y leerla de una sola pasada

En vez de una llamada de visión por fotograma, se recortan **varias franjas** de la misma zona en
momentos distintos y se pegan en una sola imagen (5 columnas). Una llamada de visión devuelve las
tarjetas de todas las paletas del vídeo: nombre y hex, en orden.

```python
from PIL import Image
import subprocess
trozos = []
for t in (5, 9, 13, 17, 21):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i","reel.mp4","-frames:v","1","/tmp/f.jpg"], check=True)
    trozos.append(Image.open("/tmp/f.jpg").crop((690, 100, 1010, 1560)).resize((260, 1180)))
W = sum(t.size[0] for t in trozos) + 8 * (len(trozos) - 1)
L = Image.new("RGB", (W, 1180), "white"); x = 0
for t in trozos:
    L.paste(t, (x, 0)); x += t.size[0] + 8
L.save("/tmp/pilas.jpg", quality=90)
```

La pregunta a la visión, literal: *«Transcribe para cada columna los nombres y hex que se lean, de
arriba abajo»*. No pidas «describe la paleta»: devuelve adjetivos en vez de códigos.

## 4. Cuando el reel no trae ni un hex

Hay reels que solo enseñan cuadraditos de color sobre una maqueta, sin códigos. Ahí no hay nada que
leer: toca muestrear, y el resultado se entrega como aproximado. El orden que funciona:

```bash
python3 scripts/reel_a_paleta.py reel.mp4 --hoja /tmp/hoja.png --fps 0.62 --rejilla 5x3
```

Una sola imagen con quince fotogramas: se ve de un vistazo cuántas paletas hay, en qué orden y en qué
zona del encuadre están los bloques planos. Después, muestreo por zona descartando el fondo:

```bash
python3 scripts/reel_a_paleta.py reel.mp4 --muestra "0.03,0.30,0.97,0.80" --fondo 0.65-0.87 --colores 6
```

- **`--fondo` es el rango de tono del decorado**, no un color. En estos reels el plató suele ser de un
  solo tono saturado (morado, azul); se mira la hoja, se estima su H en grados y se pasa en fracción
  (morado ≈ 0.68-0.85). Sin eso, el fondo se come el 60 % de la muestra y tapa los colores reales.
- **Muestrear los campos grandes de la maqueta, no los cuadraditos.** Los chips son de 40 px y están
  en una banda que hay que localizar a ojo; errar 20 px devuelve todo fondo. Los carteles, las fotos y
  los fondos de la maqueta ocupan media pantalla y son el mismo color que el chip.
- **El acento se busca por ventana de tono**, no por frecuencia: un barrido con H y saturación acotados
  (amarillo 0.10-0.20 y S>0.4, naranja 0.02-0.06 y S>0.5, dorado 0.09-0.13) lo encuentra aunque ocupe
  el 2 % del fotograma.
- **Decir que es aproximado.** La compresión desplaza 1-3 puntos por canal: `#E85820` puede leerse
  `#E45418`. Se publica el hex con esa salvedad y no se presenta como el código de la marca.

## 5. Anotar con el análisis hecho, no solo los hex

```bash
python3 scripts/palette.py analizar "#14213D" "#F4EDE0" "#FF6B5B"
```

Cada paleta se guarda en `references/catalogo-reels.md` con: nombre del reel, hex por rol, L y C de
cada color, y los contrastes que importan. El patrón que se repite (dos neutros + un acento, y el
acento casi nunca sirve como texto sobre el fondo claro) es lo que se reutiliza después.

## Trampas

- **No leer el hex del texto del reel a ojo**: los códigos van en tipografía pequeña y se confunden
  1/l, 0/O. O se leen de la tarjeta ampliada o se comprueban con el color muestreado del bloque.
- **Si la tarjeta trae código, manda la tarjeta**: el muestreo del fotograma (un `#FF6B5B` que sale
  `#F86A5C`) solo vale para confirmar que la tarjeta leída es la que se ve. Si no hay código en
  pantalla, se muestrea con el apartado 4 y se publica como aproximado.
- **Un reel con 5 paletas no son 5 paletas nuevas**: si comparten estructura, se anota el patrón una
  vez y las variantes como acentos distintos. El catálogo es de estructuras, no de capturas.
- **Ni el hex leído ni el muestreado se publican sin pasar por `analizar`**: el dato que se usa luego
  para decidir no es el hex, es la L y el contraste. Un `.md` con doce hex y ninguna L no sirve para
  construir; obliga a repetir el trabajo.
