# Investigar una empresa antes de escribirle

Cuándo: Jorge dice «investiga esta empresa» y hay que decidir si merece una carta, qué contarle y a
quién. El resultado es un dossier en `data/<empresa>.md` más una fila en `companies.csv`, nunca un
párrafo suelto en el chat.

## Fuentes, en orden de rentabilidad

1. **Web propia y subdominios.** `security.`, `marketing.`, `portal.`… revelan líneas de negocio que la
   home esconde. Leer también `/about-us`, `/software-development`, capability statement y el aviso de
   privacidad (dice qué datos tratan y con qué proveedores).
2. **Tiendas de apps.** Es el paso que todo el mundo se salta y el que más cambia el veredicto (abajo).
3. **Google Places** con `places.reviews` en el field mask: cinco reseñas reales dicen quién es el
   cliente, de qué sector y si el trabajo es soporte o software.
4. **LinkedIn sin cuenta**, vía buscador (`web_search("<empresa>" site:linkedin.com)`): los snippets traen
   plantilla y variación interanual, facturación estimada, año de fundación, ejecutivos, reparto por
   departamento, y sobre todo **de dónde viene su gente** (talent sources/alumni).
5. **Agregadores de actividad**: MSP Signal, Datanyze, RocketReach, Bouncewatch. Dan «0 vacantes en 90
   días», tendencia de plantilla y cifras alternativas de facturación.
6. **Registros sectoriales**: capability statement (UEI/SAM/NAICS/CAGE), NENA para revendedores de VoIP,
   registro estatal de sociedades. La página del registro se pide **por buscador, no por HTTP**: Sunbiz
   responde 403 a `curl` y challenge de Cloudflare al navegador, pero `web_search('site:sunbiz.org
   "<empresa>"')` devuelve el detalle en el snippet con **número de documento, FEI/EIN, fecha de alta y
   estado**, y con ese número se arma después la URL del detalle. Igual con los agregadores que copian
   registros (bizapedia, bizprofile, bisprofiles): el snippet es el dato, no hace falta abrir la página.
7. **`/terms` y `/privacy`**: es donde aparece la **razón social exacta**, la dirección completa y, muy
   a menudo, la **entidad que factura** y las sociedades hermanas. En un estudio pequeño eso destapa
   una segunda LLC que no está en la home y que además es dueña de un producto propio — señal de que el
   negocio tiene dos patas y de quién manda.
8. **Respuestas a RFP en portales de compras públicas.** Una empresa que puja contratos (sector público,
   educación, cooperativas de compra) sube su propuesta en PDF al portal del comprador, y ese documento
   es la mejor tabla de contactos que existe: nombres, cargos, correos, teléfonos **directos** de cada
   persona del equipo, más FEIN, CAGE/SPIN, años en el negocio y número de oficinas. Se encuentra con
   `web_search("<empresa>" RFP response filetype:pdf)` o `"<empresa>" proposal pdf <portal de compras>`,
   y el propio PDF confirma la dirección y el `www` de la empresa.
   **Lo que caduca es el buzón, no el dominio**: un RFP de hace cinco años da el dominio correcto con
   certeza y las direcciones con probabilidad. Se dice así al entregar («el dominio es suyo, los buzones
   son de 2021») y la verificación barata es **llamar a su número y pedir el correo de la persona por su
   nombre**; sin llamada, el deducido va en copia y el publicado en el destinatario, hasta que el cliente
   de correo lo confirme (chip de contacto con foto al escribir la dirección en «Para»).

## Tiendas de apps: cómo se comprueba

```bash
# iOS — el catálogo completo del vendedor, no solo una búsqueda por nombre
curl -s "https://itunes.apple.com/search?term=<nombre>&entity=software&country=us&limit=25" \
  | python3 -c "import json,sys; [print(a['trackName'],a['sellerName'],a['bundleId'],a['version'],a['releaseDate'][:10]) for a in json.load(sys.stdin)['results']]"

# Android — existencia por package id: 200 publicada, 404 no
curl -s -o /dev/null -w "%{http_code}\n" "https://play.google.com/store/apps/details?id=<bundle>&hl=en&gl=US"
```

Lectura correcta:

- **No buscar el nombre del desarrollador en el HTML de una búsqueda de Play**: la página repite el
  término buscado y todo da positivo. Solo vale el `details?id=` directo.
- **Bundle que no coincide con el dominio de la empresa** (`com.tercero.*`) = app publicada para un
  cliente bajo la cuenta de ellos: están haciendo móvil de encargo.
- **Instalaciones de 5-10+** no son un fracaso: son apps B2B o internas. Lo que importa es que estén
  vivas (versión y fecha recientes) y qué dominio cubren (VoIP, logística, salud…).
- Versión 0.x en un producto propio = trabajo pendiente de madurar. Es material para la carta.

## De qué está hecha su app (stack real, no el que dice su web)

Saber si su móvil es nativo o multiplataforma cambia el mensaje entero, y no se averigua en la web: se
saca del binario. **Solo para preparar la conversación** —estructura del APK, manifiesto y assets—, nunca
para contarlo: decir «vi en tu APK que usáis Flutter» a quien lleva años construyéndolo se lee como que
le has abierto el cajón. La pregunta se hace igual, como si no lo supieras.

El camino corto (espejos tipo APKPure/APKCombo/Aptoide) **no sirve para apps de 5-10 instalaciones**:
responden 403 por Cloudflare o 404 porque nadie las replica. La fuente fiable es un dispositivo propio:

```bash
adb shell pm path com.empresa.app          # App Bundle: base.apk + split_config.<abi>.apk + splits de idioma
adb pull <ruta>/base.apk app.apk
adb pull <ruta>/split_config.arm64_v8a.apk app-arm64.apk   # las .so viven AQUÍ, no en la base

aapt2 dump badging app.apk | grep -E "^package:|targetSdkVersion|uses-permission:"   # versión, target, permisos
unzip -l app-arm64.apk | grep '\.so'      # huella del framework
unzip -p app-arm64.apk lib/arm64-v8a/libapp.so | strings | grep -oE 'package:[a-z0-9_]+/' | sort | uniq -c | sort -rn | head -25
unzip -l app.apk | grep -E 'assets/(index.android.bundle|app.config|flutter_assets)'
```

| Lo que aparece | Framework |
|---|---|
| `libflutter.so` + `libapp.so` | Flutter (Dart AOT) |
| `libhermes.so`, `libjsi.so`, `libreactnative.so` | React Native |
| `libexpo-modules-core.so` + `assets/app.config` | React Native **con Expo** (el config trae `updates.url` = OTA activo) |
| `libmono.so` / `libunity.so` | Xamarin / Unity |
| solo `libandroidx.*` | nativo Kotlin/Java |

Lectura que sí cambia el acercamiento:

- **Los plugins de Flutter son un currículum.** `sip_ua` + `flutter_webrtc` + `libjingle_peerconnection` =
  softphone SIP real; `msal_flutter` = SSO con Microsoft; `riverpod`/`go_router`/`dio` = un equipo que
  sigue el ecosistema. En RN, `react-native-paper` = Material 2 (no 3), `expo-*` = managed workflow.
- **`targetSdk` distingue quién mantiene qué**: 36 en una app y 35 en otra del mismo equipo dice dónde
  está el orgullo técnico y dónde la deuda.
- **Permisos heredados = deuda medible**: una docena de permisos de *badges* de lanzadores OEM
  (Samsung/HTC/Sony/Huawei/OPPO) más `READ_EXTERNAL_STORAGE` y `USE_FINGERPRINT` obsoletos son una
  librería de notificaciones mal elegida, no una decisión. `MANAGE_OWN_CALLS`, `FOREGROUND_SERVICE_PHONE_CALL`,
  `USE_FULL_SCREEN_INTENT` y sensor de proximidad son lo contrario: softphone hecho con criterio.
- **Con la respuesta, el mensaje cambia, no las preguntas**: si es multiplataforma, la entrada es «dos
  stacks para un equipo de tres cuestan caros, y el nativo se nota justo en las llamadas en segundo
  plano»; si es nativo, se habla de arquitectura; si es Java viejo o Xamarin, la deuda es la puerta.

Límites que no se cruzan: no descompilar lógica, no extraer claves, no llamar a su backend. Mirar la
estructura del binario es investigación; usar sus credenciales o su API no lo es.

## Plantilla y facturación: qué cifra creer

Tres fuentes dan tres números distintos y no todas valen lo mismo:

| Fuente | Qué da | Cuánto creerla |
|---|---|---|
| **Clutch** (ficha de la empresa) | empleados por tramo, tarifa/hora, ticket mínimo, año de fundación, número de reseñas | Estructurado y útil para tarifas y fundación; **el tramo de empleados es un desplegable que rellenan ellos** y va inflado por defecto (10-49 en casi todas) |
| **The Org, ZoomInfo, Prospeo, AeroLeads** | plantilla estimada por señales (1-10, 11-50) | Más honestos en el tramo bajo, y coinciden entre sí cuando la empresa es diminuta |
| **Revenue estimators** (Prospeo, Growjo, RocketReach) | facturación inventada por algoritmo | **No se citan como dato.** Un estudio con proyectos de $20-50k salía con «$85.555» de facturación anual |

Regla: cuando el desplegable dice 10-49 y tres estimadores dicen 1-10, **se cree a los tres** y se dice
por qué en el informe. La facturación se calcula, no se copia: **ticket medio × proyectos al año**, con el
ticket que publica Clutch y la tarifa/hora como ancla. Y se da horquilla, no cifra.

**El «X employees» de LinkedIn no es plantilla: es número de perfiles** que llevan la empresa en su
historial, exalumnos incluidos, y por eso sale siempre por encima de la realidad (159 para una casa que
los estimadores ponen en 40-70). El dato que sí vale de esa ficha es la **banda declarada** (11-50,
51-200) y el reparto por departamento (un departamento de ingeniería de nueve personas en un MSP dice
más que el total). Cuando la cifra del agregador y la banda se contradicen por un factor de tres, se
entrega la horquilla con el motivo, no el número grande.

Señal que no engaña y que cierra la discusión: la **página de empleo propia**. «No open positions right
now — we are not hiring at this time» es la respuesta más útil del dossier: no hay ATS que rastrear, no
hay candidatura que mandar, y el único camino es el mensaje directo al fundador, ofreciendo apoyo por
proyecto en vez de un puesto.

Y si esa misma página trae un apartado de **cómo trabajan con ingenieros** (alcance escrito, demo al
final de cada hito, revisión de código, rendimiento medido, bilingüe desde el modelo de datos), es
material de primera para la carta: se cita **una** de esas prácticas, la que Jorge cumple y puede
enseñar, y se dice que por eso escribe. Copiar tres o cuatro y llamarlas «cómo trabajo yo» se lee como
adulación y se cae al pedirle un ejemplo.

## Si la vacante existe hoy, y dónde

Los agregadores mienten con la ubicación: anuncian «Miami» porque ahí está la oficina o la cuota, no
porque ahí esté el equipo. El ATS de la empresa es la única fuente, y varios son públicos y sin clave:

```bash
# Greenhouse — el <token> es el slug del portal (job-boards.greenhouse.io/<token>)
curl -s "https://boards-api.greenhouse.io/v1/boards/<token>/jobs?content=false" -o jobs.json
python3 -c "import json; [print(j['title'],'|',j['location']['name']) for j in json.load(open('jobs.json'))['jobs']]"

# Ashby
curl -s "https://api.ashbyhq.com/posting-api/job-board/<token>" -o jobs.json
python3 -c "import json; [print(j['title'],'|',j.get('location')) for j in json.load(open('jobs.json'))['jobs']]"
```

Los portales modernos publican la ficha como datos estructurados: `curl` de la URL del puesto y extraer el
bloque `<script type="application/ld+json">` con `@type: JobPosting` da `title`, `datePosted`, `jobLocation`
y la descripción entera en un `json.loads`, sin pelear con 400 KB de CSS y el banner de cookies que dejan el
texto visible ilegible. **El código de estado de la ficha también informa: `200` viva, `410 Gone` cerrada**
—el buscador del portal la sigue listando meses después de retirarla—. Y si el cuerpo dice «siempre nos
interesa conocer desarrolladores de este perfil», no es una vacante: es una cantera abierta, se anota como
pipeline y no se prepara candidatura.

Filtrar por «miami» en la localización y contar. Medido: una empresa con fama de contratar mucho en Miami
tenía 115 vacantes y **una** allí, y era comercial — la ingeniería Android estaba en Boston. Sin esa
comprobación el informe la colocaba arriba por una señal falsa.

Regla: **la vacante se confirma en el ATS y la ciudad también.** Si no hay tablón público, lo que se
escribe es «sin vacante publicada», nunca «probablemente sí».

## Cuando su propia web no carga: el diagnóstico es el dato

Antes de concluir «su web no responde, paso a la siguiente», se interroga la infraestructura: el fallo
dice cosas del negocio y a veces es el mejor gancho del correo.

```bash
# ¿qué certificado sirve el dominio? Si no es el suyo, el apex está mal apuntado
echo | openssl s_client -connect <dominio>:443 -servername <dominio> 2>/dev/null \
  | openssl x509 -noout -subject -dates

# ¿existe portal de empleo? DNS negativo es prueba, no ausencia de dato
for h in jobs careers hiring apply; do printf "%s " $h; getent hosts $h.<dominio> || echo "sin DNS"; done

# ¿dónde vive la web viva? El histórico revela la redirección
curl -s "http://archive.org/wayback/available?url=<dominio>"
```

Lectura:

- **Certificado de otro servicio** (medido: un dominio de marketing sirviendo el certificado de
  `*.us-east-1.es.amazonaws.com`) = el apex apunta a un balanceador que no sirve su web. Quien teclea el
  dominio ve un aviso de privacidad y se va. Es negligencia de operación y, para Jorge, una excusa natural
  para escribir sin pedir trabajo.
- **403 o challenge de reCAPTCHA a `curl`** no significa que la web esté caída: el sitio real suele estar
  en `www1.` o detrás de un WAF, y el navegador pasa el reto. Si ni así carga, se lee el contenido por
  **Wayback** (`https://web.archive.org/web/<timestamp>/<url>`), que además sirve para el stack.
- **Sin DNS en `jobs/careers/hiring/apply`** confirma que no hay portal propio: se pasa al canal directo
  sin gastar una hora buscando el enlace que no existe.

## Stack y vigencia del equipo, desde fuera

- **El HTML archivado delata el stack de marketing**: WordPress con W3 Total Cache o WP Rocket, jQuery,
  Font Awesome, y los identificadores de GA4 (`G-…`), GTM (`GTM-…`) y Google Ads (`AW-…`). Sirve para
  saber qué mantienen, no para presumir de haberlo mirado.
- **El stack del producto se saca de sus propios desarrolladores cuando no hay vacantes.** Sin página de
  empleo ni ofertas, los snippets de LinkedIn de quien trabaja allí publican las tecnologías exactas:
  `web_search('"<empresa>" "Full Stack" developer requirements')` y `'"<empresa>" software engineer'`
  devuelven perfiles con la línea de experiencia («Development in Angular, Phalcon PHP, MySQL, Mongo and
  Docker»). Dos o tres perfiles que coinciden valen más que cualquier «technology stack» de un agregador,
  que lista lo que detecta en la web de marketing —WordPress, jQuery— y no lo que corre en el producto.
  Es la diferencia entre decir «hacen PHP con Phalcon y Angular» y decir «tienen WordPress».
- **La fecha de fin en el historial de LinkedIn es la señal fuerte.** Los snippets de búsqueda traen los
  tramos («CTO — ago 2008 · sep 2024»): un CTO que terminó hace un año deja el puesto vacío o en manos del
  fundador, y eso decide a quién se escribe. Se comprueba igual el cofundador y el COO; dos salidas del
  núcleo en el mismo período es un dato del dossier, no un rumor.
- **El estado «Closed» de un agregador no cierra una empresa.** Medido: Crunchbase marcaba «closed»
  mientras LinkedIn sumaba 118 perfiles activos y el portal de empleo publicaba vacantes. Se cruza con dos
  fuentes vivas antes de citarlo.
- **Ojo con los homónimos de marca.** Un mismo nombre puede ser dos empresas sin relación (una de datos y
  otra de software para concesionarios en el caso medido): antes de atribuir un CTO, un stack o una
  adquisición, confirmar que la fuente habla del **dominio** investigado y no de la marca.

## Si el dominio ya apunta al comprador: la empresa fue adquirida

Es distinto de «la web no carga». Aquí el dominio responde 200 y carga perfecto — pero ya no es suyo.

```bash
# ¿a dónde lleva de verdad?
curl -sSL -o /dev/null -w "%{http_code} %{url_effective}\n" https://<dominio>
# ¿de quién es el certificado que sirve?
echo | openssl s_client -connect <dominio>:443 -servername <dominio> 2>/dev/null \
  | openssl x509 -noout -subject -issuer
```

Medido: un dominio de software marítimo con `CN=*.tritansoft.com` emitido a nombre de otra compañía y
redirigiendo a `ideagen.com/noram/...`. Eso significa **adquisición consumada**, no una web rota.

Qué cambia en el dossier, todo a la vez:

- **El empleador es el grupo**, no la marca local. Se busca «<marca> acquired by <grupo>» para la fecha y
  el asesor de la operación (los bancos de M&A publican la ficha el mismo día).
- **El ATS es el del grupo** y suele ser un portal propio por país: `careers-<grupo>us.icims.com`,
  `careers.<grupo>.com`, Workday. El buscador público de iCIMS puede **redirigir a la web de marketing**
  cuando la consulta no trae contexto: en vez de pelearse con la URL, se buscan las fichas por buscador
  (`site:careers-<grupo>us.icims.com "<ciudad>"`) y se abre la ficha concreta.
- **El hub de EE. UU. no es la oficina histórica.** Medido: la marca conservaba 32 personas en Kendall y
  todo el reclutamiento americano salía de Fort Lauderdale, en ventas y preventa — cero ingeniería.
- **El stack que importa es el del grupo**, y lo que la marca hacía queda como legado.
- **El fundador ya no decide**: se comprueba su LinkedIn (si el puesto actual es otro, vendió) y se busca
  quién firma hoy como responsable técnico. Si el CTO salió el mismo año que la compra, la vacante de
  facto es suya y no hay a quién mandarle un CV jerárquico: se escribe al par técnico que siga dentro.
- **La oficina local del grupo también puede ser un buzón.** Se comprueba en dos sitios: el domicilio que
  declara el registro estatal (un `PMB` —personal mailbox— no es una oficina) y el prefijo del teléfono,
  que puede ser de **otro país** y no solo de otro condado (351 Portugal, 54 Argentina en una ficha de
  Miami). Si además la dirección no aparece en la lista de oficinas del grupo, la ingeniería está donde
  está el centro de entrega y la ciudad del anuncio es solo comercial.

## Cuando no hay comprador: la empresa está muerta

El cuarto estado del dominio. Se distingue en tres comandos y no se confunde con la adquisición ni con
la web rota:

```bash
curl -sSL -A "Mozilla/5.0" https://<dominio> -o /tmp/x.html -w "%{http_code} %{url_effective}\n"
grep -oiE "<title>[^<]*" /tmp/x.html          # ¿de quién es el título que sirve?
dig +short MX <dominio>                        # ¿sigue recibiendo correo?
```

Señales que juntas cierran el caso (medido en una agencia de Miami fundada en 2005):

- **El apex redirige a un negocio ajeno** de otro idioma y otro sector (apuestas, casino, spam SEO).
- **El segundo dominio de la marca está aparcado en el registrador**: la página dice «has been recently
  registered with namecheap.com — discover domains on auction».
- **El blog propio devuelve 402 Payment Required**: dejaron de pagar el servicio.

Acción: **descartar sin escribir**. No hay empresa a la que aplicar, y el buzón `@sudominio` ya va a un
tercero que compró el dominio — un correo ahí es una candidatura perdida o algo peor. Se anota en el
dossier como cerrada, con la fecha del último rastreo de Wayback en el que la web aún era suya (el CDX
lo da: la secuencia de `301` marca el día en que cambió de manos), y lo único que queda por si él quiere
intentarlo es el LinkedIn del fundador, con un mensaje sobre lo que construye ahora —nunca una
candidatura a la marca muerta—.

## Actividad de contratación

Si el agregador dice «0 vacantes en 90 días» y la plantilla encoge, no hay portal que rastrear: la
entrada es referido o mensaje directo. En ese caso la carta **ofrece un problema concreto**, no pide una
vacante. Y si su web no tiene `/careers`, no perder tiempo buscándolo.

## Dónde está el buzón que contesta

La web da el buzón genérico; el que lee una persona suele estar en otro sitio. Todos son fuentes
publicadas por ellos, así que ninguno viola la regla de no deducir direcciones.

- **Bloque «About the developer» de Google Play.** Debajo de la ficha hay correo, teléfono y dirección
del desarrollador, y en una casa pequeña es el correo **de una persona con nombre y apellidos** —el
jefe de desarrollo o quien mantiene las apps—, no `info@`. Se saca con el `details?id=` y un grep,
repetido en todas sus apps (si el dato se repite en las cuatro, es el que mantienen):

```bash
UA="Mozilla/5.0 (X11; Linux x86_64) Chrome/120"
curl -sL -A "$UA" "https://play.google.com/store/apps/details?id=<bundle>&hl=en_US&gl=US" \
  | grep -oE "[a-z0-9._%+-]+@<dominio>\.com|\+1 305-[0-9-]{8}" | sort -u
```

- **`wa.me/<número>` del pie de la web.** Ese es su WhatsApp real: el número del `href`, no el del
`tel:` de la cabecera. Para un MSP es el canal que contestan el mismo día.
- **WordPress: `sitemap_index.xml` → `page-sitemap.xml`.** Da las 20-30 páginas de golpe; recorrerlas
con un bucle y `grep -o "[a-z0-9._%+-]\+@dominio\.com"` encuentra el `mailto:` que no está en la home.
Adivinar `/contact`, `/careers` o `/jobs` gasta llamadas y devuelve 404.
- **Capability statement (PDF).** Si venden al gobierno, el pie trae contacto de procurement con
**nombre, cargo, correo y teléfono**. Ese buzón es para proveedores y licitaciones: sirve para saber
quien manda, no para mandar una candidatura.
- **`dig +short MX dominio`**: MX en Google Workspace o Microsoft confirma que el dominio recibe
correo. No prueba que el buzón exista —nada lo prueba sin enviar—, pero descarta el dominio aparcado.

Regla de orden: al buzón **de una persona** antes que al genérico, y al WhatsApp antes que al fijo.

## Si lo que hay que identificar es un número

Cuando lo que llega es una llamada perdida y no una empresa (`+1 305…`), no hay nombre que sacar gratis y
se dice así en la primera línea. Lo que sí se obtiene, sin pagar:

- **Titularidad técnica**: `whocalld.com/+1<número>` devuelve operador, OCN, *rate center*, estado y
  **fecha de asignación**. Basta para saber si es fijo, móvil o VoIP y desde cuándo existe.
- **Reputación**: `lookup.robokiller.com/p/<número-con-guiones>` da veredicto (allowed/spam), llamadas
  registradas y reportes de usuarios. Cero reportes no es «de confianza»: es «sin historial».
- **Los directorios que dan nombre** (ThatsThem, TruePeopleSearch, 800notes) responden 403/CloudFront o
  exigen pago. No se insiste: se dice que el nombre requiere consulta de pago y qué haría falta.

Dos lecturas que evitan conclusiones falsas: **el rate center no es la ubicación de quien llama** —un
número con central en los Cayos puede marcar por VoIP desde cualquier sitio— y **un número limpio no es
un contacto útil**: sin mensaje no se devuelve la llamada; si era de trabajo, vuelve a llamar o escribe.

## El entregable

Dossier `.md` con estas secciones, en este orden: ficha (razón social, dirección, teléfono, web, año,
plantilla, facturación con las cifras contradictorias y cuál creer, valoración y reseñas), qué hacen de
verdad ordenado por peso del negocio, **productos y apps con versiones y fechas**, dinero y plantilla,
organigrama con nombres y cargos, cómo contratan, encaje a favor / en contra, veredicto, a quién
escribir y borrador del mensaje.

Y la fila en `companies.csv`: estado `prioritaria` y una nota de una línea con el gancho.

## Reglas del veredicto

- Clasificar el negocio **antes** de mirar la tecnología (MSP, agencia, producto, reclutador).
- El sueldo se estima por tamaño y facturación, no por el mercado de la ciudad.
- Decir «trampolín» o «destino» con esas palabras; un informe que no se moja no sirve.
- **Solo correos publicados** (`mailto:`, `/contact`, pie, capability statement, bloque «About the
  developer» de Google Play). Nunca deducir
  `nombre@dominio`, ni siquiera con la pista enmascarada de Datanyze o RocketReach. Si una dirección
  deducida se usa alguna vez, va **en copia** y nunca como único destinatario: sin confirmación del buzón
  (chip de contacto en el cliente de correo, o llamada), el destinatario es el publicado.
- El borrador nombra sus apps/productos por su nombre, propone un problema concreto y cierra con una
  acción barata (una visita, una llamada). No pide trabajo en la primera frase.
- Si el equipo es de la misma procedencia que Jorge (ingenieros formados fuera, equipo en español), eso
  va al informe como ventaja de encaje: no tendrá que explicar su recorrido desde cero.
