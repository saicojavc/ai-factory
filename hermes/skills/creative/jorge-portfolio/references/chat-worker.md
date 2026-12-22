# Chat con IA en el portfolio (Worker + widget)

Arquitectura, límites y despliegue del asistente que **cualifica** al visitante —cliente o
reclutador— y recoge el lead.

## Reparto de responsabilidades

| Pieza | Dónde | Qué hace |
|---|---|---|
| Widget | `src/components/chat/ChatWidget.jsx` | Botón flotante, panel, historial en memoria, bilingüe con `useLang` |
| Proxy | `worker/index.js` | Guarda la clave, limita por IP, inyecta el conocimiento, extrae leads |
| Conocimiento | `worker/knowledge.js` | Perfil, proyectos y **reglas** del asistente, en texto plano |
| Almacén | KV `LEADS` | Un registro por lead + contadores de rate limit con TTL |

La división importa: el prompt del sistema vive en el Worker y no viaja en la petición, así que un
visitante no puede reescribir las reglas ni hacer que el asistente invente experiencia.

## Endpoints

- `POST /api/chat` — `{messages:[{role,content}], lang}` → `{reply, lead, usage}`. Corta a 6 mensajes
de 280 caracteres; `deepseek-chat`, 200 tokens, temperatura 0.3. `usage` viene del modelo y sirve para
medir el gasto: es lo que permite afirmar «bajó de 1.049 a 400» en vez de estimarlo.
- `POST /api/lead` — formulario directo, mismo almacén.
- `GET /api/leads` — exige cabecera `x-admin-token`; sin ella, 403.
- `DELETE /api/leads` — mismo token; borra todo (limpieza de pruebas). Sin esto, cada prueba deja
  basura que el resumen diario vuelve a mandar.
- `GET /health` — `{ok, model}` para comprobar el despliegue en un segundo.

El lead guardado lleva `type` (`client` | `recruiter`), `name`, `email`, `company`, `need`,
`platform`, `timeline`, `budget`, `lang`, `at` y `avisado`.

## Captura de leads sin tool-calling

El modelo no necesita herramientas: cuando ya tiene nombre, email y qué hace falta, emite al final de su
respuesta un bloque `[[LEAD]]{json}[[/LEAD]]`. El Worker lo extrae con una regex, valida el email, guarda
en KV y **borra el bloque** antes de devolver el texto. Regla para el prompt: no emitirlo hasta tener
nombre y email, no mencionarlo nunca al visitante.

Si el JSON viene mal formado o sin email, no se guarda y la conversación sigue igual: un lead perdido es
preferible a un error visible en la cara del visitante.

## Dos pistas: cliente o reclutador

El guion (`worker/knowledge.js`) no presenta a Jorge: pregunta primero «¿vienes a contratar para un
puesto o a encargar un proyecto?» y sigue una secuencia distinta según la respuesta.

- **Cliente**: qué construir → plataforma → estado (idea, prototipo, app existente) → plazo →
  presupuesto → nombre, email y empresa.
- **Reclutador**: puesto y empresa → presencial/remoto y ciudad → tecnologías y producto → rango
  salarial → fases del proceso → nombre, email y cargo.

Reglas que el prompt lleva escritas: dos frases como máximo, una sola pregunta por mensaje, los datos de
contacto al final y nunca una cifra de precio propia (se ofrecen dos rangos y elige el visitante).

### Endurecer el prompt: prohibiciones explícitas, no adjetivos

Con instrucciones en positivo («sé breve», «no des información sobre él») el modelo sigue recitando el
perfil y listando el stack. Lo que funcionó fue enumerar las conductas **prohibidas** con nombre propio
—abrir con «¡Hola!» o «Buena idea», enumerar tecnologías, pedir email antes del alcance— y añadir un par
de ejemplos por pista: una respuesta correcta y una incorrecta. Se verifica con la conversación más corta
posible («quiero una app para mi negocio») exigiendo que la primera respuesta sea una pregunta de
alcance, no una presentación.

## Presupuesto de tokens (Jorge lo pide explícito)

El coste se paga en **cada mensaje**, así que se recorta en cuatro sitios y se mide antes de afirmar
nada. Medido con `usage`: **1.049 tokens de entrada → 367-440** por mensaje.

| Palanca | Antes | Después | Por qué |
|---|---|---|---|
| Guion del sistema | ~1.400 tokens | ~370 | Una regla por línea, sin ejemplos largos ni párrafos |
| Historial | 12 × 900 | 6 × 280 **+ el primero siempre** | Recortar solo por la cola le hace preguntar otra vez lo ya dicho, y eso cuesta más que lo ahorrado |
| Salida | 500 | 200 | Dos frases no necesitan más |
| Sufijo por petición | `Idioma: es` al final del sistema | fuera | Un prefijo idéntico activa la caché de DeepSeek: 128-256 de los 367 llegan cacheados |

Dos trucos que valen más que recortar texto:

- **El idioma va en el guion, no en un sufijo por petición.** Cualquier cosa que cambie el prefijo del
  sistema rompe la caché y encarece todas las llamadas.
- **Si el visitante escribe un email, se añade al último mensaje de usuario una instrucción de ~15
  tokens para que emita el bloque LEAD en ese turno.** Confiar en que el modelo lo recuerde falla, y un
  lead perdido cuesta más que los 15 tokens. Es la única instrucción por turno que se permite.

## Límites que no se negocian

- Rate limit por IP en KV: 20/hora y 60/día, con `expirationTtl`. Sin esto, cualquiera con la URL vacía
  la cuenta del modelo en una tarde.
- `max_tokens` bajo (200) y `temperature` 0.3: respuestas cortas, coste céntimos.
- CORS por lista blanca de orígenes en `vars.ALLOWED_ORIGINS`; nunca `*` en producción.
- Ningún dato sensible en el historial que se manda al modelo: el widget manda solo la conversación.

## Desarrollo y despliegue

```bash
cd worker
cp .dev.vars.example .dev.vars        # DEEPSEEK_API_KEY y ADMIN_TOKEN (chmod 600)
npx wrangler dev --port 8787 --local  # sin cuenta ni login, Miniflare en local
```

El sitio apunta al proxy local desde `.env.development.local` (`VITE_CHAT_API=http://localhost:8787`).
Ese valor **no** puede quedarse en `.env.local`, porque `npm run build` también lo lee y el sitio
publicado acabaría llamando a `localhost`.

Producción:

```bash
npx wrangler login                        # lo hace Jorge: abre navegador
npx wrangler kv namespace create LEADS    # pegar el id en wrangler.toml
npx wrangler secret put DEEPSEEK_API_KEY
npx wrangler secret put ADMIN_TOKEN
npx wrangler deploy                       # imprime la URL workers.dev
```

La URL del Worker va en `VITE_CHAT_API` **del build de producción**; sin eso el widget cae al valor por
defecto del componente y falla en silencio con CORS.

### Primer despliegue: lo que sale mal

- **«You need to register a workers.dev subdomain»** y el deploy aborta. Hay que registrarlo una vez por
  cuenta. El prompt es interactivo y con `wrangler` en segundo plano nadie lo contesta: lanzarlo con
  `pty=True`, escribir `y`, el subdominio (el handle de GitHub funciona) y un Enter para confirmar. La
  URL queda `https://<worker>.<subdominio>.workers.dev` y conviene apuntarla antes de seguir.
- **TLS `handshake failure` (exit 35) durante el primer minuto.** El DNS ya resuelve pero el certificado
  del subdominio aún se está emitiendo, así que `curl` devuelve 000 y parece que el deploy falló. No
  tocar nada: reintentar cada 20 s hasta `200` en `/health`. Si a los 5 minutos sigue igual, entonces sí
  hay un problema real.
- **El `id` del KV namespace va a `wrangler.toml`** antes del deploy; si se queda en el placeholder, el
  Worker arranca sin almacén y los leads fallan en silencio al escribir.

## Aviso de leads: inmediato, y el resumen como red

Cada lead guardado dispara un mensaje de Telegram **en el momento**, desde el propio Worker
(`TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` como secretos). Dos detalles que cuestan un diagnóstico:

- **Avisar antes de escribir en KV**, no después: así el registro guarda `avisado` y se puede saber si
  el mensaje salió. Si se guarda primero, todos los leads parecen no avisados.
- **Un resumen solo diario se lee como «no funciona».** Jorge probó el chat, vio que el lead no llegaba
  a ninguna parte y creyó que se había perdido: estaba guardado y habría salido a las 9:00 del día
  siguiente. Lo instantáneo es lo que se espera; el diario es el respaldo.

`~/.hermes/scripts/leads_digest.py` sigue leyendo `/api/leads`, comparando con lo ya avisado
(`~/.hermes/state/portfolio-leads.json`) y mandando a Telegram solo lo nuevo. Es un cron `no_agent`
diario: el script habla por su cuenta, así que el job se crea con `deliver='local'` para no duplicar el
mensaje. El `ADMIN_TOKEN` vive en `~/.hermes/portfolio-chat-admin.env` (600), no en el repo.

**Cloudflare responde 403 al User-Agent por defecto de `urllib`** (`Python-urllib/3.x`) antes de que la
petición llegue al Worker: el `curl` equivalente funciona y el script falla, que despista. Cualquier
script que llame a un `*.workers.dev` tiene que mandar su propio `User-Agent`; con eso, 200.

## Comprobación de punta a punta (sin desplegar)

1. `curl -s localhost:8787/health` → `{"ok":true}`.
2. Pregunta normal: el texto cita datos reales del perfil y **no** aparece `[[LEAD]]`.
3. Conversación de contratación: nombre + email + necesidad → `lead: {saved: true}` y la respuesta sale
   limpia, sin el marcador.
4. `GET /api/leads` con el token: el registro está completo (nombre, email, empresa, necesidad, plazo).
5. En el navegador: abrir panel, lanzar una pregunta de arranque, comprobar que llega la respuesta; en
   móvil (390 px) el panel mide 359 px y no se sale.

## Aspecto del widget (lo que Jorge pidió)

- **Botón circular de 56 px**, no píldora con texto: burbuja de chat dentro, **punto verde de disponible**
  (`#22C55E`) en la esquina, y una X cuando el panel está abierto. `aria-label` y `title` con el texto que
  antes se veía.
- **Panel de `min(520px, 72vh)`**: con una altura fija se sale por arriba en móviles bajos.
- **El pie reserva hueco** (`pb-24` / `md:pb-28`): un botón `fixed` tapa los enlaces del footer si no.
  Comprobarlo midiendo rectángulos del botón y de los `footer a`, no a ojo.

### `bg-paper` no existe: la ventana sale transparente

El tema define `background`, `surface` y `surface-elevated`; **no hay token `paper`**. Una clase
inexistente no da error de build: el panel queda sin fondo, se lee el sitio por detrás y parece un
problema de opacidad. Usar `bg-surface-elevated` en la ventana, `bg-surface` en la burbuja del asistente
y `bg-ink`/`text-background` en la del visitante. Verificar con
`getComputedStyle(panel).backgroundColor` → un `rgb(...)` sólido, nunca `rgba(0,0,0,0)`.

## Trampas

- **`.wrangler/` no se versiona**: contiene el estado local de Miniflare con SQLite y los leads de
  prueba. Va al `.gitignore` desde el primer commit, o entra en el repo sin que nadie lo mire.
- Si el visitante pregunta algo fuera del conocimiento, la respuesta correcta es «no lo sé, se lo
  traslado a Jorge», nunca una invención con tono seguro.
