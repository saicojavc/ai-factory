# Sitios de calculadora con datos oficiales

Canal elegido tras descartar el contenido técnico: una herramienta que el usuario **usa** (calcula
impuestos, tasas, recargos) con datos copiados de una publicación oficial, una página por
jurisdicción y una portada con la tabla completa. Decidido en diciembre de 2026; el primer sitio es
la calculadora de sales tax de Florida (`~/sitetax`).

## 1. Fuente y parseo (nada tecleado a mano)

- Descarga el PDF oficial y guárdalo en `data/` junto al parser. Florida DOR:
  `https://floridarevenue.com/Forms_library/current/dr15dss_26.pdf` (DR-15DSS, «Discretionary Sales
  Surtax Information for Calendar Year 2026»).
- También sirven: `pointmatch.floridarevenue.com/General/DiscretionarySalesSurtaxRates.aspx` (tabla
  HTML, pero solo muestra 25 filas en la primera carga) y `edr.state.fl.us/.../2026LDSSrates.xlsx`
  (detalle por componente, hoja única de 132 filas × 88 columnas). El PDF es la fuente más limpia
  para el **total** por condado.
- **`pdftotext -layout` rompe estas tablas de dos columnas**: la mitad izquierda llega hasta ~x 290
  aunque la cabecera de la derecha empiece en la columna 81, y el corte se come las fechas. Usa
  PyMuPDF por coordenadas (`pip install pymupdf`):
  - `words = page.get_text("words")` → agrupar por `round(y/3)` → ordenar por x.
  - Separar cada línea en mitades con `x_split ≈ 300` (mitad izquierda < 300, derecha ≥ 300).
  - En cada mitad, la primera columna (x == mínimo de esa mitad) abre un condado nuevo:
    `^([A-Z][A-Za-z.\-' ]*?)\s+(None|[\d.]+%)\s*(.*)$`.
  - Las líneas que empiezan por `(x%)` son componentes (fila gris) del condado anterior de esa misma
    mitad; se les añade efectivo/vencimiento con
    `\((rate)\)\s*(Jan 1, 2019)\s*(Dec 31, 2030|None)`.
  - Un condado de un solo componente trae sus fechas en la misma línea, sin paréntesis: captúralas
    con `^(date)\s*(None|date)$`.
- **Validación obligatoria antes de publicar**: (a) el número de filas es el esperado (67 condados en
  Florida); (b) la suma de componentes iguala el total de cada condado y el parser avisa si no;
  (c) spot-check de condados conocidos (2026: Miami-Dade 7 %, Broward 7 %, Palm Beach 6,5 % —nuevo
  0,5 % escolar—, Orange 6,5 %, Duval 7,5 %, Hillsborough 7,5 %, Collier y Citrus 6 %, Hamilton 8 %).
  La distribución resultante: 2×6 %, 7×6,5 %, 35×7 %, 22×7,5 %, 1×8 %.

## 2. La regla que la calculadora debe implementar

- Estado 6 % sobre el importe completo; surtax solo sobre **los primeros 5.000 $ de cada artículo** de
  propiedad tangible: `surtax = rate × min(amount, 5000)`. La nota «County surtax applied to the first
  $5,000 only» se muestra cuando el importe pasa de 5.000.
- Comprobación a mano: 100 $ en Miami-Dade → 6,00 $ estado + 1,00 $ condado = 7,00 $; total 107,00 $.
- En la página, di también lo que **no** cubre: servicios, alquiler, mano de obra y envío tienen otro
  trato; el tope es por artículo; los condados pueden imponer o derogar recargos con efecto el día 1
  de mes.

## 3. Generador y forma del sitio

- `build.py` en Python puro (sin npm), leyendo `data/counties.json`: escribe `site/` con portada,
  `/<slug>/index.html` por condado (slugs en minúsculas, sin puntos: `st-johns`, `desoto`), `/about/`,
  `style.css`, `calc.js`, `sitemap.xml`, `robots.txt`. Canonical fijo al dominio en cada página.
- La calculadora es un `<select>` con un `data-c` JSON por opción (`surtax_pct`, `combined_pct`), un
  input de importe y salida desglosada; el JS recalcula en `input` y `change`.
- Cada página de condado: H1 «X County sales tax rate: N%», tabla estado/condado/combinado/tope,
  componentes con fecha de entrada y vencimiento («no expiration date» si es `None`), enlace al PDF
  oficial, «Page updated <mes año>» y aviso de que es una estimación y no asesoría fiscal.
- Portada: calculadora con Miami-Dade preseleccionado, explicación del tope y tabla de los 67.
- Estilo: papel #fbf9f4, tinta #141414, Georgia, un solo acento rojo, sin dependencias ni fuentes
  externas — el estándar sobrio de Jorge.

## 4. Verificación

- `python3 build.py` → cuenta de páginas (portada + about + 67 condados + índice de guías + guías + ranking).
- Render con chromium headless (`--screenshot=...`): **sírvelo por HTTP, no por `file://`**. Con
  `file://` el CSS raíz (`/style.css`) no resuelve y la captura sale sin estilos, lo que parece un
  fallo de maquetación que no existe. Levanta `python3 -m http.server 8791` en `site/` como proceso
  en background, captura `http://127.0.0.1:8791/...` y mátalo al terminar. Comprueba que el puerto
  está libre: otro proceso del usuario puede tener el 8765 y servirá una pantalla ajena.
- Si `vision_analyze` falla, pasa la captura por `~/.hermes/scripts/ocr_img.py` y comprueba que
  aparecen las cifras (6,00 / 1,00 / 7,00 / 107,00), el breadcrumb y las tablas.
- Crawl de enlaces internos en `execute_code`: recorre `site/**/*.html`, saca `href="/..."` y
  comprueba que existe `site/<ruta>/index.html`; debe dar 0 rotos antes de publicar.
- Comprueba que el JSON-LD parsea con `json.loads` del bloque `application/ld+json`.
- Fallos del generador con pathlib: `OUT / ("/" + "index.html")` escribe en `/index.html`
  (PermissionError) porque un string que empieza por `/` se trata como ruta absoluta — normaliza con
  `ruta.strip("/")`. Regenera con `shutil.rmtree(OUT)` para no dejar páginas viejas.
- Para rehacer un `build.py` ya existente, hermes `write_file` exige haber leído el fichero entero
  (una lectura con offset/limit no cuenta): lee `build.py` completo o escribe un `build2.py` nuevo.

## 4b. Capa SEO (segunda pasada: lo que permite rankear)

El SEO se hace **en el generador**, no a mano, y sin tráfico la calculadora no vale nada.

- **Guías de apoyo** (5-6, cada una sostenida por una página oficial del regulador y con la URL al
  pie): cómo se calcula; el tope de 5.000 $ y qué queda fuera (admisiones, alquileres transitorios,
  llamadas prepago, servicios); cambios del año por condado; qué condado aplica según la entrega
  (vehículos: domicilio del comprador); qué está exento; y un **ranking de los 67 condados** por tipo
  combinado. Sin guías, AdSense puede rechazar el sitio por contenido escaso.
- **Enlazado interno**: cada condado enlaza a 3 guías y al ranking; cada guía enlaza a los condados
  que menciona; la portada a todas las guías. Es lo que reparte autoridad entre las 70 páginas.
- **Head por página**: `title` y `description` únicos con el dato dentro («X County sales tax rate
  2026 — N% combined»), `canonical`, Open Graph, Twitter card.
- **JSON-LD en grafo**: `WebSite` + `WebApplication` (con `dateModified`) + `BreadcrumbList` por
  página, y breadcrumb también visible. Genera el JSON con `json.dumps` de dicts, no con f-strings a
  mano: comillas y llaves se escapan solas.
- **Sitemap con `lastmod`**, `robots.txt` y **`llms.txt`** (hechos clave + tabla de los 67 condados +
  URLs) para que buscadores e IA lo citen. «Last updated <fecha>» visible y enlace a la fuente
  oficial en todas.
- Lo que no se puede fabricar: backlinks. Pocos y reales — foros de contadores con cuenta propia,
  directorios de herramientas, respuestas que citen la guía; y Search Console + sitemap al publicar.

## 4c. Monetización: dar los números antes de que los pida

- AdSense en el nicho (EE. UU., finanzas/impuestos/comercio): RPM 8-20 $ → 100 $/mes ≈ 8.000 páginas
  vistas; 500 $/mes ≈ 40.000. Con 100 visitas/día: 10-20 $/mes.
- El dinero real está en el **afiliado de software fiscal** (Stripe Tax/Avalara/TaxJar 10-20 %
  recurrente o 50-200 $/alta; QuickBooks/Xero 30-100 $/registro): 1.000 visitas/mes × 0,5-1 % son
  5-10 registros.
- White-label del widget para despachos contables: más adelante, exige tráfico o contactos.
- Decirlo sin adornos: cero ingresos esperables los 3 primeros meses; es un experimento con opción,
  no un ingreso.

## 5. Publicar y regla de corte

- Disponibilidad del dominio: `curl -sL -o /dev/null -w "%{http_code}" https://rdap.verisign.com/com/v1/domain/<dominio>` →
  **404 = libre**, 200 = cogido (rdap.org da 429 con frecuencia). Libres en la fecha: floridasalestaxcalc.com,
  flsalestaxcalc.com, fltaxcalc.com; cogido: salestaxflorida.com.
- **Jorge compra el dominio** (Cloudflare Registrar) y publica: `wrangler` no está configurado en el
  portátil de Hermes (el Worker del portfolio se desplegó desde Windows). Vías: él ejecuta
  `npx wrangler pages deploy site --project-name ...` desde Windows, o se sube el sitio a un repo de
  GitHub y él conecta Cloudflare Pages al repo.
- Sin AdSense al principio: primero medir. Criterio de muerte: **día 60 sin 100 impresiones semanales
  en Search Console → parar**.
