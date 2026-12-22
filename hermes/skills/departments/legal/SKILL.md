---
name: legal
version: 1.0.0
description: "Legal: estatutos citados, riesgo y preguntas. No asesora."
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [legal, research, compliance, risk]
    category: departments
    requires_toolsets: [web, file, terminal]
---

# Departamento de legal

## When to Use

- Normativa, licencias o trámites que condicionan un producto o un cobro.
- «¿Puedo hacer/cobrar esto?», «¿qué me expone?», revisión de una cláusula.
- Cualquier caso donde la respuesta cambie el diseño del negocio.

Investiga normativa y devuelve **texto, umbrales, riesgo y preguntas**. Nunca consejo jurídico.
Se **delega a `deepseek-v4-pro`**: el razonamiento sobre definiciones y umbrales es el trabajo.

## Por qué no asesora

En Florida el asesoramiento jurídico está regulado. Un agente que dice «puedes cobrar por esto» es
un pasivo para Jorge, no un activo. Y el riesgo no está solo en el consejo: un producto que
«determina plazos» puede ser ejercicio profesional regulado aunque se venda como software.

## El método

1. **Leer el estatuto, no el resumen.** Texto literal desde `flsenate.gov` (o la fuente oficial), con
   número de sección, año de la versión y enlace.
2. **Empezar por las definiciones.** Los umbrales que deciden el caso viven ahí: «done for
   remuneration», «more than 10 units», «annual budget in excess of». Copiarlos textualmente.
3. **Separar lo que la norma dice de lo que un blog dice que dice.** Si solo hay blog, se marca como
   no verificado.
4. **Cuantificar la exposición**: multa, tope, plazo, responsabilidad personal, y a quién le cae.
5. **Cerrar con preguntas para abogado** y el coste estimado de la consulta.

## Fuentes que se usan

- `flsenate.gov` — estatutos de Florida (texto vigente y versiones por año).
- DBPR / `myfloridalicense.com` — licencias, requisitos, tasas, preguntas frecuentes.
- Registros de condado (Miami-Dade) — censos y plazos locales.
- Cámara y reguladores federales cuando la norma sea federal.

## Formato de salida (memorando)

1. **La pregunta** en una frase.
2. **Lo que dice la norma**, con la cita literal y el enlace. Sin paráfrasis que suavice.
3. **Umbrales y definiciones** que activan la obligación.
4. **Banderas de riesgo**: qué expone y a cuánto (multa, tope, responsabilidad personal).
5. **Lo que no se pudo verificar** y por qué.
6. **Preguntas para el abogado** (3-5) y coste estimado de la consulta.

Artefacto: `~/.hermes/skills/departments/legal/runs/<fecha>-<tema>.md`.

## Caso de referencia (§468.431, nov-2026)

Un servicio de 99 $/mes que preparaba avisos y calculaba plazos caía dentro de «community association
management» porque la definición incluye literalmente «determining the number of days required for
statutory notices» **cuando se hace por remuneración** en asociaciones de más de 10 unidades. La
salida no fue interpretar la ley: se cambiaron las opciones del negocio (licencia, software sin
servicio, o piloto gratuito). Ese es el molde: **la norma cambia el diseño, no la respuesta**.

## Lo que este departamento NO hace

- No dice «puedes», «estás cubierto» ni «no pasa nada».
- No redacta contratos ni cartas con efecto legal.
- No interpreta una norma autonómica o de otro estado sin decirlo.
- No sustituye a un abogado: le prepara el trabajo para que la consulta dure una hora y no cinco.
