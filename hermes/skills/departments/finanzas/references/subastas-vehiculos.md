# Subastas de vehículos en Miami-Dade: canales, coste real y verificación

Para «¿se pueden comprar carros decomisados / del sheriff a precio ridículo?». La respuesta corta que
se entrega primero: **se puede, no es una mina**. Debajo, lo que hace falta para no perder dinero.

## Los cuatro canales (no hay uno solo)

| canal | qué vende | dónde |
|---|---|---|
| **Condado — flota retirada** | sedanes, vans, buses, equipo | GovDeals / AllSurplus, vendedor «Miami-Dade County» (id **7167**) |
| **Sheriff — decomiso** | bienes incautados tras proceso judicial | BIDERA + Dixie Transport («Court Property Custodian»); FS 932.701-932.706 |
| **Grúas y abandonados** | coches sin reclamar | subastadores con licencia, anuncios en floridapublicnotices.com; FS 705.103 |
| **Federal** | decomisos de caso federal | US Marshals (Bid4Assets, Apple Auctioneering), Treasury TEOAF |

En Miami-Dade el volumen local es **mínimo**: comprobado, el perfil del condado tenía 24 lotes y **un
solo vehículo**. Lo que de verdad se mueve son las subastas del sheriff de los condados vecinos
(Broward sobre todo), que sí traen 25-30 vehículos por evento.

## Cómo se leen estos sitios (lo que funciona)

- **GovDeals / AllSurplus**: `curl` y el navegador headless reciben «Access Denied» (Akamai), pero la
  página se lee bien con `web_extract` y devuelve el micrositio del vendedor con las categorías y los
  enlaces `/en/asset/<id>/7167`. Los enlaces con nombre son la lista; el detalle trae VIN, millas,
  condición y si arranca.
- **BIDERA**: es una SPA; `web_extract` da solo el encabezado. Con el navegador, `document.body.innerText`
  devuelve la lista completa de lotes con puja actual, número de pujas y tiempo restante, más el
  «First Lot Closes» y la prima del comprador en la cabecera del evento. `bidera.com/Events` lista los
  activos y los próximos; los cerrados sirven para ver a qué precio se fue cada modelo.

## El coste real

**precio puesto en casa ≈ puja × 1,20 + reparaciones**

- Prima del comprador: **13 %** medido en las subastas del sheriff (varía por subastador, 10-15 %).
- Sales tax de Miami-Dade: **7 %**.
- Grúa o transporte si no arranca: 150-300 $.
- Título, placas y trámites: 100-200 $.
- Reparaciones: 500-2.000 $ en flota con 120.000+ millas que no se ha podido probar.

## Lo que dice la letra pequeña (y hay que leer en voz alta al usuario)

- «As-is, where-is», sin devolución ni garantía; «all sales are final» en el condado.
- «Customers are NOT allowed to turn on any vehicle during physical inspection»: no se prueba, no se
  arranca. El estado se deduce de las fotos y del texto («NOT running», «engine problems»).
- **Título**: el condado lo manda por correo (etiqueta prepaga a `PIOD-CAPINV@miamidade.gov`); en
  general los vehículos del condado salen con título limpio **salvo que la ficha diga otra cosa**
  (Certificate of Destruction, salvage). «Bill of sale only» = no se puede matricular.
- Sin el Bill of Sale firmado no se libera el vehículo en el punto de recogida.

## Cómo se decide si un lote es bueno

1. Precio de mercado del mismo año/millas en Miami (particular, no concesionario).
2. Restar el coste real de arriba, no la puja.
3. **El número de pujas es el termómetro**: 100+ pujas significa que el mercado ya lo encontró y el
   margen se ha ido. Los chollos están en lotes con 5-20 pujas y fotos malas.
4. Los que suelen dejar margen: coches de flota con pocas millas y daño cosmético (un CR-V de 38.000
   millas), vans familiares, pickups. Los que no: deportivos, lujo decomisado y todo lo que huela a
   ex-policial con horas de ralentí.

## Veredicto que se entrega

«Se puede comprar y hay coches baratos, pero no es una mina: poco volumen, sin garantías, 20 % de costes
ocultos y competencia profesional.» Como compra informada para coche propio, tiene sentido; como negocio
de reventa exige taller y tiempo completo. Y siempre con la lista de lotes, puja actual y enlace, no con
una descripción del mecanismo.
