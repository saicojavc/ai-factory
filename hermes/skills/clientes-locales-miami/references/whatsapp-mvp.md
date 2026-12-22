# MVP del bot de WhatsApp · montaje, límites y errores

Producto: recibir una solicitud por WhatsApp, registrarla y avisar a quien tiene que responder. Nada
más en la primera versión.

## Stack

| Pieza | Elección | Por qué |
|---|---|---|
| Canal | **WhatsApp Cloud API** (Meta, oficial) | Los no oficiales (Baileys y similares) te tumban el número |
| Backend | Node + TypeScript (Fastify) | Ejemplos de webhook abundantes, despliegue simple |
| Base de datos | Postgres en Supabase | Conversaciones, solicitudes, sedes, tokens; auth incluida |
| Panel | React + PWA | Se abre en la tablet del local; nada que instalar |
| Cobros (fase 2) | Stripe Payment Links | 2,9 % + 30 ¢, lo paga el negocio |
| Infra | Railway o Fly.io | 20-40 $/mes en total |

## Montaje, en tres días

**Día 1 — cuentas y webhook**
1. Cuenta en Meta for Developers → app de tipo Business → producto WhatsApp.
2. Meta da un **número de prueba** y un *Phone Number ID*. Guardar token y ID en `.env` (nunca en el repo).
3. Webhook: `GET` para la verificación (comparar el `hub.verify_token` que eliges y devolver
   `hub.challenge`) y `POST` donde llegan los mensajes. Tiene que ser **HTTPS público**: en local no
   funciona.
4. Desplegar, pegar la URL y el token en el panel de Meta, y probar escribiéndose a sí mismo.

**Día 2 — menú y conversación**
1. Catálogo en Postgres: platos o programas, con precio y categoría.
2. Responder al «hola» con **lista interactiva** (máximo 10 filas): categorías primero, platos después.
3. Carrito o solicitud en memoria del servidor, identificado por el número de teléfono.
4. Al confirmar: guardar y devolver resumen con número de referencia.

**Día 3 — panel y aviso**
1. Panel con estado por solicitud: nuevo, contactado, cerrado.
2. Aviso a la dueña por correo o WhatsApp. Sin esto el producto no existe.
3. Sonido y refresco automático si va en una tablet de cocina.

## Límites que hay que conocer antes de programar

- **10 filas y 3 botones** por mensaje interactivo. Un menú grande se pagina por categorías.
- **Ventana de 24 h**: si el usuario no escribió primero, solo se puede contactar con **plantillas**
  aprobadas por Meta. Un mensaje libre fuera de la ventana se rechaza y no avisa.
- **El número de prueba no sirve para producción**: hace falta un número verificado con el negocio.
- Los mensajes **iniciados por el cliente** caen en la ventana de servicio y no se cobran; el coste real
  del MVP son las lecturas de LLM (1-4 $/mes por cliente) y el hosting.

## Errores que cuestan un día cada uno

- Usar el número de prueba con clientes reales.
- Olvidar que Meta **reintenta** los webhooks: hay que deduplicar por id de mensaje.
- Guardar el token en el repositorio: se filtra en cuanto el repo es público.
- Probar solo con el propio número: hay que probar con un segundo teléfono y con **audio y foto**, que
  llegan en otro formato (`type` distinto y sin `text.body`).
- Confiar en texto libre para todo: el LLM como respaldo está bien; como único mecanismo, rompe el 30 %
  de los pedidos. El camino principal son botones y listas.

## Qué no entra en el MVP

Cobros, fotos de menores o historiales médicos, integración con TPV o con apps de delivery, app nativa,
IA que «atiende sola», multi-idioma automático. Todo eso es fase 2 o nunca.

## Privacidad cuando el cliente es una guardería

Se guardan nombre del adulto, teléfono y motivo de la consulta. **No** se almacenan datos del menor,
ni documentos, ni información médica: eso vive en el sistema de la guardería, no en el bot. Decirlo en
la propuesta quita la mitad de las objeciones.
