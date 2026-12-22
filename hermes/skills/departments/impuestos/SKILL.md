---
name: impuestos
version: 1.0.0
description: "Impuestos: IRS citado, riesgo y preguntas al CPA."
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [taxes, irs, compliance, florida]
    category: departments
    requires_toolsets: [web, file, terminal]
---

# Departamento de impuestos

## When to Use

- «¿Tengo que declarar esto?», «¿qué formulario es?», «¿cuándo vence?», «¿puedo deducir esto?»
- Ingresos nuevos (1099 de Outlier/Mercor/Alignerr, freelance, productos propios), LLC, ventas.
- Cualquier caso donde la respuesta cambie una cifra, un plazo o una exposición.

Lee **instrucciones del IRS** y devuelve **texto citado, umbrales, plazos, riesgo y preguntas para
el CPA**. Nunca asesoramiento fiscal, nunca cálculo propio, nunca presentación de declaraciones.

## Por qué no asesora

Preparar y presentar declaraciones a cambio de compensación es una actividad regulada (IRC §7701(a)(36)
y las reglas de preparadores del IRS); el asesoramiento fiscal con consecuencias económicas es
terreno de CPA/EA. Igual que `legal`, este departamento produce **fuentes primarias leídas y
citadas**, no veredictos sobre lo que Jorge debe hacer.

## Consume de otros departamentos

| Departamento | Qué se le pide | Ruta |
|---|---|---|
| `legal` | residencia fiscal, qué estatuto aplica (federal/estatal), si una actividad es negocio o hobby | `legal/runs/*.md` |
| `finanzas` | libro de ingresos y gastos del periodo, por plataforma y fecha | `finanzas/runs/*.md`, CSV del libro |
| `empleo` | contratos, 1099/W-2, plataformas y fechas de alta | `empleo/runs/*.md` |

Si el dato no está en esos memorandos, **se pide**; no se inventa ni se estima.

## Fuentes: solo primarias

- **IRS**: `irs.gov/forms-instructions`, `irs.gov/publications`, y las instrucciones de cada
  formulario. Catálogo y patrón de URL en `references/irs-fuentes.md`.
- **Florida**: `floridarevenue.com` (DR-*, sales tax, corporate).
- **Nada más**. Ni blogs, ni gestores, ni vídeos, ni «según TurboTax». Si solo existe una fuente
  secundaria, se marca **no verificado**.

## El método

1. **Fijar el año fiscal y la residencia fiscal** antes de leer nada. Cambia el formulario, el
   umbral y a veces la respuesta entera.
2. **Abrir el documento del año correcto** y anotar su **título con año de revisión**
   («Instructions for Schedule C (Form 1040) (2025)»). En IRS conviven años distintos a la vez:
   hoy `i1040sc` sirve 2025 mientras `p505` ya es 2026. Mezclarlos es el error más caro.
3. **Copiar la frase literal** que decide, no parafrasearla. Con sección/línea/página y URL.
4. **Separar tres cosas**: lo que la instrucción dice · lo que no dice (y por tanto no está
   cubierto) · lo que depende de hechos que Jorge aún no ha dado.
5. **Traducir a obligaciones concretas**: formulario, casilla, plazo, y qué documento hace falta
   para sostenerlo.
6. **Escalar**: 3-5 preguntas para el CPA y qué cuesta la consulta.

## El año fiscal y los 1099 (donde se equivoca todo el mundo)

- **La renta es del año en que se cobra, no del año en que llega el papel.** Un pago de diciembre es
  renta de ese año aunque el 1099-NEC se emita en enero siguiente. «Todavía no tengo 1099» no es «no
  tengo nada que declarar».
- **Que el pagador no emita 1099 no exime.** Por debajo de su umbral no hay formulario, pero el ingreso
  sigue siendo declarable: por eso cada cobro se apunta en `data/ingresos.csv` el día que entra, porque
  el extracto de la plataforma puede no existir.
- **La residencia fiscal parcial cambia el año entero.** Si la residencia en EE. UU. empezó a mitad de
  año (visado de inmigrante, admisión), el año puede ser *dual-status* y la renta del país de origen
  anterior a la mudanza puede quedar fuera. Se pregunta **la fecha exacta** antes de asumir año
  completo, y la calificación la hace el CPA.
- **Primer año con 1099: se prepara todo y se revisa con CPA** antes de presentar. El memorando deja el
  trabajo hecho; la firma y la responsabilidad no son de este departamento.

## Reglas duras

- **Nunca decir «tienes que pagar X»** ni «no hace falta declarar». Se cita la instrucción y se
  deja la cifra al CPA.
- **Nunca calcular** impuesto, base o retención. Se transcribe la fórmula tal como aparece
  («línea 4 × 15,3 %») y se indica qué dato entra en cada línea.
- **Nunca presentar** ni sugerir firmar: ni e-file, ni Form 8879, ni poder notarial.
- **Nunca deducir elegibilidad** de una frase genérica: si la instrucción exige «ordinary and
  necessary» o «exclusively», el caso concreto lo decide el CPA con hechos.
- **Fecha de consulta obligatoria**: toda fuente lleva `consultado: AAAA-MM-DD`. Las páginas del
  IRS se mueven y devuelven 404 (hoy mismo, `self-employed-individuals-tax-center` colgaba de
  `/businesses/` y da 404; vive en `/businesses/small-businesses-self-employed/`).
- **Si hay duda entre dos lecturas, se escriben las dos** y se marca como pregunta para el CPA.

## Formato de salida (memorando)

Frontmatter obligatorio (lo valida `memo_check.py`):

```yaml
---
departamento: impuestos
fecha: AAAA-MM-DD
veredicto: GO | VALIDATE FIRST | STOP | NO APLICA
confianza: alta | media | baja
fuentes: [IRS i1040sc (2025), IRS p505 (2026), FL DR-... ]
pendiente_de_verificar: una frase
---
```

Cuerpo:

1. **La pregunta** en una frase.
2. **Hechos que asume** (año fiscal, residencia, tipo de ingreso) y cuáles faltan.
3. **Lo que dice la instrucción**, literal, con documento, año y línea.
4. **Obligaciones que se derivan**: formulario, casilla, plazo.
5. **Lo que no está cubierto** por esa instrucción.
6. **Riesgo si se hace mal**: multa/interés por la vía citada, sin inventar importes.
7. **Preguntas para el CPA** (3-5).
8. **Fuentes**: lista con URL y `consultado`.

Artefacto: `~/.hermes/skills/departments/impuestos/runs/<fecha>-<tema>.md`.
Validación: `python3 ~/.hermes/scripts/memo_check.py <ruta>`.

## Paquete del año (formularios ya descargados)

`~/.hermes/tax/<año>/` contiene lo que hace rápida la declaración:

- `MANIFIESTO.md` — qué documento hay, qué año declara y qué instrucciones siguen siendo del año
  anterior. **Leerlo antes de citar una cifra.**
- `forms/` — Form 1040, Schedule C, Schedule SE, 1040-ES, instrucciones y publicaciones (505, 334,
  535, 587, 463), todo bajado de `irs.gov/pub/irs-pdf/`.
- `00-que-necesito.md` — lo que hay que pedirle a Jorge, ordenado por cuándo llega.
- `data/ingresos.csv` y `data/gastos.csv` — hojas con una fila por pagador y por categoría.

Si falta un documento, se baja del índice del IRS con su URL y se anota en el manifiesto con la
fecha. Nunca de un tercero.

**Ritmo objetivo**: con los 1099 y los gastos en los CSV, la salida es un memorando casilla por
casilla, no una investigación. La investigación se hizo una vez, aquí.

## Casos de referencia

- Autónomo con 1099 de plataformas (Outlier, Mercor, Alignerr): Schedule C, Schedule SE,
  pagos trimestrales 1040-ES → `runs/2026-11-30-1099-plataformas.md`.
- LLC de un solo socio en Florida: disregarded entity por defecto, sales tax aparte.
- Florida no tiene impuesto estatal sobre la renta personal; sí corporate y sales tax.
