# Desplegar y verificar (Hosting + prerender)

## Quién despliega

El deploy sale de la máquina Windows de Jorge (`D:\Jorgito\Portfolio`). En Linux no hay sesión de
Firebase, así que el agente no puede publicar: deja el cambio commiteado y empujado y da los dos
comandos (`git pull` y `npx firebase deploy --only hosting`). `dist/` está en `.gitignore`: en la otra
máquina hay que construir, nunca copiar el `dist` a mano.

`firebase.json` lleva `hosting.predeploy: ["npm run build"]`, de modo que desplegar construye y
**aborta** si el build falla. Sin ese gancho se publica el `dist` que hubiera —una compilación de
semanas atrás— y el log del deploy dice «Deploy complete!» igual de contento.

## Que el build sea verde de verdad

`npm run build` es `vite build && node scripts/prerender.mjs`. **El «✓ built in» pertenece a Vite**;
si el prerender revienta después, la cadena sale con error pero el mensaje verde ya está en pantalla.
Mirar las líneas del prerender, que tienen que decir:

```
prerender: N proyectos desde Firestore
prerender: N rutas escritas + sitemap
```

Esperado: **5 proyectos** (4 en Firestore + Mi mercado local) y **8 rutas** (home, `cv`, `privacy`,
`projects` ×5). Con la sección de escritura encendida son **11**: se suman `writing` y sus dos
artículos. Con «desde content.js» o una cuenta corta faltan Ticket y JIT: el prerender no encontró la
configuración de Firebase y cayó al respaldo.

## Trampas de Windows (allí se construye)

- `await import("D:\...")` aborta con `ERR_UNSUPPORTED_ESM_URL_SCHEME`: Node exige `file://`. Usar
  `await import(pathToFileURL(join(raiz, 'src/data/content.js')).href)`, con `pathToFileURL` de
  `node:url`.
- El prerender tiene que leer las **mismas variables que Vite**: `loadEnv('production', raiz, 'VITE_')`.
  Parsear solo `.env.local` a mano deja fuera `.env` y `.env.production`, y en la máquina que los usa
  el prerender cae a `content.js` mientras el navegador sí ve Firestore.
- En `cmd` el `#` no comenta: un comentario pegado detrás de un comando se pasa como argumento y acaba
  dentro del script de npm.

## Verificación en producción

La fuente de verdad es el dominio. Después de desplegar:

```bash
for u in /projects/ticket /projects/jit /projects/mi-mercado /cv; do
  printf "%-22s " "$u"; curl -s "https://jorge-android-dev.web.app$u" | grep -o "<title>[^<]*"
done
curl -s https://jorge-android-dev.web.app/sitemap.xml | grep -c "<loc>"      # 8 (11 con escritura)
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" \
  https://jorge-android-dev.web.app/Jorge-Valdes-Android-Engineer.pdf         # 43 KB
```

- **No usar `/writing` como sonda**: está aparcada a propósito y devuelve el título de la home aunque
  todo esté bien desplegado. Sondea una ruta de proyecto.

- Título de la home en una ruta hija = esa ruta no está prerenderizada: el rewrite `**` →
  `/index.html` la está tapando.
- Un PDF que devuelve ~6.4 KB es el `index.html`, no el PDF: el fichero no llegó a `dist`.
- Repetir con `?v=<aleatorio>` y `Cache-Control: no-cache` antes de culpar al build: descarta la CDN.

## Caché: el bundle viejo que deja los clics muertos

`index.html` se servía con `max-age=3600`, así que tras un despliegue el navegador seguía usando el
HTML de la hora anterior, que apunta a un bundle con otro hash. Ese fichero ya no existe, y como el
rewrite `**` → `/index.html` contesta a todo, el `.js` llega como **HTML con estado 200**. El navegador
intenta ejecutarlo, falla, y React nunca arranca: la página se ve —está prerenderizada— pero todos los
enlaces son decorativos. Recargar lo arregla hasta el siguiente despliegue, que es lo que hace que el
síntoma parezca intermitente.

Diagnóstico, sin tocar el build: pedir un asset con un hash antiguo y mirar el tipo.

```bash
curl -sI https://jorge-android-dev.web.app/assets/index-<hash-viejo>.js | grep -i content-type
# text/html = el fichero no existe y lo está tapando el rewrite
```

Arreglo, en `firebase.json` → `hosting.headers`, de general a específico (gana la última que casa):

```json
"headers": [
  { "source": "**", "headers": [{ "key": "Cache-Control", "value": "no-cache, max-age=0, must-revalidate" }] },
  { "source": "**/*.@(js|css)", "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }] },
  { "source": "**/*.@(woff2|svg|webp|png|jpg|jpeg|ico|gif)", "headers": [{ "key": "Cache-Control", "value": "public, max-age=604800" }] },
  { "source": "**/*.pdf", "headers": [{ "key": "Cache-Control", "value": "public, max-age=86400" }] }
]
```

El HTML nunca se cachea porque es el que nombra los assets; los que llevan hash en el nombre van un
año `immutable`; el PDF no lleva hash, así que un día y no un año. Después de desplegar esto, un
`Ctrl + Shift + R` una vez: el HTML viejo sigue en la caché del navegador de Jorge.

## Cuando el dueño pega el log

Leer la **última** línea antes de teorizar. Un diagnóstico previo equivocado (por ejemplo «el `dist`
de la otra máquina está viejo») se rectifica en cuanto el log enseña la causa real; se dice que se
rectificó, no se deja el informe con la hipótesis cómoda.
