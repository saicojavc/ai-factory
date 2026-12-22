# Ejercicio de código: doc publicado → rejilla

Tipo de encargo: «decoding a secret message». Hay un Google Doc publicado con una tabla de tres columnas
(`x-coordinate`, `Character`, `y-coordinate`) y hay que escribir una función que reciba la URL, lea los
datos e **imprima** la rejilla; al verla en monoespaciada, los caracteres forman letras mayúsculas.

## Antes de escribir código

- Abrir la URL y mirar el formato real, no el que describe el enunciado. Puede ser una tabla HTML o texto
  suelto, y la diferencia decide el parser.
- Mirar **los caracteres**, no solo las coordenadas: en el doc de ejemplo conviven `█` (U+2588, bloque
  completo) y `▀` (U+2580, medio bloque). Por eso las barras se ven finas al imprimirlo, y por eso al copiar
  la salida a un chat los bloques se sueldan y la figura desaparece: el carácter forma parte del dato.
- Cuidado con lo que ese doc **es**: se describe a sí mismo como muestra del formato de los datos. Sus 8
  puntos dan una rejilla de 4×3 que no dibuja ninguna letra, así que no sirve para validar la orientación.
- Comprobar si el doc usa entidades (`&#9608;`) o envuelve las celdas en `<span>`: `html.unescape` más un
  `re.sub(r'<[^>]+>', '', celda)` resuelven las dos cosas.

## Código base (solo biblioteca estándar)

`urllib`, `re` y `html` vienen con Python; `requests` o `bs4` pueden no estar en el entorno de la prueba y
el ejercicio se cae por algo tonto.

```python
import re, sys, urllib.request
from html import unescape


def fetch_html(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    return data.decode("utf-8", "replace") if isinstance(data, bytes) else data


def parse_points(html):
    points = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        cells = [unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S | re.I)]
        if len(cells) < 3:
            continue
        x_txt, ch, y_txt = cells[0], cells[1], cells[2]
        if not x_txt.lstrip("-").isdigit() or not y_txt.lstrip("-").isdigit():
            continue
        if not ch:
            continue
        points.append((int(x_txt), ch[0], int(y_txt)))
    return points


def print_grid(points):
    if not points:
        print("No data found.")
        return
    xs, ys = [p[0] for p in points], [p[2] for p in points]
    min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
    grid = [[" "] * (max_x - min_x + 1) for _ in range(max_y - min_y + 1)]
    for x, ch, y in points:
        grid[y - min_y][x - min_x] = ch
    for row in reversed(grid):          # y crece hacia arriba
        print("".join(row))


def decode_secret_message(url):
    print_grid(parse_points(fetch_html(url)))


if __name__ == "__main__":
    decode_secret_message(sys.argv[1])
```

## Trampas comprobadas

- **`if name == "main":`** en vez de `__name__`: `NameError` al arrancar. El pseudocódigo que genera alguien
  con prisa trae este fallo más veces de las que parece.
- **Clases con `def init(self)`** en vez de `__init__`: no falla al definirla, falla al usarla —el objeto no
  tiene ningún atributo y el primer `handle_data` lanza `AttributeError`—. Si una revisión trae un
  `HTMLParser`, se arranca antes de aceptarla; el `super().init()` viene en el mismo paquete.
- **Orientación.** En una F, la fila más ancha es la barra de arriba: si la fila de cuatro bloques está en
  `y = 2`, entonces `y` crece hacia arriba y se imprime empezando por `max_y`. Sin esa comprobación sale la
  letra del revés y no hay forma de saberlo mirando el código.
- **Coordenadas que no empiezan en 0.** Recortar con `min_x`/`min_y`; si se indexa por el valor bruto, en
  cuanto el doc use otra base salen franjas vacías o un `IndexError`.
- **`th` además de `td`.** La cabecera suele venir como `<th>` y un `findall` de `<td>` la mete como si
  fuera una fila de datos, o la deja fuera y descuadra el `len(cells)`.
- **Imprimir para verificar ≠ imprimir para entregar.** Se entrega sin separadores, como pide el enunciado.
  Para comprobar que la letra existe, se imprime con `" ".join(row)` y un punto en los huecos: con bloques
  pegados, `█` llena la celda y las filas se sueldan en una mancha que no parece ninguna letra.

## Leer el mensaje de la rejilla

Imprimir no es el objetivo: el objetivo es transcribir letras. Con bloques pegados, el volcado de texto no se
lee, y ahí es donde uno se autoengaña.

1. Separar los glifos por columnas **completamente vacías** (todas las filas con espacio) y mirar el ancho de
   cada uno: 7 filas de alto y 11–18 columnas de ancho es lo normal; una `I` puede medir 6.
2. Renderizar cada letra a PNG (HTML con `<pre>`, monoespaciada, blanco sobre negro) y mirarla con visión. El
   volcado en texto engaña porque `█` llena la celda y las filas se funden en una mancha.
3. Desambiguar las parejas que se confunden: `O` frente a `D` por las esquinas (la O las tiene redondeadas
   hacia dentro; la D, rectas) y `B` frente a `E` por el lado derecho (la B lo cierra en las tres barras).
4. Si el mensaje no forma palabra, no inventarla. Estas pruebas pueden generar una cadena aleatoria distinta
   por candidato; se transcribe, se le enseña la imagen al usuario y se le dice qué letra es dudosa.

La regla que costó dos correcciones: **no afirmar que una figura «se lee» sin haberla mirado renderizada**.
Decir «ahí está la F» sobre una cuña de tres filas, o presentar como correcta una salida que en pantalla es
una mancha, es peor que decir «no se distingue». Si el usuario contesta que no se ve, se vuelve a los datos
—número de filas, juego de caracteres, anchos de glifo— y no se defiende la lectura anterior.

## Verificación antes de decir «listo»

1. Ejecutarlo contra el doc del enunciado: lo que se comprueba es que **lee todo** —número de puntos y
   tamaño de la rejilla cuadran con la tabla—, no que salga una letra. Si el doc es la muestra de formato,
   no hay figura que reconocer, y empeñarse en verla lleva a racionalizar una cuña como si fuera una F.
2. Un doc inventado con coordenadas que empiezan en 5 y 10 y una letra distinta: prueba el recorte.
3. Tabla sin filas de datos → mensaje, sin excepción.
4. Cabecera con `<th>`, celdas con `<span>` y caracteres como entidad: los tres se leen.
