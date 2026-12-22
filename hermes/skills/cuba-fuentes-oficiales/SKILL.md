---
name: cuba-fuentes-oficiales
description: "Datos de Cuba: Gaceta, CNAE y registros citables."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cuba, gaceta, derecho, registros, represion, minint]
    category: research
    related_skills: [legal, genealogia, grounded-citations]
---

# Fuentes oficiales de Cuba

## When to Use

Cuando la pregunta es «¿está prohibido o permitido X en Cuba?», «¿en qué ley lo dice?», «¿quién es este
funcionario o este agente?», o hay que verificar un dato que solo existe en un documento cubano. No es
una consulta de derecho de EE. UU. — el departamento `legal` trabaja con estatutos de Florida y aquí el
material es otro.

## Regla 1 — La Constitución casi nunca es la respuesta

En Cuba lo que se prohíbe y lo que se permite vive en **decretos, decretos-ley y resoluciones** de la
Gaceta Oficial, no en la Constitución. Y muchas veces la prohibición **no usa la palabra**: el artículo
declara lícito todo «excepto» lo que figura en el anexo, y el anexo enumera **códigos del clasificador de
actividades económicas (CNAE)**. Si el grep de la palabra clave da cero en el PDF, no significa que no
esté prohibido: significa que está prohibido por remisión a un código.

## Regla 2 — Citar la cadena completa, no el eslabón

`decreto → artículo que remite al anexo → apartado → código → definición del clasificador`. Citar solo el
decreto deja un hueco que cualquiera puede discutir con razón («ahí no dice arquitectura»); con la cadena
el argumento se cierra.

## Dónde se verifica

- **Gaceta Oficial** (`gacetaoficial.gob.cu`): el PDF trae capa de texto, así que `pdftotext -layout` y
  `grep` funcionan de verdad. Es la fuente primaria; número y año identifican la norma.
- **ONEI** (`onei.gob.cu`): nomenclatura y notas explicativas del CNAE. Los enlaces directos a `.xlsx`
  caducan con frecuencia; si no bajan, usar la definición internacional equivalente y decirlo.
- **UNSD** (`unstats.un.org/unsd/classifications/Econ/Detail/EN/27/<código>`): ISIC/CIIU revisión 4, con
  nota explicativa en inglés. El CNAE cubano la replica, así que sirve para reconstruir la definición.
- **Prensa provincial oficial** (Escambray, Radio Reloj, Granma) y la propia Gaceta (condecoraciones,
  ascensos): confirman **cargo, rango y pertenencia a un órgano**; no confirman acusaciones de abuso.

Detalle del caso de las actividades profesionales no autorizadas (arquitectura e ingeniería):
`references/actividades-prohibidas.md`.

## Funcionarios, agentes y represión

El registro público consultable es **Represores Cubanos** (Fundación Hispano-Cubana); su API, catálogos y
forma de filtrar están en `references/registro-represores.md`. Cuando ya hay un `id` concreto —edad,
unidad, qué campos se leen y qué datos personales no se publican— `references/ficha-individual-represor.md`.

Reglas de redacción, no negociables:

- **«Acusado de», nunca «responsable de».** Las fichas se construyen con testimonios de víctimas y el
  propio registro admite réplica y revisión; decirlo en la respuesta.
- **Separar lo corroborado de lo atribuido.** Que la prensa oficial o la Gaceta nombren a la persona con
  su rango prueba que existe y que pertenece al órgano; los hechos siguen siendo acusación.
- **No inventar nombres ni cargos.** Si el registro no tiene a nadie de ese municipio, se dice y se
  explica dónde sí aparecería: denuncias de Cubalex, FANTU u OCDH, expedientes y sentencias.
- Toda lista de nombres lleva su descargo: quién la publica, con qué método, y que no es una condena
  judicial.
- **No reproducir los datos personales que trae la ficha**: domicilio exacto, teléfonos, redes sociales y
  nombre de familiares sin acusación pública. Se investiga el cargo y los hechos; la dirección de una casa
  no aporta nada al caso y convierte la respuesta en una herramienta de acoso. Se dice que la ficha los
  contiene y se enlaza, sin copiarlos.

## Siglas que se confunden

- **MININT** — Ministerio del Interior.
- **DSE** — Seguridad del Estado: contrainteligencia y oposición política.
- **DTI** — Departamento Técnico de Investigaciones: seguimientos, intervención de comunicaciones,
  trabajo técnico de vigilancia. **No es DSE**; si la pregunta es por pinchazos o seguimientos, es DTI.
- **Sección 21** — «Enfrentamiento a la Actividad Subversiva Enemiga».
- **PNR** — Policía Nacional Revolucionaria. **BRR** — Brigadas de Respuesta Rápida (choque y actos de
  repudio).

## Teléfono: desvíos y falsos códigos de «pinchazo»

Cuando la pregunta es «¿qué código marcaba para ver si me tienen intervenido el teléfono?», la respuesta
corta es que **ningún código detecta una intervención**; los códigos GSM solo muestran **desvíos** de
llamada. Fijos ETECSA y móviles Cubacel, con la distinción entre ellos, en
`references/codigos-telefonia-ussd.md`.


## Localizar una mención en un libro escaneado (archive.org)

Cuando la pregunta es «busca en este libro lo que dice de X» y no hay ejemplar en papel, el ítem de
archive.org sirve para **localizar** el pasaje (no para regalar la copia).

- El texto completo está en `https://{server}/…/{item}_djvu.txt`: `grep -in` responde en segundos. El OCR
  parte palabras con guion, así que se busca la raíz y no la frase entera.
- **Probar variantes de grafía antes de decir que no aparece**: s/z (`Esquerra`/`Ezquerra`), con o sin h,
  apellidos invertidos. Un «cero ocurrencias» sin variantes es un falso negativo.
- **Para dar la hoja exacta**, `{item}_djvu.xml` trae un `<OBJECT>` por hoja escaneada: `re.split(r"<OBJECT ",
  xml)`, buscar allí y enlazar el índice (0-based) como
  `archive.org/details/{item}/page/n{índice}`.
- **Los marcadores «Página N» del epub no son la página del libro impreso ni la del escaneo**: si se cita
  uno, decir de qué edición sale; si hay duda, dar capítulo y nota.

## Pitfalls

- **No dar por hecho que la prohibición está en la norma que menciona el usuario.** La creencia popular
  apunta a la Constitución y la norma suele estar en un decreto concreto; verificarlo antes de citar.
- **Contar ocurrencias antes de afirmar una ausencia**: `grep -ic` sobre el texto completo del PDF. Un
  «no aparece» sin ese número es una impresión, no un dato.
- Los documentos oficiales mezclan folio impreso y página del PDF; citar el folio cuando exista.
- Con personas, el apellido puede figurar en otro orden o con otra grafía (s/z, apellidos invertidos)
  entre el registro y la fuente oficial. Probar variantes antes de concluir que no existe.
- Un nombre con rango militar en una condecoración oficial es corroboración de la persona, no del acto
  que se le atribuye; no mezclar ambas cosas en la misma frase.
- **Citar libros por capítulo y nota, no por página.** La paginación cambia entre edición impresa, epub y
  escaneos, y un número de página equivocado manda al usuario a buscar donde no está y quema la respuesta.
  Se localiza el pasaje por capítulo, se cita así, y la página solo se añade del ejemplar en papel que se
  haya fotografiado.
- **Si la ficha se contradice consigo misma** (por ejemplo, ubicación en el exterior junto a «dirige desde
  su casa en Cuba»), se señala la contradicción en vez de escoger la versión que conviene al relato: el
  dato que se elige sin avisar es el que después tumba el caso.
