# Fuentes del IRS: dónde está cada cosa y cómo se cita

Catálogo verificado el **2026-11-30** con peticiones reales. Toda cita de este departamento sale de
aquí, con año de revisión y fecha de consulta.

## Patrón de URL (lo que hay que memorizar)

| qué | URL | comprobado |
|---|---|---|
| Índice de formularios e instrucciones | `https://www.irs.gov/forms-instructions` | 200 |
| Índice de publicaciones | `https://www.irs.gov/publications` | 200 |
| Instrucciones de un formulario | `https://www.irs.gov/instructions/i<form>` — p. ej. `i1040sc`, `i1040sse` | 200 |
| Una publicación | `https://www.irs.gov/publications/p<pub>` — p. ej. `p505`, `p334`, `p583` | 200 |
| Centro del autónomo | `https://www.irs.gov/businesses/small-businesses-self-employed/self-employed-individuals-tax-center` | 200 |
| ¿Contratista o empleado? | `https://www.irs.gov/businesses/small-businesses-self-employed/independent-contractor-self-employed-or-employee` | 200 |
| Impuesto estimado | `https://www.irs.gov/businesses/small-businesses-self-employed/estimated-taxes` | 200 |
| Formulario 1040-ES | `https://www.irs.gov/forms-pubs/about-form-1040-es` | 200 |
| Florida (DOR) | `https://floridarevenue.com/taxes/Pages/default.aspx` | 200 |

**Trampa comprobada**: `irs.gov/businesses/self-employed-individuals-tax-center` devuelve **404**.
La página existe solo bajo `/businesses/small-businesses-self-employed/`. Si una URL da 404, se busca
el documento por nombre en el índice, nunca se cita de memoria.

## Documentos de referencia por tema

| tema | documento | año visto hoy |
|---|---|---|
| Ingresos de autónomo, gastos, Schedule C | **Instructions for Schedule C (Form 1040)** — `i1040sc` | 2025 |
| Seguridad Social y Medicare del autónomo | **Instructions for Schedule SE** — `i1040sse` | 2026 |
| Retención y pago estimado | **Publication 505** — `p505` | 2026 |
| Guía de negocio pequeño | **Publication 334** — `p334` | 2025 |
| Empezar negocio y llevar registros | **Publication 583** — `p583` | 12/2024 |
| Pago trimestral | **Form 1040-ES** | vigente |

**Regla**: los años NO coinciden entre documentos. `i1040sc` va por 2025 mientras `p505` ya es 2026.
Mezclar años es el error más caro de este departamento; cada cita lleva su año.

## Cómo se cita (formato exacto)

```
Instructions for Schedule C (Form 1040) (2025), «Deductible expenses», p. 9.
https://www.irs.gov/instructions/i1040sc — consultado 2026-11-30.
```

Cuatro elementos, siempre: **título + año · sección o línea · URL · fecha de consulta**.

Si la frase que decide está en una tabla o en una casilla, se cita la casilla («línea 30») además
de la página.

## Cómo se comprueba que una instrucción sigue vigente

1. El **año entre paréntesis** en el título del documento.
2. La etiqueta **«For use in 2026»** o el año en la cabecera del PDF.
3. Si aparece **Draft** o **Early release**, se marca como borrador y no se usa para decidir.
4. Las páginas del IRS se mueven: se comprueba el **HTTP 200** antes de citar.
5. Si el año del documento no es el año fiscal del caso, se dice: «la instrucción disponible es de
   X; para Y puede cambiar».

## Lo que este departamento no usa

- Blogs fiscales, gestores online, resúmenes de terceros, vídeos.
- Notas de prensa sobre cambios legislativos: se va al texto del IRS o al estatuto (IRC) vía `legal`.
- Cifras de memoria: umbrales, límites y tasas se leen cada vez. Cambian por año y por indexación.

## Florida (estatal)

- **No hay impuesto estatal sobre la renta personal.** Eso no exime de nada federal.
- Sí existen **sales tax** (DR-15), **corporate income tax** para ciertas entidades, y licencias
  locales. Si el caso toca cobrar a clientes de Florida, eso es de `legal` + DOR, no de este
  catálogo.
