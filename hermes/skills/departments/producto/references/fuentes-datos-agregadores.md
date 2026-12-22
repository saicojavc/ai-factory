# Agregadores: la fuente de datos decide antes que el producto

Un agregador (eventos, restaurantes, ofertas, inmuebles, precios) no falla por la app: falla
porque los datos no se pueden obtener de forma legal y estable. Antes de costear el producto,
probar la fuente. Si no pasa esta prueba, el veredicto es STOP por muy buena que sea la idea.

## Las tres pruebas, en este orden y con comandos

1. **¿Existe una API de descubrimiento?** No basta con que la empresa tenga API: casi siempre es
   para *sus* datos (tu organización, tu catálogo), no para buscar los de todos.

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' "https://api.<servicio>.com/v3/search"
   ```

   Y leer la documentación buscando la palabra **deprecated** al lado del endpoint de búsqueda. Un
   endpoint retirado sigue documentado durante años y devuelve 404 o 401 sin explicar por qué.

2. **¿Los términos permiten el uso?** Scraping del buscador de una plataforma es la vía que se rompe
   cada mes y la que puede costar caro. Si la única forma de tener los datos es raspar el HTML, el
   producto no existe: existe una dependencia.

3. **¿Aguanta un cambio de maquetación?** Cada adaptador necesita un fixture grabado y un test que
   falle cuando la forma del dato cambie. Sin eso, el pipeline se cae en silencio y la app enseña
   registros viejos sin avisar.

## Lo que se encontró al probar las fuentes de eventos (Miami, 2026)

| fuente | API de descubrimiento | veredicto |
|---|---|---|
| Eventbrite | **retirada** (búsqueda pública cerrada en 2019); solo funciona con tu propia organización | ❌ no sirve para agregar |
| Meetup | GraphQL solo para suscriptores de Meetup Pro; el REST antiguo está retirado | ❌ de pago |
| Luma | sin API pública; solo endpoints internos | ❌ scraping |
| **Localist** (universidades: FIU y muchas otras) | `https://<institución>/api/2/events?days=90&pp=100` → JSON, sin clave | ✅ **empezar aquí** |
| Bibliotecas públicas | feed JSON/RSS propio (`/rss/events`) que suele exigir los mismos parámetros que el buscador | ⚠️ hay que resolver la query |
| Ticketmaster Discovery / SeatGeek | clave gratuita, cuota diaria | ⚠️ catálogo de pago: sirve para «qué hay», no para «qué es gratis» |
| Calendarios municipales | ICS/HTML; muchos son JS | ⚠️ buscar el `.ics` real por municipio |

**El patrón que se repite en todos los sectores**: lo comunitario y gratuito no está en las
plataformas comerciales —que cierran el acceso justo cuando hay un negocio alrededor— sino en
calendarios institucionales (universidades, bibliotecas, ayuntamientos, parques). Esas fuentes son
abiertas, legales y estables, y son las que nadie agrega. Ahí está la cuña.

## Consecuencia arquitectónica que hay que decir en el veredicto

- **La app sola no puede ingerir**: el navegador no lee otros dominios (CORS). Un agregador necesita
  backend + cron, aunque el cliente sea móvil o Flutter Web. Coste real con este volumen: 0-3 $/mes.
- **La clave de una API nunca va en el cliente.** Si el plan la mete en la app, el producto tiene un
  secreto regalado en cada instalación.
- **Zona horaria y zona geográfica se normalizan en la ingesta**, no en la vista.
- **El trabajo que decide no es el algoritmo, es la curación**: revisar categorías, caducados y
  duplicados. Con 40 registros se hace a mano; con 200 ya no. Eso marca el techo de ciudades que se
  pueden cubrir con una persona.
- **Monetización**: si el contenido es gratuito por definición, no hay ingreso por transacción. Queda
  patrocinio o boletín. Se dice en el veredicto antes de que el dueño invierta semanas.
- **Deduplicar por día exacto antes de la ventana horaria**: con una tolerancia de ±2 h y umbral de
  similitud alto, dos ediciones del mismo evento recurrente se fusionan en una. Y no fusionar si la
  duración difiere más de la mitad.

## Cómo se entrega

El documento para el agente que continúe lleva: contrato de datos canónico (`id` = `fuente:source_id`,
`start_utc`, `timezone`, `last_seen`, `status`), las fases con criterio de aceptación y horas, y
una sección explícita de **lo que no se hace** (scraping de plataformas, claves en el cliente, horas
locales sin zona). Sin esa sección el agente vuelve a proponer el scraping como primer paso.
