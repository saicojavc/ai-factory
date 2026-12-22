---
name: jorge-portfolio
description: "Portfolio de Jorge: contenido, rutas, imágenes y build."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [portfolio, react, vite, firebase, web]
    related_skills: [web-editorial-redesign, screenshot-retouching, impeccable]
---

# Portfolio de Jorge (jorge-android-dev.web.app)

## When to Use

Cualquier cambio en `~/Portfolio/Portfolio`: secciones, proyectos, casos de estudio, portadas, textos
bilingües, navegación, CV o escritura. También para verificar el sitio antes de mandarle un enlace a un
reclutador.

## El bucle de trabajo

1. Leer `AGENTS.md` de la raíz: ahí está el mapa (diseño, datos, i18n, prerender). No repetirlo aquí.
2. Editar.
3. `npm run build` — es `vite build` **más** `node scripts/prerender.mjs`. Un build verde no prueba
   nada del navegador: solo que compila.
4. `npx vite preview --port 5180 --strictPort` en background y comprobar con el navegador (CDP).
5. **Medir, no mirar**: para cualquier cosa de navegación o scroll, leer `location.pathname + hash` y
   `getBoundingClientRect().top` del destino. «Se ve bien» no es una comprobación.
6. Commit en español, imperativo y explicando el porqué del cambio; push con el token de `~/.hermes/.env`.
7. **El deploy lo hace Jorge desde Windows** (`npx firebase deploy --only hosting`, que ya construye
   por `predeploy`). Aquí no hay sesión de Firebase: el agente deja el commit empujado, da los dos
   comandos y verifica el resultado **en el dominio**, no en `dist/`. Comandos, valores esperados y
   trampas de Windows: `references/despliegue.md`.
   Cuando pregunta «¿esto lo hago en la Linux o en Windows?», la respuesta es **la Linux** para todo lo
   que sea desarrollo —npm, git, wrangler, scripts— y Windows solo para ese `firebase deploy` final.

## Firestore es de solo lectura para el agente

Los proyectos y la experiencia viven en Firestore y se leen con la `VITE_FIREBASE_API_KEY` de
`.env.local` (lectura pública). No hay credenciales de escritura, así que **no se puede crear un
documento desde aquí**.

Patrón que funciona: **override local keyed por slug/id**, fusionado donde se lee.

| Qué | Dónde | Cómo se aplica |
|---|---|---|
| Portadas | `src/data/covers.js` → `portadaDe(project)` | La tarjeta, el detalle y el `og:image` del prerender usan esa función |
| Textos de experiencia | `bilingualContent.experience[id]` | `Experience.jsx` lee `[lang]` |
| Proyecto nuevo | `content.js` + merge por slug | `useProjects` y `prerender.mjs` añaden los que faltan en Firestore |

Regla: Firestore gana si el documento existe; el local solo rellena huecos. Nunca duplicar contenido
en los dos sitios, o el panel deja de mandar.

## Bilingüe de verdad

Cada cadena visible necesita `en` y `es`. El fallo típico está en la asimetría: la rama inglesa lee el
campo de Firestore —que suele venir vacío— y la española lee el override, así que la fila aparece en
un idioma y desaparece en el otro. Usar `bilingualContent...[lang]` en los dos casos y **comprobar la
página cambiando de idioma** antes de dar nada por hecho.

## Navegación a secciones de la home

- Nunca `<a href="#about">` fuera de la home: el navegador le añade el hash a la ruta actual
  (`/projects/x#about`) y no navega.
- Los enlaces son `<Link to="/#about">`; el desplazamiento lo hace un componente en `App` que escucha
  `pathname + hash` y reintenta la posición (las imágenes son `lazy` y la página sigue creciendo).
  Posición correcta medible: la sección a ~168 px del borde superior, justo bajo la barra fija.
- Lenis: un **listener delegado** en `document` y la instancia en `window.__lenis`. Enlazar los
  `a[href^="#"]` con `querySelectorAll` al montar deja fuera el menú móvil y hace `preventDefault`
  sobre destinos que no existen en esa ruta.

### Cambio de ruta: scroll y animación de aparición

Un SPA puede *parecer* roto sin estarlo: la página se pinta y no responde, o se queda en blanco hasta
recargar. Dos causas, las dos medidas:

- **El scroll no se reinicia.** Al pasar de una página larga desplazada a una corta, la ventana sigue
  mirando más allá del final del documento: papel en blanco, y recargar «lo arregla» porque el navegador
  vuelve a cero. Hace falta un efecto sobre `pathname` que suba arriba
  (`lenis.scrollTo(0, { immediate: true })` + `lenis.resize()`) y que repita `resize()` a los
  120/420/900 ms, porque las imágenes lazy siguen haciendo crecer el documento. El efecto no debe
  dispararse en el montaje inicial: recargar una página a media lectura tiene que quedarse ahí.
- **La animación de aparición deja elementos en opacidad 0.** Marcar un elemento como `.reveal-item` y
  no volver a observarlo lo deja invisible para siempre (medido: el segundo artículo de `/writing`
  seguía a 0 cuatro segundos después de navegar). El rescaneo tiene que re-observar todo lo que no
  tenga `is-visible` —no basta con saltarse lo ya marcado con `data-rv`— y una red de seguridad debe
  mostrar lo que ya está en pantalla o por encima, ~700 ms y 1,6 s después de cada rescaneo.

Comprobación: recorrer home → proyecto → writing → post → `#projects` midiendo en cada salto
`pathname`, `scrollY` y cuántos `.reveal-item` **en pantalla** tienen `opacity < 0.2`. Cero es el único
resultado aceptable, y hay que esperar 2-3 s tras el clic: la animación tarda 520 ms y la red actúa
después. Una captura de pantalla no delata una opacidad a 0.

## Esconder una sección sin romperla

Cuando Jorge pide quitar algo «pero solo esconder el botón», se oculta el enlace y **no** se borra la
página: las rutas siguen prerenderizadas para que un enlace ya compartido no dé 404, y volver atrás no
cuesta nada.

- Un interruptor por sección en `src/data/ui.js` (`export const MOSTRAR_ESCRITURA = false;`) y los
  enlaces envueltos en `{MOSTRAR_ESCRITURA && (...)}`. Son **tres sitios**: navbar de escritorio, menú
  móvil y pie. Olvidar el móvil deja el enlace vivo justo donde él lo prueba.
- Comprobar con `document.querySelectorAll('a[href="/writing"]').length` en la home: tiene que dar 0.
- Si además tiene que dejar de indexarse, se quita del prerender y del sitemap. Así quedó la escritura:
  `prerender.mjs` importa `MOSTRAR_ESCRITURA` y condiciona el bloque de `/writing` y sus
  entradas del sitemap — **8 rutas** en vez de 11—, más `Disallow: /writing` en `robots.txt` y
  `X-Robots-Tag: noindex, follow` para `/writing**` en `firebase.json`. Las rutas siguen en `App.jsx` a
  propósito: un enlace viejo abre la página igual (200), pero el HTML servido es el de la home y su
  `canonical` apunta a `/`, así que no se indexa como página propia.

## SEO: lo que un buscador ve del sitio (medido)

El prerender escribe el `<head>` pero **no el cuerpo**: React pinta el resto en cliente. Medido en la
home publicada: **29 palabras visibles**, **0 `h2`**, **0 enlaces internos** en el HTML, y `hreflang="es"`
apuntando a la **misma URL inglesa**. Google lo renderiza tarde y los buscadores de IA no lo renderizan:
para ellos el sitio es una página de 29 palabras.

Auditoría, en una pasada y sin herramientas externas:

```bash
S=https://jorge-android-dev.web.app
curl -sL $S -o /tmp/h.html
python3 - <<'EOF'
import re,html
t=open('/tmp/h.html',encoding='utf-8',errors='ignore').read()
txt=re.sub(r'<(script|style)[^>]*>.*?</\1>','',t,flags=re.S|re.I)
txt=re.sub(r'<[^>]+>',' ',txt)
print('palabras:', len(re.sub(r'\s+',' ',html.unescape(txt)).split()))
for tag in ('h1','h2'): print(tag, len(re.findall(f'<{tag}', t)))
print('enlaces internos:', sorted(set(re.findall(r'href="(/[^"#]*)"', t))))
print('hreflang:', re.findall(r'hreflang="([a-z-]+)"[^>]+href="([^"]+)"', t))
print('json-ld:', len(re.findall(r'application/ld\+json', t)))
EOF
curl -s $S/sitemap.xml | grep -o '<loc>[^<]*'
```

Reglas que salen de ahí, en orden de efecto:

- **El cuerpo se prerenderiza** (SSG o captura con Puppeteer en el build). Sin texto en el HTML no hay
  nada que posicionar, y el resto es decoración.
- **Una URL por intención**, no una home que lo dice todo: `/android-developer-miami` y
  `/es/desarrollador-android-miami`, cada una con su `title`, su `h1` y su entrada en el sitemap. El `h1`
  actual es su nombre, y nadie busca su nombre.
- **`hreflang` apunta a la URL de su idioma**, nunca las dos al mismo `href`; `x-default` a la inglesa.
  Si las versiones `es` existen pero no están en el sitemap, Google las ignora.
- **Enlaces internos a cada `/projects/*`** desde home y landings: hoy el HTML no tiene ni uno, así que
  el resto del sitio son páginas huérfanas.
- **`ProfessionalService` con `areaServed: Miami`** además del `Person` (que hoy está duplicado en dos
  bloques `ld+json`). Es lo que alimenta resultados locales y respuestas de IA.
- **Títulos distintos por ruta**: `/cv` y `/es/cv` devuelven hoy el título de la home, que para un
  buscador es contenido duplicado.
- Fuera del código, y decide más que el on-page: **perfil de Google** con área de servicio Miami,
  dominio propio (un `.dev` de 12 $/año) y enlaces entrantes reales (GitHub, LinkedIn, un artículo
  técnico y el meetup local). Sin backlinks no hay ranking por mucho meta que se arregle.
- **Antes de optimizar, elegir la consulta y comprobar si está indexado.** `site:<dominio>` en el
  buscador: si no devuelve nada, el problema no es el meta, es que no hay contenido ni enlaces que
  indexar. Y las consultas genéricas en inglés («android developer miami») están copadas por Indeed,
  LinkedIn, Built In y Upwork, que no se ganan con una landing; las ganables son la variante en
  español («desarrollador android miami»), «freelance android developer miami» y «app developer
  kendall», que tienen intención de contratar y pocos resultados decentes.

## Assets dibujados por script

- `npm run assets` regenera los SVG de anatomía (hero, 404, proceso, CV);
  `node scripts/anatomy/hero-flow.mjs` el diagrama de flujo.
- **Los recursos que necesita un script van en el repo**, nunca en `~/.hermes/cache/scratch/`: ese
  directorio se limpia y el build deja de funcionar sin avisar (la fuente Caveat ya costó una vez).
- Todo asset con texto se genera **en dos idiomas** (`hero-flow-en/es`, `process-{en,es}`) y el
  componente elige por `lang`; el `aria-label` también. Misma semilla del PRNG en las dos versiones
  para que el dibujo sea idéntico y solo cambien las letras.
- El texto en español es más largo: si un subtítulo con acento o descendente toca el borde de su caja,
  subirlo 1-2 px en lugar de agrandar la caja (mueve todo el diagrama).

## Imágenes de proyectos

- WebP en `public/projects/<slug>/`: portada 1600×1000 (16:10 de la tarjeta), 60-80 KB; capturas a
  591 px de ancho, 20-45 KB.
- La composición de la portada y la hoja de contactos para elegir capturas están en la skill
  `screenshot-retouching` (`scripts/portada.py`).

## Añadir un proyecto nuevo (caso de estudio)

Un proyecto nuevo se toca en **cinco sitios**; olvidar uno se nota después de desplegar:

1. `src/data/content.js` → array `projects`: `slug`, `title`, `tagline`, `description`, `coverURL`,
   `screenshots`, `tags`, `category`, `featured`, `order`, `githubURL`, `status`. Menor `order` va
   antes; el `sort` es estable, así que dos con el mismo `order` quedan en el orden del array.
2. `src/data/content.js` → `caseStudies`: el caso en **inglés** (`challenge`, `solution`,
   `architecture`, `techDecisions[{ title, detail }]`, `outcomes[]`).
3. `src/data/caseStudies.es.js` → el mismo objeto en español, misma estructura y mismo número de
   decisiones técnicas: si una se cae en un idioma, la página se lee a medias.
4. `src/data/bilingualContent.js` → `projects[slug].{ en, es }` con `tagline` y `description`, o el
   detalle aparece en un idioma y vacío en el otro.
5. `src/data/covers.js` → `PORTADAS_LOCALES[slug]` más las imágenes en `public/projects/<slug>/`.
6. `scripts/prerender.mjs` → el `<title>` de cada `/projects/<slug>` sale de una plantilla común
   («— project by …»). Si el proyecto no es una app Android, comprobar que la plantilla no lo etiquete
   como tal antes de dar el SEO por bueno.

El texto se escribe con lo que el proyecto **hace de verdad**: si el feed corre sobre un fixture, se
nombra; si una revisión encontró defectos, van en `outcomes`. Un caso que solo enumera tecnología no
se distingue de una landing comercial, y Jorge vende criterio, no sellos.

Captura de pantallas de apps que dibujan en canvas (Flutter web, juegos) y montaje de la portada:
`references/casos-de-estudio.md`.

## Chat del sitio (asistente con IA)

El widget flotante vive en `src/components/chat/ChatWidget.jsx` y el proxy en `worker/` (Cloudflare
Worker). La clave del modelo **nunca** va al navegador: si alguien propone llamar a DeepSeek/OpenAI
desde el cliente, la respuesta es no, porque la clave queda publicada en el bundle.

Su trabajo es **cualificar**, no presentar: detecta si escribe un cliente o un reclutador, pide el
alcance antes que los datos de contacto y termina con un lead. Un asistente que recita el perfil o
enumera el stack no capta nada — el sitio ya cuenta todo eso.

Detalles de arquitectura, límites por IP, captura de leads, **presupuesto de tokens** y despliegue:
`references/chat-worker.md`. Jorge pide que gaste lo mínimo: el guion se escribe con una regla por línea
y el historial se recorta conservando siempre el primer mensaje, porque recortar solo la cola le hace
volver a preguntar lo ya dicho.

## CV: el tercero, «Software Engineer»

Además de los dos de siempre hay un CV orientado a ingeniero de software, no a Android:
`~/Documents/cv/jorge-valdes-software-engineer.html` → `Jorge-Valdes-Software-Engineer.pdf`.
Titular «Software Engineer · Android, Flutter & React», resumen de producto de punta a punta y skills
separadas en `Cross-platform` (Flutter, Dart), `Web` (React 19, Vite, Tailwind), `Backend` y
`AI integration`. En experiencia entran Miavent, el portfolio con el asistente y ai-factory.

Regla: **solo entra lo que se pueda enseñar**. Antes de añadir una tecnología, comprobar que hay un
repositorio público que la respalde; si no, se pregunta a Jorge si la ha tocado de verdad. Un CV que
lista lo que no puede defender se cae en la primera entrevista técnica.

### PDF desde HTML sin herramienta de impresión

En esta máquina **no hay** `weasyprint`, `wkhtmltopdf`, `chromium` ni `pandoc` (comprobado con
`command -v`). El PDF se saca con el navegador del harness:

```python
goto_url("file:///home/jorge/Documents/cv/<fichero>.html"); wait_for_load()
res = cdp('Page.printToPDF', printBackground=True, preferCSSPageSize=True)
open(destino, "wb").write(base64.b64decode(res['data']))
```

Y se verifica con `pdfinfo` (`Pages: 1`) y `pdftotext -layout` (texto seleccionable y keywords
presentes). Si sale a dos páginas: bajar el cuerpo de 9,3 a 9,0 pt, `line-height` de 1,28 a 1,23,
márgenes de `h2` y fusionar un bullet. Se ajusta el CSS, no se recorta contenido, y el cambio se replica
en los otros CV: un dato que solo está en uno se convierte en contradicción.

## Verificar antes de decir «hecho»

- Las imágenes cargan de verdad: `naturalWidth > 0` **después** de hacer scroll (son `lazy`). Y los
  nombres del array `screenshots` existen en disco: una ruta mal escrita no rompe el build, solo deja
  la imagen en `naturalWidth: 0`, así que se listan todas con
  `[...document.images].map(i => i.src.split('/').pop() + ':' + i.naturalWidth)`.
- El prerender escribió la ruta: `dist/projects/<slug>/index.html` con `og:image` absoluta y la ruta
  en `dist/sitemap.xml`.
- Los dos idiomas, y que la URL del asset cambie con el idioma cuando toca. **El idioma es un estado
  en `localStorage` (`portfolio-lang`), no una ruta**: `/es/projects/<slug>` da 404. Para comprobar el
  español, `localStorage.setItem('portfolio-lang','es')` y recargar la misma URL; validar que los `h2`
  salen traducidos.
- El log del prerender: la línea «N proyecto(s) solo en content.js» dice cuántos no están en Firestore.

## Pitfalls

- **No inventar clases de color: comprobar el token en `tailwind.config.js`.** El tema define
  `background`, `surface`, `surface-elevated`, `rule`, `ink`, `ink-soft`, `primary` y `secondary`; no hay
  `paper` ni `card`. Una clase inexistente no rompe el build ni avisa: simplemente no pinta, y un panel
  con `bg-paper` se queda transparente y se lee el sitio por detrás. Cuando algo aparece «sin fondo» o
  «transparente», es esto antes que un problema de opacidad o de z-index: medir
  `getComputedStyle(el).backgroundColor` y exigir un `rgb(...)` sólido.

- **Dos proyectos no pueden compartir `id`.** `Projects.jsx` pinta la lista con `key={project.slug}`
  justamente por esto: con claves repetidas React reutiliza el nodo al cambiar de filtro, deja la fila
  anterior pegada y la duplica al volver a «Todos», y solo un refresco lo limpia. Al copiar un proyecto
  para crear otro, cambiar el `id` y comprobar el ciclo Todos → Personal → Profesional → Todos contando
  filas antes de dar el arreglo por hecho.

- **Commits con identidad falsa no cuentan en su perfil.** El repo ya tiene la correcta
  (`Jorge Adrian Valdes Camacho <jorgito.avc03@gmail.com>`); nunca sobreescribirla con
  `-c user.email=...`. GitHub atribuye por correo: 44 de 61 commits acabaron como `jorge@local`, no
  salieron en el gráfico de contribuciones y hubo que reescribir el historial y hacer force-push.
  Antes de empujar: `git log -3 --format='%ae'` tiene que devolver el Gmail. Si hay que arreglarlo,
  `git filter-branch --env-filter` preserva fechas y árbol, y luego avisar a Jorge de que en Windows
  haga `git fetch origin && git reset --hard origin/main` (un `git pull` no basta: los SHA cambian).

- `write_file` se niega a sobrescribir un fichero que no se ha leído con `read_file` en la tarea;
  abrirlo desde el terminal no cuenta como lectura. Leer primero o usar `patch`.
- **El «✓ built in» es de Vite, no del build.** `npm run build` es `vite build && node
  scripts/prerender.mjs`: si el prerender falla después, la línea verde ya se leyó y el `dist` se queda
  sin páginas por ruta. Exigir en el log `prerender: N proyectos desde Firestore` y `prerender: N rutas
  escritas` (5 proyectos; **8 rutas** con la escritura apagada, 11 si se vuelve a encender);
  «desde content.js» o una cuenta corta significa que faltan Ticket y JIT.
- El prerender cae a `content.js` **en silencio** por dos motivos que ya costaron un deploy: leer solo
  `.env.local` en vez de las mismas variables que Vite (usar `loadEnv` de `vite`), y un `import()` con
  ruta absoluta, que en Windows revienta con `ERR_UNSUPPORTED_ESM_URL_SCHEME` (hace falta
  `pathToFileURL(...).href`). Cualquier `import()` dinámico nuevo, igual.
- El sitio público puede estar varias versiones por detrás del repo. Comprobarlo antes de mandar el
  enlace a nadie: `curl <url>/projects/fitlog` y mirar el `<title>` — si devuelve el de la home, está
  sin desplegar. (No sondear con `/writing`: está aparcada y devuelve el título de la home aunque el
  build sea el bueno.)
- **Página pintada y clics muertos = bundle viejo en caché.** Si el `index.html` que tiene el navegador
  apunta a un `.js` que ya no existe, el rewrite responde `HTTP 200 text/html` y el navegador no
  arranca React: se ve el HTML prerenderizado, pero ningún `<Link>` hace nada y recargar lo arregla
  hasta el siguiente despliegue. Caché y cabeceras: `references/despliegue.md`.
- Al terminar un despliegue, decirle a Jorge que haga **un `Ctrl + Shift + R`**: su navegador conserva
  el HTML de antes aunque el servidor ya sirva el nuevo.
- La página `/cv` es solo la descarga; el CV de verdad es el PDF de `public/`. **El fichero depende del
  idioma**: `const PDF = { en, es }` en `CV.jsx`, elegido con `PDF[lang] || PDF.en`, y `cvFile` en
  `data/ui.js` apunta a uno distinto en cada bloque (`en` → `Jorge-Valdes-Android-Engineer.pdf`,
  `es` → `Jorge-Valdes-Desarrollador-Android.pdf`). Se tocan a la vez los dos `cvFile`, el mapa de
  `CV.jsx` y la copia que repite páginas y peso. No volver a meter el CV largo en HTML.
- **Los generadores del CV tienen que vivir en el repo.** Hoy están en `~/.hermes/cache/scratch/cv/`
  (`gen_cv.py`, `gen_cv_es.py`), que se poda por inactividad: el día que desaparezca no se puede
  regenerar ninguno de los dos PDF. Se mueven a `scripts/cv/` del repo, con `~/Documents/cv/` solo como
  salida. Misma regla que la fuente Caveat de los SVG: lo que hace falta para producir un entregable no
  vive en scratch.
- **El PDF servido y el adjunto son el mismo fichero.** Cuando sale una versión nueva se copia al
  repo, se comprueba que `/cv` la descarga en los dos idiomas y se actualizan los textos de la página
  (páginas, peso). Un PDF en la web y otro distinto en el correo se contradicen en la primera llamada.
- **Hay dos CV, no dos versiones.** `Jorge-Valdes-Android-Engineer.pdf` (inglés, el que sirve la web y
  el que se manda por defecto en EE. UU.) y `Jorge-Valdes-Desarrollador-Android.pdf` (español, para
  contactos hispanohablantes). Mismo contenido, mismo orden, una página cada uno; los generadores son
  `scratch/cv/gen_cv.py` y `gen_cv_es.py`. **Cambiar uno obliga a cambiar el otro**: un dato que solo
  está en inglés se convierte en una contradicción en cuanto el reclutador cubano pregunta.
  El español es más largo —tarda una línea más por bloque—: si el inglés cabe y el español se va a dos
  páginas, se ajusta el CSS del español, nunca se recorta contenido de uno solo.
