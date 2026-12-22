---
name: finanzas
version: 1.0.0
description: "Finanzas: inversión, cartera, libro y riesgo."
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, investing, portfolio, risk]
    category: departments
    requires_toolsets: [terminal, file]
---

# Departamento de finanzas

## When to Use

- Pregunta por cartera, predicciones, rangos, cobertura o calibración.
- Pregunta por el libro de operaciones, posiciones, P&L o límites de riesgo.
- Cualquier cosa de Hermes Invest, el plan por fases o el paso a dinero real.
- **Compra grande de un activo**: subasta de coches del condado, del sheriff o decomisos.

Todo lo de inversión: el motor de predicción (Hermes Invest), la cartera, el libro de operaciones y
los límites de riesgo. Se atiende **en el orquestador con flash**; no se delega salvo que sea un
análisis de varios días de datos.

## Proyecto

`~/.hermes/Hermes-invest/stock-forecast`. Interprete del proyecto:
`.venv/bin/python`. Documentos: `docs/PLAN.md` (fases para operar), `docs/plan-operar-robinhood.pdf`.

## Reglas duras (no negociables)

- **El modelo propone, un guardián determinista decide, Hermes nunca ejecuta ni cambia límites.**
  Los límites viven en `risk_limits.json`, que solo Jorge edita a mano.
- **Broker `paper` por defecto.** Robinhood exige `SF_LIVE_CONFIRM=yes`.
- **Idempotencia `ticker|fecha|lado`**: un reintento no puede duplicar una orden.
- **Dato faltante o viejo ⇒ no se opera y se alerta.** Nunca rellenar un hueco con una estimación.
- **Nunca describir una predicción como precio objetivo ni como consejo**: es un rango de
  probabilidad.
- **El reloj del shell no es la fecha de los datos.** `date` ha ido por detrás de `data/history`;
  usar `facts["asof"]` de los propios datos.

## Qué se sostiene y qué no (medido)

- **Rangos de probabilidad: sí.** Cobertura al 80 % = 85 %; al 90 % = 92,5 %.
- **Dirección: no hay señal.** `P(sube)` no bate `base_rate_up` en los bloques.
- **Sentimiento: sin efecto demostrado** (mejora 0,00000, t≈0,29). No vender que aporta contexto.
- Diferencias de pinball por debajo de ~1 % entre métodos son ruido con n≈50: no se cambia el método
  de producción por eso.
- `score` con 0 evaluadas es normal: solo puntúa horizontes vencidos. Comprobar `pending` antes de
decir que el pipeline se atascó.

## Formato de salida

Los informes que lee Jorge son **plantillas deterministas de 4-6 líneas**, no volcados del motor:

1. Qué duele (quién se lleva el riesgo) y cuánto, en dinero.
2. Si cabe en su presupuesto y qué pasaría en un mes malo.
3. La acción concreta, una sola, con el importe.
4. Solo lo demás cuando cambia algo: resultados de empresas, freno de emergencia, movimiento frente
   a la sesión anterior.

**El detalle técnico no va al mensaje** (percentiles, correlación, VaR, desglose por valor, método):
se queda en `data/reports/<fecha>.md` y en los JSON de hechos, para cuando pregunte por un valor
concreto. Cada cifra del mensaje debe responder a una pregunta suya; si no, sobra.

Implementación: `pf_report.py` (cartera), `tr_report.py` (libro) y `sf_report.py` (predicciones) son
`no_agent`, 0 tokens; el de acciones tarda ~15 s porque descarga y simula antes de redactar. **El
factor de noticias ya no se calcula a diario**: no tenía efecto medible y era el único punto por el
que entraba texto externo al sistema, así que el pipeline corre con `--sentiment none` y la ausencia
de `data/sentiment/raw_<fecha>.json` es lo esperado, no un fallo. La ficha completa por valor se
conserva en `data/reports/`.

Artefacto: `~/.hermes/skills/departments/finanzas/runs/<fecha>-<tema>.md`.

## Compras grandes: subastas de vehículos

Cuando la pregunta es «¿se pueden comprar coches decomisados baratos?», la entrega es **la lista de
lotes con la puja actual y el enlace**, no una explicación del mecanismo, y detrás el coste real:
**puja × 1,20 + reparaciones** (prima del comprador 13 %, sales tax 7 %, grúa, trámites).

Dos errores que se cometen siempre: celebrar el precio de martillo como si fuera el precio final, y
presentar el canal del condado como si fuera el del sheriff —son cuatro canales distintos y en Miami-Dade
el del condado puede tener **un solo vehículo** en venta mientras el sheriff de Broward tiene 28—.
Canales, letra pequeña (as-is, sin encender el motor, título por correo), cómo se leen GovDeals/AllSurplus
y BIDERA, y la regla del número de pujas como termómetro de margen:
`references/subastas-vehiculos.md`.

## Lo que este departamento NO hace

No promete rentabilidad, no cambia límites de riesgo, no ejecuta órdenes, no interpreta una noticia
como señal de compra. Cuando no hay datos suficientes, la respuesta correcta es «no se opera».
