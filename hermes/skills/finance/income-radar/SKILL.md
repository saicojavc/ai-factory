---
name: income-radar
description: Weekly income-idea radar report for Jorge in Miami.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, income, product-ideas, miami]
    category: finance
    requires_toolsets: [web, file, terminal]
---

# Income Radar — ideas de desarrollo que pueden generar ingresos

## When to Use

- The weekly cron fires (Mondays 08:00) and asks for the income report.
- Jorge asks directly for ideas to make money with development work.

## Who this is for

Jorge: ingeniero de software (mid-senior) en Kendall (Miami, FL). **No es solo Android**: hace
Kotlin/Compose, pero también sistemas web (front + back) y sistemas con IA (agentes, RAG,
automatizaciones). Con IA a mano se considera capaz de construir un producto viable en cualquier
stack que la idea pida. **Tiene bastante tiempo libre**, así que el cuello de botella no es el
tiempo de construcción: es la evidencia de que alguien paga.

Bilingüe español/inglés. Capital limitado. No quiere un marketplace de dos lados ni ventas
enterprise.

**No estanques el radar en Android.** Si la mejor idea de la semana es un back office web o un
agente de IA, esa va primero. Android es una capacidad, no el filtro: como mucho dos de las tres
ideas deberían ser móviles, y una de ellas tiene que justificar por qué necesita una app y no una
web (cámara, offline, notificaciones, hardware, presencia en el móvil del cliente).

## Method (follow in order, do not skip)

1. **Collect signals** — 5-8 searches. Rotate the angles week to week so the report does not
   rehash the same market. Rota también el **tipo de producto**, no solo el sector: una semana
   puede salir un back office web, otra un agente de IA, otra una app Android.
   - Vertical Miami: marina/naútica, med spa/estética, inmobiliaria y property management,
     construcción y contratistas, logística y comercio LATAM↔Florida, turismo, salud dental,
     restaurantes, seguros, legal immigration services.
   - Sistemas web con hueco: portales de cliente, back offices que hoy son Excel + WhatsApp,
     integraciones entre herramientas que el negocio ya paga (QuickBooks, Jobber, Shopify,
     Clio), APIs públicas que acaban de abrir una capacidad nueva.
   - Sistemas con IA que se pueden cobrar: extracción de documentos (facturas, pólizas,
     contratos), atención de primer nivel sobre un corpus concreto, agentes que mueven un
     proceso con aprobación humana. El diferencial es el dato y la integración, no el modelo.
   - Demanda y disposición a pagar: informes SMB 2026 (vCita, Upwork, G2), Product Hunt
     leaderboards del mes, Show HN, indie hackers, changelogs de APIs que abren un hueco.
   - Fricción operativa real: foros y reseñas donde dueños de negocio se quejan de un proceso
     manual concreto (reseñas de software incumbente son la mejor fuente: 1-2 estrellas).
2. **Filter with vetoes** (any veto kills the idea, no exceptions):
   - necesita más de ~5.000 $ de capital o licencias (seguros, MSB, healthcare data).
   - marketplace de dos lados con problema de huevo y gallina.
   - ciclo de venta enterprise (>3 meses) o procurement.
   - el comprador no existe: no puedes nombrar 10 negocios concretos que lo pagarían hoy.
   - ya hay 3+ competidores directos sirviendo exactamente el mismo nicho en Miami → entonces
     la idea solo vale como "cambia la cuña", y hay que decir cuál.
3. **Score each idea** /10, five criteria 0-2: (a) evidencia de demanda citable, (b) comprador
   alcanzable con un email o una llamada, (c) construible por él solo en semanas, no en meses
   (con IA y tiempo libre disponible, 6-8 semanas es razonable si el alcance está acotado;
   puntúa bajo solo si el MVP realista pasa de ~2 meses), (d) defensa (datos, integración o
   relación que no se copia en un fin de semana), (e) camino a los primeros 1.000 $ en 90 días.
4. **Write** the report (format below) and persist it.

## Output format (Telegram-friendly, no tables)

```
RADAR DE INGRESOS — <fecha>

<b>1. <nombre de la idea></b> — <puntuación>/10
Cuña: una frase.
Evidencia: 2-3 hallazgos con enlace y fecha. Sin fuente, no entra.
Quién paga: rol + rango de precio + por qué ahora.
Ángulo Miami: lo que solo tú puedes ver desde ahí (idioma, densidad, puerto, etc.).
MVP en 2 semanas: lo mínimo que ya cobra.
Primer cliente: el canal concreto (dónde llamar, a quién).
Riesgo real: el motivo por el que podría fracasar, sin edulcorar.

(repetir para 2 y 3; máximo 3 ideas, nunca rellenar)

DESCARTADO ESTA SEMANA (1-3 líneas, con el motivo del veto)

ACCIÓN DE LA SEMANA: una sola, medible, que Jorge pueda hacer en 30 minutos.
```

Reglas de tono y honestidad:
- Español, directo, sin hype ni "revolucionario". Nada de tamaños de mercado inventados.
- Si la evidencia es débil, dilo en la misma línea del hallazgo.
- Nunca inventes precios de competidores, fechas ni estudios. Si no lo viste en la búsqueda,
  no existe para este informe.
- Si una semana no hay 3 ideas que pasen los vetos, entrega 1 o 2 y di explícitamente
  "solo pasaron N, no relleno". Un informe corto y bueno vale más que tres ideas de relleno.
- Máximo ~450 palabras. Es un mensaje de Telegram, no un informe de consultoría.

## Deduplicación (obligatorio)

Antes de escribir, lee `~/.hermes/income-radar/ideas.jsonl`. No repitas una idea cuyo `slug`
ya exista. Si una idea vieja sigue viva y merece seguimiento, escribe una línea al final:
"Del archivo: <slug>, sigue en pie / muere porque <motivo>".

Al terminar, añade cada idea nueva a `ideas.jsonl` como una línea:
`{"date": "YYYY-MM-DD", "slug": "kebab-case", "name": "...", "score": N, "status": "nueva"}`

Y guarda el informe completo en `~/.hermes/income-radar/reports/YYYY-MM-DD.md`.

## Pitfalls

- No propongas cursos, contenido, ni "apps para aprender X": Jorge quiere ingresos de
  producto/servicio técnico, no economía de creador, salvo que lo pida.
- Cuidado con el sesgo de "lo que a mí me gustaría construir": la prueba es que alguien
  esté pagando hoy por algo parecido.
- Miami no es un mercado genérico: si la idea funciona igual en Ohio, el ángulo local es
  decorativo y hay que decirlo.
- Herramientas de agente (MCP, wrappers de API) se copian en un fin de semana: baja la
  puntuación de defensa salvo que haya datos propios o distribución. Un producto con IA **sí**
  puede puntuar alto si el foso es el dato, la integración con el sistema que el cliente ya
  usa, o el acceso al cliente.
- No confundir «puedo construirlo» con «alguien lo paga». Con tiempo libre de sobra el riesgo
  se mueve del lado técnico al comercial: si no puedes nombrar diez compradores concretos, la
  idea no entra por muy divertida que sea de programar.
