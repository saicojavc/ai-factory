# Ingresos puente: plataformas de entrenamiento de IA

Trabajo de contratista (1099) evaluando y corrigiendo salidas de modelos. No es un empleo y no
sustituye la búsqueda: es dinero mientras la búsqueda avanza. Con la autorización de trabajo en mano se
puede facturar; **las pruebas se pueden hacer antes** (no son trabajo pagado), pero no se cobra hasta
estar autorizado.

## Las que existen, y en qué orden hacerlas

| Plataforma | Pago | Entrada | Notas |
|---|---|---|---|
| **DataAnnotation.tech** | 20-40 $/h; coding hasta 150 $/h | **Un solo intento**, aceptación ~2,6 % | Test general + test de código (Python/JavaScript). La que mejor paga y la única que no perdona un mal día |
| **Outlier** (Scale AI) | coding hasta 50 $/h; otros 15-27 $/h | Onboarding abierto | Pago semanal por PayPal/AirTM. El de más volumen de trabajo |
| **Alignerr** (Labelbox) | 40-120 $/h en revisión de código | CV + pruebas por rol; algunos piden entrevista con su IA | La que mejor encaja con un perfil Android: pide CV y evalúa código |
| **Mercor** | tarifas altas por rol | **una entrevista con IA** reutilizable en todas sus ofertas | El embudo más eficiente: se hace el trabajo una vez |
| **Mindrift** (Toloka) | coding 32-90 $/h | abierto | **Paga por tarea aprobada, no por hora**: la tarifa publicada no es lo que se cobra |
| **Handshake AI** | hasta 120 $/h en roles expertos | abierto | Hay disputas de pago documentadas: entrar sí, depender no |
| **Prolific** | 8-15 $/h | inmediato | Estudios académicos; sirve para el café, nada más |

Orden: **DataAnnotation** (descansado, a primera hora) → **Outlier** (rápido, para tener algo hecho) →
**Alignerr** (pide CV) → **Mercor** (su entrevista es hablada: con el inglés algo calentado) → Mindrift y
Handshake si queda energía.

## Las tres reglas que deciden si entras

1. **La prueba evalúa cómo escribes en inglés, no si sabes inglés.** Es literalmente el producto que
   venden. Un texto pasado por traductor se reconoce —frases más largas de lo normal, giros calcados del
español, preposiciones raras— y con IA es rechazo automático. Se escribe **claro y corto**: frases
   simples y correctas puntúan más que ambiciosas y torcidas. Y se practica **antes**, no durante: tres
textos de 250 palabras sin ayuda sobre temas que ya domina.
2. **Identidad propia, siempre.** El alta pide W-9/W-8BEN y paga por PayPal: si el nombre del test no
   coincide con el del cobro, el pago se bloquea. **Sin SSN no hay W-9**, así que la configuración de cobro
   espera: en la cita del SSN se pide el número el mismo día para el I-9/W-9 (la tarjeta tarda semanas, el
   número no), la cuenta se abre con SSN, pasaporte y comprobante de domicilio, y para cobrar **ACH antes
   que PayPal** —sin comisión y sin cambio de divisa—. Y las cuentas cruzadas se detectan por correo, IP,
   dispositivo y método de pago: un intento con datos de otra persona no es un atajo, es un bloqueo
   permanente —y deja el intento legítimo intacto, porque va por identidad, no por dispositivo.
3. **El silencio es la respuesta normal.** Varias no contestan nunca y eso no es un rechazo: es cómo
   funcionan. Por eso se hacen cinco, no una.

## Cómo se hace bien la prueba

- Portátil, conexión estable, **sin VPN**, en el mismo equipo que se usará para trabajar.
- Leer las instrucciones dos veces y respetar el formato al milímetro: muchos suspensos son de forma
  (número de ejemplos, plantilla, longitud), no de conocimiento.
- Nada de IA ni traductores. Ni en el test ni en las tareas.
- Guardar lo que se envía: si aceptan, la primera tarea suele ser repetir el ejercicio con otro ejemplo.
- El test de código de DataAnnotation va en **Python y JavaScript**, no en Kotlin: dos tardes leyendo y
ejecutando código de esos dos lenguajes, no escribiéndolo de cero.
- Su FAQ menciona **proyectos multilingües** para quien tiene fluidez nativa en otros idiomas: un perfil
  bilingüe español/inglés tiene menos competencia ahí que en el general.

## Cuando la prueba usa tu propio repositorio

Alignerr y otras piden **conectar el GitHub**, evaluar el modelo contra tu código, hacer una entrevista
con IA y luego preguntas sobre el proyecto. Es su flujo normal, no una señal rara — y es la prueba que
mejor le va a Jorge, porque su código real es su mejor argumento.

- **Conectar «Only select repositories», nunca «All repositories»**, y hacerlo cuando el repo esté
  limpio: sin `.env`, sin claves vivas, con README que explique la arquitectura y sin `TODO`,
  `prueba2` ni código comentado en los ficheros principales. Un modelo que evalúa código también lee los
  mensajes de commit.
- **La entrevista con IA pregunta por decisiones, no por sintaxis**: por qué esa modularización, qué se
  probó sin emulador, qué se haría distinto hoy. Cuatro respuestas preparadas con hechos propios (módulos,
  ficheros del dominio, reglas de la base, qué falta) y una regla: lo que no se hizo, se dice — estos
  modelos detectan el relleno y la exageración.
- **El dinero se confirma antes de invertir horas**: tarifa, horas estimadas y si la evaluación se paga.
  Alignerr paga **por tarea aprobada**, no por tiempo: hay proyectos con tres horas de entrevista que no
  liquidan nada. Sus cifras de nov-2026: rango 30-140 $/h, **mediana ~60 $/h**, pago semanal por Stripe o
  PayPal — el «80 $/h» de su portada es el techo, y los proyectos *generalist* están muy por debajo.
  Mercor anuncia **80-200 $/h** para ingenieros con una entrevista de IA reutilizable; micro1 ronda 71 $/h
  de media. Pedir los proyectos de **revisión de código**, no los de redacción.

## El alta de Alignerr, en orden (no hay «paperwork» que descargar)

Cuando Jorge pide «el PDF del paperwork», la respuesta correcta no es un documento: **su contrato se firma
dentro de la app y los datos fiscales se meten en Stripe Connect** durante el alta de cobro. Lo único que
es un PDF es el **W-9 del IRS** (`irs.gov/pub/irs-pdf/fw9.pdf`), que se rellena como *individual/sole
proprietor* con el SSN en la casilla 3 — y si Stripe lo pide en pantalla, se completa ahí y no se manda por
correo.

Secuencia real: alta → solicitud de proyecto → **verificación de identidad (Persona)** → **contrato en la
app** → **formación de seguridad** → *billing* (Stripe o PayPal) + background check → Discord → proyectos.

- **Lo que se puede hacer sin SSN**: identidad, contrato, formación y Discord. Lo que no: background check
y cobro. Así que los días de espera no son muertos.
- **Ningún proyecto antes del cobro configurado.** Los proyectos se quitan y se reasignan; las horas
trabajadas sin Stripe/PayPal pueden quedarse sin liquidar.
- **«Completa el onboarding para tener acceso a proyectos» no es «tienes un proyecto»**: las invitaciones no
  llegan en tiempo real y los proyectos son competitivos. Se aplica a varios a la vez y se mantiene Discord
  abierto, que es donde se anuncian antes.
- **Un proyecto sin prueba inicial es normal**: el filtro se hace por perfil y la calibración llega dentro,
  con las primeras tareas. Ahí las diez primeras entregas son la entrevista: guías leídas y tareas cortas y
  limpias, porque lo que paga es la aprobación, no el volumen.

## Outlier en concreto

- **No es un examen único.** Onboarding de plataforma (cuenta y verificación de identidad) → **cualificación
  por proyecto** (leer las guías y hacer tareas de evaluación) → trabajo real. Suspender una cualificación no
  cierra la plataforma: se opta a otro proyecto. Ahí está la diferencia con DataAnnotation.
- **30-90 minutos** de onboarding según su FAQ, y la cualificación inicial no siempre se paga.
- **La pantalla graba cámara y micrófono** y pide razonar en voz alta mientras se resuelve. No es una
  videollamada: es control de identidad y de autoría. Sin cámara no se empieza, y el mensaje «Your camera or
  microphone could not be started» es de Windows, no de Outlier: se diagnostica abriendo la app Cámara (si
  ahí falla, es driver o interruptor físico; si ahí funciona, es permiso del navegador o antivirus con
  escudo de webcam).
- **Para Jorge ese es el filtro real, no el código.** Cuatro estructuras bastan: «First I check…», «This
  loop goes through…», «The problem here is…», «I would use X because…». Frases cortas; puntúan que se
  entienda, no la gramática. Si un proyecto exige explicación hablada y no se siente cómodo, hay proyectos de
  solo texto, y ahí su inglés escrito juega a favor.
- **Entrar es fácil; trabajar no.** Lista de espera reportada de un día a varios meses, gente que estuvo
  meses sin tareas y después trabajó con regularidad, y revisiones de calidad que sacan de un proyecto (a
  veces con razón, a veces no). Por eso: dos plataformas en paralelo, nunca una.

## Un proyecto de *bench* se lee por la descripción, no por el nombre

Outlier asigna por proyecto y el nombre no dice nada: **Aether** agrupa tareas de varios clientes y lo que
reparte es describir imágenes, comparar pares y puntuar conversaciones de voz. Es banco de tareas, no
empleo, y no tiene relación con el stack de quien lo hace.

- **Regla de lectura**: si la descripción habla de imágenes, audio o «rate this response», es generalista
  (15-25 $/h). Si habla de repos, PRs, tests o «evaluate this solution», es revisión de código (40-90 $/h).
  Se pide la segunda desde el primer mensaje.
- **Un bench no deja entregable**: nada que enseñar en una entrevista y nada que poner en el CV. Vale como
  caja, no como experiencia; a los seis meses sigue siendo la misma línea en blanco.
- Se acepta para arrancar y se cambia en cuanto haya cola de código. Rechazarlo del todo deja la cuenta
  parada, que es peor: los proyectos se asignan por historial de tareas aprobadas.

## «Todos los entrevistadores están ocupados» no es un rechazo

Mercor (y las demás que filtran con entrevista grabada) no tienen personas al otro lado: es un modelo de voz
en tiempo real con un número limitado de sesiones simultáneas. Cuando se llena, devuelve ese mensaje en vez
de dejar la sala en espera.

- **No consume el intento y la candidatura sigue viva.** No hay que reinscribirse ni escribir a nadie.
- **Se reintenta en hora valle**: primera hora de la mañana ET (7-9) o después de las 21, y el domingo. La
  cola se llena en horario laboral de EE. UU.
- **Chrome de escritorio, sin VPN, micrófono y cámara permitidos.** La VPN rompe WebRTC y produce justo este
  error; en móvil con datos pasa lo mismo.
- **No refrescar a mitad de la grabación**: un corte sí gasta intento.
- Si falla dos veces seguidas, soporte con la hora exacta y el mensaje copiado.

**Enlaces de alta (oficiales, de su propia documentación):** `mercor.com/experts` para el registro,
`work.mercor.com` para ver ofertas y tarifas, `talent.docs.mercor.com` para la guía del proceso. Cloudflare
responde 403 a las comprobaciones automáticas desde esta máquina, así que se entregan diciendo que no se
pudieron abrir desde aquí —nunca presentados como «probados»— y se avisa de que, si a él le sale el aviso de
Cloudflare, pruebe incógnito sin extensiones.

## Cartera de plataformas: cómo se llevan cinco a la vez

- **Una hoja por plataforma**: proyecto, tarifa, horas, saldo pendiente y estado. Sin eso no se sabe quién
debe dinero, y se descubre el día que hace falta.
- **Retirar cada semana** en cada una. El saldo acumulado es lo primero que se pierde en una desactivación
  por «calidad», y las desactivaciones no avisan ni explican.
- **Tope de una hora de assessment no pagado por plataforma.** Cuatro horas de prueba gratis no son una
  prueba: son trabajo regalado.
- **No aceptar el mismo cliente o la misma tarea en dos plataformas.** Todas llevan NDA y algunas prohíben
  datos del mismo cliente; es motivo de expulsión, no una zona gris.
- **Prioridad por tarifa y por encaje**, no por orden de llegada: las de código primero; la generalista de
  relleno para los días sin cola.
- **Todo es 1099 independiente**: el 25-30 % se aparta desde el primer cobro y las preguntas fiscales van al
  departamento `impuestos` (skill `impuestos`), que cita la instrucción del IRS y cierra con preguntas para
  el CPA. No se contestan de memoria ni se calculan cifras a ojo.

**Tarifas y volumen medidos en los tableros de las plataformas (nov-2026; revisar antes de repetirlas):**
G2i 150 $/h en coding · Mercor mediana 79 $/h (406 vacantes) · micro1 70 $/h (406, 79 de código) · Alignerr
60 $/h con diferencia el mayor volumen (503 vacantes, 121 de código) · AfterQuery ~90 $/h · OpenTrain AI
1.709 vacantes, mucho generalista · Meridial/Invisible ~36 $/h · Handshake AI y Welocalize por debajo ·
Outlier 19-25 $/h. Son tarifas **anunciadas**, no cobradas: el filtro real es si el proyecto es de código.

## Las skills dentro de la plataforma (Outlier)

Aprobar la primera prueba no abre el trabajo: abre el **panel de skills**, donde se certifican una por una
(Git, Dart, idiomas…) y cada una es otra **grabación con cámara**. De ahí salen tres reglas:

- **Dos al día como máximo**, la primera de la mañana. A la cuarta grabación seguida se habla peor de lo
  que se sabe, y esa nota no se repite.
- **Orden por coste de preparación**: primero lo que se defiende sin ensayar (Git), después lo que tiene
  proyecto real detrás (Flutter/Dart con un APK compilado en el disco), y las de idioma al final o nunca.
- **«Payment Setup Required» bloquea las tareas, no las certificaciones.** Se sigue certificando mientras
  llegan el SSN y la cuenta bancaria; el cobro se configura al final, en diez minutos.

**Qué preguntan.** Comportamiento en vídeo («describe un desafío con varias prioridades a la vez»,
«reflexiona sobre un cambio de plan») y reflexión escrita de unas 300 palabras con el mismo patrón.

**La forma que funciona**, igual en español que en inglés: tres o cuatro párrafos **en prosa**, no viñetas
(una lista se lee como plantilla); situación concreta con nombre de proyecto; **una estrategia concreta por
cada cosa que se mencione**; resultado **con una consecuencia negativa reconocida**; y dos lecciones
aplicables. Cerrar con algo que no sea «cumplí todas las metas»: decir que la prioridad la marca el impacto,
no quien más insiste, suena a alguien que ha trabajado.

La anécdota es real y suya —la migración de Firestore a RTDB, la decisión de Firebase en Mi mercado—; se le
da la estructura y la escribe él. En español no hay que fingir registro: se cuida el orden, no el
vocabulario. Y se le avisa de que no lea: en la grabación se nota en los ojos.

## Cuánto se saca si le mete horas

56 h/semana (10 × 5 días + 6 el fin de semana) ≈ 242 h/mes, **si todas fueran facturables**:

| Tarifa | Bruto/mes | Neto aprox. (−25 % de 1099) |
|---|---|---|
| 15 $/h | ~3.600 $ | ~2.700 $ |
| 25 $/h | ~6.000 $ | ~4.500 $ |
| 35 $/h | ~8.500 $ | ~6.350 $ |
| 50 $/h | ~12.100 $ | ~9.100 $ |

Pero **las horas no dependen de él**: cuando el proyecto se acaba, la cola se vacía. Un mes bueno son
150-180 h facturables; uno malo, 80 o menos. Realista: **2.500-4.500 $ brutos**. Y el techo real es el
cansancio —diez horas diarias evaluando salidas de un modelo se aguantan dos o tres semanas, no tres
meses—, así que el límite no es la plataforma, es la cabeza.

De ahí la regla que Jorge aceptó: **no es el plan, es el suelo**. Se trabaja hasta cubrir el mínimo de vida,
no hasta maximizar; el bloque de la plataforma va en la franja mecánica del día y el bloque bueno es para
candidaturas. La medida de la semana son las candidaturas enviadas, no las horas facturadas.

## Cupos colectivos, pantallas desincronizadas y cualificaciones dormidas

Las plataformas no tienen cola por orden de llegada: tienen **cupos** y **proyectos que abren y cierran**.
Lo que se ve en el panel no siempre coincide con lo que anuncia el gestor del proyecto.

- **«Tasks are temporarily limited — You've reached a temporary platform-wide limit»** (Outlier/Aether) es el
  cupo **colectivo** del proyecto agotado, no una sanción ni una alerta de calidad: el texto dice «No action
  is needed from you» y la cuenta sigue viva. En Aether rondó las 14.000 h/día con 5.000-14.000 personas
  dentro: se agota en 3-5 h desde el reinicio (12:00 AM hora del Pacífico = 3:00 AM en Miami).
- **Los anuncios de los gestores van por la comunidad (Discord/Multimango), no por el panel.** El panel puede
  seguir en «limited» o mostrar tareas fantasma que al abrirlas dicen «all caught up» / «no inputs»: es la
  interfaz mostrando tareas ya drenadas, no la cuenta. Y el proyecto lo controla el cliente: Outlier se
  desmarca de la disponibilidad y de los fallos técnicos del proyecto.
- **Aprobar un screener no da trabajo.** La cualificación queda dormida si el proyecto se pausa o cierra, y
  los subproyectos aparecen y desaparecen del panel en días (uno anunciado y cerrado la misma semana). No
  hay recurso: un ticket corto, capturas de las horas ya trabajadas y seguir.
- **Lo que sí cuesta el proyecto**: dejar tareas abiertas al irse. Las horas cerradas sin aprobar se reclaman
  con captura del tablero antes de que el proyecto desaparezca.
- **Prioridad: entrar justo en el reinicio** (madrugada ET) o pegado al anuncio. Fuera de esa ventana no hay
  nada que hacer.
- **Mercor no tiene cola: los «pools» son etiquetas pasivas.** Lo que mueve una asignación es aplicar a
  proyectos abiertos del listado, tener los tests de skills hechos, el perfil cerrado y responder en horas
  (si se tarda un día, el proyecto se llena).

## Entrevistas con IA: respuestas con número, no con adjetivos

micro1 y Mercor puntúan con rúbrica de LLM («concreción, evidencia, resultado»), y de ahí el patrón de «tus
conocimientos están bien pero no diste ejemplos concretos»: la parte técnica ya pasó y lo que falla es la
forma. La respuesta que pasa lleva situación, tarea, tres acciones con decisión técnica, **un resultado con
número** y un *trade-off* reconocido — «optimicé el build» no vale; «pasé de 90 s a 35 s separando la capa de
datos» sí. Toda respuesta necesita al menos una cifra medible (módulos, líneas, tests, %, horas, versiones).
Se prepara un banco de ocho historias reales del propio material y se reutilizan según la pregunta, en vez
de improvisar cada vez.

## Expectativas

Ninguna cobra por entrar: si piden tarjeta, es estafa. Los ingresos son irregulares —un mes 400 $, otro
60—, así que se cuentan como puente. Y si DataAnnotation rechaza, no se insiste: Outlier y Alignerr tienen
entrada abierta y repetible.

# Puente presencial: trabajar en el propio edificio

El otro puente no pasa por un portátil. En un condominio de Miami hay plantilla fija —recepción, conserje,
portería, mantenimiento, administración— que se contrata en semanas, paga por hora y no exige inglés
fluido. Para Jorge, que vive en uno, es la vía más rápida a un ingreso mientras sale algo de lo suyo.

## Quién contrata de verdad

No contrata la junta: contrata la **empresa administradora** que lleva la comunidad, y es ella la que tiene
la plantilla y publica (o no) las plazas. Cadena para averiguarlo, toda con datos públicos:

1. **Sunbiz, búsqueda por nombre de la asociación**
   (`search.sunbiz.org/Inquiry/CorporationSearch/SearchResults?inquiryType=EntityName&searchTerm=<NOMBRE>`).
   Las asociaciones aparecen como *Florida Not For Profit Corporation* con número de documento.
2. **Ficha de la asociación**: da la **dirección principal** —que suele ser la oficina dentro del propio
   complejo, la que se ve desde la calle—, los **oficiales** (presidente, tesorero-secretario: nombres a
   los que dirigirse) y el **agente registrado**.
3. **El agente registrado casi nunca es el administrador**: en estas comunidades es el **abogado** de la
   asociación (se confirma buscando su nombre en floridabar.org, que devuelve despacho, teléfono y correo).
   Escribirle una candidatura ahí es mandarla a quien no contrata.
4. **El administrador sale de los directorios de condominios por número de documento**:
   `florida-hoa.com/fhhoa_list.php?masterkey1=<número>` y
   `florida-condo-associations.com/cdetail_list.php?masterkey1=<número>` publican el bloque «Property
   Manager» con la empresa. Ojo: la dirección que dan puede ser la de la central en otro condado (una
   administradora de Miami aparecía con domicilio en Sarasota) — hay que ir a la web de esa empresa para
   su oficina y su teléfono reales.
5. **La administradora lleva varios edificios.** Al escribir, se ofrece para cualquiera de sus comunidades:
   si no hay plaza en la de Jorge, puede haberla a dos calles.

## Qué puesto pide licencia y cuál no

- **Recepción, conserjería, portería, administración y auxiliar de mantenimiento: sin licencia.** Es por
don­de se empieza.
- **Guardia de seguridad: licencia Clase D de Florida** (curso de 40 h, huellas, solicitud al estado). No se
  entra mañana por esa puerta; pero las empresas de seguridad contratadas (Kent, Admiral, GardaWorld) pagan
  el curso y tramitan la licencia al contratar, así que es la vía si se quiere ese sueldo.

## Tarifas en Kendall (2026)

Recepción 15-18 $/h · portería 15-17 $ · mantenimiento 18-24 $ · seguridad con licencia 17-22 $. A 40 h son
2.400-3.100 $ brutos al mes en un puesto de recepción: menos que Outlier por hora, pero estable, con nómina
y sin depender de que haya cola de tareas.

## Cómo se pide

1. **Correo a la administradora** (`info@` de su web, o el buzón que publiquen) con asunto que nombre el
   edificio, la primera línea diciendo que es **residente** y la petición concreta de las plazas. Sin
   adjuntar el CV de ingeniero: aquí sobra y confunde.
2. **Visita a la oficina del complejo, día de semana entre 10 y 11 de la mañana** —es cuando el
   administrador está y no hay follón de entregas— con **una hoja impresa**: nombre, teléfono,
   disponibilidad inmediata y tres líneas de lo que sabe hacer. Ser residente es la ventaja real: no falla
   por tráfico, lo conocen y responde por él el vecindario.
3. **Llamar antes que escribir** cuando haya teléfono: el correo lo lee cualquiera, el teléfono lleva a la
   persona. Se pregunta por «el administrador de <edificio>» por su nombre si se tiene.

Lo que no se hace: presentarse como ingeniero de software pidiendo un puesto de recepción y contar la
urgencia. Se dice lo que se busca —trabajo estable, disponibilidad inmediata— y se guarda el portfolio para
la conversación de lo suyo.

# Puente de soporte IT (help desk, desktop support)

El otro puente con nómina: hospitales, universidades y MSP de Miami contratan técnicos de soporte de forma
continua y con menos competencia que un puesto de desarrollo. Paga menos —**18-28 $/h**, 37-58 k; el
técnico de escritorio de una universidad tiene banda de 44-60 k— y sirve para tener historial y caja, no
como plan.

## El CV se reetiqueta, no se reescribe

Su experiencia real ya es soporte visto desde el otro lado: dispositivos físicos, drivers, ADB, despliegues,
logs, entornos de compilación y clientes no técnicos. Se cambia el titular a **IT Support Technician** y las
viñetas hablan de diagnosticar, desplegar y documentar; **no se inventa** Active Directory, Intune, ticketing
ni PowerShell, porque son justo lo que se pregunta en la primera llamada. Un CV de soporte con Java y SQL en
«Languages» sobra: esas dos líneas se quitan.

## El hueco se cierra en dos fines de semana, y una certificación lo abre

Laboratorios concretos: tenant gratuito de Microsoft 365 (usuarios, grupos, licencias, reseteo), inscribir un
dispositivo en Intune con una política, veinte tickets en un helpdesk gratuito, DHCP/DNS/VLAN explicados sin
dudar, y cinco scripts de altas y bajas.

**CompTIA A+** es el atajo que de verdad filtra: dos exámenes de ~250 $ y es la palabra que usan los ATS de
help desk. Sin ella descartan; con ella llaman. Se estudia en 4-6 semanas y se añade al CV como «A+ in
progress» solo cuando el examen esté agendado.

## Sacar las vacantes sin navegador (Workday)

Universidades y hospitales grandes publican en Workday, que responde por API sin clave. Para UM:

```bash
curl -s -X POST 'https://umiami.wd1.myworkdayjobs.com/wday/cxs/umiami/UMCareerStaff/jobs' \
  -H 'Content-Type: application/json' -H 'Accept: application/json' \
  -d '{"appliedFacets":{},"limit":20,"offset":0,"searchText":"desktop support"}'
```

Devuelve `title`, `locationsText`, `postedOn` y `externalPath`; el detalle de cada una es
`GET .../UMCareerStaff<externalPath>` y trae la descripción completa. El buscador del portal **ignora el
filtro de ciudad** (una búsqueda con `l=Miami` devolvió 1.934 puestos de todo el país), así que se filtra en
Python sobre `locationsText`. Se consulta el mismo rol con varios términos («help desk», «desktop support»,
«endpoint», «technician») porque el buscador es difuso y devuelve cientos de resultados de enfermería y
laboratorio. Se aplica en el Workday, no en Glassdoor: Glassdoor solo redirige y el perfil se guarda en el
portal.

## El formulario de la universidad

- **Salario actual:** el ingreso real de los últimos doce meses anualizado; en una universidad pública la
  verificación laboral es seria y una cifra que no cuadra con los impuestos saca del proceso. **Si como
  freelance se ha generado 0, se pone `0`** —es la respuesta verdadera— y se explica en la entrevista. No se
  escribe «unemployed»: el campo pide una cifra y muchas veces no acepta texto.
- **Salario deseado:** el **punto medio** de la banda del puesto (55.000 para una banda de 44-60 k), en un
  número pelado. Un rango se lee por el extremo bajo, y el techo solo cuando la empresa haya publicado la
  banda.
- **La frase que cierra el tema en la entrevista:** «no he tenido salario formal; he estado desarrollando
  producto propio y buscando mi primera posición con nómina».

# Puente de oficina: back office sin atención al público

El tercer puente, y el que pide cuando el inglés pesa: **papeleo, no mostrador**. La condición no es «un
trabajo de oficina cualquiera» —recepción, front desk y call center son justo lo que no puede hacer, porque
son cara al público y teléfono todo el día—. El filtro es la tarea: **data entry, archivo, historiales
clínicos, unit clerk, facturación, siniestros**. Rango real en Kendall: **16-22 $/h**, 35-45 k.

## Qué títulos sí y cuáles no

- **Sí**: *data entry clerk, file clerk, records clerk, HIM / document tech, unit secretary / unit clerk,
  billing clerk, accounts payable clerk, claims processor, office clerk, inventory clerk*.
- **No**: *receptionist, front desk, patient access / registration, customer service rep, call center*.
  Suenan a oficina y son mostrador: en un hospital el patient access es quien recibe y cobra en ventanilla.
- El **unit secretary** es el secretario de planta: papeleo y llamadas internas de enfermería, sin público.
  El **HIM / document tech** escanea y clasifica historiales: cero público y cero teléfono.

## Canal 1: agencias (la vía rápida, y la primera que se prueba)

No hay entrevista con la empresa: se hace un test de typing y Excel y te asignan. El inglés que hace falta
es leer formularios, no conversar. Con oficina en Kendall o a menos de 20 minutos:

| Agencia | Dirección | Teléfono |
|---|---|---|
| **Express Employment Professionals** | 10491 N Kendall Dr Ste F-202, 33176 | (786) 323-6813 |
| **Robert Half** (AP/AR, data entry, 20-23 $/h) | 6505 Waterford District Dr, 33126 | (305) 814-3949 |
| **PrideStaff** (data entry 18-20 $/h) | 8400 NW 36th St Ste 450, Doral 33166 | (305) 299-5300 |
| **Aston Carter** (office clerk corporativo) | 8333 NW 53rd St #601, Doral 33166 | (305) 908-6060 |
| **Randstad** | 15280 NW 79th Ct Ste 106, Miami Lakes 33016 | (305) 556-9060 |

Se entra por la web de cada una, se sube el CV de oficina y se pide **asignación temporal en back office**;
no se espera a que publique la vacante. La prueban con typing y Excel el mismo día o al siguiente.

**Pero una asignación temporal no es el puente que él quiere.** Jorge rechaza lo de «de paso» cuando no
tiene estabilidad: una plaza de 10:00 a 16:00 en contrato de semanas da 2.300-2.600 $ al mes y se acaba sola.
La agencia sirve como segundo canal y para pisar una empresa desde dentro, nunca como respuesta a «busco algo
estable». Lo que se ofrece primero es **plaza fija con beneficios**: back office de hospital, banco,
aseguradora y concesionario, y la temporal se plantea dicha así —«esto son tres semanas, sigue buscando en
paralelo»—, no disfrazada de empleo.

## Canal 2: hospitales (el volumen está aquí)

- **HCA Florida Kendall Hospital** — 11750 SW 40th St, 33175 · (305) 223-3000 ·
  `careers.hcahealthcare.com` buscando «clerk» en Miami. Roles vistos: Unit Secretary, Health File Clerk
  (15-21 $/h), OR Scheduling Coordinator.
- **Baptist Hospital of Miami** — 8900 N Kendall Dr, 33176 · `careers.baptisthealth.net/search-jobs?k=clerk`.
  Roles vistos: Unit Clerk/Admin Partner (33176), HIM Document Tech, Agency Collector.

Los dos portales se pintan con JavaScript y **el buscador no acepta el filtro por palabra clave en la URL**:
se escribe el término en la caja y se lee la lista, o se localizan por indexación (`site:careers...`).
HCA responde con **Cloudflare** a las peticiones automáticas: se abre en el navegador normal.

## Canal 3 y 4: concesionarios y aseguradoras

- **Concesionarios**: back office de servicio y oficina. Bean Automotive (Lexus/Toyota de Kendall) publica
  *Operations Clerk - Service*, entry level, full-time; Bomnin Chevrolet West Kendall, *Office Clerk* a
  17-25 $/h. Es papeleo de órdenes de reparación con algo de mostrador: se pregunta en la entrevista cuánto.
- **Aseguradoras de salud**: AvMed (3470 NW 82nd Ave, Doral) y Doctors HealthCare Plans (Coral Gables)
  procesan siniestros: mesa, sin público y el bilingüe suma en vez de estorbar.

## El CV y el encuadre

- **CV aparte, una página, sin Kotlin ni Compose.** Con el CV de ingeniero se cae por sobrecualificado antes
de que nadie lea: se reetiqueta a oficina (Excel, Outlook, organización, atención al cliente por escrito) y
  la experiencia técnica se cuenta como «documentación y procesos», no como stack.
- **El bilingüe es la ventaja real**: casi todos los puestos de la zona lo piden y buena parte de los
  candidatos no lo son.
- **Disponibilidad inmediata** en la primera línea; aquí no se habla de portfolio.

## La trampa de los enlaces

Los listados de agregadores (**emploive, career.io, tealhq, glassdoor, monster**) devuelven **410 o 404 en
semanas** y dejan al usuario con una lista de callejones. Antes de entregar una lista se comprueba el estado
con `curl -sSL -o /dev/null -w '%{http_code}' <url>` y solo se presentan las vivas; lo estable es el **ATS del
empleador** y las **URLs de búsqueda de Indeed** (`indeed.com/q-file-clerk-l-kendall,-fl-jobs.html`), que no
caducan aunque el listado cambie. Las direcciones de cada empresa salen de Places (Text Search), no del
listado del agregador, y se entregan como enlace a Maps.

Ya no basta el código de estado: **People First devuelve 200 en vacantes cerradas** («This position is no
longer being advertised») y **Workday devuelve 200 con «The page you are looking for doesn't exist»** en las
URLs viejas que indexó el buscador. Se verifica contra la API del ATS —Greenhouse
`boards-api.greenhouse.io/v1/boards/<token>/jobs/<id>` con `updated_at`, Workable
`apply.workable.com/api/v1/widget/accounts/<slug>?details=true`— o se lee el cuerpo de la página. Un enlace
que no se ha abierto no se entrega: es el fallo que más veces ha hecho repetir la búsqueda.

## Cuando el cruce no existe, se dice

«Cerca de casa + sin público + sin experiencia» es casi vacío en Miami, y decirlo es parte del trabajo. Lo que
hay son plazas que piden uno o dos años en salud, y lo que él quiere es estabilidad: no se le presenta un
temporal como si fuera un puesto. Se entrega en tres bloques y en este orden:

1. **Lo que solo *prefiere* experiencia** («minimum one-year related experience preferred» es preferred, no
   required) y está en su zona — es la única puerta real por ATS y se trabaja esa misma tarde.
2. **Los portales con el Social pendiente** — se guarda borrador y se sigue; no se para la búsqueda por un
   trámite.
3. **La ronda a pie de la plaza**, cuando lo que hay alrededor son oficinas pequeñas sin ATS: bufetes,
títulos y escrow, CPA, agencias de seguros y gestorías de siniestros. Plazas densas de Kendall (por ejemplo
10661 N Kendall Dr) tienen decenas de despachos en un radio de 300 m y contratan por teléfono o por la
puerta: CV de oficina impreso, martes a jueves de 10:00 a 11:30, pedir el nombre de quien lleva la oficina y
volver a los diez días. Ahí el filtro no es un ATS, es una persona que se acuerda de quién pasó.

