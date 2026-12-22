---
name: miavent
description: "Miavent: app Flutter de eventos gratis de Miami."
version: 1.0.0
author: Jorge Valdés
metadata:
  hermes:
    tags: [flutter, eventos, miami, ingesta]
    category: software-development
    requires_toolsets: [terminal, file]
---

# Miavent

App Flutter de descubrimiento de **eventos gratuitos** en Miami. Repo privado `saicojavc/miavent`
(la copia de trabajo está en `d:\Jorgito\Proyects\Miavent\miavent`, Windows). Hoy es portfolio y
utilidad propia; se monetiza solo si hay tráfico y suscriptores.

## When to Use

- Jorge pide avanzar, revisar o planificar Miavent, su ingesta de eventos o la suscripción.
- Hay que decidir una fuente de eventos o integrar una nueva.

## Estado y documentos (rama `docs/ingesta-eventos`)

Los documentos viven en esa rama y **no están fusionados** con el código. Antes de dar por hecho que
un agente los verá, comprueba en qué rama estás: el código real está en `feat/fase5-boletin`.

| fichero | para qué |
|---|---|
| `AGENTS.md` | reglas y alcance; lo leen el agente de Android Studio y Antigravity |
| `docs/arranque-mvp.md` | fases 0-5 con criterios de aceptación (~30 h) |
| `docs/fuentes-eventos.md` | catálogo de fuentes con estado de verificación |
| `docs/ingesta-eventos.md` | contrato de datos y arquitectura |
| `docs/pipeline-desarrollo.md` | intake → spec → gates → PR → merge |
| `specs/*.toml` | encargos para el factory (ingesta FIU, suscripción) |

## Estado del código (dos ramas, no una)

**`feat/fase5-boletin` es la rama de trabajo real** — la que Jorge llama "fase 5". Trae ~35 commits
sobre `main` y una arquitectura distinta: **la app llama directo a las APIs públicas y el backend
Python se borró** (`d71cef4`). Si te pide "la última rama" y no existe el nombre exacto, lista las
ramas por API antes de concluir que no ha hecho push:

```bash
curl -s -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/repos/saicojavc/miavent/branches?per_page=100"
```

- **App (rama fase5)**: 3.159 líneas Dart, `core/{domain,data,network}` + `features/*/presentation`,
  `PublicApiEventsDatasource` con paginación, reintentos y limpieza de HTML. `flutter analyze` limpio
  y 14/14 tests verdes.
- **`main`**: se queda atrás, con el backend Python (SQLite, `/events`, seed de 7 eventos mock y
  cero ingesta real). Auditar `main` y creer que ese es el trabajo de Jorge da un veredicto falso.
- **CORS verificado**: `events.miamibeachfl.gov` devuelve `access-control-allow-origin` reflejando el
  origen y `calendar.fiu.edu` devuelve `*`. Llamar a esas APIs desde Flutter Web **funciona**; no
  hace falta backend para leer. Sí hace falta para el boletín y la suscripción.
- **El backend borrado se llevó las fases 1, 3 y 5**: `ingest_fiu.py`, `newsletter.py` y sus tests
  existieron y se eliminaron. Se recuperan con `git show <sha>:backend/newsletter.py`.
- `material_ui` es el paquete OFICIAL de Flutter (publisher flutter.dev), no un typo de
  `flutter/material`.

### Cómo verificarlo (comandos que funcionan)

```bash
git clone --branch feat/fase5-boletin https://github.com/saicojavc/miavent.git
export PATH="$HOME/development/flutter/bin:$PATH" # Flutter está instalado pero fuera del PATH
flutter pub get && flutter analyze && flutter test
curl -s -o /dev/null -D - -H "Origin: https://miavent.web.app" \
  "https://events.miamibeachfl.gov/wp-json/tribe/events/v1/events?per_page=1" | grep -i access-control
```

En `main` además: `cd backend && python3 -m unittest discover -s tests -v`, y el servidor en un
puerto libre (`PORT=8099`) porque 8080 suele estar ocupado — y sin `seed()` previo devuelve `count: 0`.

## Fuentes verificadas (2026-11-25)

```
FIU         https://calendar.fiu.edu/api/2/events?days=120&pp=100   JSON, sin auth, campo free
Miami Beach https://events.miamibeachfl.gov/wp-json/tribe/events/v1/events?per_page=100
                                                                     JSON, sin auth, 1.141 eventos, 229 páginas
            ICS de respaldo: https://events.miamibeachfl.gov/events/?ical=1
MDPLS       https://mdpls.org/events (HTML) y /rss/events (JSON vacío sin parámetros)
```

Ticketmaster (5.000/día, 5 req/s) y SeatGeek sirven para eventos **de pago**. FindLocal tiene 91
metros con Miami, pero **100 llamadas/mes**. Descartadas: Eventbrite (búsqueda pública retirada en
dic-2019), Meetup (solo Pro), Luma (sin API), Facebook Events (cerrado en 2018).

## Decisiones tomadas

- Solo eventos `is_free`; si el precio no está, no se asume gratis.
- **Lectura sin backend**: la app consulta las APIs públicas directo (el CORS lo permite, comprobado).
  Firebase queda solo para lo que la app no puede hacer sola: suscripción y boletín. No propongas
  reconstruir un backend de lectura sin una razón medida (caché compartida, cuota, o geocodificar).
- Suscripción con **doble opt-in** vía Buttondown/MailerLite; la app solo llama a una función.
- Sin anuncios, sin cuentas, sin dashboard hasta que haya 1.000 suscriptores.

## Pitfalls medidos

- **La suscripción es un `Future.delayed(350ms)`**: `subscription_controller.dart` valida el correo,
  espera y marca éxito, sin HTTP ni almacenamiento, y **la UI no avisa de que es una simulación**. Es
  el fallo más grave a nivel de producto: el usuario cree que se ha suscrito. Mientras no haya
  servicio real, el botón debe decir "próximamente".
- **El filtro de gratis no descarta nada**: la propia salida de los tests lo delata
  (`rawEvents=250 / deduped=228 / after freeOnly=228`) porque `cost.isEmpty` se trata como gratis en
  `public_api_events_datasource.dart`. Nunca des por bueno un filtro sin mirar cuántas filas quita.
- **Coordenadas de relleno**: si falta `geo_lat/lng` se asigna el centro de Miami Beach
  (25.7907, -80.1300) a todos los eventos, así que el filtro por millas miente. Mejor `null` y
  "zona aproximada" en la tarjeta que una distancia inventada.
- **`canonicalSource: EventSource.manual` para todo**: se pierde la procedencia y con ella la
  deduplicación por jerarquía de fuentes. Cada API debe etiquetar lo suyo.
- **Tope de 5 páginas × 50 = 250 eventos y sin caché**: cada arranque repite hasta 5 peticiones a la
  API. Con 1.141 eventos disponibles, el catálogo real que ve el usuario es el primero por fecha.
- **`_getWithRetry` se traga las excepciones**: devuelve lista parcial sin log ni aviso. Un fallo de
  red se ve como "pocos eventos", no como error.
- **`geo` vacío**: solo 4 de 20 eventos de Miami Beach traen lat/lng, y FIU también viene sin
  coordenadas. Sin geocodificar no hay filtro por millas, que es el diferencial del producto.
- **`event_instances`**: un evento recurrente son varias fechas. El id es
  `<source>:<event_id>:<instance_id>`; guardar solo `first_date` pierde las ediciones semanales.
- **`cost` vacío no es gratis demostrado**: marcar `is_free` solo si `cost` es vacío/0 y el texto no
  menciona precio.
- **Deduplicación**: comparar día exacto antes de la ventana ±2 h, o dos ediciones del mismo
  mercado semanal se fusionan en una. El motor actual sigue con `maxTimeDifference = 2 h` y sin
  comprobación de día: el fallo está vivo, no solo documentado.
- **El id debe llevar la instancia** (`<source>:<event_id>:<instance_id>`). El backend usa
  `source:source_id`, así que los recurrentes se pisan entre sí.
- **`run_server()` no siembra la base**: crea tablas y arranca, así que `/events` devuelve `count: 0`
  y `/sources` `[]`. Antes de concluir que un filtro falla, comprueba que hay filas.
- **`is_free INTEGER NOT NULL DEFAULT 1`** en el esquema: si una ingesta olvida el campo, todo entra
  como gratis. El default debe ser 0 y el valor explícito.
- **`query_events` no filtra por fecha ni pagina**: devuelve eventos pasados y trae todas las filas
  para filtrar el radio en Python. `start_utc >= now()` + `LIMIT` antes de mirar el radio.
- **Un fixture con cero eventos gratis no prueba el filtro de gratis**: contar antes de usarlo
  (`len(events)`, `free == true`, con coordenadas).
- **Nunca** scraping de Eventbrite ni Luma: lo prohíben sus términos y su HTML cambia cada mes.
- Las claves de API van en el backend, nunca en la app.

## Reglas de convivencia con las fuentes

User-Agent identificable, máximo 1 req/s por dominio, caché de 6 h, guardar siempre `source`,
`source_id` y `source_url`, y publicar título + extracto corto + enlace (no la descripción entera).

## Verificar que una fuente sigue viva

HTTP 200 · cuerpo JSON válido · eventos futuros en la zona · un evento contrastado con su página ·
paginación con páginas distintas · condiciones de uso que lo permitan.
