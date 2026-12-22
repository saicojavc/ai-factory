# Códigos de teléfono en Cuba: desvíos y el mito del «código del pinchazo»

La creencia popular dice que marcando un código se sabe si el teléfono está intervenido. No existe:
los códigos **solo muestran desvíos de llamada**. Una intervención real (ETECSA, MININT) se hace en la
red y no deja rastro en el aparato; ningún menú, tono ni mensaje la revela.

El desvío, en cambio, sí es la vía doméstica real de escucha: se pone la línea a sonar en otro teléfono y
se atiende desde allí. Eso es lo que el usuario recuerda, y es lo que conviene explicar con precisión.

## Fija (ETECSA)

Fuente: folleto «Servicios Suplementarios» de ETECSA (PDF en etecsa.cu, 4 págs). En fijo **no hay consulta
de estado**: los códigos activan o desactivan.

| Servicio | Activa | Desactiva |
|---|---|---|
| Desvío automático (todas las llamadas) | `*21*número#` | `#21#` |
| Desvío en ocupado | `*23*número#` | `#23#` |
| Desvío en no responde | `*24*número#` | `#24#` |
| Llamada en espera | `*43#` | `#43#` |
| Rellamada en ocupado | `R` (Flash) `*5#` | igual |

Los servicios se solicitan antes por el 112. Con el desvío activo el tono de marcar es discontinuo.

## Móvil (Cubacel, normas GSM/3GPP — universales, no cubanas)

| Código | Qué muestra |
|---|---|
| `*#21#` | Desvío incondicional: si está activo y a qué número |
| `*#62#` | Desvío cuando el teléfono está apagado o sin cobertura (buzón) |
| `*#67#` | Desvío si está ocupado |
| `*#61#` | Desvío si no contesta |
| `*#43#` | Llamada en espera |
| `*#06#` | IMEI |
| `*#002#` / `##002#` | Borra todos los desvíos |

## Reglas al responder

- **Separar fijo de móvil**: en fijo no hay consulta, solo activación; el `*#21#` de consulta es de móvil.
- **Los SMS no se desvían** con estos códigos. Si el usuario recuerda «llamadas y mensajes», corregirlo:
  solo cubre llamadas.
- **No inflar el hallazgo**: encontrar un desvío prueba que alguien lo configuró, no quién ni con qué fin.
  Puede ser el buzón de voz, una configuración vieja o el propio usuario.
- Si la pregunta es por vigilancia estatal, el órgano es el **DTI** (Departamento Técnico de
  Investigaciones), no el DSE.
