# Auditoría web de un negocio pequeño en 15 minutos

Objetivo: encontrar los huecos **operativos** que se pueden vender, sin inventar gravedad. Se audita
antes de ofrecer, y el informe al dueño va sin siglas (las siglas van al anexo o al chat con Jorge).

## 1. Qué es y cómo está alojado

```bash
curl -sI -A "Mozilla/5.0" https://dominio.com | head -30      # server, x-powered-by, cdn
curl -sL https://dominio.com/ | grep -oiE "_next|astro|nuxt|webflow|wix|wp-content|react|vite" | sort -u
dig +short MX dominio.com                                       # Google Workspace / Outlook / ninguno
echo | openssl s_client -connect dominio.com:443 -servername dominio.com 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
curl -s https://dominio.com/robots.txt; curl -s -o /dev/null -w "%{http_code}\n" https://dominio.com/sitemap.xml
```

Pistas de stack: `x-railway-*` o `x-vercel-*` en cabeceras = hosting gestionado; `cf-ray` = Cloudflare
delante; `wp-content` = WordPress; `_astro` = Astro; `_next` = Next.js.

## 2. Rutas que no deberían existir

```bash
for p in .env .git/config package.json .DS_Store api admin wp-login.php backup.zip; do
  printf "%-18s " "$p"; curl -s -o /dev/null -w "%{http_code}\n" -A "Mozilla/5.0" "https://dominio.com/$p"
done
```

Muchos sitios responden **301 a la versión con barra** para todo: hay que seguir la redirección
(`-L`) antes de concluir. Un 404 real no es un problema; una ruta sensible con 200 sí.

## 3. Cabeceras de seguridad (lo más frecuente)

```bash
curl -sI https://dominio.com/ | grep -iE "strict-transport|content-security|x-frame|x-content-type|referrer-policy|permissions-policy"
```

Si no devuelve nada, faltan todas. Cómo se explican al dueño, sin siglas:

| Cabecera | Qué hace | Frase para el dueño |
|---|---|---|
| CSP | Dice qué scripts puede ejecutar la página | «Si alguien mete código en tu web, el navegador lo ejecuta» |
| HSTS | Obliga a usar HTTPS siempre | «El primer acceso por HTTP puede interceptarse» |
| X-Frame-Options | Impide meter la web en un marco ajeno | «Otra web puede hacer que pulses sin saber dónde» |
| X-Content-Type-Options | Evita que el navegador adivine el tipo de fichero | «El navegador puede ejecutar algo que no debería» |
| Referrer-Policy | Controla qué se comparte de la visita | «Se filtra a qué páginas entraste» |
| Permissions-Policy | Limita cámara, micrófono, ubicación | «La web puede pedir permisos que no necesita» |

## 4. Formularios: dónde acaban los datos

Es el hallazgo que vende. Buscar a dónde apunta el formulario:

```bash
curl -sL https://dominio.com/contacto | grep -oiE "<form[^>]*|action=\"[^\"]+\"|data-booking-url=\"[^\"]+\"|calendly|jotform|typeform|mailto:[^\"']+"
```

Patrones y qué significan:

- `script.google.com/macros/s/.../exec` → **Google Apps Script**: los envíos van a una hoja de cálculo de
  una cuenta personal. Sin autenticación, sin CRM, sin aviso si falla. Se comprueba con un `GET` (no
  enviar datos): suele responder «… is live».
- `mailto:` como respaldo → si el script falla, la persona tendría que enviar el correo a mano: no lo
  hace.
- Formulario de un tercero (Jotform, Typeform, Calendly) → hay bandeja, pero fuera de su web.

## 5. Analítica, consentimiento y correo

- Presencia de `googletagmanager` / `gtag(` / `fbq(` sin banner de cookies → exposición menor (CCPA,
  visitas desde Europa) y, sobre todo, nadie ha configurado conversiones.
- Correo publicado (`info@…`) vs `@gmail.com` en los datos estructurados: si el dominio tiene MX propio
  y el negocio escribe desde Gmail, es un hallazgo de credibilidad, no técnico.

## 6. Peso y rendimiento

```bash
for i in /images/logo.png /images/hero.jpg; do
  printf "%-30s " "$i"; curl -s -o /dev/null -w "%{size_download} bytes\n" "https://dominio.com$i"
done
```

Un logo de más de 50 KB en PNG y fotos JPG sin WebP/AVIF ni `width`/`height` explican dos métricas que
Google mide: **LCP** (cuánto tarda en verse el contenido principal) y **CLS** (cuánto salta la página al
cargar). La mayoría del tráfico de un negocio de barrio entra por móvil con datos.

## 7. Cómo se redacta el hallazgo

- Gravedad honesta: **media** para el formulario sin dueño real y para el bloque de cabeceras; **baja**
  para Gmail, sitemap, consentimiento e imágenes. Si no hay nada explotable, se dice explícitamente.
- Cada hallazgo con su consecuencia en dinero o en clientes, no en tecnología: «si el script falla, la
  familia que quería visitar se convierte en un correo que tiene que enviar ella».
- Cerrar con lo que **sí** está bien (TLS válido, 404 correctos, sin ficheros expuestos): da credibilidad
  a lo demás y evita que el dueño se ponga a la defensiva.

## 8. Errores que arruinan la auditoría

- Llamar «brecha» a la falta de cabeceras: no hay intrusión, hay dejadez. Si se exagera, el dueño
  pregunta a su informático y la conversación se acaba.
- Dar por hecho que no hay web mirando solo la ficha de Google (ver SKILL.md).
- Enviar datos de prueba al formulario del cliente: se comprueba con `GET`, nunca con un `POST` que
  ensucie su bandeja o su hoja.
- Presentar el informe con siglas: el dueño no sabe qué es CSP y no lo va a preguntar.
