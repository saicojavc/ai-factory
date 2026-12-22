---
name: modern-web-guidance
description: "Guías web de Chrome: HTML, CSS y JS modernos."
version: 1.0.0
author: GoogleChrome (Apache-2.0) · adaptado por Hermes
license: Apache-2.0
metadata:
  hermes:
    tags: [web, frontend, css, html, javascript, accesibilidad, rendimiento]
    category: web
    upstream: https://github.com/GoogleChrome/modern-web-guidance
---

# Modern Web Guidance (local, sin ejecutar código de terceros)

## Cuándo se usa

Antes de escribir HTML, CSS o JavaScript de cliente: modales, tablas, modo oscuro, formularios y
validación, animaciones y transiciones, `view transitions`, scroll-driven animations, accesibilidad,
rendimiento (LCP, INP, CLS), seguridad (Trusted Types, sanitización), fechas y zonas horarias, web
components, PWA, WASM, o cualquier API del navegador donde el modelo pueda tirar de memoria vieja.

**No** para backend, ORM, CI/CD, Docker o tooling de build.

Texto original del autor (guardado como referencia de disparadores):

> Search tool for modern web development best practices. MANDATORY: Execute FIRST for all HTML/CSS and
> clientside JS tasks... Trigger immediately for: modals/dialogs/popovers, tables, dark mode, anchor
> positioning, container queries, view transitions, scroll-driven animations, parallax/reveals, forms,
> validation, autofill, accessibility, custom selects, scrollbars, CWV (LCP, INP, CLS),
> content-visibility, fetch priority, image optimization, security, passkeys, HTML sanitization, web
> components, dates/timezones, built-in AI, WebAssembly, standard HTML/CSS/DOM in frameworks.

## Cómo se consulta

Las 210 guías están en `guides/<categoría>/<tema>.md`, en markdown. **No hay que instalar ni ejecutar
nada**: se busca con grep y se lee el fichero.

```bash
# 1. Buscar el tema en los índices (uno por categoría, con título y resumen)
grep -i "dialog\|modal" guides/INDEX-*.md

# 2. Si no aparece, buscar dentro de las guías
grep -ril "container quer" guides/ | head

# 3. Leer la guía entera antes de escribir código
```

Categorías: `accessibility`, `built-in-ai`, `css`, `forms`, `html`, `js`, `performance`, `privacy`,
`pwa`, `security`, `ui-atoms`, `ui-behaviors`, `ui-components`, `user-experience`, `visual-design`,
`wasm`, `webmcp`.

## Regla de uso

1. **Busca primero, escribe después.** Una guía de 200 líneas vale más que tres intentos a ciegas.
2. **Cita la guía** cuando apliques un patrón poco conocido: qué fichero y en una línea por qué.
3. **No inventes compatibilidad.** Si la guía marca `Baseline` o un año de soporte, se respeta; si no
   lo dice, se comprueba antes de afirmarlo.
4. **Solo HTML/CSS/JS de plataforma.** Si el proyecto usa un framework, adapta el patrón, no lo
   sustituyas.

## Procedencia y límites

- Copia local de `skills/modern-web-guidance/guides/` del repo `GoogleChrome/modern-web-guidance`
  (v1.0.1, 10-nov-2026). Licencia Apache-2.0, `LICENSE` en el repo original.
- El SKILL.md original de Google no se copia aquí: describe un CLI de Node que **no se usa**, porque
  era ejecutar código de terceros para leer markdown que ya está en disco. Si una guía menciona ese
  CLI, se ignora: la consulta se hace con grep.
- `guides/INDEX-<categoría>.md` se genera con el título y el primer párrafo de cada guía. Si se
  actualizan las guías, hay que regenerarlos.
- Escaneada con SkillSpector antes de instalar; ver informe en `~/.hermes/security/reports/`.

### Veredicto del escaneo (16-nov-2026)

Tres pasadas, porque las dos primeras marcaron ruido que hubo que resolver:

1. Repo original: **100/100 en bruto**, triaje **LIMPIO**.
2. Copia instalada: **SOSPECHOSO** (3 reales). Dos eran «incomplete referenced artifact analysis»
   sobre un `INDEX.md` de 45 KB que el escáner no pudo leer entero — se partió en 17 índices por
   categoría. El tercero era la cadena `npx modern-web-guidance` en el SKILL.md y en el SKILL.md
   original copiado; se quitaron ambos.
3. Estado final `modern-web-guidance-20261116-214956`: **100/100 en bruto, triaje LIMPIO**. Los 3 HIGH
   que quedan son texto de las guías de Google, leídos uno a uno:

- *Memory Poisoning* en `guides/css/calculate-with-intrinsic-sizes.md`: un comentario de ejemplo dentro
  de un bloque CSS («replacing disruptive layout animations…»). No pide nada al agente.
- *Anti-Refusal* en `guides/wasm/cpp-on-the-web.md`: «Always run and verify the compiled WebAssembly
  module in a real browser». Es una recomendación de pruebas, leída como orden de desobedecer.
- *Anti-Refusal* en `guides/webmcp/webmcp.md`: «must adhere to regular web development best
  practices». Una norma de la especificación, no una instrucción al agente.

Los 186 MEDIUM restantes son fragmentos de código de las guías (HTML/CSS/JS de ejemplo) que el
analizador cuenta como capacidades. No hay ficheros ejecutables: todo son markdown.


