"""Markdown → HTML maquetado para imprimir a PDF con el navegador (Page.printToPDF).

Uso:
    python md2pdf.py documento.md /tmp/doc.html "Título del documento"

Después, en el navegador: goto_url("file:///tmp/doc.html") y
cdp('Page.printToPDF', printBackground=True, preferCSSPageSize=True,
    marginTop=0, marginBottom=0, marginLeft=0, marginRight=0).

Paginación: añadir `displayHeaderFooter=True` con `headerTemplate='<div></div>'` y un
`footerTemplate` que use `<span class="pageNumber"></span>` y `<span class="totalPages"></span>`.
Con `marginBottom=0` el pie se pega al borde, así que el pie debe ser corto (una línea de 8 px).
Los `[texto](url)` del Markdown salen como anotaciones `/URI` clicables: comprobarlo con
`pdfinfo` no basta, contar `b'/URI'` en los bytes del PDF.

Por qué un script y no HTML a mano: el CSS de aquí es el que sale bien en documentos
largos en español (Letter, serif de lectura, filetes finos, bloques de código mono sin
desbordar). Reutilizarlo evita re-descubrir que `@page { margin: 0 }` con
`preferCSSPageSize` deja el pie pegado al borde y que las tablas se cortan si no llevan
`page-break-inside: avoid`. Los bloques de código van con `white-space: pre-wrap`: con
`overflow-x: hidden` una línea larga (un comando con su ruta) se corta en silencio y el PDF
parece correcto hasta que alguien la copia.

Requiere: markdown (python -m pip install markdown).
"""
import pathlib
import sys

import markdown

CSS = """
@page { size: Letter; margin: 19mm 17mm 16mm 17mm; }
html { -webkit-print-color-adjust: exact; }
body { font-family: Georgia, "Times New Roman", serif; font-size: 10.3pt; line-height: 1.52;
       color: #14110F; margin: 0; }
h1 { font-size: 20pt; line-height: 1.15; margin: 0 0 4mm; letter-spacing: -0.01em; }
h2 { font-size: 14pt; margin: 9mm 0 3mm; padding-top: 3mm; border-top: 0.6pt solid #d8d2c6;
     page-break-after: avoid; }
h3 { font-size: 11.4pt; margin: 6mm 0 2mm; page-break-after: avoid; }
p, li { orphans: 2; widows: 2; }
ul, ol { margin: 2mm 0 3mm; padding-left: 6mm; }
li { margin-bottom: 1.2mm; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.6pt; background: #f4f1ea;
       padding: 0.3mm 1mm; border-radius: 1mm; }
pre { background: #f7f4ed; border: 0.5pt solid #e2dccf; border-radius: 1.5mm; padding: 3mm;
      font-size: 8.2pt; line-height: 1.35; white-space: pre-wrap; overflow-wrap: anywhere;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: inherit; }
table { width: 100%; border-collapse: collapse; margin: 3mm 0 5mm; font-size: 9pt;
        page-break-inside: avoid; }
th, td { border-bottom: 0.5pt solid #e0dacd; padding: 1.6mm 2mm; text-align: left; vertical-align: top; }
th { background: #f4f1ea; font-family: "DejaVu Sans", sans-serif; font-size: 8.6pt;
     text-transform: uppercase; letter-spacing: 0.04em; }
blockquote { margin: 3mm 0; padding-left: 4mm; border-left: 1.5pt solid #A8442A; color: #2A241E; }
hr { border: 0; border-top: 0.5pt solid #ded6c3; margin: 7mm 0; }
"""

TPL = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>{titulo}</title><style>{css}</style></head><body>{cuerpo}</body></html>"""


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    titulo = sys.argv[3] if len(sys.argv) > 3 else src.stem.replace("-", " ").title()
    cuerpo = markdown.markdown(
        src.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
    )
    dst.write_text(TPL.format(titulo=titulo, css=CSS, cuerpo=cuerpo), encoding="utf-8")
    print(f"{dst}  ({len(cuerpo)} chars de cuerpo)")
    print("Siguiente: abrir file://" + str(dst.resolve()) + " y Page.printToPDF")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
