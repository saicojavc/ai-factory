# Sitio de calculadora con datos oficiales (experimento en curso)

Cuándo: construir una web-herramienta de un impuesto, tasa o tarifa que publica una agencia
(Departamento de Revenu de Florida, condado, estado) — la variante del experimento de contenido que
Jorge aprobó después de descartar el nicho de Android. Referencia: `~/sitetax/` (calculadora de
sales tax de los 67 condados de Florida, 2026).

## Reglas duras

- **Solo datos oficiales, ninguna cifra estimada.** Se descarga la publicación de la agencia (PDF o
  XLSX), se parsea y se comprueba con sumas internas: si el total de una fila no iguala la suma de sus
  componentes, o faltan filas (67 condados), se para y se arregla el parser. No se completa a mano de
  memoria.
- **Cada número con su fuente enlazada y la fecha de actualización visible** (y `dateModified` en el
  JSON-LD). El usuario lo pidió literalmente: «que sea con datos oficiales, nada a la imaginación».
- **Las reglas del cálculo se citan de la página de la agencia** (tope de 5.000 $ del surtax, redondeo
  al tercer decimal, condado de entrega frente a domicilio del comprador para vehículos), no del
  conocimiento del modelo. Cada guía cierra con «Source: <página oficial>».

## Procedimiento

1. Descargar la fuente a `data/` y parsearla. Si es tabla de dos columnas del PDF, usar PyMuPDF por
   coordenadas (ver el pitfall en la skill `pdf`). Validar filas y sumas.
2. Generar con un script de Python (`build2.py`): una página por entidad, portada con la tabla completa
   y la calculadora, guías que explican las reglas, página de ranking, `about` con metodología y
   límites, `sitemap.xml` con `lastmod`, `robots.txt`, `llms.txt` con la tabla resumida.
3. Verificar antes de entregar: enlaces internos (0 rotos), JSON-LD válido, aritmética de la calculadora
   (p. ej. 9.000 $ en Miami-Dade → 590 $), y render real sirviendo por HTTP local (una `file://` con
   `/style.css` absoluto sale sin estilos y engaña).
4. Publicar en Cloudflare Pages; después Search Console + envío del sitemap.

## SEO que mueve la aguja

- Páginas por entidad + guías de reglas con tablas; breadcrumbs visibles + `BreadcrumbList`,
  `WebSite` + `WebApplication` con `dateModified`, Open Graph, canonical, descripciones únicas.
- Enlazado interno: cada entidad enlaza a las guías y al ranking; las guías enlazan a entidades concretas.
- `llms.txt` con los datos clave para que las IA citen.
- Lo que no se puede fabricar: backlinks. Foros de contadores o pequeños negocios con cuenta real.

## Criterio de corte y cuentas

- Día 60 sin **100 impresiones semanales** en Search Console → parar.
- Ingresos esperables los primeros 3 meses: cero. Primero afiliados de software fiscal (Stripe Tax,
  Avalara, QuickBooks: 30-200 $ por alta o 10-20 % recurrente), después AdSense (RPM 8-20 $ en EE. UU.;
  100 visitas/día ≈ 10-20 $/mes; 40.000 páginas vistas/mes ≈ 500 $).
- El dominio cuesta ~10 $/año; el resto es tiempo. No presentarlo como ingreso, sino como experimento
  con opción a ingreso.
