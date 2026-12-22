---
name: empleo
description: Buscar empleo Android en Miami y remoto, con pipeline.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [empleo, busqueda, android, miami, pipeline]
    related_skills: [producto, web-editorial-redesign]
---

# Empleo · buscar trabajo Android (Miami + remoto)

## When to Use

Cargar cuando la petición sea sobre **encontrar trabajo**: buscar ofertas, preparar una candidatura,
seguir el estado de lo enviado, elegir plataformas o encontrar empresas de la zona a las que escribir.
No usarla para vender servicios ni para evaluar una idea de negocio (eso es `producto`).

Departamento de empleo. Jorge tiene permiso de trabajo aprobado (nov-2026) y busca puesto
Android/Kotlin en Miami o remoto en EE.UU. No necesita patrocinio de visa: eso es una **ventaja**
que hay que poner en la primera línea de cada candidatura, porque descarta al 60 % de la competencia
extranjera para el reclutador.

Trabajo de este departamento: **pocas candidaturas, bien hechas, y seguimiento**. Aplicar en masa
a 100 ofertas produce una tasa de respuesta peor que 15 aplicaciones con carta propia.

## Dónde se busca, por rendimiento real

> Para dirigirte al responsable directo de una vacante (LinkedIn + directorio de la institución, correo real y verificación del dominio): `references/contacto-responsable.md`. Para el radar diario con la categoría de oficina / IT support (filtros y exclusiones): `references/radar-oficina.md`.

| Plataforma | Para qué sirve | Coste |
|---|---|---|
| **LinkedIn** | Dónde está la conversación y los reclutadores. Filtro «Remote» + «United States», alertas diarias. Escribir al reclutador, no solo aplicar. | Gratis |
| **Indeed** | Volumen bruto: empresas medianas que no publican en LinkedIn. Filtro Miami + 50 mi. | Gratis |
| **Built In** | Empresas de producto con ficha de cultura y salario visible. Bueno para filtrar basura. | Gratis |
| **Dice** | Contratos y consultoría técnica. Mucho intermediario: útil para entrar rápido. | Gratis |
| **Wellfound** (ex-AngelList) | Startups; respuestas rápidas del fundador. Sueldos más bajos, más responsabilidad. | Gratis |
| **RemoteOnly / RemoteHunt / androidjobs.io** | Agregadores de móvil; enlazan a la web de la empresa. | Gratis |
| **Refresh Miami** (jobs.refreshmiami.com) | El tablón del ecosistema local. Pocas ofertas Android, pero las que hay son de Miami. | Gratis |
| **Employ Florida / CareerSource** | Tablón del estado; empresas que reciben incentivos por contratar local. | Gratis |
| **Hired / Gun.io / Lemon.io / Toptal** | Redes de contratación con entrevista previa. Lentas de entrar, buenas tarifas. | Gratis (Lemon/Toptal cobran comisión al cliente) |
| **STAFFING (Motion Recruitment, TEKsystems, Insight Global, Robert Half, Apollo Technical, TekRecruiter)** | Contratos de 6-12 meses en banca, salud y logística de Miami. Pagan menos por hora pero entras en semanas. Un correo con el CV a cada uno. | Gratis |

Lo que **no** se hace: raspar LinkedIn o Indeed. Sus términos lo prohíben y el resultado es una cuenta
bloqueada justo cuando más falta hace. El repo `ai-job-search` trae un CLI comunitario
(`linkedin-search`) que consulta las páginas públicas: es opt-in y va contra esos mismos términos, así
que si se usa, una pasada al día y nunca en volumen (ver `references/ai-job-search-repo.md`).

## El pipeline del repo `ai-job-search`

Para barrer LinkedIn por título y ciudad, rankear contra el perfil y sacar CV y carta con su rúbrica,
lo más rápido es el repo `ai-job-search` — Claude Code o, si no tiene sesión, Hermes haciendo de agente
con sus ficheros `.claude/`. Montaje, los cuatro ficheros de perfil que hay que rellenar y la trampa del
buscador por palabra clave (el ruido del 50-70 %) en `references/ai-job-search-repo.md`.

**Un día con «0 nuevas» en el radar diario no es un día sin ofertas.** El cron solo mira 2 días de
antigüedad; para ver el mes entero, `python3 ~/ai-job-search/sweep.py 30` (9 consultas × 2 zonas,
`--jobage 30`, `--format json` del CLI, filtro de título móvil, fuera senior/lead y ruido de otros
oficios). Tarda ~30 s y saca lo publicado entre 2 y 30 días con fecha, empresa, zona y enlace —así se
encuentra la oferta que el radar diario ya no ve—. El JSON del CLI trae `id`, `title`, `company`,
`location`, `url`, `date`; el detalle de una vacante es `cli.ts detail <id>`.

Cuando Jorge dice «ya apliqué» sin haberlo registrado, se anota en ese momento con `track.py add`
(`--estado enviada`) y se le pregunta por las demás candidaturas abiertas de la sesión.

## Herramientas (en `~/.hermes/job-search/`)

```bash
cd ~/.hermes/job-search

# ofertas nuevas del día (RemoteOK, WWR, Remotive, Arbeitnow, HN Who is hiring)
python3 scripts/harvest.py --limit 15            # resumen en data/<fecha>.md
python3 scripts/harvest.py --min-score 5         # solo las que encajan de verdad

# empresas de la zona (Google Places; OSM solo como modo sin clave)
python3 scripts/companies.py --vertical tech --city "Kendall, FL" --limit 80
python3 scripts/companies.py --vertical agency --city "Miami, FL" --google
# los términos de «agency» importan: «employment agency» devuelve temporales genéricos
# (Adecco, Westaff, Labor Finders); para reclutadores de tecnología usar «IT staffing agency»,
# «technology recruiting firm», «software recruitment agency».

# ¿tienen vacantes? entra en la web de cada empresa y consulta su ATS
python3 scripts/watch_careers.py --todo          # data/careers.jsonl

# ficha de cada empresa: qué hace, qué producto tiene y si encaja
python3 scripts/profile_companies.py             # data/perfiles.csv + data/perfiles.md

# pipeline
python3 scripts/track.py add --empresa ... --puesto ... --url ... --fuente ...
python3 scripts/track.py list --estado enviada
python3 scripts/track.py update 3 --estado entrevista --notas "técnica el martes"
python3 scripts/track.py resumen                  # incluye las mudas de +21 días

# cola del día: ofertas con la nota ya escrita y el enlace para aplicar
python3 scripts/cola.py --tope 20                 # data/cola-<fecha>.md
python3 scripts/cola.py --nota --empresa X --puesto Y --texto "fintech app"

# correo en frío a empresas que no publican vacantes (el canal de Miami)
python3 scripts/emails.py                          # saca el correo de su propia web → data/emails.csv
python3 scripts/outreach.py --tope 40 --incluir-reclutadores
python3 scripts/outreach.py --enviado SDSol        # marca enviada y pone seguimiento a 11 días
```

`--estado` acepta solo `guardada, enviada, respuesta, entrevista, prueba, oferta, cerrada, rechazada`;
un sinónimo como `respondida` aborta el comando y la candidatura se queda sin actualizar. Si el
`update` falla, `list` para ver el estado real antes de reintentar, no adivinar el nombre.

**El registro va el día que se envía, y el parte de Jorge manda sobre el fichero.** Cuando dice «ya están
se ejecuta `track.py add` para cada una en ese momento —fecha, canal y notas— antes de cualquier otra cosa.
Las que se registran son **las que se trabajaron en la sesión**: se reconstruyen del hilo y se presentan
para que corrija, en vez de preguntar «¿a cuáles?» —acaba de decirlo y la pregunta suena a que no se estaba
escuchando, que es el mismo reproche que «si lo hemos visto juntos»—.
cualquier otra cosa. Al revés no: la ausencia de línea en `applications.jsonl` **no prueba** que no se
envió, prueba que no se apuntó. Presentar un marcador («una candidatura en diez días») leyendo solo el
fichero es un error que desmoraliza con datos falsos, y encima dispara un plan que ya no toca; si hay
duda, se pregunta antes de contar.

`outreach.py` deja cada carta con un enlace `mailto:` que abre el cliente de correo con
asunto y cuerpo ya escritos: la carta cuesta 20 segundos, no 10 minutos. El gancho cambia por
tipo de negocio —a una agencia se le habla de picos de trabajo, a una empresa de producto de
que el móvil se deja para el final, a un reclutador del CV— y **nunca** se le atribuye un
sector a una agencia: sirve a muchos y se nota que es plantilla.

Medido: de 110 empresas con web, **73 publican correo** (66 %). El resto solo teléfono o
formulario. Ojo con los correos trampa que publican algunas webs (`sample@test.com`,
`jane@company.com`, artefactos `u003e@`): el filtro de `emails.py` los tira, y si no, la carta
sale a un buzón que no existe.

Los scripts se ejecutan desde `scripts/`, así que **ninguno puede llamarse igual que un módulo de la
biblioteca estándar**: `queue.py` rompía `ThreadPoolExecutor` porque `concurrent.futures` importaba el
fichero local en vez del módulo `queue`. De ahí `cola.py`.

Claves necesarias en `~/.hermes/.env`:

- `GOOGLE_MAPS_API_KEY` — Places API (New), Text Search. 5.000 peticiones gratis/mes. Verificada:
  una búsqueda de «software company in Kendall, FL» devuelve 60+ empresas de software con teléfono y web.
- **Adzuna: no usar hasta que haya método de pago.** Con la cuenta en «pending activation» la clave
  responde `401 AUTH_FAIL` en US y UK, con y sin cabecera, y el correo confirmado no lo arregla. Las 25
  llamadas de prueba no se consumen porque el rechazo ocurre en la autenticación, así que reintentar no
  acerca la aprobación ni gasta cupo: es tiempo perdido. Sustitutos gratuitos: **Jooble** (clave al
  registrarse) o **JSearch en RapidAPI** (200 llamadas/mes, agrega Indeed y LinkedIn).

Sin claves el sistema funciona igual, pero solo con lo remoto.

Detalle de cada endpoint, reglas de puntuación y mantenimiento del almacén:
`references/fuentes-api.md`. Leerlo antes de tocar `harvest.py` o `companies.py` — las trampas de cada
API (el aviso legal de RemoteOK, el formato del RSS de WWR, el POST de Overpass) están todas ahí.

## El canal depende del tamaño de la empresa

No todas las empresas se abordan igual, y esto decide dónde se invierte el tiempo:

- **Empresa de producto grande** (banca, salud, retail, aseguradora): portal de empleo y ATS. Aplicar
  por la web y buscar el reclutador en LinkedIn el mismo día.
- **Startup con ATS** (Greenhouse, Lever, Workable, Ashby, Recruitee, Teamtailor): la vacante existe y
  está en su API pública; `watch_careers.py` la encuentra sin raspar el portal.
- **Agencia local de apps / consultora pequeña de Miami**: **no publica vacantes**. Medido: de 45
  empresas de la zona, 3 tenían página de empleo y ninguna oferta de Android. El canal es el correo con
  el portfolio y el teléfono que ya está en `companies.csv`, no el tablón. No perder horas buscando su
  «careers».
- **MSP o empresa de soporte informático pequeño**: **el teléfono va antes que el correo**. Viven de
  atender llamadas, así que contestan; se pide por su nombre al jefe de desarrollo o al de la persona
  que salga en su web, y la primera frase es una pregunta sobre su producto, no una candidatura. El
  **WhatsApp que anuncian es el embudo de ventas** (todos los botones de «pide presupuesto» apuntan
  ahí): sirve para preguntar a quién dirigirse, no para mandar un CV. Y `procurement@` es para
  proveedores y licitaciones federales — escribir ahí con una candidatura dice que no se leyó la web.
  En LinkedIn, **primero un desarrollador del equipo, después el jefe**: el par contesta más y no tiene
  el filtro del cargo.
- **Staffing / reclutador técnico**: un correo con el CV y la línea de «sin patrocinio». Son los que
  colocan contratos en semanas.

## Investigar una empresa antes de escribirle

Antes de descartar una empresa porque «no es mi stack», mirar sus **apps en las tiendas**: una agencia o un MSP de Miami con equipo de desarrollo publica apps bajo su **propia cuenta de desarrollador**, y su web no lo dice. `itunes.apple.com/search?term=<nombre>&entity=software&country=us` **busca, no filtra**: devuelve apps de terceros que coinciden solo por texto. Quedarse únicamente con las que tengan `sellerName` = nombre de la empresa — una consultora salió con siete apps en la primera pasada y solo cuatro eran suyas; las otras tres eran de vendedores sin relación. En Play, el campo desarrollador de la ficha es la prueba, y `details?id=<bundle>` responde 404 si la app no está publicada. **Y mira el namespace del paquete**: si la app la publica la empresa pero el `id` no es suyo (una app de un MSP como `com.appicator.itp_voice`), el móvil lo construyó un tercero — y ese es el gancho más fuerte que existe para escribirles: llevar la app dentro de casa en vez de depender de un externo para cada cambio. El paquete se ve en la ficha de Play y en cualquier APK; no hace falta decir cómo se obtuvo. Ese mismo bloque —«About the developer»— publica **correo, teléfono y dirección del responsable de desarrollo**: en una casa pequeña es el buzón de una persona con nombre y apellidos, y es el mejor canal que existe para escribirle. Comprobarlo en todas sus apps: si el dato se repite, es el que mantienen. Ese bloque da dos buzones de función —`dev@` y `apps@`— que están vivos y los lee el equipo técnico: son mejores destinatarios que el correo comercial. Los que publican los directorios (Facebook, BBB, ZoomInfo) se mueren sin avisar: medido, un `info@` sacado del listado de Facebook rebotó con 550 mientras `dev@` y `apps@` entregaron. El `nombre@dominio` del patrón es siempre una deducción —las páginas de «email format» de LeadIQ y
AeroLeads dan la forma (`First@dominio.com` es la más común en empresas pequeñas), no el buzón—: se pone en
copia, nunca en el destinatario principal, para que un rebote no arrastre el mensaje. Y si un destinatario de varios rebota, el resto ya
lo recibió: no se reenvía.

**La deducción se confirma en el cliente de correo, no en un verificador.** Al escribir la dirección en
el campo «Para» de Gmail, si aparece el chip de contacto con foto de perfil, el buzón existe: la libreta
pública solo devuelve contactos de cuentas reales. Con esa señal, la dirección deducida pasa a «Para» sin
miedo; sin ella, se queda en copia y el destinatario principal es el buzón publicado (`info@`, `sales@`).
Los verificadores de SMTP por socket no sirven aquí: el puerto 25 sale bloqueado desde esta red y el
resultado sería una ausencia de dato disfrazada de dato. Fechas de actualización: sirven más que el número de apps — una app tocada este mes prueba que hay alguien escribiendo ese código ahora. Medido: una consultora que por su web parecía solo de soporte IT tenía tres apps Android vivas, dos de ellas softphones de su línea de VoIP, y las actualizaba ese mismo mes.
Eso cambia la carta entera: se le escribe a un problema concreto de su producto, no a «busco trabajo».

Y antes de mandar a nadie al portfolio, comprobar que el sitio **publicado** sirve el build actual:
`git push` no despliega. Prueba rápida: pedir el `<title>` de varias rutas; si todas devuelven el mismo
título de la home, el prerender no está desplegado y en `/cv` o `/writing` el visitante ve la home.

**La web que no carga también es un dato.** Antes de descartar una empresa porque su dominio no responde, mirar el certificado (`openssl s_client ... | openssl x509 -noout -subject`) y el histórico de Wayback: un certificado de otro servicio o un apex mal apuntado significan que su web está rota para todo el mundo, no que falte cobertura desde aquí — y una web rota es el gancho más honesto que existe para escribir al fundador sin pedirle un puesto. Cómo se comprueba el portal de empleo por DNS negativo y cómo se lee la vigencia del equipo técnico (fechas de fin en LinkedIn, homónimos de marca): `references/investigacion-empresa.md`.

**Antes de perfilar a nadie, comprobar de quién es hoy el dominio.** `curl -sSL -o /dev/null -w "%{url_effective}\n" https://<dominio>` da la web final: si aterriza en el dominio de otro —un grupo industrial, un competidor— la empresa **fue adquirida** y el dossier cambia entero. El empleo se decide entonces en el ATS del grupo, el hub de EE. UU. suele estar en otra ciudad que la oficina histórica, el stack que se lee es el del grupo y el fundador que sale en la prensa ya no está. Se busca la fecha de la operación y se dice en la primera línea del dossier, porque es lo que decide si hay algo que hacer.

**Y el cuarto estado del dominio es el cementerio.** Si el apex sirve contenido de un negocio ajeno —apuestas, casino, spam SEO en otro idioma—, el segundo dominio de la marca está aparcado en el registrador («has been recently registered with namecheap.com») y su blog devuelve **402 Payment Required**, no hay adquisición ni web rota: la empresa cerró y perdió el dominio. Ahí no se escribe dossier ni carta; se anota descartada con la fecha del último rastreo que sí era suyo y, si acaso, se guarda el LinkedIn del fundador como único canal vivo. Confundir esto con «web rota, buen gancho para escribir» cuesta un correo a un dominio que ahora controla un tercero.

**La respuesta a «dame información de esta empresa» tiene forma fija**, y se entrega entera o no se entrega: a qué se dedican, producto, **stack verificado**, página de empleo (o su ausencia), si contratan ahora y **dónde**, última contratación conocida con fecha y **a quién escribirle** con nombre y buzón. El veredicto va al final, en dos líneas, con lo que eso significa para él. Nada de historia de la compañía ni de misión: solo lo que decide una candidatura.

Si la empresa contrata con el Gobierno, su **capability statement** —un PDF de una página enlazado desde
la web, con UEI, NAICS y SAM activo— publica el **contacto de procurement con nombre, correo y teléfono**.
Es el buzón de alguien con poder de compra y casi nunca aparece en el resto de la web.

**El dueño no siempre está en Sunbiz.** En una LLC, `Authorized Person` puede ser una sociedad holding domiciliada en otro estado y el agente registrado una gestoría: el registro da razón social, número de documento y EIN, no un nombre al que escribir. El nombre sale de la web (quién firma los artículos técnicos), de los directorios del sector (MSPPartners, Clutch), del BBB o del bloque «About the developer» de sus apps. Cuando dos fuentes se contradicen —un directorio lo pone de director general y otro de soporte— se cita el cargo más alto solo si la web lo respalda, y se avisa del margen: un cargo inventado en el asunto quema el correo. Y antes de dar por
bueno un correo, mirar el **MX** del dominio: si va con Google Workspace el dominio recibe correo, pero
eso no prueba que el buzón exista; solo se escribe a direcciones que ellos publican.

Procedimiento completo —fuentes en orden de rentabilidad, reseñas de Google, LinkedIn sin cuenta,
actividad de contratación, formato del dossier y reglas del veredicto—: `references/investigacion-empresa.md`.
Si lo que hay que identificar es un número de teléfono que llamó, no una empresa, el método está en la
misma referencia, sección «Si lo que hay que identificar es un número».

Si la empresa **puja contratos públicos**, sus respuestas a RFP viven en portales de compras y llevan
nombre, cargo, correo, teléfono directo y hasta el FEIN de cada persona del equipo: es la tabla de
contactos que su web no publica. Cómo encontrarlas y qué caduca: la misma referencia.

### Comprobar que la vacante existe de verdad (y no es de otro sitio)

Una empresa remota puede publicar **el mismo puesto clonado en cientos de ciudades**: medido, un solo rol
aparecía 492 veces —Miami, Aarhus, Albuquerque, Atenas— idéntico y todo «Remote», porque la empresa no
tiene oficina. Presentar eso como «vacante en Miami» es un error que se deshace en la primera llamada.

- **Contar duplicados en el ATS** antes de anunciar una vacante local: si el título se repite por
  ciudades y todas dicen «Remote», es una oferta única y global.
- **Verificar contra el ATS público, no contra la página de empleo**: la web se pinta con JavaScript y
  devuelve vacío al hacer  `curl`. Cuatro endpoints que sirven para esto sin clave ni sesión:
  `boards-api.greenhouse.io/v1/boards/<token>/jobs` (y `/jobs/<id>` para el texto completo, que trae
  requisitos y banda salarial), `api.ashbyhq.com/posting-api/job-board/<token>`,
  `api.lever.co/v0/postings/<token>` (y `.../<token>/<id>` para el detalle), y
  `<empresa>.bamboohr.com/careers/list`, que devuelve `jobOpeningName` + `location` de cada vacante.
  En Workable, `apply.workable.com/api/v1/widget/accounts/<slug>?details=true` es el que responde
  (la v3 da 404 y las fichas no traen JSON-LD). Filtrar por
  `location` en Python, no a ojo. **Workable** también responde sin clave:
  `POST apply.workable.com/api/v3/accounts/<slug>/jobs` con cuerpo
  `{"query":"","location":[],"department":[],"worktype":[],"remote":[]}`, y devuelve título, ciudad,
  país y modalidad de cada vacante. La geografía de esas vacantes delata el modelo de la casa: medido en
  una agencia con sede en Miami, sus diez plazas estaban en Uzbekistán, Argentina y México y las tres de
  EE. UU. eran comerciales —ingeniería offshore, ningún puesto local y ningún Kotlin—.
- **El ATS se encuentra en el HTML de la página de empleo, no adivinando subdominios.** `jobs.`, `careers.`
  y `apply.` casi nunca existen; lo que sí aparece es el enlace al proveedor:
  `curl -sSL <web>/company/careers | grep -oE 'href="[^"]*career[^"]*"'` devuelve el host real (medido:
  `careers-<empresa>.icims.com`). Ese host redirige al sitio corporativo cuando se le pide el buscador sin
  sesión —los `?searchKeyword=` devuelven la portada de marketing—, así que las vacantes se localizan por
  indexación: `site:careers-<empresa>.icims.com "Software Engineer"` y `site:... Miami`, cuyas fichas sí
  responden y traen el campo `Location`. Si ahí no hay ingeniería, eso ya es la respuesta: el portal
  americano contrata ventas y el desarrollo está en otra sede.
- **«Contrata en Miami» no significa «hay ingeniería en Miami».** Contar vacantes por ciudad engaña:
  medido, una empresa con 115 puestos abiertos tenía **uno** en Miami y era comercial, con toda la
  ingeniería en otra ciudad. Antes de meterla en la lista de objetivos locales, leer el título y el
  equipo de cada vacante de esa ciudad; si son ventas, marketing o soporte, no es un empleador de
  desarrollo por muy grande que sea su oficina.
- **Una empresa con muchas vacantes abiertas puede no ser móvil en absoluto**: en la misma ciudad, 16
  puestos abiertos eran de Java, Rust e infraestructura. Las vacantes se cuentan por **stack**, no por
  total.
- **El buscador del portal corporativo es difuso y hay que leer la fecha.** Medido en una naviera con
  miles de empleados en Miami: «android» devolvía **un** puesto —y era de producto, no de ingeniería—,
  «kotlin» cero, y «mobile» ocho resultados de relleno (un marinero en una isla). Se consulta el mismo
  rol con tres términos, se abre cada ficha y se mira la fecha; si no hay nada del stack, se activa la
  alerta de empleo del portal y se pasa a la siguiente empresa en lugar de seguir afinando palabras.
- **La fecha de publicación decide si se escribe a medida.** Una ficha de este mes se trabaja; una con un
  año encima está repostada sin actualizar o ya se cubrió, y preparar hoja y correo para ella es tiempo
  perdido. Medido en el mismo sondeo: una vacante Android con catorce meses y otra con seis días — solo la
  segunda se trabajó, y la vieja se anotó como «comprobar antes de invertir».
- **El enlace del agregador caduca; el del empleador no.** Los listados de emploive, career.io, tealhq,
  Glassdoor y Monster responden **410 o 404 en semanas** y dejan una lista de callejones al usuario que la
  recibe. Antes de entregar se comprueba con `curl -sSL -o /dev/null -w '%{http_code}' <url>` y solo pasan
  las vivas: la vacante del ATS propio y las **URLs de búsqueda de Indeed** por código postal, que son
  estables aunque el puesto concreto cambie. Y la dirección del puesto sale de Places contra el nombre del
  empleador, no del listado del agregador.
- **Se verifica con la API del ATS, no con el código de estado.** Un 200 no prueba que el puesto siga
  vivo: People First (empleo del Estado de Florida) devuelve 200 en vacantes cerradas y el cuerpo dice
  «This position is no longer being advertised»; Workday devuelve 200 con «The page you are looking for
  doesn't exist» cuando la URL que indexó el buscador es vieja. Recetas sin clave que sí responden:
  `boards-api.greenhouse.io/v1/boards/<token>/jobs/<id>` (título, `location`, `updated_at` y requisitos
  en `content`) y `apply.workable.com/api/v1/widget/accounts/<slug>?details=true` (todas las vivas con
  `shortcode`, ciudad y `published_on`; la v3 responde 404 y las fichas de Workable no traen JSON-LD).
  Para Workday se abre el buscador del tenant y se toman los enlaces de la página: las URLs de Workday
  que devuelve la búsqueda web están muertas con frecuencia. Se lee el **cuerpo**, no el título.
- **Un enlace que no se ha abierto es un enlace que se rompe en la cara del usuario.** Si en la entrega
  aparece una ficha de agregador sin pasar por `curl` o por la API, el fallo es del informe, y dos rondas
  de «no me lleva a ningún sitio» cuestan más que comprobar diez URLs. Cuando el portal del empleador
  bloquea la consulta automática (Cloudflare 403 en HCA), se entrega su **URL de búsqueda** con término y
  ciudad avisando de que se abre desde el navegador del usuario —nunca una ficha concreta sin verificar—,
  y se separa lo comprobado hoy de lo que el índice sigue listando.
- **Los contratos federales con acceso a datos de inmigración exigen ciudadanía estadounidense.**
  Los archiveros y data entry de contratistas de USCIS (Sciolex, Crossroads y similares) pagan bien para
  el nivel —19 $/h, jornada completa, cero atención al público— y encajan en el filtro de «oficina sin
  cara al cliente», pero con permiso de trabajo no se puede optar: el requisito es ser ciudadano, no
  tener autorización. Antes de preparar nada, buscar «citizenship» o «security clearance» en la ficha;
  si aparece, se descarta en una línea y se pasa a la siguiente. Los mismos puestos en el **estado**
  (fiscalía, cortes, agencias de Florida) sí admiten autorización de trabajo: ahí no se pide ciudadanía.
- **La ficha se lee del `ld+json`, y el código de estado cierra la duda.** Los portales modernos
  (Teamtailor y compañía) publican un `<script type="application/ld+json">` con `@type: JobPosting` que
  trae título, `datePosted`, `jobLocation` y la descripción completa sin el ruido de CSS y cookies:
  extraer ese bloque y `json.loads` da la ubicación y los requisitos en una línea, cuando el HTML son
  400 KB de estilos. Y **410 = cerrada, 200 = viva**: una vacante que el índice sigue listando puede
  devolver 410. Si el texto dice «siempre nos interesa conocer desarrolladores», es cantera abierta, no
  un puesto: se anota como pipeline y no se prepara candidatura.
- **La ciudad que cuenta es la de la ficha, no la de la sede.** Una casa con sede en Miami puede tener su
  única vacante Android en otra ciudad y en híbrido: medido, dos puestos Kotlin perfectos que estaban a
  tres horas en coche. Se lee el `location` del ATS antes de meterla en la lista local, o se avisa de que
  exige mudarse — presentarla como «empresa de Miami» se cae en la primera llamada. El error inverso es
  el que más caro sale: el tablón mete la ciudad del usuario en una ficha que la empresa nunca publicó
  ahí. Cuando un listado local dice «Miami», se abre la ficha y se lee la línea de sedes («2 locations»):
  si Miami no está entre ellas, la geolocalización es del agregador y no de la empresa. La variante que
  sí sirve entonces es la que dice **remote-eligible**, y trae su propia banda, más baja que la del
  titular: se cita la del remoto, no la de la sede que no se va a pisar.
- **Más vacantes abiertas que empleados es un embudo, no una empresa contratando.** Medido: 545 puestos,
  300 nuevos en un mes, en una compañía de 11-25 personas; el mismo título de ingeniero replicado en ocho
  ciudades; sueldo mediano anunciado de 250 k. Eso no es crecimiento, es captación de currículos —o un
  revendedor de perfiles—. Se corta antes de redactar nada, y **si ya se había recomendado, se retira en
  la primera línea del informe** («lo puse como mejor apuesta y me equivoqué»), no se deja caer por lo
  bajo. Regla de bolsillo: vacantes > plantilla declarada, o el mismo título en más de tres ciudades, y
  se pasa a la siguiente sin preparar hoja ni carta.
- **Una banda muy por encima del nivel obliga a leer «Basic Qualifications», no a frotarse las manos.**
  Un puesto de 197-246 k pedía cuatro años de ingeniería y tres de móvil nativo; con tres años reales el
  filtro automático lo descarta antes de leer el CV. Se leen los requisitos básicos, se contrastan años y
  título, y si falta uno se dice con el número delante. Lo que se ofrece entonces es el escalón de abajo
  —«Mobile Engineer 3», «Software Engineer, Android»— más la alerta del portal, en vez de una candidatura
  a la banda alta. Aplicar a la variante remota sigue siendo legítimo cuando los años son defendibles; lo
  lo que no se hace es presentarla como «tu puesto» sin decir en qué se queda corto. Y el título
  engaña también al revés: un **«IT Client Delivery Leader»** con «IT» en el nombre es presupuesto,
  gobierno de demandas y hasta 50 % de viaje —5+ años de liderazgo, relación con directores de
  hospital—, no soporte técnico ni desarrollo; se lee el bloque «Education and Experience
  Requirement» antes de presentarlo como encaje, porque el filtro que tumba ahí no es el stack sino
  el nivel y el inglés ejecutivo.
- **Cuando pide «más empresas como esta», la entrega va en dos tramos separados.** Primero las de la misma
  clase —producto propio, app móvil, casa pequeña, alguien con nombre al otro lado—; aparte y etiquetada
  como otra liga, la corporativa de la misma ciudad (banca, aseguradora, gran tecnológica) con sus bandas
  de 160-250 k y su proceso de cuatro rondas. Mezclarlas en una sola tabla hace que se aplique a la que no
  toca: el tramo corporativo se ofrece como decisión suya, no como recomendación.
- **La página de empleo propia también es dato**: algunas casas pequeñas escriben «no open positions
  right now». Eso no cierra la puerta —cierra la candidatura—: ahí se escribe ofreciendo apoyo por
  proyecto, que es lo que de verdad contrata una agencia de tres a seis personas.
- **«Pueden contratar en EE. UU.» y «tienen el puesto en EE. UU.» son dos frases distintas.** El reparto
  de la plantilla por país en LinkedIn resuelve cuál es cuál: medido, 29 empleados con **cinco en Estados
  Unidos y ninguno en ingeniería**. Eso no cierra la puerta —hay entidad y nómina americana, así que un
  W-2 es posible—, pero deja claro que no existe hueco técnico hasta que un cliente lo exija, y el mensaje
  se escribe como capacidad local («el ingeniero que pueden presentar como equipo de aquí sin mover a
  nadie»), no como candidatura a una vacante que no está publicada.
- **Una sede en Miami puede ser solo la cara comercial.** Cuatro señales juntas delatan una casa que
  desarrolla fuera: el dominio no es del país (`.co.uk`), la dirección es una suite pequeña dentro de un
  edificio de oficinas, el teléfono tiene prefijo de otro condado (239 de Naples en una empresa «de
  Miami») y su portal de empleo dice «not currently looking for talent». Ahí la nómina americana es
  improbable y el Android nativo suele ser marginal: se plantea como cliente de freelance —les venden
  *staff augmentation*— o se pasa a la siguiente, en vez de preparar hoja y carta para un puesto que se
  cubre a 3.500 km.
- **Tamaño de la empresa: el que déclara ella misma es el menos fiable.** Clutch pide elegir de un
  desplegable y contesta el proveedor (10-49 empleados); The Org, ZoomInfo y los estimadores dicen
  1-10 para la misma empresa. Con portfolio de 27 casos y un SaaS en beta, lo realista son 3-6 personas
  más freelance. Y los ingresos de los agregadores tipo Prospeo son inventados: se calculan con el
  ticket medio y el número de proyectos, y se presentan como si fueran un dato.

**El barrido se automatiza en cuanto hay más de dos fuentes.** Un script que consulta las APIs del ATS
(Greenhouse, Workable, Lever, BambooHR) y filtra por título y ciudad, instalado como cron `no_agent` a
las 8:00, entrega solo lo nuevo cada mañana y cuesta **cero tokens** (stdout vacío = no manda nada).
Tres detalles que lo hacen útil: un fichero de vistos con la clave `<empresa>|<título>|<ciudad>` para no
repetir; una regex de **exclusión** además de la de inclusión (`nurse`, `driver`, `manager`,
`receptionist`, `warehouse`, `director`…), porque los portales devuelven mucho ruido que ensucia la
lista; y las empresas como lista de tokens dentro del script, no como búsqueda web —así lo que se
rompe es una línea y se ve en el log, no el informe entero—. El enlace que entrega es el del ATS, que
no caduca.

## La cuadra: empresas vecinas de la misma actividad

En servicios informáticos la competencia no está repartida por la ciudad: se agrupa. Alrededor de una
empresa objetivo suele haber tres o cuatro del mismo tamaño y el mismo negocio, muchas veces en la
misma acera. Eso multiplica las puertas sin alargar el desplazamiento, y es la forma más rápida de
convertir una empresa en una zona.

Procedimiento, con distancias reales y no «zona aproximada»:

1. **Coordenadas del objetivo**: `nominatim.openstreetmap.org/search?q=<dirección>&format=json`.
2. **Barrido alrededor**, con Overpass por POST urlencoded (`data=<consulta>`); el filtro por nombre va
   con la bandera `,i` al final del regex — `["name"~"software|tech|it",i]`. La forma `(?i)` en línea
   **no** es válida y devuelve un 400 con el error dentro de un HTML.

```
[out:json][timeout:60];
(
  nwr(around:4500,LAT,LON)["office"~"^(it|company|software|consulting)$"];
  nwr(around:4500,LAT,LON)["shop"="computer"];
  nwr(around:4500,LAT,LON)["office"]["name"~"software|tech|systems|solutions|digital|consult|computer",i];
);
out center tags;
```

3. **Completar con búsqueda web por código postal**, porque OSM en EE. UU. cubre una fracción de las
   empresas: `"IT services" <ciudad> <zip>` y los directorios de la zona (Chamber of Commerce,
   Clutch por ciudad, listados de MSP) dan las que el mapa no tiene.
4. **Dirección y distancia de cada candidata**: la dirección real está en el JSON-LD de su web
   (`"streetAddress"` + `"postalCode"`), no en el texto de la portada. Geocodificar esa dirección y
   ordenar por kilómetros. Las distancias de los directorios suelen ser de otra sede o de la antigua.
5. **Clasificar por modelo, no por palabra clave**: entra quien vende servicios de IT por contrato con
   algo de desarrollo propio. Fuera las tiendas de informática, los talleres de reparación y las
   agencias de marketing web: contratan otro perfil.

Dos reglas que se aprenden caras:

- **Nunca el mismo correo, el mismo día, a las cuatro de la cuadra.** Se conocen, coinciden en las
  mismas ferias y a veces sirven al mismo cliente: un copy-paste detectado en la misma calle quema la
  zona entera. Una por semana, con el gancho cambiado y el orden por encaje de negocio —primero la que
  ya vende lo que Jorge hace (agentes de IA, portales de cliente), después el resto—.
- **En un clúster denso vale más la visita que el correo.** Tres empresas a las que se llega andando en
  veinte minutos, con el portfolio en el móvil, superan a veinte mensajes. Y si preguntan si ya habló
  con el vecino, la respuesta honesta («sí, estamos hablando») sube el interés en vez de bajarlo.

- **Las páginas «app developers in <ciudad>» son SEO, no vecinos.** Antes de meter a nadie en la tabla,
  sacar su dirección del JSON-LD de su web: medido, de las agencias que salían primeras para un barrio de
  Miami, cuatro estaban a 19-45 km (Plantation, Brickell, downtown) y solo una era local. Una dirección
  lejana en un resultado «cerca de mí» es una landing page de posicionamiento; incluirla quema una visita
  y desacredita el informe entero. **El teléfono lo delata antes que la dirección**: un prefijo de otra
  ciudad (865 Knoxville, 619 San Diego, 664 Tijuana) en una agencia que se anuncia en Miami significa
  que la página es SEO y la empresa no está aquí.
- **Un edificio puede ser el clúster.** En Brickell, una sola torre alberga cuatro agencias de apps y
  software: una visita con el CV toca cuatro puertas en el mismo ascensor. Merece la pena agrupar la
  ronda por dirección postal, no solo por barrio.
- **Pero compartir edificio no es tener un contacto.** Que un familiar o un conocido trabaje en la misma
  torre —o en la misma planta— no abre ninguna puerta: son empresas distintas, con administraciones
  distintas, y en un edificio de quince pisos no hay relación implícita. Solo cuenta si esa persona
  concreta se ofrece a presentar a alguien con nombre y apellidos; si no, el canal es el mismo que con un
  desconocido, se dice así en el informe y no se monta la ronda sobre una coincidencia.
- **Pero una suite compartida no es un vecino.** Si seis fichas comparten «Suite 2201» y en esa misma
  dirección aparece el proveedor de espacios —Regus, Anex Office, executive suites—, son buzones con
  recepción: no hay oficina ni nadie a quien darle la mano, y el teléfono puede ser de otro condado. Se
  filtra antes de armar la ronda: web propia, equipo visible en LinkedIn y, si hay vacantes, un ATS.
  Un LLC de hace meses sin web ni teléfono en una de esas suites es un proyecto personal, no un empleador.
- **En un barrio residencial no hay clúster y se cambia de método.** Si el barrido no devuelve ninguna
  empresa de la actividad (en Kendall: cero agencias de apps en 6 km, solo consultoras de IT y algún MSP),
  se dice en la primera línea del informe y se pasa a **buscar por puesto, no por empresa**: tablones
  filtrados por código postal y «remote», porque ahí el trabajo móvil vive en equipos internos de salud,
  seguros, logística y retail que no aparecen en ningún listado de agencias. Rellenar la tabla con lo que
  haya cerca es peor que decir que no hay nada.
- **La secuencia no se serializa.** Esperar la respuesta de una empresa no bloquea la ronda siguiente: se
  solapan con fechas (seguimiento el miércoles, primera puerta de la zona el mismo día, ronda de Brickell
  la semana siguiente) y el carril de tablones no espera a nadie nunca.

El entregable es una tabla por tramos de distancia con dirección, teléfono, correo y qué hace cada
una; las distancias se miden, no se estiman. **La dirección va como enlace tocable a Google Maps** —
`https://www.google.com/maps/search/?api=1&query=<nombre+urlencoded+dirección>` — y al lado el enlace a
su web. Jorge lee estas listas desde el móvil y quiere poder abrir el mapa de un toque; una dirección en
texto plano le obliga a copiarla y pegarla, y lo pide explícitamente.

Lista de partida para «empresas de Miami con producto móvil»: `references/empresas-producto-movil-miami.md`.

**Cuando pide «búscame empresas en toda la ciudad», el barrido va por zonas y se filtra por HTTP, no a
ojo.** Procedimiento completo (Places API por barrio, deduplicado por dominio, descarte de landings
SEO, verificación de portales por código de estado y la página de Built In por ciudad como fuente de
vacantes reales): `references/barrido-ciudad.md`.

Cuando una empresa gusta y se quieren más de su clase —producto propio, app móvil, sede local— se busca por
su **ATS**, no por su sector: `site:job-boards.greenhouse.io "Miami" android engineer` y
`site:jobs.ashbyhq.com Miami mobile engineer` devuelven justo las casas que publican por Greenhouse o Ashby,
que son las que contratan ingeniería de verdad, con la ciudad escrita en la ficha. Cada resultado se
verifica abriendo la ficha (ubicación, stack, fecha) y se anota con su enlace; los agregadores tipo
ZipRecruiter sirven para descubrir el nombre, nunca como prueba de que la vacante exista.

## El proceso real en EE. UU.

Embudo típico: ATS → llamada de reclutador (20-30 min, no técnica) → manager (45-60 min) → prueba
técnica → diseño (si senior) → oferta → background check. Unas **4-5 rondas y ~23 días**, casi todo
virtual. El candidato medio aplica a **47 puestos por oferta**: el silencio es estadística, no veredicto.
Desde 2026 manda el **live coding** (61 %) y baja el take-home (24 %), porque la IA lo invalida; el 62 %
de las empresas todavía prohíbe IA en la entrevista y cada vez más piden **leer y corregir código
generado**. Detalle, cifras salariales de Miami, verificación de empleos extranjeros y guion de
negociación: `references/proceso-eeuu.md`.

Regla que decide más que el CV: **preguntar con qué entidad se contrata** (Miami o Bogotá). Misma
empresa, dos mercados: la nómina de Miami paga banda americana; la de Bogotá paga banda colombiana y
el permiso de trabajo deja de aportar. Se resuelve con una frase en la primera llamada.

El tamaño pesa tanto como la entidad: un equipo de 15-20 personas facturando $1-2 M no paga la banda de
Miami ($110-140 k de mercado). Ahí el rango real es **$65-90 k** y el puesto suele ser dev generalista,
no Android puro. Si Jorge lo plantea como «primer trabajo a toda costa», decirlo con esas palabras en el
informe: sirve de trampolín, no de destino, y una empresa así se juzga por lo que enseña en 18 meses.

## Material de preparación

Antes de usar o entregar una guía de entrevista, **auditar cada proyecto y cada cifra contra el
portfolio, el CV y Play Store**. Una guía que cita módulos o apps que no están en el material público
obliga a contradecirse en vivo. Cobertura mínima, ejercicios y formato: `references/preparacion-entrevista.md`.

### «¿Cuánto tardaste en hacerla?» — horas de un proyecto

No se estima a ojo ni se cuenta el número de commits, que no dice nada. Se suman **ventanas de trabajo
por día** con tope, y se cruza con el tamaño del código:

```bash
git log --format="%at" | sort -n | python3 -c "
import sys, datetime
ts=[int(l) for l in sys.stdin if l.strip()]
d={}
for t in ts: d.setdefault(datetime.date.fromtimestamp(t), []).append(t)
tot=0
for k,v in sorted(d.items()):
    v.sort(); h=min((v[-1]-v[0])/3600, 10); tot+=h
    print(k, len(v), round(h,1))
print('ventanas:', round(tot,1), 'h en', len(d), 'días')"
```

Eso da el **suelo**, no el total: solo mide los días en que hubo commits, y el diseño, la depuración y
las pruebas manuales no dejan commit. Se cruza con el tamaño (ficheros y líneas) y con lo que falta:
para una app de ~10.000 líneas Kotlin, 80-110 h de escritura neta y **120-200 h de trabajo efectivo**.
En la entrevista se dice «tres meses, unas 150 horas», nunca la suma de ventanas («35 horas»), que suena
a fin de semana y contradice el tamaño del repositorio. Antes de dar la cifra, comprobar que el repo
local no esté por detrás del publicado (`git log -1`, líneas locales contra las del portfolio): si lo
está, el número real es mayor.

La guía se entrega como **PDF maquetado** (portada, índice con números de página, plan con casillas),
no como texto en el chat: la receta de render está en la skill `pdf`, en su referencia
«html-to-pdf-chrome». Y las
historias STAR **no se escriben por él**: se dan la estructura, los seis temas y el material de cada
una, pero la respuesta concreta la redacta Jorge — leída en voz alta, una respuesta ajena se nota en
la segunda frase.

**Las respuestas se escriben en inglés.** Jorge las practica en voz alta: una respuesta en español no
le sirve, y una explicación tampoco. Cada pregunta lleva su respuesta decible (2-5 frases, primera
persona) y, como mucho, una línea en español con lo que el entrevistador está midiendo. Un material con
más explicación que respuesta está mal, aunque la explicación sea correcta.

**Las preguntas de comportamiento no necesitan drama.** «Cuéntame un conflicto» se contesta con tres
frases —qué pasaba, qué hice, qué cambió— y «no colecciono conflictos; cuando dos enfoques compiten, los
mido y decidimos con el resultado» es mejor respuesta que un conflicto inventado. Lo que se evalúa es el
orden del relato, no la intensidad.

Si la pregunta toca algo que no ha hecho a esa escala —un equipo de veinte personas, millones de
escrituras por segundo— la respuesta empieza diciéndolo: «I haven't run that at that scale, but here's
how I'd approach it». Eso puntúa; inventar se cae en la pregunta siguiente.

### El inglés hablado es el cuello de botella, no el código

Jorge lee y escribe bien en inglés; hablar y escuchar es lo que no ha podido practicar. Las ofertas
senior lo piden por escrito («excellent communication skills») y el proceso son varias entrevistas en
una semana: ahí no se cae por lo que sabe, se cae por el ruido del momento. Se planifica con eso:

- **Ordenar los objetivos por probabilidad, no por prestigio**: primero equipos hispanohablantes y
  empresas cuyo primer filtro es **escrito** (prueba sobre código real, take-home, revisión de código);
  las casas que empiezan con llamada en inglés, después, cuando ya haya rodaje.
- **No gastar la bala en un puesto senior antes de cerrar el hueco técnico.** Una vacante que pide
audio en segundo plano, vistas personalizadas con Canvas y liderazgo no se compensa con portfolio: se
compensa con una app pequeña que haga exactamente eso. Cuando exista, se aplica; antes, se archiva.
- **La práctica es en voz alta y con corrección después**, no leyendo: veinte minutos diarios de
  entrevista simulada por audio, en inglés, y repaso de qué sonó a traducción. En la entrevista real se
  pueden tener notas escritas delante —es normal y legítimo—, así que la preparación escrita no se tira:
  se usa como red.
- **Los cursos gratuitos del gobierno no le suben el nivel.** USA Learns (financiado por el Departamento
  de Educación) es real y gratis, pero su material va de principiante a intermedio bajo y su interfaz es
  de 2008: para alguien que ya trabaja y hace entrevistas en inglés no mueve la aguja, y Jorge lo rechaza
  en cuanto lo abre. Lo que sí sirve, gratis: **Mango Languages con el carnet de la biblioteca de
  Miami-Dade** (licencia del sistema, app actual), VOA Learning English y BBC Learning English para
  *shadowing*, y hablar con una IA por voz. El hueco no es vocabulario ni gramática: es soltura bajo
  presión, y eso se entrena con simulacros, no con unidades.

### La cuartilla de antes de la llamada (interlocutor hispanohablante)

Cuando por fin hay día y hora, lo que se entrega es **una página**, no una guía: se lee el día antes y
otra vez diez minutos antes. Cinco bloques y ni uno más.

1. **Por qué freelance**, con la frase que no se cambia: «no podía trabajar legalmente hasta que salió
   el permiso», nunca «no encontré trabajo». Un dato y qué hizo con ese tiempo.
2. **La historia de dos minutos** de un solo proyecto, en orden fijo: qué es, la decisión de
   arquitectura, lo difícil, el detalle que engancha y una frase de cierre. Una historia bien contada
   vale más que cuatro a medias.
3. **Lo que no sabe**, con fecha: «lo he tocado, no he publicado nada en producción; con dos semanas
   entro». Nunca un sí a algo que no entrega la semana siguiente.
4. **El dinero**, en tres escenarios y con la primera jugada siempre igual: preguntar **su** rango antes
   de dar cifra. Empleo W-2 en una casa de 15-20 personas: pedir el techo de su banda (~$85-90 k) y no
   bajar de $75 k con beneficios — la banda de mercado de Miami ($110-140 k) ahí no aplica y pedirla
   cierra la puerta. Por horas (1099): $65-75/h, suelo $55. Por proyecto: por hora estimando horas y
   cierre por hitos. Nunca «lo que ustedes consideren».
5. **Cierre con paso concreto**: «¿le mando el portfolio y me dice si quiere que pase por la oficina?»,
   no un «quedo pendiente».

Y tres cosas que no se dicen: hablar mal de Cuba, de la empresa anterior o del mercado; que necesita el
trabajo —aunque sea verdad—; y velocidad que no ha medido.

## Pendientes abiertos

`PENDIENTES.md` en la raíz del workspace lleva la lista viva. **Los dos proyectos que venden están ya en el
portfolio**: `/projects/mi-mercado` —app en pruebas internas en Play, catálogo USDA, escaneo de código de
barras, lista compartida por familia— y `/projects/miavent`, el agregador de eventos gratis de Miami, con
capturas reales y caso de estudio en los dos idiomas. Miavent es el que habla el idioma de la ciudad y el
que enseña criterio de ingeniería (deduplicación determinista, dominio sin Flutter, fuentes públicas
verificadas); Mi mercado es el que enseña producto publicado. Se citan por lo que demuestran, no por orden.
Lo que queda abierto es el **CV** y **desplegar**: hasta que no corra `firebase deploy`, el sitio publicado
sigue siendo el build viejo y el enlace que se manda en una candidatura no enseña nada de eso. Antes de
escribir cualquier
guion de entrevista, leer `data/proyectos.md`: fija qué es cada proyecto (Mi mercado «construyendo»,
My Brain «prototipo», Solvent «idea», Ticket 17 módulos). Un documento que contradiga esa hoja está mal.

## Ritmo: tres carriles, no cinco cartas a la semana

El volumen no lo limita Jorge, lo limita la oferta: los tablones con API (RemoteOK, WWR, Remotive,
Arbeitnow, HN) publican **3-8 puestos de Android al día en todo el país**; medido, un día normal deja 3
tras filtrar. Para llegar a las 47 candidaturas medias hay que sumar los canales sin API, que es donde
está el volumen. Reparto que funciona:

- **Volumen** — 15 al día (25 min): `cola.py` + Easy Apply de LinkedIn e Indeed. Unas 75 por semana.
  Cada una cuesta 90 s: nota ya escrita, enlace directo, `track.py add`.
- **Profundidad** — 5 por semana con referido: buscar a alguien de dentro y escribirle tres líneas
  antes de aplicar. Convierte 10-20 veces mejor que el envío en frío.
- **Directo** — 8-10 correos de `outreach.py` al día mientras queden empresas sin tocar, más el
  contacto con reclutadores. Es el carril que cierra en semanas.

Con eso, las 47 caen en tres días hábiles y las 100 en una semana. Sin el carril de volumen, «pocas y
bien hechas» son cuatro meses.

El suelo de calidad que no se salta: no aplicar a lo que pide 8+ años ni a lo que exige patrocinio —
quema la ventana de reaplicar, que en muchas empresas es de seis meses.

## Cómo se presenta (lo que decide)

1. **Primera línea**: «Android Engineer, 3+ años, Miami, autorizado para trabajar en EE.UU. sin
   patrocinio». Quita la duda antes de que exista.
2. **Portfolio antes que CV**: `jorge-android-dev.web.app` con capturas reales y casos. El CV va
   después y en PDF ATS. Las capturas se preparan con la skill `screenshot-retouching` antes de
   subirlas: textos en el idioma de la página, botones mal rotulados corregidos y datos personales
   (familiares, correo, códigos de invitación) sustituidos.
3. **Tres frases de impacto con número**: motores en el dominio con pruebas, multi-módulo, apps
   publicadas en Play. Nada de «apasionado por la tecnología».
4. **Nada de la empresa sancionada en el discurso**: la experiencia se cuenta por lo construido
   (apps en producción, millones de usuarios), sin nombrar la empresa si no preguntan.
5. **Pedir la banda, no la cifra, primero**: si dan rango, moverse dentro; si piden número, dar un
   rango anclado en el mercado de Miami (ver `references/proceso-eeuu.md`) y recordar que la entidad
   que contrata define la tabla.
6. **Perfil de GitHub**: es la segunda parada de quien llega desde el portfolio. Se reescribe con
   `templates/github-profile-readme.md` y las reglas de ahí: sin badges, sin tarjetas de estadísticas ni
   racha, misma estética que el portfolio, y **cada enlace a un repo que existe**. Antes de proponer
   cambios, revisar en qué apuntan los enlaces actuales: un botón «View repo» que lleva al propio perfil
   es el peor detalle posible y pasa desapercibido. Si un repo es privado, no se enlaza: se cuenta en el
   portfolio o se enseña en la entrevista.
   **El README lleva banner**, no solo texto: GitHub no admite CSS y elimina el SVG en línea, así que el
   diseño tiene que ser un archivo de imagen del repo referenciado con `<picture>` (claro y oscuro). Se
   genera con `scripts/github-banner.py`. Markdown limpio sin imagen no es «elegante», es un documento
   sin maquetar, y Jorge lo rechaza como tal.
   **El README se entrega en un bloque de código en el chat**, no solo como adjunto: él copia y pega.
Los `.svg` del banner sí van como archivos, porque GitHub necesita el fichero dentro del repo y no
   renderiza SVG en línea por mucho que se pegue en el markdown.

**Portfolio dirigido a una vacante concreta**: cuando hay una oferta real que se quiere ganar, además
del CV genérico se entrega una **hoja de una o dos páginas, con la experiencia de trabajo dentro** —la
profundidad arriba, el resto del stack con etiqueta de nivel honesta, y lo que la oferta pide y él ya
hace—. Al portal va el CV plano; la hoja va al correo de la persona que decide. El hueco (C#, otro
se dice **en el correo, en una línea**, nunca en una sección propia de la hoja; y cada nivel se
escribe como capacidad («enough to pick up a feature and carry it to release»), jamás como proceso
(«instalé el SDK y compilé un APK», que suena a tutorial). **Nada de secciones de opinión**: «cómo
trabajo» y «qué haría el primer mes» las quita él en cuanto las ve —son relleno, y una hoja de dos
páginas con profundidad y experiencia se lee mejor que una con cuatro bloques de intención—. Anatomía,
pesos, render y trampas:
`references/portfolio-dirigido.md`.

## Perfil de Upwork (y portales de freelance)

El «About» de Upwork se lee como una vitrina, no como un CV: primero lo que el cliente se lleva, al final
las herramientas. Y tiene dos reglas que no son de estilo:

- **Fuera el enlace al portfolio.** Upwork prohíbe llevar contactos fuera de la plataforma; un dominio
  propio en el perfil es motivo de aviso o suspensión. Los casos de estudio van en la sección Portfolio
  con capturas.
- **Fuera las notas para LLMs.** El truco de pedir una frase clave para detectar propuestas escritas por
  IA sirve en la propuesta, no en el perfil: ocupa el espacio más leído y al cliente le parece raro.

Estructura que funciona, en este orden: una frase de resultado («You need an Android app built properly
and shipped — not a prototype that stalls»), qué hace de punta a punta, **tres proyectos con lo que
demuestran** (no con el stack), cómo trabaja (documento de alcance, builds semanales que se pueden
instalar, entrega con repo y claves) y una llamada a la acción que pide el alcance y el plazo. Titular de
70 caracteres con el stack que se busca: «Android Developer · Kotlin & Jetpack Compose · Play Store
launch».

La razón del orden: **los resultados de búsqueda muestran unas 200 letras**, y el cliente que busca en
Upwork casi nunca sabe qué es Clean Architecture; sí sabe que su última app se quedó a medias.

## CV: una página, ATS y sin adornos

El CV no se diseña: se fabrica para que lo lea una máquina y lo escanee una persona en veinte
segundos. Un PDF de LibreOffice o Word con párrafos reales ya pasa casi todos los filtros de formato —
una columna, fuentes estándar embebidas, sin imágenes, secciones con nombre convencional—; lo que
falla casi siempre es **lo que el texto dice**.

- **Las URLs se escriben.** «Portfolio · GitHub · LinkedIn» como hipervínculos no deja la URL en el
texto: el ATS no la guarda y quien imprime no la ve.
- **Cada sección lleva los términos de su categoría.** Una sección «Testing» que lista `StateFlow` y
`AlarmManager` no contiene ni un test: el ATS que busca *JUnit* no la encuentra y el entrevistador
técnico lo nota.
- **Autorización de trabajo en la cuarta línea**: «Authorized to work in the United States — no
sponsorship required». Es el primer filtro y el primer alivio del reclutador.
- **Una página con tres años de experiencia.** Si la segunda lleva cinco líneas, se recorta, no se
reduce el cuerpo por debajo de 9,4 pt.
- **No se lista lo que no está en los repos.** Antes de poner MockK, Turbine, CI o WorkManager, buscarlo
en los proyectos: en la entrevista se pregunta y ahí se cae todo. Lo que sí está: JUnit, Compose UI
Test, Espresso, Hilt, Room, Retrofit, Navigation Compose.
- **Consistencia con lo que circula.** Lo que se decide quitar del portfolio —una plataforma de
  freelanceo, una cifra de descargas, el nombre de una empresa— se quita también del PDF que se manda
  por correo, o la primera llamada empieza con una contradicción.
- **Ningún verbo de dirección sin confirmarlo.** «Dirigí la migración» cuando solo participó en ella se
  cae en treinta segundos de conversación y contamina el resto del CV. Cada *led / dirigí / owned* se
  pregunta antes de publicarlo; «participé» aguanta cualquier repregunta. Lo mismo con las cifras: la
  versión que él mismo corrige es la que se queda.
- **Dos PDF, un solo contenido.** Inglés para todo lo que se manda por defecto en EE. UU.; español para
  un interlocutor hispanohablante, que se envía **junto** al inglés. No son dos versiones: son dos
  idiomas del mismo documento, y un dato que solo esté en uno se convierte en contradicción en cuanto el
  reclutador pregunta. Si cambia uno, se cambia el otro en el mismo movimiento.

**CV dirigido a una oferta concreta, cuando el puesto no es Android puro** (soporte a desarrolladores,
ingeniero de plataforma, IT): se reescribe alrededor del anuncio, no se reutiliza el genérico.

- **El titular copia el del puesto**, no el propio: «Android Engineer · Developer Support & Technical
  Troubleshooting». El primer filtro es léxico; si la primera línea no se parece a la vacante, no hay segunda.
- **Las skills se agrupan por lo que pide el anuncio, no por lo que hay**: una línea «Debugging &
  Diagnostics» (stack traces, Logcat, Crashlytics, profilers) y otra «Developer Support & Documentation»
  (reproducción de incidencias, causa raíz, guías) colocan el CV en ese puesto mejor que la lista de librerías.
- **Los bullets se reencuadran con la evidencia que ya existe**: los mismos hechos, contados como
  diagnóstico —«triaged and fixed production crashes from Crashlytics stack traces, including device-specific
  failures that did not reproduce on the emulator»—. No se añade experiencia, se cambia el ángulo del relato.
- **La cobertura de palabras clave se mide**: `pdftotext cv.pdf - | tr 'A-Z' 'a-z'` contra la lista extraída
  del anuncio, y se entrega con el número («20 de 21, falta `technical support`»). Una palabra que no se ha
  usado no se escribe ni en skills ni en el resumen —el requisito duro que no tiene (un SDK de pagos, una
  herramienta de soporte) se omite y se dice al usuario en la entrega—; en el campo «puesto deseado» del
  formulario sí va el título del anuncio, porque es a lo que aplica, no una experiencia que reclama.
- **Una página se comprueba**: `pdfinfo cv.pdf | grep Pages` después de cada recorte. Si sobran cuatro
  líneas se bajan interlineado y márgenes, nunca el cuerpo por debajo de 9 pt.

**CV para un puesto por debajo del perfil (oficina, archivo, data entry, unit clerk).** El riesgo no es
que lo rechacen por falta de nivel: es que lo descarten por sobrecualificado y por fuga —un ingeniero con
tres años pidiendo un puesto que exige secundaria se lee como alguien que se irá en tres meses—.

- **El titular deja de decir «Engineer» y nombra el puesto**: «Records & Data Entry · Clerical Support ·
  Computer Science background». La carrera se queda, pero como origen, no como cargo.
- **Los puestos anteriores se retitulan «Software Developer»**: es verdad y no dispara la expectativa de
  sueldo de «Android Engineer».
- **Los bullets se traducen al idioma del destino**: bases de datos con validación → «mantengo registros
  completos y exactos, sin duplicados ni datos incompletos»; control de acceso → «manejo información
  confidencial y controlo quién puede leer o cambiar cada registro». Fuera Git, SQL y migraciones.
- **Una línea desactiva la duda de fuga** («looking for a long-term clerical role») y en hábitos se añade
  «comfortable with repetitive detail work»: en un archivo clínico eso es el requisito, no un defecto.
- **Lo que no se escribe**: experiencia sanitaria, PACS/RIS ni HIPAA que no tenga. Se pone «willing to be
  trained on…» y se dice al usuario, en la entrega, qué falta y por qué la plaza lo admite.

Auditoría en cinco comandos (`pdfinfo`, `pdffonts`, `pdfimages`, `pdftotext` con y sin `-layout`),
maquetación del PDF y reglas de contenido: `references/cv-ats.md`.

**El generador vive en la skill o en `~/Documents/`, nunca solo en el directorio temporal.** El scratch
se poda a las 24 h de inactividad y un `gen_cv.py` que solo existía ahí desaparece justo cuando hay que
regenerar el PDF con una corrección; el HTML y el PDF finales van a `~/Documents/cv/` y el generador a
`scripts/` de la skill.

El render se hace con el Chromium de Playwright que ya está en la máquina:
`~/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome --headless --no-sandbox --hide-scrollbars
--virtual-time-budget=7000 --no-pdf-header-footer --print-to-pdf=<salida>.pdf file://<html>`. En el python
de Hermes **no hay numpy ni ImageMagick** (PIL sí): para manipular una imagen se usa Pillow, y para las
viñetas de marca de agua, alfa calculado píxel a píxel con `ImageOps.invert` y `Image.radial_gradient`.
Comprobar la ruta antes de usarla: si cambia la versión de Playwright, cambia el número.

### El formulario del portal: años y salario

Tres campos se repiten en todas las candidaturas y los tres se contestan con criterio, no a ojo:

- **Años de frontend**: se cuentan los años en que el front fue parte del trabajo —para Jorge, React y
  JavaScript desde el portfolio y la app de la familia—, no los años de Android. Dos es defendible;
  tres o cinco se caen en la primera repregunta.
- **Años de backend: cero si lo único que hay es Firebase.** Un servicio gestionado (Firestore, Realtime
  Database, Auth) no es backend: no hay servidor propio, ni despliegue, ni colas. Poner un 2 ahí se
  deshace en la primera pregunta técnica. Con campo libre: «0 — Firebase (security rules, Realtime
  Database) is the closest I have come; no server-side framework in production».
- **Salario objetivo: el techo de la banda publicada, no el suelo de mercado.** Es un número con el que
  se criba, no una negociación: con una banda de 70-85 k, escribir 120 k descarta antes de que nadie lea.
  Se pone el techo de lo publicado y se negocia cuando hay oferta en la mano. Si ese techo queda por
  debajo del mínimo vital, se dice en el informe y se decide si se aplica —nunca se finge una cifra que
  luego no se sostiene—.
- **Sin banda publicada y casa de outsourcing o staff augmentation: un número, no un rango.** Esas casas
  pagan por debajo de mercado para proteger su margen, así que un rango se lee como apertura de
  negociación y lo bajan; un número bajo ancla para siempre. Para su nivel en Miami, **95.000** pelado:
  por encima de 110 no es creíble en una casa de body-shop y por debajo de 85 regala el trabajo. Se
  explica en dos líneas por qué ese número y no otro, y no se acompaña de «negociable» —la palabra invita
  a bajar sin pedir nada a cambio—.
- **El campo numérico va pelado**: `85000`, sin `$`, sin punto ni coma de miles. `85.000` y `85,000`
  devuelven «your answer must be a number» y el formulario no avanza. Y si tras escribir 85000 sigue
  fallando, mirar el `value` real del input en el inspector: una extensión o el autocompletado de
  salario puede haber metido un espacio (`85 000`), que no es un número para el validador. Se borra y
  se escribe a mano, o se pega con `Ctrl+Shift+V` en una ventana de incógnito.
- **Coherencia con lo demás**: los años del formulario, las etiquetas de la hoja y las líneas del CV
  dicen lo mismo. Un «3 años de React» en el portal junto a «working knowledge» en la hoja es la
  contradicción que se cobra en la entrevista.
- **En un ATS de hospital (Taleo, Phenom) las preguntas no son requisitos.** Piden meses de EPIC y Cerner,
  certificación EPIC, licencias de Florida y los últimos cuatro dígitos del Social. Se contesta la verdad
  —`0 meses`, `0 meses`, `No`, licencia «Ninguna»— y se sigue: en una vacante con «No Experience
  Required» eso es criba estándar, y mentir se cae en la primera entrevista o en la verificación de
  antecedentes. El Social se escribe si lo tiene a mano; si no, se guarda el borrador y se trabaja otro
  canal mientras llega, porque el borrador de Taleo caduca.
- **Dos referencias obligatorias y con correo válido**: `none` no pasa el validador del campo. Vale
  cualquiera que pueda hablar del trabajo o de la formación —profesor, compañero de equipo, cliente—, con
  la relación escrita tal cual (`professor`, `colleague`, `client`). Se les avisa antes de enviar de que
  les llegará un correo automático en inglés y se eligen los que revisan el correo a diario: una
  referencia que no contesta cuenta como no verificable, y en un hospital eso retira la oferta.

## Estudiar mientras se busca

Varios documentos de estudio abiertos no son varios planes: son una columna vertebral con satélites.
Tratarlos como cuatro calendarios paralelos deja cuatro cosas a medias.

- **Un solo frente con secuencia** (el plan grande). Todo lo demás va dentro de él —los tests se
escriben la misma semana en que se construye la función— o está en espera hasta que un disparador lo
abra (te contestan una oferta, una empresa concreta propone hablar).
- **Si una semana se cae, se recorta el alcance; no se acumula.** El orden importa, el ritmo no.
- **Los documentos de consulta no se leen de principio a fin**: se usan como referencia puntual y como
drills de veinte minutos, en voz alta y en inglés.
- **Lo que se repite en varios documentos se estudia una vez**, en la columna; en los demás solo se
lee el índice para anotar la diferencia. Releer lo mismo en tres sitios es la forma más cómoda de no
avanzar.

A un documento de estudio **no le falta el calendario: le falta el material**. Cada unidad va con el
contenido explicado, la fuente con su sección y su coste, el ejercicio, la autoevaluación y la trampa.
Los enlaces se verifican uno a uno antes de escribir (un slug adivinado da 404 con toda naturalidad y
se queda dentro del PDF). Un plan de temas con «mira la documentación» al lado no se entrega.

Disparadores, mapa de solapes, formato de cada unidad y verificación de fuentes:
`references/plan-de-estudio.md`.

## Escribirle a una persona, no a un portal

Cuando el canal es un conocido, un referido o alguien que se ofreció a orientar (no un ATS), la carta
de `outreach.py` no sirve: se escribe a mano, en cinco líneas, y hay cuatro reglas que deciden.

1. **Si esa persona ya dijo que no puede contratar ni recomendar, decirlo por ella en la primera
   línea.** «Sé que ahí no están contratando y no te escribo por una recomendación» desarma la
   defensa y demuestra que se escuchó. Lo que se pide es criterio, no un puesto.
2. **No abrir con la app publicada si tiene pocas descargas.** «Tengo una app en Google Play» invita a
   «¿cuántos usuarios?», y diez instalaciones de tus testers restan más que el silencio. Se lidera con
   lo que aguanta repregunta —años en Android, Kotlin/Compose, arquitectura modular, un proyecto que
   se puede enseñar— y si preguntan por la app se dice la verdad y se gira a lo técnico: está en fase
   temprana, con pocos usuarios, y lo que demuestra es el motor y la sincronización.
3. **Corregir en una línea el dato falso que le llegó.** Si un tercero le contó que «no tiene
   experiencia», no se discute con el tercero: se escribe «no vengo de cero» y se sigue. Sin eso, la
   conversación entera se va en consejos de principiante.
4. **Una sola petición, pequeña y concreta.** Quince minutos, tres preguntas nombradas (qué sorprende a
   quien llega de Cuba, qué se mira en una entrevista de móvil que casi nadie trae, qué haría él en tu
   lugar estas dos semanas). Ofrecer alternativa —audio o escrito— para quien no puede llamar.

Formato: **texto, no nota de voz** (un audio obliga; un texto se lee en diez segundos), enviado una vez
y sin adjuntos; el CV y el portfolio solo si los pide, porque el sitio tiene que estar desplegado antes
de ofrecerlo. Después de la llamada, un mensaje de agradecimiento con algo concreto que se va a aplicar:
eso convierte una llamada de cortesía en un contacto al que se puede volver a escribir.

Lo que hunde este mensaje: «busco trabajo de lo que sea», «cualquier ayuda me sirve», pedir el reenvío
del CV a recursos humanos y contar la urgencia. La urgencia se lee como riesgo.

### El buzón real del responsable: directorio oficial antes que suposición

Antes de inventar la dirección con el patrón (`inicial+apellido@`, `nombre.apellido@`), buscar el
**directorio oficial de personal** de la institución — universidades, hospitales y agencias lo publican
con el buzón verdadero. En instituciones grandes el buzón no sigue el patrón y la suposición falla
justo en el correo que más importaba.

- **Universidad de Miami**: el directorio es `people.miami.edu`. La búsqueda de personas es
  `https://people.miami.edu/search/search-results.html?q=<nombre>` y la ficha
  (`people.miami.edu/profile/<hash>/`) trae nombre completo, cargo, **correo real**, teléfono y unidad.
  El buzón es del tipo `s.ramos4@miami.edu` (inicial + apellido + dígito), no `sramos@miami.edu`.
  La página de un departamento (`people.miami.edu/administration/information-technology/`) lista a todo
  el personal con su correo, pero carga por lotes con un botón **LOAD MORE**: pulsarlo hasta que no
  quede (eran 202 perfiles) antes de concluir que alguien no está en la lista.
- **Orden de búsqueda**: ficha de la vacante → perfil de LinkedIn → directorio oficial de la entidad →
  patrón deducido, que va el último y en copia.
- **Un LinkedIn con 2-3 contactos y un solo puesto viejo** no prueba que la persona siga en la empresa:
  el rastro se confirma por otros lados (reseñas de clientes, prensa, el propio directorio).
- **Dominio de remitente que no existe** (RDAP 404 y sin MX): no se escribe a la nada, es un typo o una
  suplantación. Probar la variante real quitando una letra (`trylogyed.com` → `trilogyed.com`),
  comprobar el MX (Google Workspace confirma que el dominio recibe correo, no que el buzón exista) y
  avisar al usuario de que el hilo original no lleva a ningún buzón. No presentar la variante corregida
  como un dato hallado hasta que la persona responda desde ese dominio.
- **No afirmar un correo como hallado si sale del patrón**: decir de dónde salió (directorio, web,
  deducción) para que el usuario sepa cuánto se fía.

### El mensaje de la página de empresa de LinkedIn

La página de empresa **sí acepta mensajes gratis** cuando muestra el botón «Message»: abre un
formulario con desplegable de asunto —elegir **Employment**— y un tope de **750 caracteres**. Llega a
quien administra la página y no gasta InMail. No confundirlo con escribir a una persona que no es
contacto: eso sí pide Premium, y de ahí sale la conclusión falsa de que «la página tampoco deja».

- **Por debajo de 700 caracteres**, con margen para el salto de línea que mete el formulario.
- **Nombrar a la persona** a la que hay que reenviarlo («could you point me to <nombre> or HR»): un
  mensaje sin destinatario se queda en la bandeja genérica; con nombre, se reenvía.
- **El formulario no acepta CV**: se ofrece y se pregunta a quién mandarlo.
- **Si la vacante ya está cerrada, se habla en pasado** y se pide entrar en la siguiente ronda
  («It's no longer open, but I'd like to be considered when it reopens»). Escribir «I'm applying for
  a role» sobre un puesto que ya no existe delata que no se leyó la ficha.

### El mensaje dice qué ha hecho, no lo mucho que le gusta

Jorge aplica a lo que encuentra por necesidad de ingresos, no por vocación. Una frase como «la mitad
de la ingeniería que más disfruto es el soporte» se cae en la primera repregunta y él la rechaza de
plano. La fórmula que aguanta es **el hecho, sin adjetivos de motivación**: «I build Android apps and
spend much of my time on what comes after release: reading stack traces, reproducing bugs that only
happen on one device, writing down what fixed them».

- **El mensaje se escribe para el puesto, no para el CV.** Presentarse como desarrollador Android en
  una candidatura de soporte es un desajuste que se ve en la primera línea: se nombra el trabajo que
  pide el anuncio y la experiencia se cuenta como prueba de ese trabajo.
- **Nada de «me encanta», «siempre me ha apasionado», «I enjoy».** Se sustituye por algo comprobable.
- **La versión corta gana**: 500-600 caracteres con dos hechos y una pregunta concreta superan a 750
  con tres párrafos de encaje.

## Correo en frío al jefe de desarrollo, sin vacante

En una casa pequeña no hay vacante hasta que alguien se va: preguntar «¿tenéis previsto abrir alguna
posición?» invita a un «no» que cierra el hilo. El correo se escribe para ser el nombre que se recuerde
el día que haya hueco, y aun así tiene que terminar en algo que se pueda contestar.

- **Perfilar a quien decide antes de redactar.** El «About» de LinkedIn da los años, las credenciales
  (MBA, PMP) y cómo se define él mismo; lo que publica —blog de la empresa, posts, entrevistas— da su
  marco mental y su vocabulario; lo que presume (premios, certificaciones, clientes) da lo que vende. El
  mensaje se escribe en **su** eje, no en el propio: a un responsable de viabilidad de producto se le
  habla de entrega, coste y riesgo de auditoría; a un CTO de código, de arquitectura. Un mensaje que
  ignora ese eje se contesta por cortesía y se archiva. Y si publica a menudo, un comentario con
  sustancia el día antes del mensaje llega con nombre reconocido en vez de como el desconocido número
  veinte de la bandeja.
- **No presuponer la necesidad.** «No sé si ahora mismo tenéis necesidad de móvil, y no te escribo a
  preguntarte por una vacante que quizá no exista». Presuponerla es lo que mata el mensaje; el extremo
  contrario —«por si algún día»— se archiva y no vuelve.
- **Pero el correo dice que está buscando trabajo, sin rodeos.** Quitar la presunción de vacante no es
  suavizar la petición: Jorge corrige las dos veces que se ha ido al otro extremo («si en algún momento
  quieren llevar la app dentro de casa… me tienes a mano»). La frase que acepta: «Estoy buscando trabajo
  y creo que podría encajar en su equipo» — no presume que haya plaza y no finge que es una consulta.
  El «si algún día os falta alguien» va al final como salida fácil, nunca como la petición.
- **De candidato, no de proveedor.** El cuerpo no puede ofrecer construirles nada: «I build the kind of
  tooling that fixes that» o «si en algún momento quieren llevar la app dentro de casa» es una promesa
  comercial y Jorge lo rechaza así —«parece que les quiero vender algo y no que puedo encajar en lo que
  hacen»—. El orden es siempre **ellos** (qué hacen y qué se vio de ellos) → **tú** (qué has construido)
  → **el encaje como conclusión en primera persona** («creo que podría encajar en un equipo como el
  suyo») → una micro-petición. Un párrafo que empiece por «puedo ayudarles con…» está mal aunque el
  resto sea perfecto: suena a consultoría y el correo deja de ser una candidatura.
- **Primero el producto, después el titular.** Antes de escribir una línea hay que saber qué vende la
  empresa: si no tiene software propio (un MSP de redes y servicios gestionados), no hay puesto de
  móvil que ofrecer y el correo se replantea como automatización y herramientas internas —o no se manda
  y se guarda la bala para una casa que sí haga apps—. Y si hay vacante, el stack se lee **en el texto
  de la vacante**, no de lo que uno supone: una oferta de Miami que Jorge daba por Kotlin pedía C#,
  React, TypeScript, Node, Dart y Flutter, y no mencionaba Kotlin en ninguna línea.
- **Validar antes de redactar.** Cada dato que va en el cuerpo —nombre, cargo, correo, qué apps tienen y
  en qué están hechas— se comprueba contra fuente primaria antes de escribir la carta, y lo deducido se
  queda fuera del texto aunque se use en la conversación. Corregir después de enviar cuesta un correo
  quemado; el orden es siempre investigar → validar → redactar.
- **«Encajo» sin prueba es una opinión**, y la de un desconocido no se contesta. En una empresa que
  mantiene apps vivas —versiones viejas, varias tiendas, cuatro apps en producción— el argumento es el
  **mantenimiento**: publicar, actualizar y migrar sin romper lo que ya funciona. Un recién graduado no
  lo tiene.
- **El stack se nombra con la puerta abierta, no se esconde.** Una agencia o un MSP vende «móvil», así
  que el titular útil es «desarrollador Android» **más** una cláusula de adaptabilidad: «trabajo sobre
  todo Kotlin nativo, y también he tocado Flutter y JavaScript, así que me adapto a lo que ya usan
  ustedes». Jorge prefiere presentarse como Android y no cerrarse, y esa fórmula es la que manda:
  nombra el fuerte sin prometer el resto. Omitir el stack entero «para dejar una segunda conversación»
  no funciona —un correo sin stack se lee genérico y no da motivo para contestarlo— y escribir «básico»
  de lo que se ha tocado resta. Si se nombra Flutter, hay que poder enseñar una pantalla hecha en
  Flutter; si no, se calla.
- **Antes de escribir, saber en qué están hechas sus apps** (skill `apk-triage`). Se decide con eso el
  orden del correo, no con lo que uno preferiría: si sus apps son Flutter y React Native, **Kotlin deja
  de ser el titular** y el párrafo de Flutter/JS sube al centro, porque es el idioma de su casa; si son
  nativas, se queda donde estaba. Medido en una casa pequeña: de tres apps, dos eran Expo y Flutter y
  ninguna Kotlin, y su web no lo decía por ningún lado.
- **La distancia suma** en una empresa de servicios con clientes en la ciudad: barrio y tiempo medido
  con una ruta real, nunca a ojo. Y no deducir el barrio de Jorge por la dirección de la empresa.
- **Cierre con salida fácil**: «si no es el momento, dímelo y no te doy más la lata» consigue más
  respuestas que una pregunta abierta, porque contestar deja de comprometer a nada. Con una
  micro-petición detrás («¿te mando el CV?») se gana el segundo mensaje gratis.
- **Nada adjunto en el primer correo.** El CV se ofrece, no se envía: el adjunto se lee como candidatura
  en masa y se contesta con un «gracias, lo tendré en cuenta».
- **Asunto concreto** (puesto, ciudad, stack), nunca «contacto» ni «candidatura». Y cuando la empresa
  no hace la tecnología de uno, el asunto no puede nombrarla: un MSP de redes recibió «Developer in
  Miami — Android and automation» y Jorge lo llamó «un mojón, yo lo que estoy buscando es trabajo».
  Antes de escribir, comprobar qué vende la empresa y si su vacante lista el stack; si no lista Kotlin,
  el titular es el que sí piden (`Application: developer — automation and internal tools`).
- **Si hay vacante abierta, el asunto lo dice**: `Application: <puesto> — <ciudad>`. Se aplica primero
  por su ATS y el correo va el mismo día al que decide en ingeniería, para ponerle nombre a la
  candidatura. Y si la oferta pide un stack que él no tiene (C#, Flutter), se admite en una línea
  («C# y su backend los estaría aprendiendo, y prefiero decirlo») en vez de fingir: en una vacante real
  el reclutador ya tiene el texto delante.
- **Escalera sin repetir canal**: correo → a la semana, WhatsApp al número que publican → a la semana
  siguiente, LinkedIn del CEO → se deja. Tres canales es constancia; el cuarto es acoso.
- **Se entrega en un bloque copiable, no en prosa.** Jorge pide «dame el correo completo para copiarlo»
  y lo pega tal cual: un solo bloque con `To:`, `Cc:`, `Subject:`, `Attachment:` y el cuerpo debajo, sin
  una sola frase de explicación dentro. Las notas —qué cambió y por qué, qué falta— van **fuera** del
  bloque; un cuerpo partido por comentarios le obliga a recomponerlo a mano y es donde se cuelan las
  erratas.

Esqueleto que Jorge aprueba: cinco párrafos y unas 120 palabras. Saludo con su nombre de pila y
tratamiento de usted; quién es y qué vio («Vi en Google Play que mantienen A, B y C, y que el equipo de
desarrollo está aquí, en Miami»); trayectoria en una frase con cifras exactas —una app publicada, otra
en pruebas cerradas, portfolio—; stack con la cláusula de adaptabilidad; y «creo que podría encajar
bien con su equipo» con la micro-petición detrás («¿Se lo paso y, si le encaja, hablamos diez
minutos?»). Los nombres de sus apps, escritos bien: es lo que separa el mensaje de una plantilla.

## Cuando contestan

La respuesta de un jefe de desarrollo en una casa pequeña suele ser cálida y sin promesas: «mándame el
currículo, no te prometo nada, dime con quién estás trabajando o si estás freelance». Son dos preguntas
y un aviso: se contestan las dos y **no se reacciona al aviso** —agradecerlo o justificarse suena a
urgencia—.

- **«Estoy en freelance»**, con fechas exactas y sin relato del hueco: «desde enero de 2025 trabajo por
  mi cuenta; antes estuve en el equipo de Android de XETID hasta enero de 2025. Estoy disponible para
  empezar cuando haga falta». Si no lo dice él y el entrevistador lo busca, parece que lo escondía;
  dicho por él, es un dato.
- **El CV se adjunta dentro de la hora siguiente**, no se enlaza. A un interlocutor hispanohablante se
  le mandan **los dos PDF**, con una línea: «en español y en inglés, por si lo necesita pasar
  internamente». El español lo lee él; el inglés existe para que el CV circule hacia un cliente
  americano o un contrato federal sin tener que pedirlo.
- **Ofrecer la visita** cuando la empresa está cerca: quince minutos en persona con el jefe de
  Desarrollo valen más que veinte correos en un negocio que atiende clientes en la ciudad.
- **Registrar la respuesta** con `track.py update <id> --estado ... --notas ...` y anotar en el dossier
  qué pidió. Un hilo contestado sin apuntar es un hilo que se pierde.
- **Una visita al perfil es señal, no respuesta.** Cuando salta «alguien de <empresa> vio tu perfil», se
  mira el cargo antes de actuar: si es de ingeniería o el fundador, el hilo se deja quieto —ya tiene el
  correo—; si es de reclutamiento, tres líneas ofreciendo el PDF; si no tiene cargo claro, es una
  herramienta de rastreo y no se hace nada. Y se aprovecha el minuto para que el titular y los destacados
  del perfil digan lo mismo que la candidatura.
- **El seguimiento de un hilo tibio va a los siete días, no al lunes siguiente.** Si contestó una vez y
  luego calló, se escribe el mismo día que se cumple la semana —jueves por la tarde— y el WhatsApp al
  número publicado se deja para el viernes de 9 a 10, que es cuando un jefe de desarrollo mira el móvil
  antes de entrar en reuniones. Esperar al lunes convierte siete días en once y el hilo se enfría.
- **El seguimiento pregunta si llegó, no vuelve a presentarse.** Se responde al mismo hilo (`Re:` del
  asunto original) con tres o cuatro líneas: el contexto en una frase —«por si se quedó entre el correo
  de esos días»—, **una sola pregunta** («¿te llegó el CV?») y la firma. Nada de disponibilidad, de
  ofrecer una llamada ni de repetir el stack: quien contesta ya sabe para qué se escribió, y repetirlo
  convierte el seguimiento en una segunda candidatura. Tampoco un «¿alguna novedad?» a secas, que se lee
  como presión y no da nada que contestar. Si el mensaje anterior quedó en una línea seca, se completa
  con la frase de contexto; no se alarga con argumentos.
- **Los seguimientos de empresas distintas no compiten entre sí.** No se retrasa un correo a la empresa A
  «por ver si contesta B»: son procesos independientes y el silencio de una no mejora la otra. Lo que sí
  se escalona es el mismo hilo: un correo, un WhatsApp a la semana, LinkedIn del CEO a la siguiente y
  después silencio hasta que pase algo.
- Si propone día y hora, se acepta el primero que dé.

## Cuando el ánimo se cae

Estudiar en voz alta le puede provocar pánico: dos años sin nómina pesan más que cualquier plan. En ese
momento **no se abre un frente nuevo** ni se le repasa lo que le falta.

- Nombrar lo que es real: dos años sin nómina no son dos años sin trabajar —apps publicadas, un
  multi-módulo de once mil líneas, portfolio, factory—. El hueco se explica en treinta segundos y no es
  un veredicto.
- Dejar todo aparcado y ofrecer **una** acción pequeña y opcional, diciendo explícitamente que puede no
  hacer nada hoy.
- No prometer que la primera entrevista saldrá bien: la primera duele y a la décima hay callo. La
  honestidad calma más que el ánimo.

## Antes de dar acceso al código

Cuando Jorge ofrece acceso a su GitHub, comprobar primero qué es público: `api.github.com/users/<user>/repos`
responde sin token y suele bastar.

**Y se comprueba antes de rellenar el formulario de una plataforma, no cuando ya está enviado.** Mercor
(y Alignerr, micro1) piden en el alta «Name», LinkedIn, «GitHub profile», «top repositories you maintain»
y «repositories you contributed to», 500 caracteres por campo. Con 34 repos y uno solo público, la
respuesta honesta suena a nada y el revisor lo ve en un clic. Antes de enviar: elegidos **tres** —el
proyecto móvil, el pipeline de agentes y el portfolio—, revisar el historial en busca de claves, README
en inglés con stack, arquitectura y cómo ejecutarlo, licencia MIT, y publicarlos. Media hora, y cambia
lo que ve el revisor. Cómo limpiar el historial si tiene `.env` o claves: la skill `github` trae el
procedimiento completo de publicación de un repo que era privado. La respuesta del formulario nombra
repos que existen y son públicos, con lo que se hizo en cada uno; nunca cifras de estrellas ni métricas
inventadas. Para repos privados, token *fine-grained* de solo lectura (Contents y
Metadata read-only, caducidad 90 días), en `~/.hermes/.env` con permisos 600; además sube el límite de
60 a 5.000 peticiones/hora.

Y de paso, auditar lo que hay expuesto: un `.env` versionado en un repo público con una clave de API
real obliga a sacarlo del índice y **rotar la clave**, porque ya está copiada. Que el `.gitignore` lo
mencione no borra el pasado.

**Pero no se exige rotar sin mirar antes si la clave está viva, ni se reescribe el historial por una
clave muerta.** El orden, con las tres comprobaciones que deciden:

1. **Visibilidad del repo** (`api.github.com/repos/<user>/<repo>` → `private`): un `.env` en un repo
   público lleva expuesto desde el primer push, no desde hoy.
2. **¿La clave funciona?** Una petición autenticada contra la API del servicio: 401/403 significa
   revocada o caducada, y entonces no hay nada urgente que rotar. Sale más barato probarla que alarmar.
3. **¿Están abiertas las reglas de la base de datos?** `google-services.json` y la URL de Firebase son
   **identificadores públicos por diseño**, no credenciales: el secreto son las reglas. Se prueba sin
token —`GET <db>/.json?shallow=true` y un `PUT` a un nodo de prueba— y ambas deben responder 401. Si
deniegan, el repo puede ser público sin más consecuencia que la estética.

Sacarlo del índice (`git rm --cached .env`, `.env` al `.gitignore`, commit) y **confirmar contra el
remoto, no contra el working tree**: `api.github.com/repos/<user>/<repo>/contents/.env?ref=<rama>` tiene
que dar 404 en las ramas que existan. Dos trampas de ese paso: un `git pull --rebase` descarta tu commit
sin avisar cuando el cambio **ya está upstream** (dice «patch contents already upstream» y no se perdió
nada), y el `push` por HTTPS sin token en el remoto falla con «could not read Username» — ahí se empuja
desde su máquina o se configura el remoto con el token, no se insiste. Reescribir el historial para
borrar el fichero se justifica con una clave viva; con una caducada solo rompe las copias clonadas.

## La tarjeta del EAD: escribir ya, no esperar al plástico

Jorge pregunta cada vez que avanza el trámite, así que la respuesta es una regla y no un caso: **con la
aprobación se escribe; la tarjeta solo hace falta para firmar el I-9 el día de la oferta**. Entre el
primer mensaje y una oferta pasan semanas, y esperar al plástico regala un mes de nada («producida» =
aprobada; el envío es de 1 a 3 semanas).

- En el mensaje **no se menciona el trámite**. Si preguntan: «Sí, estoy autorizado para trabajar en
  EE. UU. La tarjeta física está en camino.» Nunca «en trámite», «pendiente» ni fechas.
- Para disponibilidad se contesta con lo que quiere («puedo empezar en dos semanas»), no con lo que le
  falta.
- **Cuándo enviar**: jueves por la tarde o viernes de 8:00 a 9:30; nunca viernes después de las 15:00
  (el peor hueco de la semana). No esperar al lunes: un WhatsApp de tres líneas se lee el mismo día, y
  el lunes conviene que caiga el **seguimiento** por correo a la misma persona, no el primer mensaje.

## Ingresos puente mientras sale la entrevista

**El chat va corto.** Jorge corta cuando la respuesta se alarga («estás escribiendo demasiado, eso gasta
tokens, sé más conciso»). Un dossier o una respuesta de estrategia son el veredicto, dos o tres números y
la acción siguiente; el detalle y las fuentes van al fichero de `data/` o al documento, y se ofrecen, no
se vuelcan. La excepción es el bloque copiable (correo, asunto, formulario), que va entero porque él lo
pega tal cual.

**Una plataforma cobrando vale más que cinco onboardings a medias.** El onboarding de estas plataformas
no se paga —2-5 h de evaluación y entrevista por plataforma antes del primer dólar—, así que se hace una,
se cobra, y solo entonces la siguiente. Dos horas al día como techo mientras dure la búsqueda: la métrica
de la semana son candidaturas enviadas, no horas facturadas.

**Dinero real por plataforma** (verificado nov-2026, para no prometer de más): Alignerr es de **Labelbox**,
paga semanal por Stripe o PayPal y su banda típica es **30-140 $/h con mediana ~60 $/h** —el «80 $/h» de
su portada es el techo—; los proyectos de **código** pagan muy por encima de los de *generalist* (18-25
$/h), así que se pide explícitamente proyecto de revisión de código en vez de aceptar el primero que
llegue. Mercor anuncia **80-200 $/h** para ingenieros y micro1 ronda **71 $/h** de media; ambas filtran
con entrevista grabada por IA. Y sin **cuenta bancaria y W-9** se puede hacer el onboarding pero no
retirar: el alta se planifica cuando el banco esté abierto, no antes.

**La tarifa que vale es la mediana de las vacantes abiertas, no la de la portada.** El orden medido en
sus propios tablones (nov-2026, 2.971 vacantes): **G2i** lidera en código (~150 $/h), luego **Mercor
~79 $**, **micro1 ~70 $**, **Alignerr ~60 $** con el mayor volumen (503 vacantes, 121 de código);
**Outlier ~19-25 $** es la peor de la lista y la que más se ofrece primero. Debajo, volumen sin tarifa
útil: OpenTrain, Meridial/Invisible (~36 $), Handshake, Welocalize (~28 $), Lilt, RWS, Appen CrowdGen,
Mindrift, Sigma, Aptura. Fuera de la liga de código pero válidas para variedad: Prolific (estudios) y
UserTesting (~10 $ por test de 20 min). Con eso la cartera son **tres altas, no diez**: G2i, micro1 y
Alignerr, con Outlier de relleno cuando la cola se vacía — nunca al revés.

Plan declarado por Jorge para cuando tenga la tarjeta: **DataAnnotation.tech**, primero la prueba general
y luego la de desarrollo. Es real (corre sobre Surge AI, gratis, paga por PayPal), pero **la aceptación
ronda el 2,6 % y hay un solo intento**, y su vía de código está sesgada a Python y JavaScript —Kotlin no
basta para ese test—. Por eso no se plantea como apuesta única: la misma tarde se solicitan Outlier,
Mercor, Alignerr, Mindrift y Handshake AI, que hacen el mismo trabajo con menos lotería.

Dos advertencias que hay que dar sin adornos: las pruebas se pueden hacer antes de tener la tarjeta
(no son trabajo pagado), pero **no se factura hasta estar autorizado**, y el acceso puede caducar sin
uso, así que se hacen cuando la tarjeta esté cerca. Y es ingreso puente, no carrera: la disponibilidad
de tareas oscila y un mes pueden ser 300 dólares y otro 40. No sustituye a la búsqueda de Android.

Dos cosas hunden la prueba y no tienen nada que ver con programar: **usar traductor o IA** —la prueba
evalúa justo la naturalidad de la escritura, así que es el examen, no una ayuda— y **presentarse con los
datos de otra persona** —el nombre tiene que coincidir con el W-9 y el PayPal, y las cuentas cruzadas se
detectan; el intento legítimo sigue disponible porque la cuenta va por identidad—.

**Outlier no se juega a un solo intento, pero se juega hablando.** Su cualificación es **por proyecto**
—onboarding de cuenta, luego tareas de evaluación de ese proyecto, y si se falla se opta a otro— y eso lo
hace más seguro que DataAnnotation. Lo que cambia el cálculo es otro detalle: **la pantalla graba cámara y
micrófono y obliga a razonar en voz alta** («think out loud») para verificar identidad y autoría. Para Jorge
es el filtro de verdad, porque leer y escribir se le dan bien y hablar es su punto débil; se prepara con
cuatro estructuras de frase, no con gramática. Y la entrada es fácil pero el trabajo no: lista de espera de
días a meses y revisiones de calidad que sacan de un proyecto, así que van dos plataformas en paralelo, no
una.

Dos bloqueos que aparecen el primer día, y ninguno es de programar. **La prueba grabada no arranca sin permiso de sistema para el navegador**: se comprueba primero abriendo la app de Cámara del sistema (si ahí falla, el problema no es el sitio), después el ajuste global del navegador —«Don't allow sites to use your camera» deniega sin preguntar aunque se autorice el sitio— y por último el escudo de webcam del antivirus, que bloquea igual y sin avisar. **La configuración de cobro exige SSN y cuenta bancaria**, así que las pruebas se hacen mientras tanto y el W-9 se completa cuando llegue el número; en la cita del SSN se pide el número el mismo día para el I-9/W-9, porque la tarjeta tarda semanas y el número no. Si la tarjeta no llega en el plazo que publica la agencia, el procedimiento (teléfono, guion, duplicado gratis y formulario de contacto) está en la skill `tramites-eeuu`.

**Las cuentas, para que no se venda humo:** diez horas diarias de lunes a viernes más el fin de semana son
~242 h/mes, y a 50 $/h serían ~12.000 $ brutos — pero las horas facturables no dependen de él (cuando el
proyecto se acaba, la cola se vacía). El mes realista son **2.500-4.500 $ brutos**, menos un 20-25 % de
impuestos de autónomo. De ahí la regla que él mismo aceptó: **es el suelo que quita la urgencia, no el plan**.
Se trabaja hasta cubrir el mínimo de vida, en la franja mecánica del día, y la semana se mide por
candidaturas enviadas —no por horas facturadas.

**El proyecto que te asignan no siempre es de código, y eso cambia lo que vale.** Outlier reparte por
proyecto y muchos son de *bench* —describir imágenes, comparar pares, puntuar conversaciones de voz—: se
cobra, pero no deja entregable, no cuenta como ingeniería en el CV y la cola se vacía sin aviso. Se piden
explícitamente proyectos de evaluación de código. Y cuando la entrevista de IA contesta «todos los
entrevistadores están ocupados», es **cola de concurrencia**, no rechazo: se reintenta en hora valle, en
Chrome de escritorio y sin VPN. Cartera de plataformas, enlaces de alta y tarifas medidas por plataforma:
`references/ingresos-puente.md`. Las dudas de 1099 no se contestan de memoria: van al departamento
`impuestos`, que cita el IRS y devuelve preguntas para el CPA.

Tarifas, procesos por plataforma, orden de ataque y cómo se hace la prueba: `references/ingresos-puente.md`,
que también trae el **puente presencial** —portería, recepción, mantenimiento en el propio edificio— con la
cadena para averiguar quién contrata, la licencia que exige cada puesto y las tarifas de Kendall, y el
**puente de soporte IT** —help desk y desktop support en hospitales, universidades y MSP— con el CV
reetiquetado, los laboratorios que cierran el hueco de A+/Intune, la API de Workday para sacar sus vacantes
y las respuestas del formulario (salario actual `0` si no ha habido nómina). Y el **puente de oficina
back-office** —data entry, archivo clínico, unit clerk, facturación— para cuando pide trabajo sin atención
al público porque el inglés no es fluido: qué títulos sí y cuáles son mostrador disfrazado, las agencias de
Kendall con dirección y teléfono, los dos hospitales del área y el CV de oficina que no lleva Kotlin.
Los **formatos de pregunta** del test —eficiencia de una función, ordenar pseudocódigo, comparar dos
respuestas, ejercicio de código con un doc publicado— y cómo se resuelven cada uno: sección «Responder los
ítems de la prueba» de la skill `ingles-nativo`, con su referencia del ejercicio de código.

## Cuánto tarda (para no vender humo ni hundirle)

La pregunta vuelve cada pocas semanas. Se contesta con tres escenarios y con las variables que los
mueven, nunca con una fecha única:

- **Optimista, 2-3 meses**: alguna de las empresas pequeñas de la zona convierte en algo pagado —aunque
  sea por proyecto— y aparece la referencia estadounidense que cambia el resto de conversaciones.
- **Realista, 4-6 meses**: es lo que tarda un desarrollador con tres años y buen portfolio en su primer
  empleo en EE. UU. La cuenta: 120-250 candidaturas serias, 3-5 % de respuesta en frío y 15-20 % en
  contacto directo, 8-15 conversaciones, 3-4 entrevistas técnicas y una oferta.
- **Pesimista, 8-12 meses**: si el inglés hablado sigue siendo el cuello de botella y las candidaturas se
  quedan en portales.

Las tres palancas, en orden de efecto: **volumen** (10-15 candidaturas por semana más 2-3 contactos
directos; con cinco por semana el escenario realista se convierte en el pesimista), **inglés hablado**
(cada mes sin practicar en voz alta añade un mes al calendario) y **una referencia de EE. UU.** (un
proyecto para una empresa de Miami convierte el CV de inmigrante sin historial en profesional local, y
vale más que cualquier curso).

Y la frase que ordena la expectativa: **el primer trabajo no va a ser el bueno**. Es una empresa pequeña
de Miami, 65-90 k, con tareas que no emocionan; su función es dar el historial que hace que la segunda
búsqueda sea otra cosa —con reclutadores llamando a él—. La primera búsqueda es la cara; la segunda es la
normal.

## Banderas rojas en una oferta

- **La tarifa por hora de un contrato W2 no se compara con un salario: se convierte.** 50 $/h son ~104 k
  brutos si se trabajan 2.080 horas, pero sin PTO, sin festivos pagados y sin seguro el equivalente real
  cae a **85-95 k**. Se hace la cuenta antes de celebrar la cifra, y se pregunta por duración y
  conversión a fijo en la primera llamada: un contrato de seis meses con tasa de conversión baja es un
  trabajo de seis meses, no un empleo.
- «Senior» con 8+ años y salario sin publicar → suele ser una vacante de reciclaje.
- Consultora que pide SSN y cuenta bancaria antes de la entrevista.
- «Unpaid trial project» de más de 2 horas.
- Staffing que no dice el cliente final ni el rango por hora en la primera llamada.

## Qué se guarda

- `data/postings.jsonl` y `data/seen.json` — lo ya visto, para no repetir.
- `data/applications.jsonl` — una línea por candidatura; es la fuente de verdad del pipeline.
- `data/companies.csv` — empresas objetivo con teléfono y web, para el correo en frío.
- `data/perfiles.csv` y `data/perfiles.md` — qué hace cada empresa y su encaje. El `.md` es el dossier
  curado (13 agencias de apps, 4 de producto, 10 reclutadores técnicos); `perfiles-auto.md` es el
  volcado sin revisar y tiene ruido (agencias de modelos, SEO) que no hay que citar.
- `data/careers.jsonl` — resultado de revisar la web de cada empresa en busca de ATS y vacantes.

Método de encaje: primero se clasifica el negocio (agencia de apps / producto / reclutador / servicios
web) y solo después se suman señales técnicas. Puntuar «menciona Android» sin eso hace que un
reclutador o una agencia de modelos puntúe más alto que una agencia de apps.

Cada sesión deja, si hay algo que decidir, una nota en `runs/<fecha>.md`.
