# Firmas, sellos y superposiciones sobre un PDF ya diseñado

Para "ponle una firma aquí", "estampa el sello" o "marca esta página" sobre un PDF que **no**
se puede regenerar (un diploma, un certificado, una carta ya firmada). Cubre la ruta normal con
`pdf_stamp.py` y la de rescate cuando esa ruta no está disponible.

## Antes de dibujar nada: lee el documento

`pdftotext -layout doc.pdf -` y busca qué es. La misma petición ("pon una firma inventada") significa
cosas distintas:

- **Documento con valor oficial** (título, certificado, acta, contrato, receta): una firma, aunque sea
  inventada, convierte el archivo en una acreditación falsificada. No se hace. Se ofrece una caja
  claramente rotulada (`FIRMA PENDIENTE`, `SIN VALIDEZ`) o se remite a quien debe firmar.
- **Documento de broma, maqueta o muestra** (lleva "sin valor oficial", "ejemplar conmemorativo", es
  un regalo): la superposición es parte del diseño y se hace sin más.

La frase que decide está impresa en el propio documento; no hace falta preguntar si se lee.

## Ruta normal (con pypdf/reportlab instalados)

```bash
python scripts/pdf_stamp.py doc.pdf -o out.pdf --image firma.png --x 400 --y 60 --width 120
python scripts/pdf_stamp.py doc.pdf -o out.pdf --text "COPIA" --x 150 --y 400 \
    --font-size 60 --rotation 20 --opacity 0.25 --color "#cc0000"
```

Coordenadas en puntos, origen **abajo-izquierda** (PDF), no arriba-izquierda como en una imagen.
Con `x/y` medidos sobre una captura hay que convertir: `y_pdf = alto_pagina - y_imagen`.

## Ruta de rescate: sólo Pillow + poppler (sin pypdf ni reportlab)

Cuando no están las librerías y el encargo es una sola página:

1. `pdftoppm -png -r 300 -singlefile doc.pdf page` → rasteriza a 300 dpi (300 dpi = 4,167 px por
   punto; a 150 dpi, 2,083).
2. Compón la firma/sello con PIL sobre una capa RGBA transparente y `alpha_composite`.
3. Guarda `flat.save("out.pdf", "PDF", resolution=300.0)`.

Coste: se pierde la capa de texto (el PDF sale como imagen). Aceptable para un diploma o un cartel;
**no** para un documento que tenga que seguir siendo buscable o firmable digitalmente.

## Localizar la raya de firma sin ver la imagen

No hace falta `vision_analyze` para colocar bien: mide píxeles.

- **Rayas**: recorre las filas del tercio inferior y agrupa píxeles oscuros; un tramo horizontal de
  más de 60 px es una raya de firma. Con dos rayas, cada una pertenece a su bloque de texto.
- **Hueco disponible**: cuenta tinta por fila en la franja `linea-10 .. linea-210` y busca la primera
  fila con tinta. Ese es el techo. En un diploma real había ~100 pt de hueco a la izquierda y ~12 pt a
  la derecha: por eso una firma quedó amplia y la otra compacta.
- **Etiquetas**: `pdftotext -bbox-layout` da la caja de cada palabra; sirve para confirmar debajo de
  qué raya está cada cargo ("Jefe de Turno", "Secretario de Actas").

## Verificar sin ojos

- **Diff sobre el mismo raster.** Comparar el PNG original con un PNG renderizado desde el PDF ya
  modificado da diferencias en toda la página (antialiasing). Guarda además un `preview.png` del
  compuesto y compara **ese**: el `getbbox()` de `ImageChops.difference` devuelve exactamente la zona
  tocada, en px.
- **Tinta por franjas.** `orig=0 → nuevo=292` por encima de la raya demuestra que la firma está; si la
  franja de abajo (texto) no cambia en el mismo PNG, no se pisó nada.
- Convierte px a puntos (÷4,167 a 300 dpi) antes de dar coordenadas al usuario.

## Trampas

- **El fallback mete ruido**: cualquier comparación entre el PDF original y el re-renderizado del PDF
  modificado mostrará diferencias en toda la página. Compara siempre rasters del mismo origen.
- **Descendentes fuera del lienzo**: una firma dibujada de 0 a H se corta o invade la raya. Reserva
  `0.1H..0.9H` para el trazo y deja el floreo por debajo.
- **Alto y ancho no son independientes** si derivas el alto del ancho (`alto = 0.42*ancho`): con una
  raya corta sale una firma diminuta y con una larga invade el sello. Impón un alto máximo medido y
  deja que el ancho se ajuste.
- **Un solo cambio de unidades por medida.** El tope de alto se anota en píxeles del raster con el
  que mediste; si después lo vuelves a multiplicar por la escala al raster final (150 dpi → 300 dpi
  duplica), el tope se duplica solo y la firma vuelve a comerse el sello de arriba. Expresa el tope en
  puntos y conviértelo una vez, o mide directamente en el raster final. Después de fijarlo, comprueba
  el bbox del diff contra la banda libre que habías medido: si el borde superior del diff entra en la
  zona con tinta ajena, el tope está mal.
- **Rotación**: `rotate(expand=True)` cambia el tamaño del lienzo; pega usando `sig.width/height`
  después de rotar, no antes.

## Entregar

El mensaje es el archivo y tres o cuatro líneas: qué se puso y dónde en unidades del documento («de
464 a 500 pt sobre la raya de 507»), qué se comprobó y qué no se tocó, y qué se puede cambiar (tamaño,
nombre, número de firmas). El procedimiento, las librerías que faltaban y las iteraciones no van al
chat: Jorge corta cuando la explicación crece, y aquí el entregable es el PDF, no el método. La copia
final se deja en `~/Documents/` con nombre legible, no en el scratch, que se poda a las 24 h.
