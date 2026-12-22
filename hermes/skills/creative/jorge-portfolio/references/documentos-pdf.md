# Documentos PDF de candidatura (CV y portfolio dirigido)

Pipeline verificado para fabricar PDFs con el aspecto del portfolio sin depender de
`scripts/prerender.mjs` ni de servicios externos.

## Motor

Chromium de Playwright, en modo headless:

```bash
CH=~/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome
$CH --headless --disable-gpu --no-sandbox --hide-scrollbars \
    --run-all-compositor-stages-before-draw --virtual-time-budget=5000 \
    --no-pdf-header-footer --print-to-pdf=salida.pdf file://$PWD/doc.html
```

El binario está en `chrome-linux64/chrome`, **no** en `chrome-linux/chrome` (esa ruta no existe y el
error es un simple «No such file»).

## Dos artefactos, no uno

Un documento diseñado **no pasa un ATS**. Si la empresa tiene portal (Greenhouse, Ashby, Jobvite),
hacen falta dos ficheros:

1. **CV plano** — una columna, blanco y negro, `Liberation Sans`, encabezados estándar
   (`PROFESSIONAL SUMMARY`, `TECHNICAL SKILLS`, `PROFESSIONAL EXPERIENCE`, `EDUCATION`), sin tablas,
   sin imágenes, sin fondo de color. Verificar con `pdfinfo` (1 página), `pdfimages -list` (vacío),
   `pdffonts` (incrustadas) y `pdftotext` (texto limpio y en orden).
2. **Portfolio diseñado** — el que lee una persona: papel, serif de titular, secciones numeradas.
   Se manda al correo de la persona concreta, nunca al portal.

## Trampa del diseño multipágina

Si cada página es un `div` con altura fija (`height:11in; overflow:hidden`), el contenido **no se
pagina: se recorta en silencio**. Al cambiar el cuerpo de letra de una página hay que volver a mirar
la captura de *esa* página, no solo la primera.

Para apretar una sola página sin tocar la otra: clase propia con más especificidad
(`.page.dense{font-size:9.3pt}`, `.page.dense section{margin-top:20px}`). Cuidado con dejar dentro una
regla como `.page.dense .item p{font-size:8.95pt}`: gana a la del contenedor y el cambio de tamaño no
se ve por ninguna parte.

## Verificación que sí sirve

- `pdfinfo documento.pdf | grep Pages` — páginas.
- `pdftotext -layout documento.pdf -` — lo que va a leer un ATS.
- `pdftoppm -png -r 110 -f 2 -l 2 documento.pdf v2` y mirar la imagen con visión.
- Al regenerar la captura de un PDF ya visto, **usar un nombre de fichero nuevo**: la vista de imagen
  puede devolver la anterior por la ruta.

## Contenido que Jorge rechaza en estos documentos

- Frases que suenan a tutorial («instalé el SDK y compilé una app»). Los niveles se declaran secos:
  *working knowledge*, *shipped*.
- Secciones de autolimitación sobre lo que no sabe (se quitaron dos veces). Si hace falta, la
  franqueza va en el cuerpo del correo, en una línea, no en el papel.
- Relleno para tapar huecos: prefiere página con blanco al final antes que párrafos inventados.
