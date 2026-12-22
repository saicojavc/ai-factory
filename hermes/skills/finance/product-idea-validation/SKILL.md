---
name: product-idea-validation
description: "Vet a business proposal: claims, solo-dev fit, verdict."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [product, validation, business, market-research, solo-developer]
    category: finance
    requires_toolsets: [terminal, file, web]
---

# Validar una propuesta de producto

## When to Use

- Jorge manda un PDF/MD de propuesta (MVP, plan de negocio, idea del radar semanal) y pide opinión.
- Pregunta «¿esto es viable?», «¿lo harías tú?», «¿me sirve como desarrollador solo?».
- Hay que decidir si se construye algo antes de escribir código.

Jorge es ingeniero de software, trabaja solo y tiene tiempo; evalúa ideas por **retorno real de su
tiempo**, no por tamaño de mercado. Quiere veredictos y números, no entusiasmo.

## Procedimiento

1. **Segunda lectura automática.** Pasa el documento por el departamento de producto del factory
   (`~/ai-factory/bin/factory assess <doc>`, en background: tarda 4-6 min). Ver la skill
   `ai-factory`. Sirve para tener una opinión estructurada, no para cerrar el análisis.
2. **Verifica tú lo que sostiene el argumento.** Ley o norma citada → texto del estatuto en
   `flsenate.gov` o equivalente; precio de competidor → su página de precios; tamaño de mercado →
   el registro público. Cita la URL. Lo que no puedas comprobar se dice «no verificado».
3. **Busca la competencia que el documento no nombra.** Casi siempre el autor compara con el
   jugador que conoce y no con el que ya vende su MVP. Busca por categoría («compliance calendar
   + [sector] + [ciudad]») y por la función, no por la marca.
4. **Aplica la prueba del desarrollador solo.** Calcula horas por cliente y $/hora a 10, 50 y 100
   clientes con `execute_code`. Si las horas crecen una a una con el cliente, es un empleo, no un
   producto: dilo con la tabla delante.
5. **Comprueba si el producto es ejercicio regulado, antes de nada.** Localiza el artículo de
   **definiciones** de la ley de licencias del sector (no el de obligaciones del cliente) y lee la
   lista cerrada de prácticas. Si la función que cobras aparece **literalmente** en esa lista, el
   modelo no es «discutible»: es ejercicio sin licencia, y ningún cambio de precio lo arregla.
   El disparador suele estar en la misma frase: «a cambio de remuneración», «más de N unidades»,
   «presupuesto superior a X». La excepción que se cita siempre es para **empleados supervisados**,
   no para el proveedor. Ese caso solo se salva **cambiando el comprador o el reparto de
   responsabilidad** (vender al profesional licenciado, o software que el cliente opera), nunca
   reescribiendo la lista de funciones.
6. **Aplica los vetos de Jorge**: nada que exija licencia personal, responsabilidad legal o
   fiduciaria suya, ni contenido normativo que haya que mantener cada legislatura. Puntúa cada
   idea en cuatro ejes (0-4): licencia · normativa que mantener · comprador alcanzable · **ventaja
   real de Jorge**. Una idea sin ventaja no se salva con buen encaje legal: el producto se puede
   construir en dos semanas y no se puede defender en dos años.
7. **Veredicto + regla de corte.** `GO`, `VALIDATE FIRST` o `STOP`, y una prueba barata con umbral
   explícito: N contactos → M demos → 1 piloto, en 4 semanas, sin escribir producto. Sin umbral, el
   veredicto no vale nada.
8. **Entrega un documento, no un chat.** Escribe las correcciones en
   `~/ai-factory/docs/opiniones/<tema>-<fecha>.md`, con las fuentes verificadas y lo que se elimina
   del plan original; adjúntalo y commitea en `~/ai-factory`.

## Productos de consumidor (suscripción barata)

El procedimiento de arriba está pensado para B2B y sectores regulados. Cuando la idea es una app de
consumidor con suscripción anual, hay dos comprobaciones que deciden antes que cualquier otra cosa:

1. **¿El diferenciador ya existe, gratis?** Búscalo por la función concreta, no por la marca: «who
   added what shopping list», «barcode scan grocery list». En categorías maduras, la función que el
autor cree única suele estar en un competidor gratuito y sin anuncios. Si está, la ventaja baja a 0-1
y el veredicto es `STOP` como negocio, por bien construido que esté el producto.
2. **La aritmética de la suscripción, con `execute_code`.** Para un objetivo mensual: suscriptores =
   objetivo ÷ (precio anual ÷ 12); instalaciones = suscriptores ÷ conversión (1-3 % en utilidades);
   coste = instalaciones × CPI (0,50-3 $). Si el coste de adquisición supera varias veces el ingreso
   anual, el negocio no cierra por bueno que sea el producto. Comparar siempre con las horas
   facturables equivalentes: es la vara con la que Jorge decide.

Un producto así puede seguir teniendo valor como **pieza de portfolio** aunque el veredicto sea `STOP`
como negocio: dilo en esos términos y no lo presentes como fracaso. La regla de corte, si quiere
probar, es sin escribir código: N familias/usuarios reales durante 4 semanas, con umbral de uso
repetido y de petición de pago.

### Inventario vendido por gurús (KDP, print-on-demand, dropshipping de plantillas)

Cuando el vídeo dice «haces el libro con IA y la plataforma se encarga de todo», el negocio que se
vende es el curso. Cuatro comprobaciones lo cierran sin discutir de gustos:

1. **Margen unitario desde la tabla de costes de la plataforma, no desde el precio.** KDP: tinta negra
   24-110 páginas cuesta **2,30 $** en tamaño regular y **2,84 $** en grande (8,5×11 lo es); la regalía
es `(% × precio) − coste`, con el salto de 50 % a **60 % al pasar de 9,99 $** — de 8,99 a 9,99 $ la
   regalía se duplica (1,66 → 3,15 $). Ese umbral es la única palanca real del nicho y no aparece en
   los vídeos.
2. **Coste de anuncio contra margen.** CPC 0,25-0,75 $ con conversión 5-10 % deja 3-10 $ por venta,
   más que la regalía: sin orgánico, cada copia pierde dinero. Si el margen por unidad no aguanta un
   clic, el canal no existe.
3. **¿El producto es defendible?** Lo generado por IA no se registra (Copyright Office; Thaler v.
   Perlmutter): cualquiera lo copia. Sin propiedad no hay foso, y sin foso el precio cae a coste.
4. **La cuenta que decide, en horas:** 4-6 h por libro para 40-60 láminas utilizables; esas horas a su
   tarifa puente (19-60 $/h) son 76-360 $ garantizados, contra 0-3,50 $ de un libro que vende 0-3
   copias al mes. La comparación con la hora facturable es la que cierra la conversación, no el TAM.

Si aun así quiere probar: **un** producto, un nicho, sin anuncios, 30 días, umbral de 10 ventas. Y las
alternativas que respetan su criterio: el mismo contenido como PDF en Etsy/Gumroad (sin coste de
impresión, 3-5 $ por venta) o vender la herramienta que lo genera.

### Reels y posts de «gana X $ al mes»

Jorge manda un enlace de Instagram y pide veredicto. Cuatro comprobaciones, en este orden:

1. **Saca el texto del reel con el navegador.** Instagram no se deja por `web_extract`; abre el enlace
   con `browser_exec` y lee `document.querySelector('meta[property="og:description"]').content` —
   devuelve el caption completo (cifras incluidas).
2. **¿De qué sale el dinero que presume?** Casi siempre de vender la herramienta o el pack, no del
   negocio que se cuenta: 17.943 $/mes de «libros para colorear» eran ~550 suscripciones de 390 $/año
   a su generador de IA. Si el ingreso es suscripción al método, el negocio real es el pack y el
   veredicto para Jorge es no comprarlo.
3. **Exige el volumen que hace falta para su cifra**, no la cifra. 5.000 €/mes con RPM de 20 € son
   250.000 páginas vistas/mes (~8.300/día); con RPM de 3 €, 1,67 millones. Si el vídeo no da ese
   número, lo pones tú. Y si el margen por unidad no aguanta un clic (CPC 0,25-0,75 $, conversión
   5-10 % → 3-10 $/venta), el canal no existe.
4. **Nicho: solo lo que pide *hacer* algo.** Las AI Overviews quitan ~47,5 % del CTR orgánico de media
   (58 % en posición 1, meta-análisis de 39 estudios) y ganan las consultas de marca, las páginas
   citadas en la respuesta y lo transaccional: herramientas, calculadoras, precios, datos que cambian
   cada año. Contenido que la IA contesta de memoria (código, «cómo se hace X», errores de
   programador) está muerto; el público técnico además bloquea anuncios, así que su RPM es de los más
   bajos. **Nicho descartado por Jorge: Android.**

Prueba de entrada para un nicho de calculadora: busca la consulta y mira quién rankea. Si después de
la web oficial (gobierno, appraiser, DOR) aparecen dominios pequeños tipo `parcelmath.com`,
`mypropertytaxhelper.com`, `homesteadexemptionfinder.com` o `calcthis.co`, hay hueco. Si el top-8 son
eForms, Adobe, Stripe, omnicalculator o bufetes de abogados, no.

Vetado el asesoramiento puro (inmigración, salud, divorcio): la calculadora con datos oficiales se
puede hacer, la recomendación no. Y en cada vídeo: «comenta X y te paso...» es un lead magnet; no se
compra el pack.

Si lo que vende el reel es una **«oficina de agentes»** (a cada IA un puesto, un manual y unas
normas): la idea base es válida —rol + procedimiento escrito + límites rinde más que un chat genérico—
y Jorge ya tiene esa versión en `~/ai-factory` (roles, etapa de diseño, revisión, tests). Lo que se
vende es la plantilla de prompts. Los agentes no se supervisan entre sí: en sistemas multiagente la
tasa de error suele subir al pasar la tarea de uno a otro, y cada rol extra es otra llamada que se
paga. Lo vendible no es el pack, es montárselo a un negocio local.

## Cuando Jorge rechaza el modelo

«No me convence» no pide otra versión del mismo modelo: pide saber **qué** no convence. No rehagas el
plan una tercera vez a ciegas. Nombra las tres objeciones posibles y quédate con la que sea:

1. **No hay ventaja suya.** La función vale poco y la defensa es contenido legal o red comercial, no
   código. Si es esta, la idea muere: dilo y no la rescates con otro comprador.
2. **El comprador es inalcanzable.** Vender B2B a quien no le conoce exige demo, ciclo largo y red
   local; si no la tiene, ese es el coste real, no el desarrollo.
3. **No quiere mantener normativa.** Plazos y umbrales que cambian cada legislatura son un trabajo
   permanente; si lo rechaza, ningún modelo con contenido regulado le sirve.

Cierra con la tabla de alternativas (idea · licencia · normativa a mantener · comprador alcanzable ·
ventaja · coste y plazo de validar) y una recomendación. Incluye explícitamente la opción de **matar
la idea**: es una respuesta válida y a veces la correcta.

### «Como función está bien, pero no como producto completo»

El rechazo más frecuente en B2B de barrio no es de mercado: es de forma. Una calculadora, un informe o
un aviso **no es un producto**: es una función que vive fuera del flujo y depende de que el cliente se
acuerde de alimentarla (mandar la foto de la factura cada semana). Criterio de corte: el producto debe
**poseer un proceso completo y sustituir algo que ya existe** —papel, WhatsApp, una libreta—, no
añadirse a las seis herramientas que el negocio ya paga. Si hay que crear el hábito, se muere en el
tercer mes por buena que sea la función.

Verificado en Miami (nov-2026), para no repetir la investigación: **6.346 restaurantes** con licencia
DBPR en Miami-Dade. El software de coste de comida ya existe pero es caro para el independiente
(**MarketMan 249 $/mes**, **MarginEdge 350 $/mes**), y el de peluquería está regalado (**Fresha
19,95 $/mes**): ese vertical no admite un producto nuevo. Los flujos que siguen abiertos en
restauración son **pedidos por WhatsApp del cliente final** —sustituye el caos, no añade herramienta—
y **reserva con depósito** para locales de ticket alto; la reserva sola no, que ya es gratis con Google.

### El competidor es el de la misma función, no el famoso

Cuando Jorge dice «eso ya lo tienen UberEats y DoorDash», está comparando con el marketplace, y el
marketplace no es el competidor: lo es la empresa que vende **lo mismo sin comisión** —medido, 99-149
$/mes por pedidos directos, «tus clientes son tuyos»—. Se busca por la función («0% commission online
ordering», «direct ordering for restaurants») y sale el incumbent real, que nunca es el que el usuario
nombra. Si el hueco existe, está en el segmento que **todavía no usa ninguna de las dos cosas**: el local
que toma pedidos por teléfono.

Y en ese segmento el dolor no es el canal, es **la fuga**: la llamada que suena en hora punta y no se
coge, el pedido que se pierde y nadie cuenta. Ese es el punto donde el dinero se cae, y por tanto donde
el producto se puede cobrar. Regla general para SMB: no vender la digitalización de un canal, vender el
cierre de una fuga que ya existe y que el dueño puede medir en la primera visita.

### «Búscale una vuelta sin meternos en líos»

Cuando Jorge pide salvar una idea que se cae por riesgo, la vuelta **no es suavizar la descripción**: es
cambiar el **comprador** o quitar el **acto** que genera la exposición. Si la vuelta solo reescribe el
folleto, el riesgo sigue dentro.

- **Quitar el acto regulado**, no la función: software que el cliente opera en vez de servicio que
  presta el proveedor; vender al profesional licenciado en vez de al consumidor final.
- **Quitar la dependencia de plataforma**: en reputación, Google prohíbe **filtrar** las reseñas por
  satisfacción (solo se invita a los contentos), y eso expone el perfil del cliente a una penalización.
  Pedir reseña a todos por igual sí es válido — pero eso ya lo regalan Square y Toast, así que la vuelta
  cumple la ley y destruye el negocio: se dice, y se busca otra función.
- **Quitar el hardware**: si el producto es una tarjeta o un tótem de 2 $ que se compra en cualquier
  sitio, no hay defensa; la versión software del mismo flujo es la única que se puede mantener.
- Y el filtro final, siempre: si la vuelta sigue dependiendo de que el cliente cambie un hábito, no es
  una vuelta, es la misma idea con otro nombre.

## Formato de la respuesta

Jorge pide «mejor información», no un chat más largo: quiere **otro orden y menos prosa**. Medido: cuando
la respuesta se alarga, corta con «estás escribiendo demasiado, sé más conciso». Plantilla fija:

1. **Veredicto o hallazgo decisivo en la primera línea**, sin preámbulo ni «he analizado».
2. **Tres números** que lo sostienen (con la fuente o «no verificado»).
3. **Tres acciones** siguientes con coste y plazo, o la regla de corte.
4. **El detalle va en el documento adjunto**, no en el chat.
5. Sin narrar herramientas, sin repetir lo ya dicho en el hilo (aunque el contexto se haya
   compactado), y **corrigiendo en el mismo mensaje** cualquier cifra propia que haya cambiado.

## Reglas

- **Cifras de licencia, tasas y horas: página oficial del regulador** (checklist de solicitud, FAQ
  del board), nunca un blog ni el informe de otro modelo. Los números de un PDF ajeno se copian mal:
  18 h donde el regulador dice 16, 228 $ donde dice 205,50 $.
- **Nunca repitas una cifra del agente sin comprobarla.** Un informe que acierta el 90 % sigue
  metiendo la pata en el dato que decide la conversación — y eso incluye el informe del propio
  factory: puede negar como «no verificable» un dato que sí está publicado.
- **El documento del usuario no es el enemigo**: reconoce lo que está bien antes de corregir, y
  separa «error de hecho» de «decisión discutible».
- **Coste real, no rango vago**: abogado, seguro, onboarding, mantenimiento y adquisición con cifras
  y fuentes, o marcados como estimación.
- **Quitar la licencia no quita toda la responsabilidad.** Cuando Jorge pide «eliminemos toda la
  parte legal», el rediseño quita el **acto regulado** (software que el cliente opera, o vender al
  profesional licenciado), pero como proveedor sigue existiendo responsabilidad civil. Se dice qué
  desaparece (exposición regulatoria y fiduciaria) y qué queda (responder por el software, acotado con
  condiciones de servicio y límite de responsabilidad), y se recomienda una consulta puntual antes de
  cobrar. Prometer «cero riesgo legal» es falso y se paga caro.

## Referencias

- `references/condo-compliance-fl.md` — hechos verificados del nicho de cumplimiento de condominios
  en Florida (estatutos, plazos, competidores y precios, tamaño del mercado).
- `references/calculator-sites.md` — cómo montar un sitio de calculadora con datos oficiales (DOR,
  tablas en PDF, dos columnas con PyMuPDF, validación, generador estático, capa SEO, monetización,
  regla de corte).
- `references/sam-gov.md` — licitaciones federales: qué hace falta para pujar y la API pública de
  SAM.gov que responde sin key (parámetros que filtran y los que se ignoran).
- Skill `clientes-locales-miami` — cuando la idea pasa el corte y hay que **venderla** a negocios de
  barrio: prospección sin web con Places, auditoría del sitio del cliente y escalera de precios.
