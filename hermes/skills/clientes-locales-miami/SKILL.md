---
name: clientes-locales-miami
description: "Vender software a negocios locales de Miami."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ventas, smb, miami, prospeccion, auditoria, freelance]
    category: finance
    related_skills: [product-idea-validation, empleo, pdf]
---

# Clientes locales de Miami · prospección, auditoría y oferta

## When to Use

- Jorge quiere **vender** algo a negocios de la zona (guarderías, restaurantes, peluquerías,
  condominios) o busca **a quién** vendérselo.
- Pide auditar la web de un negocio local «solo por auditarla» antes de ofrecerle algo.
- Hay que poner precio a un trabajo pequeño de freelance: web, bot, panel.

No es la skill de empleo (`empleo`) ni la de validar una idea propia (`product-idea-validation`):
aquí el comprador es un negocio de barrio y lo que se vende es una mejora concreta.

## Las cinco reglas que deciden

1. **El producto tiene que poseer un flujo que ya existe en papel o WhatsApp.** Una calculadora, un
   informe o un aviso es una función que depende de que el dueño se acuerde de alimentarla: se muere en
   el tercer mes. Se vende **sustituir** algo (la libreta, el teléfono que suena, la hoja de cálculo),
   nunca añadir una herramienta a las seis que ya paga.
2. **Se vende el cierre de una fuga medible, no «digitalización».** La frase que abre una puerta no es
   «te hago una web»: es «¿cuántas llamadas se te quedan sin coger al mediodía?». Si el dueño puede
   medir la fuga en la primera visita, la puede pagar.
3. **Entrada barata, recurrente caro.** Los arreglos visibles (enlazar la ficha de Google al sitio, un
   sitemap, las cabeceras) se hacen casi gratis y son la tarjeta de visita; el negocio está en el alta
   (600-900 $) y la mensualidad (79-149 $). Coste real por cliente: 3-6 $/mes. Margen ~94 %.
4. **Nunca se presenta una auditoría como «te hackearon».** Si no hay nada explotable, se dice: los
   hallazgos son operativos —se pierden clientes sin enterarse—, no de intrusión. Inventar gravedad
   quema la relación en la primera pregunta técnica que haga el dueño.
5. **Una relación personal vale más que veinte correos en frío, pero solo si esa persona se compromete a
   presentar.** Un conocido que «trabaja en el mismo edificio» no es un canal: son empresas distintas y
   nadie presenta a nadie por compartir ascensor. Con presentación real, se pide una reunión de quince
   minutos y se entra con una pregunta, no con una propuesta; sin ella, el contacto es en frío y no se
   monta la ronda sobre una coincidencia.

## Qué flujo se vende y cuál no

- **Pedidos antes que reservas.** Un pedido mueve dinero hoy; una reserva perdida no siempre se nota. El
  local que nunca tomó reservas no echa de menos un bot que las tome, y el que las toma ya tiene Google
  «Reservar» gratis u OpenTable. Las reservas solo se venden donde el no-show duele —mesas limitadas,
  zona cara— y ahí el producto es **el depósito**, no la reserva.
- **El rival del pedido directo no es DoorDash, es el proveedor de «cero comisión».** Los marketplaces
  traen demanda y cobran 25-30 %; contra eso no se compite por función. El hueco es el local que **ya**
  toma pedidos por teléfono o WhatsApp, sin web ni tablet: se le vende que no se le pierdan las llamadas
  de la hora punta, no «pedir online».
- **Descartado el coste por plato:** cruzar facturas con recetas está bien como función, pero no posee
  ningún flujo (la compra es del proveedor, la venta del TPV) y depende de que el dueño mande fotos cada
  semana. Si vuelve a aparecer, el listón es poseer el flujo de compra o el de menú, no calcular por
  fuera.
- **Tamaño del cliente, en una cuenta.** Guardería: plazas × ocupación × mensualidad (79 plazas al 85 % y
  250-350 $/semana son 50-70 k al mes) — con eso se decide si merece una propuesta de 99 $/mes o si es un
  negocio de barrio sin margen. Restaurante: ticket medio y pedidos repetidos, no facturación total.

## Prospección: encontrar los que no tienen web

Google Places (New) devuelve nombre, teléfono, web, nota y número de reseñas por ficha. Barrido y
filtro, con la clave en `~/.hermes/.env` como `GOOGLE_MAPS_API_KEY`:

```python
# 1) barrido por consultas de zona (2 páginas por consulta, deduplicado por place id)
#    "restaurantes en Kendall Miami", "cafeterias Kendall", "comida cubana Kendall", ...
POST https://places.googleapis.com/v1/places:searchText
  X-Goog-FieldMask: places.id,places.displayName,places.formattedAddress,
                    places.nationalPhoneNumber,places.websiteUri,places.rating,
                    places.userRatingCount,places.types,nextPageToken

# 2) filtro que deja candidatos de verdad
sin websiteUri  +  con nationalPhoneNumber  +  rating >= 4.2  +  userRatingCount >= 80

# 3) ordenar por reseñas (proxy de volumen) y guardar CSV en ~/Documents/
```

Medido en Kendall: 15 consultas → **338 locales únicos** → **21 candidatos** tras el filtro. Menos de
80 reseñas suele ser un local sin clientela, no un cliente potencial.

### Barrido B2B alrededor de una dirección (empresas, no locales)

Para una zona concreta —un edificio, un parque de oficinas, un polígono— el barrido es el mismo con otras
consultas («software company», «IT services», «managed service provider», «web development») y un sesgo
geográfico:

```
"locationBias": {"circle": {"center": {"latitude": LAT, "longitude": LON}, "radius": 800}}
```

Dos trampas de herramienta: `locationRestriction` con círculo devolvió cero resultados en bucle donde
`locationBias` sí responde, y el JSON con comillas anidadas se rompe en la shell — se escribe el cuerpo a
un fichero y se manda con `curl -d @body.json`. Después se filtra en Python por la dirección y se quitan
comercios (Apple, Best Buy, T-Mobile) y proveedores de oficinas.

**Una suite compartida no es una empresa.** Si media docena de fichas comparten «Suite 2201» y en esa
misma dirección aparece el proveedor de espacios (Regus, Anex Office, executive suites), son buzones con
recepción: no hay oficina, no hay nadie a quien visitar y el teléfono puede ser de otro condado. Lo mismo
con un LLC recién constituido, sin web ni teléfono, en una de esas suites: es un proyecto personal, no un
cliente. Antes de armar la ronda se exige web propia y equipo visible; el resto se marca como dirección
postal.

**Los food trucks son los mejores candidatos** de esa lista: viven del teléfono, no tienen web y no
pueden pagar el 25-30 % de comisión de un marketplace.

### Pitfall que invalida la prospección

**«No tiene web en Google Maps» no significa «no tiene web».** Una marca con tres sedes puede tener un
sitio completo y solo la ficha del local estar sin enlazar. Antes de vender, buscar el nombre de la
marca: la web, sus sedes y su página de matrícula o de empleo. Si existe, el hallazgo es otro —y mejor—:
*la ficha no enlaza al sitio*, que se arregla en diez minutos y demuestra que sabes mirar.

## Auditoría antes de la oferta

Checklist, comandos y cómo explicar cada sigla sin jerga: `references/auditoria-web.md`. El resumen que
importa: cabeceras de seguridad, TLS, `robots.txt` y `sitemap`, rutas expuestas (`.env`, `.git`), huella
técnica, formularios y a qué endpoint escriben, analítica y consentimiento, peso de las imágenes.

Lo que de verdad se encuentra en negocios pequeños, por orden de valor comercial:

1. **El formulario escribe a un Google Apps Script o a un Gmail.** Sin autenticación, sin CRM y con
   `mailto:` de respaldo: si el script falla, la solicitud se pierde en silencio. Es el hallazgo que
   vende, y se comprueba con un `GET` al endpoint (responde «… is live» o similar) sin enviar datos.
2. **Cero cabeceras de seguridad.** No es una brecha, es dejadez; se explica como tal.
3. **Correo del negocio en Gmail** con dominio propio disponible: coste de credibilidad.
4. **Sin sitemap ni Search Console**: nadie sabe por qué palabras les encuentran.
5. **Analítica sin banner** y **logo/fotos sin optimizar** (peso en móvil).

## La oferta, en tres fases y una sola venta

| Fase | Contenido | Precio |
|---|---|---|
| 0. Entrada | Enlazar fichas de Google, sitemap, cabeceras, imágenes | 0-150 $ |
| 1. Captación | Bot de WhatsApp que responde y agenda; panel con las solicitudes del día | 600-900 $ + 99 $/mes |
| 2. Cobro | Formulario/matrícula y cobro con Stripe y recibo automático | +50 $/mes |
| 3. Comunicación | Avisos y fotos a clientes o familias | +80 $/mes |

Se vende **una** cosa: «que ninguna persona que pregunte se quede sin respuesta». Las fases 2 y 3 se
mencionan como futuro, no se presupuestan en la primera reunión.

## Regla de corte

15 visitas en persona → 5 demos con el bot funcionando en el móvil → **2 que paguen** el alta. Si no
salen, se cierra y no se escribe producto. La demo se enseña, no se explica: 40 segundos de vídeo o el
móvil en la mano valen más que cualquier propuesta.

## Cómo construir lo que se vende

El MVP del bot —Meta Cloud API, webhook, menú interactivo, panel y Stripe— está paso a paso, con sus
límites y sus errores caros, en `references/whatsapp-mvp.md`.
