# QR paramétrico editorial

Receta para construir el QR **sin modelos generativos**: segno para la matriz, Pillow para
la composición tipográfica. Es la vía cuando el usuario rechazó el arte generado o quiere
algo limpio, imprimible y predecible.

## Paleta por roles (no por colores sueltos)

| Rol | Hex | Uso |
|---|---|---|
| papel | `#F6F3EC` | fondo, 60 % del área |
| módulos | `#7A2E1A` | teja oscuro — **solo aquí**, 8,5:1 contra papel |
| acento | `#A8442A` | filetes, etiquetas, cifras; nunca los módulos |
| tinta | `#1A1714` | titulares, 17:1 |
| suave | `#6B5E56` | metadatos, pies |

El teja de marca sobre el papel da 5,4:1. Vale para texto (AA) y **no** para un patrón que
una cámara tiene que resolver con luz mala. Regla: si el contraste del par módulo/fondo no
llega a 7:1, se oscurece el tono del acento para los módulos y se deja el acento vivo para
lo decorativo. Un QR con dos tonos del mismo acento no se lee como incoherencia: se lee como
sistema.

## Geometría

```python
CELL, BORDER = 22, 4
qr = segno.make(url, error="h")      # H = 30 % de corrección, no negociable
n = len(qr.matrix)
lado_qr = (n + 2 * BORDER) * CELL    # exacto, sin división entera con resto
quiet   = BORDER * CELL
```

Dibujo de cada módulo oscuro, contiguo (sin separación, sin esquinas redondeadas):

```python
for my in range(n):
    for mx in range(n):
        if qr.matrix[my][mx]:
            px, py = qx + quiet + mx * CELL, qy + quiet + my * CELL
            d.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=MODULOS)
```

El `-1` no es cosmético: las coordenadas de Pillow son **inclusivas**, así que `px + CELL`
dibuja un píxel de más que invade el módulo vecino cuando está claro, y eso rompe los
patrones de sincronía y de formato sin que se note a la vista.

## Composición de la tarjeta

Orden de lectura, de arriba abajo. Todo en una sola columna, márgenes generosos:

1. **Etiqueta** mono 15 px, mayúsculas, tracking 3: `PORTFOLIO · ANDROID`.
2. **Filete** de 3 px en acento, a todo el ancho útil.
3. **QR** centrado, con su quiet zone (4 módulos) intacto.
4. **Nombre** en serif 40 px: el único texto grande de la pieza.
5. **Dos líneas** mono 13 px: stack (`KOTLIN · COMPOSE · CLEAN ARCHITECTURE`) y URL. La URL
   en acento y en negrita; el resto en `suave`.

Márgenes: 96 px por lado en una pieza de ~1.100 px de ancho. El QR ocupa el 60-65 % del
alto total.

Variante con marco: el QR encerrado en una ventana de terminal (barra de título, tres
puntos, `~/portfolio` en mono). **Es la que Jorge eligió** entre todas las variantes de esta
sesión, así que se entrega como primera opción junto a la limpia y no se descarta por
decorativa: el marco separa el código del texto, que es distinto de adornar dentro del
código. La limpia sigue siendo la más segura en una tarjeta muy pequeña —a 25 % el marco se
pierde y solo queda el ruido de los tres puntos—, así que se ofrecen las dos y él decide.

## Tipografía disponible en la máquina

- Serif titular: `/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf`
- Mono etiquetas: `.../dejavu/DejaVuSansMono.ttf` y `-Bold.ttf`

Pillow no aplica `letter-spacing`: se dibuja carácter a carácter sumando `tracking` al ancho
de cada glifo. Sin ese tracking, las etiquetas mono en mayúsculas parecen un error.

## Verificación (las dos, siempre)

```python
ok = cv2.QRCodeDetector().detectAndDecode(cv2.imread(salida))[0] == url
r  = zxingcpp.read_barcode(Image.open(salida))

# y a tamaño de uso:
small = Image.open(salida); small = small.resize((small.width//3, small.height//3), Image.LANCZOS)
zxingcpp.read_barcode(small)
```

Si falla, el orden de sospecha es: módulos con hueco → lienzo con resto → contraste bajo →
URL demasiado larga (más módulos, celdas más pequeñas).
