# Capturar pantallas de una app y montar la portada

Sirve para cualquier app que se pueda correr en el navegador, y en particular para las que dibujan
en **un solo canvas** (Flutter web, juegos): ahí no hay DOM que leer, así que ni `querySelector` ni
`innerText` sirven para saber qué hay en pantalla. Se trabaja con medidas de la imagen.

## 1. Levantar la app

```bash
export PATH="$PATH:$HOME/development/flutter/bin"
cd ~/StudioProjects/<app> && flutter build web --release
cd build/web && python3 -m http.server 8099 --bind 0.0.0.0
```

Esperar a que exista `build/web/index.html` antes de abrir el navegador; el build tarda minutos y el
primer intento de captura sale en blanco si se abre antes.

## 2. Tamaño de móvil y captura

```python
cdp('Emulation.setDeviceMetricsOverride', width=591, height=1280, deviceScaleFactor=2, mobile=True)
goto_url('http://localhost:8099/'); wait_for_load(); time.sleep(12)
```

Los 12 s no son superstición: el canvas arranca después de cargar el motor (canvaskit/flutter.js).
La captura sale a 1182×2560; se reduce a 591 de ancho al guardarla como WebP.

**`capture_screenshot()` devuelve siempre la misma ruta temporal y la sobrescribe.** Copiar el
fichero a un nombre propio con `shutil.copy` **inmediatamente** después de cada captura; si se hacen
tres capturas y se copian al final, quedan tres copias de la última.

## 3. Navegar dentro del canvas

- `window.scrollBy()` **no mueve nada**: el scroll lo gestiona el framework, no el documento.
- Los clics van por coordenadas (`click_at_xy`) y hay que **probar y comprobar**, porque no se puede
  preguntar al DOM qué hay en ese píxel. Bucle que funciona: hacer clic, capturar, comparar con la
  captura anterior con `ImageChops.difference(...).getbbox()`; si el bbox es `None`, el clic no hizo
  nada y se prueba otro punto (unas 5 posiciones, de arriba abajo, antes de rendirse).
- Para volver al inicio, `goto_url` a la raíz es más fiable que `history.back()`: si la pestaña se
  abrió en blanco, el back aterriza en `about:blank` y la siguiente captura es una página vacía.
- Confirmar qué pantalla se capturó **leyendo la imagen**, no suponiendo: OCR sobre la captura (un
  modelo de visión por API) y buscar un texto que solo exista en esa pantalla (el título del detalle,
  el botón de reservar). Nombres de fichero puestos a ojo se equivocan de pantalla.

## 4. Convertir y montar la portada

```python
im = Image.open(src).convert('RGB')
w = 591; h = int(im.size[1] * w / im.size[0])
im.resize((w, h), Image.LANCZOS).save(dst, 'WEBP', quality=86, method=6)
```

Portada 1600×1000 con `screenshot-retouching/scripts/portada.py`: `<dir> <salida.webp> <acento>
<izq> <centro> <der>`. El acento se **muestrea** de las capturas (color más saturado con valor alto)
en vez de inventarlo, o el halo no pega con la app:

```python
h,s,v = colorsys.rgb_to_hsv(r/255,g/255,b/255)   # elegir max(s*v) con s>0.45 y v>0.45
```

## 5. Verificar en el portfolio

- La ruta existe: `dist/projects/<slug>/index.html` y aparece en `dist/sitemap.xml`.
- Las imágenes cargan **después** de hacer scroll: `[...document.images].map(i => i.naturalWidth)`.
- **El nombre del fichero en `content.js` tiene que ser el del disco.** Un `03-filters.webp` que en
  realidad se guardó como `03-feed.webp` deja la portada perfecta (`naturalWidth` 1600) y las tres
  capturas a 0: el fallo se ve en la lista de anchos, no en la página.
