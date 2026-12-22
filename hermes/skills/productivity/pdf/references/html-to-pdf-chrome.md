# Documento diseñado en PDF desde HTML (Chrome headless)

Ruta para un documento **de marca**: portada, muchas secciones, índice con números de página, tipografía
del sitio, bloques de código y tablas. Para un informe estructurado simple sigue siendo más rápido
`pdf_create.py` (spec JSON). Esta receta existe porque armar eso con reportlab platypus cuesta el doble
y queda peor: en CSS ya está resuelto el flujo de página, las fuentes y las tablas.

Ruta que funciona: HTML + CSS de impresión → abrir `file://` en el navegador → `Page.printToPDF` por CDP
→ verificar con `pdftoppm` + visión → segunda pasada para numerar el índice.

## 0. Estilo de la casa (Jorge)

Un documento suyo se reconoce por esto, y no es negociable:

- **Papel, tinta y un acento.** Fondo `#F6F3EC`, texto `#14110F`, acento teja `#A8442A`, secundario
  `#57504A`. Ningún otro color, ni siquiera para el error.
- **Instrument Serif** para titulares, **Inter** para texto, **JetBrains Mono** para etiquetas, cifras y
  metadatos. Las etiquetas van en mayúsculas con `letter-spacing` 1.2-1.6.
- **Filetes, no tarjetas**: líneas de 0.6 pt y bloques con borde izquierdo teja de 1.5 pt. Sin sombras,
  sin esquinas redondeadas, sin iconos decorativos.
- **Cuerpo a 9.6-10 pt con interlineado 1.5** y columna de lectura de 68 caracteres como máximo.
- **Estructura**: portada (etiqueta + titular grande con una palabra en cursiva teja + una frase + pie
  con autor y fecha) → «cómo usar» → índice con números → partes numeradas `PARTE 01`, `PARTE 02`…
  cada una en página nueva → cierre.
- **Si es un banco de preguntas y respuestas**: bloque `Q` (mono, prefijo, sangría francesa) y bloque `A`
  con borde teja y etiqueta `A`; la nota del autor va debajo en gris itálica a 8.2 pt.
- **Nada decorativo.** Si un elemento no informa, se quita: él llama «muñeco en la esquina» a lo que no
  hace nada, y lo rechaza igual en un PDF que en una web.

## 1. CSS de impresión que importa

```css
@page { size: Letter; margin: 20mm 18mm 16mm 18mm; }
.section { page-break-before: always; }
pre, table { page-break-inside: avoid; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
```

- **Los márgenes van en `@page`, no en la llamada.** `printToPDF` con `marginTop/Bottom/Left/Right` a 0
y `preferCSSPageSize=True` deja que el CSS mande. Poner `@page { margin: 0 }` **anula** los márgenes y
el contenido sale pegado al borde: la portada se recorta por la izquierda y parece un bug de fuente.
- **`printBackground=True`** o los fondos de los bloques de código y las reglas desaparecen.
- **Fuentes**: `<link>` a Google Fonts y esperar `document.fonts.ready` antes de imprimir (sin eso el
  PDF sale con la fuente de reserva y hay que rehacerlo). Comprobar `document.fonts.size > 0`.
- **A4 vs Letter**: en EE. UU., Letter (8.5×11 in). El `@page size` y el tamaño real tienen que coincidir.

## 2. Pie con número de página

Con `displayHeaderFooter=True`, `headerTemplate="<div></div>"` y un `footerTemplate` con
`<span class="pageNumber"></span>` / `<span class="totalPages"></span>`. Chrome dibuja ese pie **dentro
del margen definido en `@page`**, así que el margen inferior tiene que ser suficiente (15-16 mm).
Fuente explícita en el template (`DejaVu Sans Mono` está siempre) y `padding` lateral igual al margen
para que el pie alinee con el texto.

## 3. Índice con números: dos pasadas

1. Primera pasada con un marcador (`—`) en el hueco del número.
2. Mapa de páginas: `pdfinfo` para el total y, por cada página, `pdftotext -f p -l p -layout doc.pdf -`
   buscando una marca única de sección (por ejemplo `PARTE 01`).
3. Inyectar el número en el HTML y volver a imprimir.

Trampas:

- **`text-transform: uppercase` cambia lo que extrae `pdftotext`.** Un `grep "Parte 01"` no encuentra
  nada aunque la sección esté ahí; hay que buscar `PARTE` en mayúsculas o con `re.I`. Perdí una pasada
  entera por esto.
- El número inyectado **no debe reflowar** el índice: va en una columna de ancho fijo
  (`flex` con `width` o `tabular-nums`). Si cambia el total de páginas después de tocar el layout,
  recalcular el mapa: los números viejos quedan mintiendo.

## 4. Layout: lo que se rompe

- **`column-count` reparte bloques a ciegas**: una cabecera puede quedar al final de la columna 1 con
  sus ítems al principio de la columna 2. Para dos columnas con grupos (un `h4` + su lista por grupo) se
  usa una `<table>` de dos celdas con `vertical-align: top`, no `column-count`.
- **Código largo**: `pre` con `white-space: pre-wrap` y `page-break-inside: avoid`; sin lo primero se
  sale del margen, sin lo segundo se parte a mitad de bloque.
- **Tablas**: `width: 100%`, celdas con `vertical-align: top` y sin `border` en el contenedor cuando la
  tabla se usa solo para maquetar.

## 4 bis. Cuando el documento tiene que caber en UNA página

Un brief denso —seis bloques, una tabla, cuatro citas— metido en el CSS de documento largo (10,3 pt,
interlineado 1,52, márgenes de 19 mm) sale en **tres páginas**, y ahí ya no es una cuartilla. No se
arregla apretando el mismo CSS: se genera una variante compacta.

- **CSS compacto**: 9,3-9,4 pt, interlineado 1,26-1,36, márgenes 11-13 mm arriba y abajo, `h1` 15 pt,
  `h2` 10 pt con 4 mm de separación y filete inferior, `blockquote` con borde teja de 1,2 pt en vez de
  caja. La tabla, en 8,8 pt sin fuente serif.
- **Se recorta texto antes de bajar de 9 pt.** Un documento de una página que no cabe tiene prosa de
  más, no letra pequeña: se fusiona el último bloque, se quitan los ejemplos y se deja una sola frase por
  idea. Por debajo de 9 pt deja de ser legible en el móvil, que es donde va a acabar.
- **No se toca el `scripts/md2pdf.py` compartido** para esto: su CSS es el bueno para documentos largos.
  Se escribe un generador propio con el Markdown en una constante y el CSS compacto al lado, y así el
  texto fuente y el PDF no se separan.
- **Si el `.md` tiene dos versiones, gana la compacta**: cuando la primera pasada sale larga y se reescribe
  el contenido, hay que volver a escribir el `.md` con el texto final. Un `.md` con el borrador largo y un
  PDF de una página se contradicen a la primera consulta.
- **Verificación obligatoria**: `pdfinfo doc.pdf | grep Pages` tiene que devolver `1`, y además se mira
  el PNG: caber no es lo mismo que estar legible.

## 5. Verificación (no se entrega sin esto)
```bash
pdfinfo doc.pdf | grep -E "Pages|Page size"       # total y tamaño real
pdftotext doc.pdf - | wc -w                        # >0: el PDF es buscable, no imágenes
pdftoppm -r 70 -png -f 1 -l 1 doc.pdf p            # portada
pdftoppm -r 70 -png -f 12 -l 12 doc.pdf p          # una interior con tabla
pdftoppm -r 70 -png -f 24 -l 24 doc.pdf p          # una con código
pdftoppm -r 70 -png -f 32 -l 32 doc.pdf p          # la de checklist/columnas
```

Y mirar cada PNG con visión pidiendo lo concreto: márgenes, texto cortado, tabla que se sale, pie con
número, cabeceras sueltas. **A 70 dpi aparecen manchas que no existen** (un cuadrado antes de un título
que a 160 dpi no está): antes de «arreglar» un artefacto, renderizar esa zona a 160 dpi y confirmarlo.

**Si `pdftotext` o `grep` devuelven `***` donde debería haber texto tuyo, comprueba los bytes antes de
tocar el HTML.** La salida de las herramientas pasa por un filtro que enmascara ciertas cadenas, así que
una frase correcta puede llegar a la pantalla como «authorized *** work» y hacer creer que el fichero está
roto; `sed -n '<línea>p' doc.html | od -c` (o `md5sum` y `stat` para ver si el PDF cambió de verdad)
decide en un segundo si el problema está en el documento o en el visor de la salida. Arreglar un `***`
que solo existe en la consola reescribe texto que estaba bien.

### Enlaces clicables

Chrome convierte cada `<a href>` en una anotación del PDF, pero eso no se ve en una captura ni en
`pdftotext` —que devuelve el texto del enlace, no la URL—. Se cuenta en los bytes del fichero:

```bash
python3 -c "d=open('doc.pdf','rb').read(); print('enlaces:', d.count(b'/URI'))"
grep -c '<a href' doc.html
```

Los dos números tienen que parecerse. Un documento de fuentes con cuarenta enlaces y cero anotaciones
es un PDF donde nadie puede pulsar nada, y el fallo no se ve mirando la página.

Y antes de escribir la lista de fuentes, **comprobar cada URL con una petición real**
(`curl -sL -o /dev/null -w '%{http_code}' <url>`), descartando los 404 y los que redirigen a otra
cosa: un slug adivinado devuelve 404 con toda naturalidad y se queda dentro del PDF para siempre.

## 5 bis. Re-render: las dos trampas que hacen mirar la versión vieja

Después de tocar el HTML, el PDF se regenera y aun así se ve idéntico. Antes de dar una corrección por
hecha:

- **Nombrar el PNG con un nombre nuevo en cada pasada, y borrar los viejos.** `pdftoppm p-*.png`
  sobreescribe, pero si se abre una ruta ya vista —o se abre `page-1.png` cuando el prefijo nuevo era
  `p`— la imagen que se inspecciona puede ser la de la pasada anterior y se «corrige» un fallo que ya
  no existe. `rm -f p-*.png && pdftoppm -png -r 110 out.pdf p` y comprobar que la fecha del PNG es
  posterior a la del PDF.
- **Si el render sale del mismo tamaño en bytes, sospechar del CSS, no del navegador.** Un selector más
específico anula el cambio sin avisar: subir `font-size` en `.page.dense` no hace nada si más abajo hay
  un `.page.dense .item p { font-size: 8.95pt }`. Antes de rehacer el diseño, `grep` del selector y de la
  propiedad en el HTML, y `md5sum`/`ls -la` para confirmar que el PDF cambió de verdad.

## 5 ter. Documento de una pieza en horizontal (diploma, certificado, reconocimiento)

Cuando el encargo es un documento único que parodia uno oficial —un diploma, un premio, un certificado
de broma—, la maqueta es una sola página fija, no un flujo que pagina solo:

```css
@page { size: A4 landscape; margin: 0; }
.page { width: 297mm; height: 210mm; overflow: hidden; page-break-after: always; }
```

- **`overflow: hidden` recorta, no empuja.** Lo que no cabe en la altura fija desaparece o se monta
  sobre el pie; ampliar la tipografía de una página no la pasa a la siguiente. Cualquier cambio de
  tamaño de letra obliga a volver a mirar la última página.
- **Gramática visual del documento oficial**: papel crema con fibra (ruido SVG en `multiply`), marco
  triple —grueso, filo, línea interna— con esquinas en rombo, emblema centrado, organismo emisor en
  versalitas espaciadas sobre el título, título en serif versal con `letter-spacing`, nombre en
  caligrafía, dos firmas con raya y cargo, sello redondo en tinta desvaída y lema al pie.
- **Marca de agua sin borde de recorte**: la imagen va en `mix-blend-mode: multiply` con `opacity`
  entre 0.08 y 0.12 y una máscara radial que la funde con el papel —sin la máscara se ve el círculo
  del recorte y parece un collage—:

```css
.retrato{ position:absolute; inset:0; margin:auto; opacity:.10; mix-blend-mode:multiply;
  filter:sepia(.4) contrast(1.08);
  -webkit-mask-image: radial-gradient(circle at 50% 45%, #000 30%, rgba(0,0,0,.72) 52%, rgba(0,0,0,.28) 68%, transparent 80%);
          mask-image: radial-gradient(circle at 50% 45%, #000 30%, rgba(0,0,0,.72) 52%, rgba(0,0,0,.28) 68%, transparent 80%); }
```

- **Año de la Revolución**: se cuenta desde 1959 como año 1, así que 2026 es el 68. Un número redondo
  inventado delata la broma más que cualquier error tipográfico.
- **La parodia se firma como parodia**: una línea minúscula al pie («ejemplar conmemorativo · sin valor
  oficial») mantiene el documento como broma y no como credencial falsificable. Se avisa de que está y
  se ofrece quitarla; no se quita por iniciativa propia.
- **La imagen de fondo lleva licencia**: si sale de Wikimedia, anotar autor y licencia en la entrega
  (CC BY-SA obliga a atribuir si el documento se publica).
- **El escudo oficial se descarga, no se dibuja.** Cuando el documento parodia uno del Estado, el emblema
  tiene que ser el oficial y no una interpretación: los símbolos nacionales están en dominio público. Se
  localiza por la API de Commons (`action=query&titles=File:Coat%20of%20arms%20of%20Cuba.svg&prop=imageinfo&iiprop=url|extmetadata`,
  que devuelve URL y licencia), se descarga el SVG y se inserta como `<img>` con altura fija. Un escudo
  dibujado a mano con cuatro formas se lee como insignia genérica y es lo primero que delata el montaje;
  el propio Jorge lo pidió cambiar. Un `filter: sepia(.12) saturate(.92) contrast(.98)` lo asienta sobre
  el papel crema sin alterar sus colores.
- **La marca de agua va con alfa de luminancia, no solo con `multiply`.** Si la foto de origen tiene
  fondo de estudio gris —no blanco puro—, `multiply` más máscara radial deja un **rectángulo** visible
  detrás del texto por mucho que se suba la opacidad, porque el gris del fondo también multiplica. Se
  precalcula un PNG RGBA con color de tinta y alfa = oscuridad del píxel, y así solo el trazo oscurece
  el papel:

```python
from PIL import Image, ImageOps, ImageFilter, ImageChops   # sin numpy: no está instalado aquí
g = Image.open('retrato.jpg').convert('L')
alpha = ImageOps.invert(g).point(lambda v: 0 if v < 46 else min(255, int((v - 46) * 1.55)))
alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))
# viñeta radial: el alfa muere en los bordes y desaparece el rectángulo del recorte
vign = ImageOps.invert(Image.radial_gradient('L').resize(g.size, Image.LANCZOS))
vign = vign.point(lambda v: min(255, int((v / 255) ** 1.6 * 255)))
alpha = ImageChops.multiply(alpha, vign)
ink = [Image.new('L', g.size, c) for c in (58, 42, 24)]
Image.merge('RGBA', (*ink, alpha)).save('retrato_agua.png')
```

  El umbral alto y la viñeta son los dos pasos que faltan cuando el resultado sigue enseñando un
  rectángulo: con un umbral bajo, el degradado del fondo del estudio entra en el alfa como un velo gris
  de bordes rectos, y ninguna `mask-image` de CSS lo tapa porque el CSS solo recorta el cuadrado, no el
  contenido. Se comprueba ampliando una esquina del PNG contra el papel.

  En el CSS basta `opacity: .2` y el tamaño; `mix-blend-mode` deja de hacer falta.
- **Los tipos versalitas y de fantasía no siempre traen ñ ni tildes.** Una palabra como «Año» sale
  «Ano» sin aviso: la fuente no tiene el glifo y el navegador cae a la de reserva sin marcarlo. Antes de
  dar por bueno el texto, renderizar y leer **las palabras con acento**; si falta, se cambia la familia
  solo en esa línea (`<span style="font-family:'EB Garamond',serif">`) y se deja la decorativa para el
  resto. Aplica a cualquier titular en versalitas, caligrafía o display.
- **El sello circular con `textPath` tiene un límite de longitud.** Si la leyenda es larga, al cerrar el
  arco las últimas letras se montan sobre las primeras y parece un error de render: primero se acorta el
  texto, después se baja el `font-size` y el `letter-spacing`; mover el sello no arregla nada. Y el texto
  interior va aparte, en un `<text>` normal, o queda ilegible dentro del círculo.
- **Los bloques del pie se miden en milímetros, no a ojo.** Con `position:absolute`, dos textos se montan
  sin que se aprecie en la captura: `document.querySelector('.lema').getBoundingClientRect()` dividido por
  `96/25.4` da los milímetros exactos de cada bloque (lema 189,8-194 / nota 191,4-193,8: solapados). Se
  mide, se recoloca y se vuelve a medir. Y la nota minúscula que firma la parodia va **en el margen del
  papel, fuera del marco** (`bottom: 4-5 mm`): entre el lema y el filete interior no cabe, y en el margen
  no puede chocar con nada.

## 6. Entrega

Copiar el PDF final a una ruta estable y con nombre legible (`Guia-Entrevistas-Android-2026.pdf`), no
dejar el `guia-v3.pdf` de la carpeta de trabajo. El HTML fuente se conserva al lado: es el original que
permite cambiar una sección sin rehacer el documento.
