# Fuentes y APIs del buscador de empleo

Lo que devuelve cada endpoint, verificado contra la API real, y las reglas de puntuación y
mantenimiento del almacén. Se necesita solo al tocar `scripts/harvest.py` o `scripts/companies.py`.

## Recolector de ofertas

- **RemoteOK** `https://remoteok.com/api`: array JSON donde el **primer elemento es el aviso legal**
  (no tiene `position`). Descartar cualquier elemento sin `position` antes de leer campos. Devuelve
  ~100 ofertas recientes sin filtro del lado servidor: filtrar en local. Su ToS pide enlazar de vuelta
  a RemoteOK (follow, sin nofollow) y no usar el logo si se republica.
- **We Work Remotely** (`/categories/remote-programming-jobs.rss`): el `<title>` viene como
  `Empresa: Puesto`; hay que partir por el primer `:` o la empresa sale pegada al puesto.
- **Hacker News**: el hilo mensual lo publica la cuenta `whoishiring`. Se busca con
  `tags=story,author_whoishiring` —buscar el texto «who is hiring» devuelve hilos viejos— y los
  comentarios con `tags=comment,story_<objectID>`. Formato del comentario: `Empresa | Puesto |
  Ubicación | ...`, y a veces agrupa varios puestos («SRE, ML, backend, …, mobile»): puntúa bajo,
  pero se conserva.
- **Remotive** `https://remotive.com/api/remote-jobs?category=software-dev&limit=200`: `jobs[]` con
  `candidate_required_location` como campo de ubicación. El dominio `remotive.io` es legacy.
- **Arbeitnow** `https://www.arbeitnow.com/api/job-board-api`: `data[]`, mucho volumen europeo,
  `remote` booleano y `created_at` en epoch.
- **Jobicy**: `industry` solo acepta slugs predefinidos (`?get=industries`); una palabra libre devuelve
  `success:false`. No compensa.
- **Tablones Getro** (p. ej. `jobs.refreshmiami.com`): `/api/jobs` devuelve **HTML, no JSON**. Tratarlos
  como tablón manual; no scrapear.
- **Adzuna** `api.adzuna.com/v1/api/jobs/us/search/<pagina>`: exige `app_id`/`app_key`. Una cuenta
  recién creada queda en «pending activation» y la clave devuelve **`401 AUTH_FAIL`** en `/us` y en `/gb`,
  con parámetros en la URL o con autenticación básica, antes y después de confirmar el correo. El rechazo
  ocurre en la autenticación, así que **no consume las 25 llamadas de prueba**: reintentar no gasta cupo
  ni acerca la aprobación. Solo se desbloquea con método de pago (£8/mes, 5.000 llamadas). Comprobación
  rápida antes de integrarla: un `app_id` inventado devuelve el mismo 401 y un `app_id` sin `app_key`, 400.
  Sustitutos gratuitos: **Jooble** (clave por correo al registrarse) y **JSearch en RapidAPI** (200
  llamadas/mes, agrega Indeed, LinkedIn y Glassdoor).

## Puntuación (lo que separa señal de ruido)

- Puntuar sobre **título + etiquetas**, nunca sobre la descripción entera: «mobile» aparece en ofertas
  de ventas y en descripciones de backend.
- Exigir señal de móvil en el título o las etiquetas, y descartar títulos de backend/frontend/SRE/QA/
  analista aunque las etiquetas digan «mobile»: un backend con `mobile` en los tags no es un puesto de
  móvil.
- Descartar clases de ruido por nombre: content reviewer, rater, annotator, translator, data entry.
- Penalizar staff/principal/lead/director y «clearance»: o no es su nivel o no aplica.
- Ajustar el umbral mirando cuántas pasan: 0 de 440 significa filtro estrecho; 40, demasiado ancho.

## Empresas de la zona

- **Overpass**: el POST debe ser `application/x-www-form-urlencoded` con `data=<query>`; mandar JSON
  devuelve **HTTP 400**. El orden del bbox es `(sur,oeste,norte,este)`.
- **Cobertura de OSM en Miami**: `office=it` en Kendall devolvió 1 empresa y `office=employment_agency`
  en Miami, 0. OSM no sirve para el tejido empresarial local: es el modo sin clave, no la fuente
  principal.
- **Google Places (New) Text Search**: `POST places.googleapis.com/v1/places:searchText` con
  `X-Goog-Api-Key` y **`X-Goog-FieldMask`** (sin field mask devuelve todo y encarece); `pageSize` máximo
  20, paginar con `nextPageToken`; descartar `businessStatus == CLOSED_PERMANENTLY`.
- **Términos de búsqueda de Places, por sector**: la etiqueta genérica trae el sector equivocado.
  `employment agency` devuelve agencias de trabajo temporal (Adecco, Westaff, Labor Finders), no
  reclutadores técnicos. Para estos últimos: `IT staffing agency`, `technology recruiting firm`,
  `software recruitment agency`, `IT recruiter Miami`, `tech talent agency` — con esos salieron
  DevsData, Rise Technical, ARO Search, SherlockTalent. Ojo: `talent agency` también arrastra agencias
  de modelos; revisar el nombre antes de escribir. Para producto propio: `software company`,
  `app development`, `fintech`, y el barrio en la consulta (`in Kendall, FL`).
- **Coste**: SKU Text Search Pro, 5.000 peticiones gratis al mes y 32 $/1.000 después. Un barrio de 120
  negocios son 8-12 peticiones, así que el tramo gratis cubre de sobra.

## ¿Tienen vacantes? (ATS de las empresas)

`watch_careers.py` entra en la web de cada empresa, detecta el ATS y consulta su API pública. Consultar
el ATS es más fiable y más barato que leer la página de empleo, que casi siempre es JavaScript.

| ATS | Se detecta en | API de ofertas |
|---|---|---|
| Greenhouse | `boards.greenhouse.io/<token>` | `boards-api.greenhouse.io/v1/boards/<token>/jobs?content=false` |
| Lever | `jobs.lever.co/<token>` | `api.lever.co/v0/postings/<token>?mode=json` |
| Workable | `apply.workable.com/<token>` | `apply.workable.com/api/v1/widget/accounts/<token>?details=false` |
| Ashby | `jobs.ashbyhq.com/<token>` | `api.ashbyhq.com/posting-api/job-board/<token>` |
| Recruitee | `<token>.recruitee.com` | `<token>.recruitee.com/api/offers/` |
| Teamtailor | `<token>.teamtailor.com` | `<token>.teamtailor.com/jobs.json` |

Trampas del rastreador, que costaron dos ejecuciones muertas:

- **`socket.setdefaulttimeout(12)` antes de nada**: `robots.txt` se lee con `RobotFileParser.read()`,
  que no acepta timeout y cuelga el proceso entero si el host no responde.
- **Capturar `Exception`, no solo `URLError`**: `http.client.RemoteDisconnected` no hereda de
  `urllib.error.URLError`, y un solo host que cierra la conexión tumba toda la tanda.
- **`robots.txt` se consulta por host una vez y se cachea**; si prohíbe, la empresa se marca y se sigue.
- Con 6 hilos y 3 rutas por web, 45 empresas tardan menos de un minuto. Más hilos no mejora: los sitios
  pequeños empiezan a cerrar conexiones.

## Mantenimiento del almacén

- Deduplicar por hash de `fuente|url` en `data/seen.json`: la segunda ejecución del día debe devolver
  **0 nuevas**. Si devuelve algo, el hash no es estable y el pipeline se llena de repetidas.
- No pisar el resumen del día con una ejecución sin novedades: escribir `data/<fecha>.md` solo si hay
  ofertas nuevas, o se pierde el parte de la mañana al volver a lanzarlo.
- `data/applications.jsonl` es la fuente de verdad del pipeline y `track.py` reescribe el archivo entero:
  no editarlo a mano mientras haya procesos abiertos.
