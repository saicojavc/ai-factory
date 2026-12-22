# Cambiar un texto en un PDF sin mover la maquetación

Para documentos que **no se pueden rehacer**: un CV que pasa por ATS, un contrato firmado, una factura
emitida. El objetivo es cambiar uno o dos caracteres y que el archivo quede idéntico en todo lo demás.

## Lo que NO hay que hacer

- **Regenerarlo desde su origen aparente** (imprimir la web que muestra el mismo contenido, volver a
  componerlo con reportlab): cambia paginación, fuentes, interlineado y orden de lectura. Un PDF de 2
  páginas se convierte en 5, y un lector ATS deja de encontrar los campos en orden.
- **Redactar y reinsertar** con PyMuPDF: tapa el texto con un rectángulo y escribe encima; el resultado
  se ve distinto (fuente distinta, kerning distinto) y el texto tapado puede seguir en la capa de texto.
- **`pdftk`/`qpdf --replace-text`**: solo hacen sustitución de bytes sobre cadenas literales; en PDF de
  LibreOffice/Word el texto está en hexadecimal con ids de glifo, así que no encuentra nada.

Si existe el documento fuente (`.docx`, `.odt`, `.tex`), ese es el camino: editar y reexportar. Esta
receta es para cuando no hay fuente.

## Receta: sustituir un glifo por otro

Funciona cuando el cambio es **1:1 en longitud** (una cifra, una letra) y el carácter nuevo existe ya
en el subconjunto de la fuente — en la práctica, siempre que ese carácter aparezca en otra parte del
documento.

```bash
python3 -m venv pdfvenv && ./pdfvenv/bin/pip -q install pikepdf
```

```python
import pikepdf, re

pdf  = pikepdf.open("entrada.pdf")
page = pdf.pages[0]

def mapa(font):
    """code -> carácter, desde el CMap ToUnicode de la fuente."""
    m = {}
    data = font.ToUnicode.read_bytes().decode("latin1", "ignore")
    for blk in re.findall(r"beginbfchar(.*?)endbfchar", data, re.S):
        for a, b in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            m[int(a, 16)] = bytes.fromhex(b).decode("utf-16-be", "ignore")
    for blk in re.findall(r"beginbfrange(.*?)endbfrange", data, re.S):
        for a, b, c in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            for i in range(int(b, 16) - int(a, 16) + 1):
                m[int(a, 16) + i] = chr(int(c, 16) + i)
    return m

# Las claves de Resources.Font vienen como '/F2'; el operador Tf trae 'F2'.
fuentes = {str(n).lstrip("/"): mapa(r) for n, r in page.Resources.Font.items()}
inverso = {v: k for k, v in fuentes["F2"].items()}   # carácter -> code
code_viejo, code_nuevo = inverso["2"], inverso["3"]

nuevas, hecho, actual = [], 0, None
for instr in pikepdf.parse_content_stream(page):
    op = str(instr.operator)
    if op == "Tf":
        actual = str(instr.operands[0]).lstrip("/")
    if op == "TJ" and actual == "F2" and not hecho:
        piezas = []
        for el in instr.operands[0]:
            if isinstance(el, pikepdf.String):
                b = bytes(el)                       # String: bytes(); .read_bytes() es solo para streams
                texto = "".join(fuentes["F2"].get(x, "?") for x in b)
                if "2+ years" in texto:
                    i = b.index(code_viejo)
                    b = b[:i] + bytes([code_nuevo]) + b[i+1:]
                    hecho += 1
                piezas.append(pikepdf.String(b))
            else:
                piezas.append(el)
        # ContentStreamInstruction.operands NO tiene setter: se crea otra instrucción
        nuevas.append(pikepdf.ContentStreamInstruction([pikepdf.Array(piezas)], pikepdf.Operator("TJ")))
        continue
    nuevas.append(instr)

assert hecho == 1
page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(nuevas))
pdf.save("salida.pdf", compress_streams=True)
```

Sustituir `"F2"` y `"2+ years"` por la fuente y la cadena que salgan del volcado. Para localizar la
fuente correcta sin adivinar, recorrer el flujo decodificando cada operando con el mapa de la fuente
activa e imprimir solo las cadenas que contengan el texto buscado.

## Verificación obligatoria

```bash
pdfinfo salida.pdf | grep -E "^Pages|^Page size"      # mismo número de páginas y tamaño
pdftotext salida.pdf - | grep "3+ years"              # el texto nuevo, y el viejo ausente
pdftoppm -r 120 -png -f 1 -l 1 original.pdf /tmp/antes
pdftoppm -r 120 -png -f 1 -l 1 salida.pdf   /tmp/despues
```

```python
from PIL import Image, ImageChops
a, b = Image.open("/tmp/antes-1.png").convert("RGB"), Image.open("/tmp/despues-1.png").convert("RGB")
d = ImageChops.difference(a, b)
print("zona distinta:", d.getbbox(), "| píxeles:", sum(1 for p in d.getdata() if p != (0, 0, 0)))
```

Un cambio de un carácter en un cuerpo de 10-11 pt da una **zona de ~10x14 px y menos de 100 píxeles
distintos**. Si el bbox es una franja ancha, se ha movido el interlineado; si es cero, no se cambió
nada; si aparece una caja vacía en el texto, el glifo nuevo no estaba en el subconjunto.

Además, mirar el recorte con `vision_analyze` para descartar un glifo de relleno o un hueco.

## Límites

- Solo sustituciones de **igual longitud** entre caracteres del mismo subconjunto.
- No reordena, no añade ni quita palabras: para eso, documento fuente.
- El ancho de los dígitos suele ser tabular y no desplaza el resto de la línea; con letras no es
  seguro, así que la comparación de píxeles deja de ser opcional.
- `pikepdf.save(..., compress_streams=True)` reescribe todo el archivo: el tamaño cambia unos cientos de
  bytes aunque el contenido visible sea idéntico. Es esperado.
- Si el PDF está firmado digitalmente o lleva XMP con hash, cualquier reescritura la invalida; en ese
  caso no se toca.
