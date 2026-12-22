---
name: second-brain
description: Capture and file notes in the Obsidian second brain.
version: 1.0.0
author: Jorge Valdes
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [notes, obsidian, productivity]
---

# Segundo cerebro (Obsidian)

Guarda y organiza las notas de Jorge en su vault de Obsidian. El vault es una carpeta
de archivos Markdown: se lee y se escribe con las herramientas de archivos normales.

**Ruta del vault:** `/home/jorge/Obsidian/SegundoCerebro`

## Cuándo usarla
- Jorge manda por Telegram una idea, un recordatorio, algo que aprendió o información
  de un proyecto y quiere "anotarlo", "guardarlo" o "apuntarlo".
- Un cron pide crear el resumen semanal.
- Jorge pregunta qué anotó sobre un tema (busca en el vault antes de responder).

## Estructura del vault
| Carpeta | Contenido |
|---|---|
| `00-Inbox/` | Capturas sin clasificar (si dudas, va aquí) |
| `10-Diario/` | Una nota por día: `AAAA-MM-DD.md` |
| `20-Proyectos/<proyecto>/` | Notas de cada proyecto (ADA, FitLog, FamilyCart, Solvent, vigila...) |
| `30-Ideas/` | Ideas sueltas, una nota por idea |
| `40-Recursos/` | Artículos, noticias guardadas, referencias |
| `60-Resumenes/` | Resúmenes semanales: `AAAA-Wnn.md` |
| `90-Plantillas/` | Plantillas. No escribir aquí salvo que Jorge lo pida |

## Cómo guardar una captura
1. Decide el destino:
   - Idea nueva → `30-Ideas/AAAA-MM-DD-slug.md` con la plantilla `idea`.
   - Información de un proyecto existente → nota dentro de `20-Proyectos/<proyecto>/`
     (lista la carpeta antes; no crees un proyecto nuevo por una variación del nombre).
   - Algo del día (tarea, recordatorio, log) → añadir a `10-Diario/AAAA-MM-DD.md`,
     bajo `## Capturas`, con la hora. Si el archivo no existe, créalo con la plantilla `diario`.
   - No está claro → `00-Inbox/AAAA-MM-DD-slug.md`.
2. `slug` = título en minúsculas, sin tildes, con guiones, máximo 6 palabras.
3. Todo archivo nuevo empieza con frontmatter:
   ```
   ---
   tipo: idea | proyecto | diario | recurso | resumen
   creado: AAAA-MM-DD
   tags: []
   proyecto: "[[Nombre]]"   # solo si aplica
   ---
   ```
4. Enlaza con `[[...]]` a proyectos y notas que ya existan (comprueba que existen).
5. Comprueba que el archivo quedó escrito (léelo de vuelta) y responde a Jorge en 1-2
   líneas con la ruta relativa creada. Sin explicaciones largas.

## Reglas que no se rompen
- **Nunca borres ni sobrescribas** una nota existente. Para cambiar una, añade al final
  o crea una versión nueva y dilo.
- **No escribas fuera del vault.**
- **No guardes secretos**: tokens, contraseñas, números de tarjeta o de documentos.
  Si el mensaje los contiene, no los anotes y avisa a Jorge.
- No inventes contenido: guarda lo que Jorge dijo, con sus palabras. Si añades un
  resumen o una sugerencia tuya, márcalo con `> Sugerencia:`.
- Idioma de las notas: el mismo en que Jorge escribió.

## Resumen semanal
Con la lista de notas modificadas que llega del script, lee las notas relevantes y crea
`60-Resumenes/AAAA-Wnn.md` con la plantilla `semana`. Solo crea esa nota; no toques otras.
