---
name: producto
version: 1.0.0
description: "Producto: ideas, validación, competencia y dolor."
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [product, validation, market, business]
    category: departments
    requires_toolsets: [web, file, terminal]
---

# Departamento de producto

## When to Use

- Idea nueva de negocio o propuesta que Jorge pide evaluar.
- «¿Esto es viable?», «¿lo harías tú?», «¿quién paga esto?».
- Investigar competencia, precios, disposición a pagar o puntos de dolor de un sector.
- Auditar una web propia (portfolio, landing de servicios) como producto: «¿qué le falta para
  competir con otros?» — no como negocio, sino como pieza que tiene que convencer a quien contrata.

Ideas de negocio, ingeniería inversa de negocios ajenos, búsqueda de puntos de dolor y validación de
propuestas. Se atiende **en el orquestador con flash**; se delega a pro solo cuando la investigación
es larga (varios competidores con precios que hay que abrir uno a uno).

## El método (en este orden)

1. **Reformular la apuesta en dos frases.** Si no se puede, el documento no está claro.
2. **Verificar lo que sostiene el argumento.** Ley o norma → texto del estatuto; precio → página de
   precios del competidor; tamaño de mercado → registro público. Citar URL. Lo no comprobado se marca
   «no verificado», nunca se estima y se presenta como dato.
   **Si la idea es un agregador, la fuente de datos es el argumento** —y casi siempre es el eslabón
   que rompe la propuesta—: comprobar que existe una API de *descubrimiento* (no solo una API para
   los datos propios), que no está retirada y que sus términos permiten el uso. Las plataformas
   comerciales cierran la búsqueda justo cuando hay negocio alrededor; lo comunitario y gratuito vive
   en calendarios institucionales abiertos. Tabla comprobada, comandos de sonda y consecuencias
   arquitectónicas (backend obligatorio por CORS, claves nunca en el cliente, curación como techo de
   escala): `references/fuentes-datos-agregadores.md`.
3. **Buscar la competencia que el documento no nombra**, por función y no por marca
   («compliance calendar + Florida», no «mi competidor»).
   **Y antes de validar una app de consumo, comprobar si el sistema operativo ya lo hace gratis**
   (iOS/Android: parking automático, detección de actividad, mapas, wallet) y si el caso difícil
   necesita infraestructura que el cliente no puede instalar sin obra (balizas BLE, señalización por
   nivel, tornos). Si lo resuelve el sistema en el caso fácil y el caso difícil es de obra, no hay
   producto de consumo: hay una función o un contrato con el dueño del edificio. Un usuario con dolor
   real no basta como evidencia de mercado.
4. **Prueba del desarrollador solo.** Horas por cliente y $/hora a 10, 50 y 100 clientes. Si las
   horas crecen una a una con el cliente, es un empleo, no un producto.
5. **Vetos duros:** licencia personal, responsabilidad legal o fiduciaria, o contenido normativo que
   haya que mantener cada legislatura. Antes de descartar por «zona gris», lee el **artículo de
   definiciones** de la ley de licencias del sector: si la función que cobras aparece literalmente en
   la lista de prácticas y la norma dice «a cambio de remuneración», no es discutible — es ejercicio
   sin licencia. Si el modelo los necesita, **se cambia el comprador**, no la lista de funciones:
   vende al profesional que ya tiene la licencia. Y al quitar la licencia se dice qué responsabilidad
   queda (la civil como proveedor sigue ahí, se acota con condiciones de servicio).
6. **Veredicto y regla de corte:** GO / VALIDATE FIRST / STOP, con una prueba barata y umbral
   explícito (N contactos → M demos → 1 piloto, en 4 semanas, sin escribir producto).

> El procedimiento completo —incluido el manejo de «no me convence» y las fuentes oficiales de
> licencias y tasas— está en la skill `product-idea-validation`. Esta skill aporta el ruteo y el
> formato; aquella, el detalle. Si divergen, manda `product-idea-validation`.

## Dónde buscar dolor

- **Reseñas de 1-2 estrellas del software incumbente**: la mejor fuente de fricción operativa real.
- Verticales de Miami: property management, contratistas y permisos, med spa, logística LATAM,
  inmobiliaria, restaurantes, legal de inmigración, marina, seguros, turismo.
- Registros públicos y changelogs de APIs: lo que acaba de abrir una capacidad nueva.

## Reels y vídeos de negocio: verificar la aritmética y buscar de dónde sale el dinero

Cuando llega un «mira esto, ¿esto funciona?» con un reel, un post o un vídeo de ingresos, el trabajo
es el de siempre (paso 1 y 2 del método): recalcular la cifra que promete y comprobar si es cierta.

- **Rehacer la cuenta con sus propios números.** «5.000 € al mes a 20 € RPM» son 250.000 páginas vistas,
  ~8.300 al día; «120 copias al día» o «550 suscriptores» se calculan igual. Si para igualar la cifra
  hace falta un volumen que él no menciona, ya está el eslabón débil.
- **Preguntar de dónde sale el dinero de verdad — casi nunca de lo que el vídeo promete.** El que
  factura con libros para colorear cobra suscripciones a su herramienta; el de webs «sin vender nada»
  cobra publicidad de Google; el de «empresa de agentes» vende plantillas. La actividad promocionada
  suele ser el escaparate; el negocio es vender el pico. Decirlo en una línea.
- **Lo que el vídeo omite va al análisis**: coste de adquisición (0,25-0,75 $/clic, conversión 5-10 %)
  contra margen unitario, política de spam de la plataforma (contenido masivo con IA en KDP o SEO),
  derechos (obra generada por IA no registrable), y la dependencia de un solo proveedor.
- **Para ideas de sitio de contenido, el aviso de AI Overviews ya está medido**: ~47 % menos de clic
  orgánico en consultas informativas. Lo que aguanta: marca, transaccional (herramientas, precios,
  datos que cambian cada año) e instituciones. Un nicho técnico (Android, errores de librerías) es de
  los peores: los devs preguntan a la IA y bloquean anuncios.
- **Veredicto en la primera línea** y, si la idea le vale como experimento, coste real (~10 $ de
  dominio), criterio de corte con fecha y qué medir. Cuando el experimento arranca (calculadora con
  datos oficiales), el procedimiento comprobado está en `references/sitio-datos-oficiales.md`.

## Evidencia con prospección (`prospect.py`)

Cuando la pregunta es «¿cuántos negocios de este tipo tienen este dolor?», no se estima: se cuenta.

```
python3 ~/.hermes/skills/departments/producto/prospect.py \
    --vertical beauty --city "Kendall, Miami, FL" --limit 60
```

- **Modo OSM** (por defecto, sin clave): cuenta negocios mapeados y lista los que **no tienen web ni
teléfono en el mapa**. Sirve para tamaño y para una lista de candidatos, **no** para afirmar «no
tiene web»: el dato que falta no es una ausencia. El propio informe lo advierte.
- **Modo Google Places** (`--google` + `GOOGLE_MAPS_API_KEY`): sí mide valoración, número de reseñas
y ausencia real de web. Es el único modo que sostiene un dolor con cifras, **pero exige cuenta de
facturación con tarjeta**. Coste: SKU **Text Search Pro**, 5.000 peticiones gratis al mes y 32 $/1.000
después; un barrio de 120 negocios son ~8-12 peticiones. El script pagina con `nextPageToken`, topa en
`--max-requests` (40 por defecto), descarta negocios cerrados y escribe **JSON + CSV + Markdown**;
`--dry-run` enseña el plan sin llamar a la API, y si falta la clave se detiene con las instrucciones de
alta en vez de caer a OSM en silencio. Regla: antes de proponer una fuente de datos, comprobar si pide método de
pago y decirlo con el importe (SKU y capa gratuita) antes de escribir código; si el dueño no quiere
tarjeta, la vía sin coste es **muestreo**: 15 negocios verificados uno a uno con búsqueda web y el
porcentaje declarado con su margen. Un cero de OSM no es «no hay negocios», y un dato que falta no
es una ausencia.
- Verticales disponibles en `OSM_TAGS`; para una nueva, se añade la etiqueta OSM.
- El resultado se guarda en `runs/<fecha>-prospect-<vertical>-<ciudad>.md` y `.json`.

**Reglas de uso (no negociables):**

1. **El sistema no contacta a nadie.** Produce una lista para que una persona decida. Nada de envíos
   automáticos.
2. **Correo comercial**: CAN-SPAM exige identificación real, asunto no engañoso y baja funcional.
3. **SMS/WhatsApp en Florida**: la FTSA permite reclamar por mensaje no solicitado (cientos de dólares
   por mensaje). Sin consentimiento previo, no se escribe por mensaje de texto.
4. **Datos**: solo datos comerciales públicos (nombre, dirección, teléfono del negocio). Nada de
   datos personales del dueño ni de empleados.
5. **Fuentes**: Google Places por su API, nunca raspando Maps (prohibido por sus términos). OSM con
   su API. Web de un negocio solo se consulta para verificar un dato, no para copiar contenido.

## Auditar una web como producto

Cuando el encargo es una web que tiene que conseguir trabajo o clientes, no se evalúa el gusto: se
evalúa **qué prueba aporta**. Capas, en orden de peso sobre la decisión de quien contrata:

1. **Prueba visual**: capturas reales del producto en uso, no iconos ni mockups genéricos.
2. **Prueba social**: dos o tres recomendaciones con nombre, cargo y empresa. Un `hook` de
testimonios cargado y sin renderizar cuenta como cero.
3. **Acceso**: CV descargable, plazo de respuesta y qué necesita el cliente para pedir presupuesto.
4. **Números**: descargas, usuarios, valoración, crash-free, arranque medido. Si no hay datos, se
dice; no se insinúa.
5. **Fricción técnica que rompe la venta**: sin 404, sin preview al compartir (los rastreadores no
ejecutan JS: el `og:` dinámico no existe para LinkedIn/X/WhatsApp), bundle que bloquea el arranque en 4G.

Reglas: se mide **sobre el sitio servido** (código compilado y dominio), no sobre el árbol de
ficheros; y **nada se declara ausente sin comprobarlo en el DOM y en los datos** — un contenido que
la portada no muestra puede estar en la página de detalle. El veredicto va en la primera línea y
las acciones con coste en horas, como en cualquier otro encargo de este departamento.

Tres reglas más, que se aplican al entregar y al día siguiente:

- **Las decisiones del dueño se escriben en el memorando, con su motivo.** «No tengo clientes
  todavía», «esa cifra no la quiero destacar», «no pienso pedir licencia»: van a `runs/` con una línea
  de razón. Si no, la siguiente pasada vuelve a proponer lo mismo como hueco y el dueño tiene que
  repetirse. Un hueco que ya fue decidido no es un hueco: es una restricción del encargo.
- **Lo que no debe destacarse se quita también de lo que viaja.** Una cifra puede salir de la página y
  seguir en la `og:description` (lo primero que se lee al compartir el enlace) y en el PDF que se
  envía por correo. Se revisa el artefacto que circula —el CV, el deck, el PDF—, no solo la web.
- **Si la medición contradice el informe, se rectifica el informe.** Cuando una afirmación se apoyó en
  el HTML estático y el comportamiento real es otro (el `lang` que sí cambia en ejecución, un dato que
  creí ausente y estaba en la página de detalle), se corrige la frase en el memorando y se dice que se
  corrigió. Un informe que se sabe equivocado y se deja así envenena la siguiente auditoría.

La lista táctica de comprobaciones (comandos, qué mirar en cada capa y coste de cerrar cada hueco)
vive en la skill `web-editorial-redesign` (cargar con `skill_view`, archivo `dev-portfolio-audit.md`):
manda ella si divergen, esto solo fija el criterio.

## Revisar una app propia sin terminar

Cuando el encargo es una app del propio Jorge y no una idea ajena, la pregunta no es «¿es viable?»
sino dos separadas, y el entregable contesta las dos:

1. **¿Vale como producto?** Compite contra especialistas y contra el sistema. Si cada función que
   cubre ya la tiene gratis un referente (TickTick y compañía, capa gratuita) o el propio sistema
   operativo, no hay cuña. Comprobarlo **por nombre y hoy**, no de memoria: los asistentes del sistema
   ya sugieren huecos en el calendario y tareas proactivas por contexto, así que «lo listo que es»
   puede haberse ido sin que el código cambie.
2. **¿Vale como portfolio?** Muchas veces sí: dominio rico, veinte casos de uso, un algoritmo propio.
   Eso se defiende veinte minutos en una entrevista; «una app a medias» no.

Si el veredicto es STOP como producto, la acción no es borrar nada:

- **Cambiar la etiqueta, no el código**: `wip` → «showcase» en el portfolio.
- **Quitar del README la promesa de lanzamiento** (`nextGoal = "… Play Store launch"`): un README que
  promete un lanzamiento que el análisis desaconseja es una promesa incumplida a los seis meses.
- **Convertir las líneas en prueba**: dos o tres tests del dominio convierten «una app a medias» en
  «un dominio con reglas probadas».
- **Contar el coste de lanzar igualmente** (ficha, capturas, política de privacidad, mantenimiento)
  frente a las horas del plan de estudio o de candidaturas. En plena búsqueda de empleo ese coste casi
  nunca compensa.

Y si el dueño mantiene la intención de lanzarla, se anota en el memorando como decisión suya, para que
la siguiente pasada no vuelva a proponer el archivo.

## Formato de salida

1. **VEREDICTO** en la primera línea, y la razón en una frase.
2. **Los tres números** que lo sostienen (precio del competidor, horas por cliente, coste de validar).
3. **El eslabón débil** y cómo comprobarlo barato.
4. **Tres acciones** con coste y plazo.

Artefacto: `~/.hermes/skills/departments/producto/runs/<fecha>-<tema>.md`.

## Caso de referencia (condominios, nov-2026)

La propuesta parecía buena hasta que se leyó el §468.431: «determining the number of days required
for statutory notices» cuando se hace por dinero es ejercicio regulado. Lección: **las definiciones
legales mandan sobre las secciones de cumplimiento** y la ventaja competitiva no era el código, era
el contenido legal que hay que mantener. Ese análisis se hace siempre antes de escribir producto.

## Lo que este departamento NO hace

No valida una idea porque a Jorge le guste construirla. No repite ideas ya publicadas (mirar
`~/.hermes/income-radar/ideas.jsonl`). No inventa tamaños de mercado ni precios. No opina de leyes:
si la ley decide el caso, el encargo va a `legal`.
