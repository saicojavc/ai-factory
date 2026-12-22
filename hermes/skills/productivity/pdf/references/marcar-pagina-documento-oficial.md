# Marcar una página de un documento oficial y entregarlo

Caso típico: «dame el PDF oficial con la página exacta marcada y el texto extraído». Una Gaceta, una
ley, un contrato, una sentencia. El entregable no es el PDF entero: es el PDF entero **con la marca
visible**, un marcador que salta a ella, y el texto del apartado aparte para leerlo en un minuto.

## Procedimiento

1. **Instalar PyMuPDF en un venv desechable.** El `python3` del entorno activo puede ser un venv sin
   pip; no luches con él:

```bash
/usr/bin/python3 -m venv /tmp/venvpdf && /tmp/venvpdf/bin/pip install -q pymupdf
```

2. **Localizar la página por texto, no por número.** El número que da el usuario suele venir de otra
   edición:

```python
import pymupdf
doc = pymupdf.open("gaceta.pdf")
p = next(i for i, pg in enumerate(doc) if "7110" in pg.get_text())
bloque = next(b for b in doc[p].get_text("blocks") if "7110" in b[4])
```

   Ojo: el número de folio impreso en el pie de página no coincide con el índice del PDF; si el
   documento lo trae, cítalo también (`folio 2761`) porque es lo que el lector ve en papel.

3. **Marcar tres cosas distintas en la misma página** — el resaltado no basta para que se vea en una
   captura o impreso en blanco y negro:

   - `page.add_highlight_annot(rect)` en amarillo sobre el bloque.
   - `page.draw_rect(rect, color=ROJO, width=1.8)` como caja visible.
   - `page.add_text_annot(point, "qué es esto", icon="Note")` con una nota que explique qué se está
     mirando (el apartado, el código, la excepción).
   - `doc.set_toc([[1, "Apartado 72", p + 1]])` para que el panel lateral salte ahí.

4. **Si el apartado continúa en la página siguiente, márcala también**: el listado de excepciones, la
   firma o el pie suelen caer al otro lado, y marcar solo la mitad deja al lector con la duda.

5. **Anteponer una ficha de una página** cuando el documento es largo y lo importante es la cadena
   (norma → artículo → anexo → código → definición). Una página A4: título, cuatro pasos numerados,
   qué comprende, excepciones literales, y las fuentes para verificar.

6. **Empaquetar al revés de lo intuitivo:** insertar la ficha **dentro** del documento marcado, no el
   documento dentro de un PDF nuevo (ver pitfall de anotaciones).

```python
gac = pymupdf.open("gaceta-marcada.pdf")
gac.insert_pdf(pymupdf.open("ficha.pdf"), start_at=0)
gac.set_toc([[1, "Ficha", 1], [1, "Gaceta - apartado 72", 73]])
gac.save("paquete.pdf", garbage=3, deflate=True)
```

7. **Extraer el texto del apartado** con `get_text()` de esas páginas y guardarlo en `.txt` con una
   cabecera que diga qué es, de qué norma y en qué folios. El usuario lo va a pegar en otro sitio.

## Pitfalls

- **`insert_pdf` en un documento nuevo se lleva las páginas pero no las anotaciones del original.** El
  resaltado, la caja y las notas se pierden en silencio: el paquete abre bien y está sin marcar. Por eso
  se inserta la página nueva en el documento que ya tiene las anotaciones, nunca al revés.
- **Las fuentes base-14 (`helv`, `hebo`, `heit`) solo cubren Latin-1.** Una raya `—`, una comilla
  tipográfica o un `…` salen como `?` en el PDF y no hay error. Pasar todo el texto por un limpiador
  antes de `insert_text`/`insert_textbox` y comprobar que el texto extraído no tiene `?` sueltos:

```python
def limpia(s):
    return (s.replace("\u2014", " - ").replace("\u2013", "-")
             .replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
             .replace("\u2026", "..."))
```

- **`insert_textbox` devuelve el espacio que sobra, no el que usó.** Si el alto se calcula como
  `(alto_pagina - retorno)` la `y` se dispara y los bloques siguientes caen fuera de la página. El alto
  usado es `(fondo - y_inicial) - retorno`, y con retorno negativo el texto se descartó **sin error**:
  después de maquetar, reextraer el texto y buscar una cadena de cada bloque.
- **«La página no tiene imágenes» no significa «está en blanco».** Un PDF de Gaceta puede ser vectorial
  con capa de texto: 0 imágenes y 13 % de tinta. Verificar midiendo píxeles oscuros de un render a 50
  dpi, no contando `get_images()`.
- **Comprimir al guardar cambia el tamaño, no el contenido**: `garbage=3, deflate=True` puede bajar un
  PDF de 5,8 MB a 1 MB. No es señal de que se haya perdido nada si la tinta renderizada coincide.
- Los enlaces a los clasificadores y nomenclaturas oficiales caducan (404 en los `.xlsx` del ONEI, por
  ejemplo). Si el dato no se puede descargar hoy, citar la definición internacional equivalente y
  decirlo, en vez de inventar la redacción del clasificador nacional.

## Verificación antes de entregar

- `page_count` y `get_toc()` del paquete final.
- `"<cadena clave>" in doc[p].get_text()` en la página marcada.
- `len(list(doc[p].annots() or []))` > 0 en cada página marcada.
- Render a 50 dpi y porcentaje de tinta > 3 % por página (descarta páginas en blanco tras el merge).
- Reextraer el texto de la ficha y buscar una cadena del primer y del último bloque: detecta el
  `insert_textbox` truncado por falta de espacio.
