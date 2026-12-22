# HTML → PDF con pymupdf `Story` (sin navegador, sin dependencias)

Ruta de rescate cuando no hay Chrome/Chromium, pandoc, wkhtmltopdf ni weasyprint, y lo único disponible es
pymupdf. Maqueta un subconjunto de HTML y CSS —encabezados, párrafos, listas, **tablas con bordes**,
negrita, cursiva, colores y tamaños— y escribe un PDF con acentos y comillas correctos.

## Receta

```python
import pymupdf, pathlib

CSS = """
body { font-family: serif; font-size: 9.6pt; line-height: 1.42; }
h1 { font-family: sans-serif; font-size: 17pt; color: #7a2e1a; }
table { border-collapse: collapse; width: 100%; font-family: sans-serif; font-size: 7.8pt; }
th { background: #efe9df; text-align: left; padding: 3pt; border: 0.5pt solid #b9b2a6; }
td { padding: 3pt; border: 0.5pt solid #cfc9bd; vertical-align: top; }
blockquote { margin-left: 14pt; border-left: 2pt solid #ccc; font-style: italic; }
"""

def build(html_path, pdf_path):
    cuerpo = pathlib.Path(html_path).read_text(encoding="utf-8")
    extra = ""
    css_hermano = pathlib.Path(str(html_path).replace(".html", ".css"))
    if css_hermano.exists():                      # ajuste fino por documento
        extra = css_hermano.read_text(encoding="utf-8")
    story = pymupdf.Story(html=f"<html><head><style>{CSS}{extra}</style></head><body>{cuerpo}</body></html>")
    page = pymupdf.paper_rect("a4")
    area = page + (48, 46, -48, -46)              # márgenes en puntos
    writer = pymupdf.DocumentWriter(pdf_path)
    more = 1
    while more:
        dev = writer.begin_page(page)
        more, _ = story.place(area)
        story.draw(dev)
        writer.end_page()
    writer.close()
```

El HTML se escribe con `write_file` (un `.html` por documento, con `h1/h2/p/table/blockquote`) y se
convierte con un único script que recorra los ficheros. Fuente de verdad: el HTML queda editable; el PDF
es el entregable.

## Flujo de trabajo que funciona

1. **Un HTML por documento**, con el contenido completo y sin números de página manuales.
2. **CSS global** en el script y **override por documento** en un `.css` hermano (mismo nombre, extensión
   `.css`) cuando uno necesita letra más pequeña para cerrar en una página menos.
3. **Convertir todos** con `build_pdf.py 01-x.html 02-y.html 03-z.html`.
4. **Verificar** (abajo) antes de entregar.

## Verificación sin ver la imagen

```python
d = pymupdf.open(pdf)
t = " ".join(p.get_text() for p in d)          # ¿están las cadenas clave?
for i, p in enumerate(d):                       # ¿alguna página en blanco o recortada?
    pix = p.get_pixmap(dpi=40); s = pix.samples
    tinta = sum(1 for b in s[::9] if b < 200) / (len(s) // 9) * 100
    if tinta < 1.0: print("página casi vacía", i + 1, tinta)
```

- Extraer texto y comprobar **la primera y la última sección**, no solo que el script no falló.
- Buscar las cadenas por fragmento: los saltos de línea parten las palabras («Declaración\nescrita»), así
  que una búsqueda de la frase completa puede dar falso negativo.

## Pitfalls

- **`@page` y numeración automática de páginas no existen**: si el documento necesita folios, se añaden
después con `insert_text` sobre cada página.
- **Una tabla larga puede partirse y dejar una fila viuda en la página siguiente**; si el documento acaba
  con una página casi vacía (menos del 1 % de tinta), apretar el CSS del documento (`font-size`,
  `line-height`, márgenes) y reconstruir en vez de entregar una página coja.
- **Los anchos de columna se controlan con `style="width:8%"` en el `th`**; sin eso, la primera columna se
  lleva el espacio y las demás se apilan.
- No sustituye a la ruta de Chrome (`references/html-to-pdf-chrome.md`) cuando el diseño importa de verdad:
  aquí no hay fuentes web, ni sombras, ni control fino de saltos. Para documentos internos, informes y
  entregables de texto con tablas, sí sobra.
