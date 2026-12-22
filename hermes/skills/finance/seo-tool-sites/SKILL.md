---
name: seo-tool-sites
description: Calculadoras SEO con datos oficiales para tráfico.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [seo, adsense, calculators, contenido, ingresos, datos-oficiales]
    category: finance
    related_skills: [pdf, income-radar, product-idea-validation]
---

# SEO tool sites — calculadoras y datos oficiales

## When to Use

Cuando Jorge quiera montar o seguir un sitio de contenido que gane tráfico orgánico para
monetizarlo (calculadoras, tablas de tarifas, datos que cambian cada año). Es un experimento de
meses, no un ingreso; el criterio de muerte vive en esta skill y no se negocia.

## Reglas duras

- **Datos solo de fuente oficial, citando el documento exacto** (PDF/organismo, no un blog que lo
  resume). Si un número no está en la fuente, no entra. La promesa que se le hizo al usuario es
  «nada a la imaginación».
- **Validar el parseo con suma de control** antes de publicar: componentes que suman el total,
  número de filas = número esperado. Un descuadre es una fila perdida.
- **No elegir preguntas que una IA responde en la SERP** (errores de librería, «cómo hacer X en
  Android», definiciones). El contenido técnico de programador tiene además RPM bajo (público con
  adblock). Elegir **intención de herramienta**: alguien quiere calcular, consultar un tipo que
  cambia por año/condado, o decidir una compra. Ahí el clic sobrevive.
- **Criterio de muerte escrito desde el día uno**: si al día 60 no hay ~100 impresiones semanales
  en Search Console, se para. Sin eso el proyecto se come el tiempo de la búsqueda de empleo.

## Procedimiento

1. **Elegir el conjunto de consultas.** Validar demanda con autocompletado de Google
   (`suggestqueries.google.com/complete/search?client=firefox&q=…`) y mirar quién rankea en la
   SERP: si tras las webs oficiales aparecen dominios pequeños, un dominio nuevo puede entrar
   (pasa con «<condado> property tax calculator», «sales tax calculator <estado>»).
2. **Conseguir el dataset oficial.** Ejemplo ya hecho: Florida DOR, *Discretionary Sales Surtax
   Information for Calendar Year 2026* (DR-15DSS, `floridarevenue.com/Forms_library/current/dr15dss_26.pdf`).
   Parsear tablas a dos columnas con el procedimiento de la skill `pdf` (`page.get_text("words")`,
   agrupar por y, separar por x base de cada mitad, continuación con «(»). Salida: JSON versionado
   con fechas de entrada/vencimiento por componente y `source` URL.
3. **Montar el sitio estático.** Un generador en Python (sin dependencias) que escriba `site/`:
   - una página por entidad (condado, estado, categoría) con su calculadora ya seleccionada;
   - portada con la calculadora + tabla completa;
   - 4-6 guías que expliquen las reglas de la fuente (el tope, qué condado aplica, exenciones,
     cambios del año) — sin ellas AdSense puede rechazar el sitio por contenido pobre;
   - una página de ranking («de mayor a menor») que genera enlaces internos.
4. **Calculadora: implementar la regla real, no la simplificada.** En Florida: 6% estatal sobre
   todo + surtax del condado sobre los primeros 5.000 $ de cada artículo (el tope no aplica a
   servicios, admisiones, alquileres transitorios ni llamadas prepago). Redondeo: tercer decimal.
   El JS lleva los datos por opción (`data-c='{...}'`) para no duplicar tablas.
5. **Capa SEO (todas las páginas):** `canonical`, `meta description` única, Open Graph,
   JSON-LD `WebSite` + `WebApplication` con `dateModified`, breadcrumb visible + `BreadcrumbList`,
   `sitemap.xml` con `lastmod`, `robots.txt`, y un `llms.txt` con los hechos clave y la tabla
   completa (para que las IA lo citen). Enlazar cada entidad con las guías y viceversa.
6. **Verificar antes de decir que está:** script que recorra todos los `href` internos y cuente los
   rotos (debe dar 0), recorrer la aritmética con casos conocidos (p. ej. 9.000 $ en Miami-Dade =
   590 $), validar el JSON-LD con `json.loads`, y ver el render con Chrome headless.
   **El CSS con rutas absolutas (`/style.css`) no carga desde `file://`**: para la captura hay que
   servir con `python3 -m http.server` (en `0.0.0.0` si la abre desde otro equipo) y abrir
   `http://127.0.0.1:<puerto>/…`. Un puerto ocupado devuelve la página de otra app: comprobar con
   `ss -ltn` o elegir otro puerto.
7. **Publicar** en Cloudflare Pages (gratis) y dar de alta la propiedad en Search Console, enviar
   el sitemap. Sin GSC no hay datos para el criterio de muerte.

## Monetización (para decirla sin adornos)

- AdSense: RPM 8-20 $ en finanzas/impuestos EE. UU.; 500 $/mes ≈ 40.000 páginas vistas.
- Afiliados de software fiscal (Stripe Tax, Avalara, QuickBooks, Xero): 30-200 $ por alta y es
  donde está el dinero; el tráfico de una calculadora es de pequeño negocio.
- Los primeros 3 meses: 0 $. El coste es dominio (~10 $/año) y tiempo.

## Pitfalls

- **No medir el éxito por el vídeo de turno** (KDP, AdSense con IA): el dinero de esos casos suele
  estar en vender la herramienta o el curso, no en el negocio que cuentan. Comprobar la aritmética
  antes de invertir tiempo.
- **No inventar cifras de volumen**: si no hay dato, decir que es estimación.
- `write_file` sobre un fichero ya existente exige haberlo leído entero en la tarea (una lectura
  paginada no cuenta): si hay que reescribir un generador, leerlo completo o escribir un `build2.py`.
- El proyecto de Florida vive en `~/sitetax` (`data/counties.json`, `data/parse_dr15dss.py`,
  `build2.py` → `site/`), dominio previsto `floridasalestaxcalc.com` (libre a dic-2026).
