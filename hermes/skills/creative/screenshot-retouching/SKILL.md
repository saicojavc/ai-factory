---
name: screenshot-retouching
description: "Edit app screenshots: translate text, hide personal data."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [capturas, screenshots, portfolio, privacidad, pillow]
    related_skills: [empleo, web-editorial-redesign, impeccable]
---

# Capturas de app: traducir, tapar datos y dejarlas presentables

## When to Use

Cargar cuando haya que **retocar capturas de pantalla de una app**: poner los textos en el idioma
del producto, sustituir datos personales antes de publicarlas, cambiar el nombre de un botón mal
etiquetado, o preparar la galería de un caso de portfolio / documentación / ficha de tienda.
También cuando el usuario manda capturas y pide «que no se vean los nombres», «arregla el idioma en
las imágenes» o «hazme la sección de X en el portfolio».

No es para rediseñar la UI: aquí se edita el **píxel de una captura ya tomada**. Si el defecto está
en el código, se arregla en el código — la imagen solo se alinea con lo que el código va a decir.

## Regla que manda sobre todo lo demás

**La captura tiene que coincidir con lo que la app dirá después.** Si Jorge está corrigiendo los
`strings.xml`, la imagen se corrige igual: un portfolio con una captura que dice «Create List» en un
botón que crea productos es una mentira que se ve en la primera entrevista. Cuando la incoherencia
no se puede arreglar limpia (botón mal rotulado, pantalla a media resolución), se dice y se ofrece
la salida — recorte, nueva captura — en vez de dejarla pasar.

## Procedimiento

### 1. Inventariar antes de tocar nada

Las capturas llegan en mensajes sueltos y no siempre en el mismo turno. **Contar los ficheros del
cache por fecha y contrastarlo con lo que el usuario dice** — `ls -lt ~/.hermes/cache/images/` —
antes de empezar. Él cuenta las imágenes que mandó, no las que se procesaron: si dice ocho y hay
ocho en el cache, se procesan las ocho.

```python
from PIL import Image
import glob, os
for f in sorted(glob.glob(os.path.expanduser('~/.hermes/cache/images/*.jpg')), key=os.path.getmtime)[-12:]:
    im = Image.open(f); print(os.path.basename(f), im.size, os.path.getsize(f)//1024, 'KB')
```

Mirar los tamaños. Una captura de 304 px de ancho entre otras de 591 es una **captura larga
empalmada**: no se estira (se ve borrosa). Se recorta el bloque que aporta — miembros, código,
roles — y se entrega como imagen de detalle; si hace falta la pantalla entera, se pide retomarla.

### 2. Localizar el texto con medidas, no a ojo

`scripts/bandas.py <img>` imprime las bandas de filas con tinta y su extensión horizontal: es el
mapa de dónde está cada línea. `scripts/rejilla.py <img> x0 y0 x1 y1 escala salida.png` pinta una
rejilla de 25 px con coordenadas sobre un recorte, para leer límites exactos.

**No fiarse de la lectura de la rejilla a ojo**: se desvía 20-40 px, y el resultado es texto viejo
asomando por el borde (`D Modo oscuro`, `Pr( Nombre del producto`). Para cajas que importan, medir
la tinta por código:

```python
def inkbox(path, y0, y1, x0, x1, th=110):
    im = Image.open(path).convert('L'); px = im.load()
    pts = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if px[x, y] > th]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))
```

Aun así el `inkbox` se contamina con lo de al lado (icono, borde, tarjeta vecina): acotar la ventana
y confirmar con un recorte ampliado antes de escribir.

### 3. Tapar: la referencia tiene que caer en fondo limpio

Dos funciones en `scripts/capas.py`:

- `tapar_fila(im, box, xref)` — rellena cada fila con el color de `(xref, y)`. **Es la que funciona**
  en tarjetas y campos con degradado: respeta la variación vertical y no deja vetas.
- `tapar(im, box, gap)` — interpola entre la fila de arriba y la de abajo. Solo vale cuando arriba y
  abajo hay fondo liso.

Las trampas, todas verificadas:

- **`xref` dentro del texto** → la fila se rellena con el color del glifo y aparece una línea
  horizontal cruzando el texto nuevo (se lee como tachado). Elegir una x a la derecha del texto y
  dentro del mismo fondo (botón, tarjeta, campo).
- **`xref` fuera del botón o del chip** → el relleno sale más oscuro que el elemento y deja un
  rectángulo visible detrás del texto. La referencia va **dentro** del elemento, a la derecha del texto.
- **`tapar` entre dos líneas contiguas** → la fila de referencia cae en la línea vecina y el relleno
  copia sus trazos como vetas verticales. Si hay dos líneas, se cubre la **unión** de las dos y se
  escriben las dos después.
- **Chips y pastillas de color** → no interpolar: rellenar con el color plano muestreado en el centro
  del chip (`(1,217,254)` para el cian de Material, no `(34,211,238)`) e insetar 2-4 px para no
  comerse las esquinas redondeadas.
- **Botón con icono dentro** («+ Crear lista», «🖼 Search photos»): hay que tapar **también el icono**,
  no solo el texto, o quedan dos símbolos seguidos en el mismo botón. Se cubre todo el interior y se
  redibuja el icono a mano —el `+` son dos barras redondeadas de 3 px, no la letra «+»— y después el
  texto con su tamaño real.
- **La palabra no empieza donde parece**: si la fila lleva icono a la izquierda (luna, puerta de
  salida, etiqueta), la tinta que devuelve `inkbox` es la del icono y la caja empieza antes del texto.
  Medir con la ventana abierta **después** del icono y tapar con 6-8 px de margen; si asoma la primera
  letra vieja es que la caja empezó tarde.
- **Etiquetas flotantes sobre un borde** («Categoría» sobre la línea del campo): rellenar con el color
  de fondo de la página y redibujar; el hueco del borde queda como estaba.

### 4. Escribir el texto nuevo

Roboto no está instalado en esta máquina: usar **Noto Sans** (`/usr/share/fonts/truetype/noto/
NotoSans-{Regular,Bold}.ttf`), que casa en métrica y no se nota a tamaño de captura.

- Tamaño: `size_por_ancho(texto, ancho_original, bold)`. Se iguala el **ancho** del texto viejo, no
  la altura de la banda (la banda mide tinta, no em, y sale 5-6 px corta).
- Color: muestrear el del texto original con `getpixel` en un trazo, no suponerlo (los grises de
  Material son `#94A3B8`, no blanco).
- El español es ~20 % más largo que el inglés: si el texto nuevo choca con un chip o el borde, bajar
  el cuerpo 2-4 px antes que mover la posición.
- Llamar a los helpers con **palabras clave** (`size=`, `color=`, `anchor=`): la firma es
  `escribe(im, xy, texto, size, color, bold, anchor)`, así que pasar el color en cuarta posición
  choca con `size=` y lanza `TypeError: got multiple values for argument 'size'`.

### 5. Exportar y verificar

- **PNG, no JPEG.** Con JPEG q95, el texto blanco sobre fondo oscuro deja halos que a tamaño 1x se
  leen como texto fantasma y hacen dudar de si quedó el original.
- Verificar con recortes ampliados (3-4x) de cada zona editada **y** una vista completa a 1x: los
  restos se ven en una, los defectos de composición en la otra.
- Lo que se entrega es la lista de cambios **por imagen** («01 Login: subtítulo y botón») más las
  limitaciones reales: datos de terceros que no se tocan porque vienen de una API (nombres de
  producto del catálogo USDA en inglés), capturas a media resolución, etc.

## Portada del caso y export para la web

Las capturas retocadas no se suben sueltas: el caso necesita una **portada** y un formato que no pese.

- **Composición**: lienzo 1600×1000 (el 16:10 del marco de la tarjeta del portfolio), fondo `#0F172A`,
tres pantallas con esquinas redondeadas (radio ~30) y rotación suave (−5°, 0°, +5°), la central más
grande y por delante, sombra negra desplazada ~20 px y desenfocada 24. Que las pantallas se salgan por
el borde inferior es correcto: parece una captura, no un póster.
- **`scripts/portada.py`** hace exactamente eso y sirve para todos los proyectos: recibe el directorio
de capturas, el destino, el slug y un color de acento por app (el halo). Mismo lienzo, mismas
posiciones y el mismo tratamiento en todas: así la sección se lee como un sistema y no como cinco
collages distintos.
- **Elegir las tres pantallas** con una hoja de contactos (una fila por app, miniaturas numeradas) y
mirarla: de un golpe se ve cuál es splash, cuál está vacía y cuál enseña el producto. Se descartan las
del menú lateral translúcido sobre otra pantalla —a tamaño de portada se leen como doble exposición—
y las que llevan nombre o correo de un tercero.
- **De dónde salen** cuando no están en el cache: los proyectos del portfolio las tienen en Firestore
(campo `screenshots`); se piden a Cloudinary insertando `f_webp,q_85,w_900` tras `/image/upload/` en
vez de bajar el PNG original.
- **Nada de rejillas ni halos dibujados a mano.** En PIL, un `fill=(r,g,b,a)` sobre un lienzo RGB
**ignora el alfa**: la rejilla sale blanca y el halo sale como un anillo de borde duro. Si hace falta
ambiente, se dibuja en una capa `RGBA` y se compone con `alpha_composite` + `GaussianBlur(120-180)`; si
duda, fondo liso.
- **Export**: WebP q82 para las capturas (591 px de ancho → 20-45 KB; siete capturas ≈ 280 KB) y q86
para la portada. El PNG se queda como maestro y para verificar en el chat; el sitio sirve WebP desde
`public/projects/<slug>/`, no desde Cloudinary si no hay credenciales.
- Verificar la portada a 1x: equilibrio, que no haya huecos muertos y que el recorte inferior parezca
intencionado.

## Qué se tapa y qué no

- **Se tapan**: nombres de familiares y de terceros, correo personal, códigos de invitación o de
  familia (con un código real cualquiera entra en la cuenta), teléfonos, direcciones y cualquier
  identificador de sesión.
- **Se queda**: el nombre propio de Jorge — ya es público en el portfolio y en LinkedIn — y los
  nombres de producto o marca que son parte del contenido.
- **Sustituir, mejor que pixelar**: nombres creíbles del mismo idioma («Ana García», «Luis Pérez»),
  conservando roles, avatares y jerarquía; un código falso con el mismo formato (`C2BJP7` → `K7M4Q9`).
  Un bloque pixelado en una captura de portfolio se lee como descuido; un nombre coherente, no.
- El email, directamente fuera: se borra la línea y la tarjeta sigue equilibrada. Si hay que dejar
  algo, un dominio reservado (`@example.com`), nunca una dirección real inventada.

## Piezas reutilizables

- `scripts/capas.py` — `tapar_fila`, `tapar`, `escribe`, `reemplaza`, `size_por_ancho`, `borra`.
- `scripts/bandas.py` — detector de líneas de texto (sin numpy; el python de Hermes no lo trae).
- `scripts/rejilla.py` — rejilla con coordenadas sobre un recorte, para leer límites.
- `scripts/portada.py` — portada 1600×1000 de tres pantallas con halo por app, y hoja de contactos
  (`--hoja`) para elegir las tres capturas.
- `scripts/ocr.py` — transcribe el texto de una captura con un modelo de visión por API (OpenRouter,
  modelos gratis con imagen). Para saber qué pantalla es una captura, leer un formulario o comprobar
  el texto redibujado sin abrirla a ojo; si un modelo no responde, pasa al siguiente del catálogo.

Estructura que funcionó: un `genera.py` con una función por captura (`login()`, `listas()`, …) y
una lista `PIEZAS = [(nombre, fn)]` que recorre y guarda; se itera sobre ese script, no sobre
ediciones sueltas, y cada pasada parte **siempre del original** para no componer errores.
