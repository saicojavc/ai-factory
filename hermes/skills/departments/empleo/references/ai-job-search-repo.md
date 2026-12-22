# ai-job-search: el repo de búsqueda de empleo (Claude Code, o cualquier agente)

Repo `ai-job-search-dev/ai-job-search` (MIT, antes de Mads Lorentzen). Es un workspace de
candidaturas: perfil del candidato + comandos `/scrape`, `/rank`, `/apply`, `/interview`, `/outcome`.
Es el pipeline que más rendimiento da cuando hay que buscar en LinkedIn sin montar nada propio.

## Si Claude Code no tiene sesión no es bloqueo

El repo está hecho para Claude Code (su `claude` CLI no tiene plan gratuito) pero su `AGENTS.md`
dice que el flujo funciona con cualquier agente: las instrucciones son ficheros markdown en
`.claude/skills/` y `.claude/commands/`. Hermes hace de Claude Code leyendo esos ficheros y
ejecutando los CLI a mano. La única pieza que se pierde son los subagentes de revisión.

## Montaje en esta máquina (ya hecho en `~/ai-job-search`)

```bash
# 1. Copia privada, NO fork: un fork es público y /setup escribe datos personales en ficheros trackeados
git clone https://github.com/ai-job-search-dev/ai-job-search.git ~/ai-job-search
cd ~/ai-job-search && git remote rename origin upstream

# 2. Bun (para los CLI de portal, que si no van con WebSearch)
curl -fsSL https://bun.sh/install | bash   # queda en ~/.bun/bin/bun

# 3. Portales de la comunidad (no vienen en el repo)
git clone --depth 1 https://github.com/ai-job-search-dev/community-portals.git /tmp/cp
cp -r /tmp/cp/portals/global/linkedin-search /tmp/cp/portals/global/freehire-search .agents/skills/
#    (hay más: gracklehq, remotegamejobs, into-design-systems; US no tiene carpeta propia, va en global)

# 4. pypdf para el chequeo de parseo ATS del /apply
/usr/bin/python3 -m pip install --user pypdf
```

LaTeX (TinyTeX) solo hace falta si se usan las plantillas `.tex` del repo. Con el CV HTML propio
(`~/Documents/cv/*.html`, render con el Chromium de Playwright) no se instala.

## Los cuatro ficheros que hay que rellenar

El `/setup` del repo los construye a preguntas, pero con el CV en `~/Documents/cv/` se rellenan a
mano en una pasada:

| Fichero | Qué lleva |
|---|---|
| `CLAUDE.md` | Bloque `## Candidate Profile` completo (identidad, autorización de trabajo, idiomas, educación, experiencia, skills, perfil de comportamiento, sectores, **compensación y deal-breakers**). El resto del fichero (workflow, checklist de verificación) se deja como está. |
| `.claude/skills/job-application-assistant/01-candidate-profile.md` | El mismo perfil en formato tabla + proyectos independientes + referencias. |
| `.claude/skills/job-application-assistant/02-behavioral-profile.md` | Autoevaluación honesta: es un patrón «independent builder», no un test psicométrico. Lo que no se tiene (seniority, inglés nativo) va en «Don't overstate». |
| `.claude/skills/job-scraper/search-queries.md` | 4 prioridades con bloques «Plain terms» (lo que consume el CLI) y «WebSearch-only». Zona, filtros y excluidos. |

Comprobar antes de seguir: `grep -c '\[YOUR_' CLAUDE.md .claude/skills/job-application-assistant/01-candidate-profile.md .claude/skills/job-scraper/search-queries.md` debe dar 0.

Datos de Jorge que van en el perfil: Miami, FL (Kendall); autorizado para trabajar, sin patrocinio;
español nativo, inglés profesional; Android/Kotlin/Compose; freelance desde ene-2025; XETID 2023-2025;
**suelo 40 $/h**; **alcance: solo Miami** (remoto fuera por ahora — confirmar antes de ampliarlo).

## Scrapear

```bash
cd ~/ai-job-search
~/.bun/bin/bun run .agents/skills/linkedin-search/cli/src/cli.ts search -q "android developer" \
  -l "Miami, Florida, United States" --jobage 14 --limit 15 --format table
~/.bun/bin/bun run .agents/skills/linkedin-search/cli/src/cli.ts detail <id> --format plain   # descripción completa
```

`scrape_run.py` (en la raíz del repo) hace el barrido de 7 queries × 2 zonas, deduplica por id y
escribe `scrape_<fecha>.csv`. Zonas que funcionan: `Miami, Florida, United States` y
`Miami-Fort Lauderdale Area, Florida, United States`.

### Trampa: el CLI busca por palabra clave en TODA la oferta

«android developer» devuelve un farmacéutico, un marinero y una técnica de producción (50-70 % de
ruido). El `/rank` del repo lo filtra después; si se presenta el crudo, el informe queda ridículo.

- **Filtrar por título antes de presentar**: regex de inclusión
  `android|mobile|flutter|kotlin|react native|ios|android engineer|software engineer` **y** de exclusión
  `senior|sr\b|principal|staff|lead|manager|director|head|vp|chief|architect|president|owner|analyst`.
- **Leer la descripción con `detail`** y contar menciones de stack (`android`, `kotlin`, `compose`,
  `flutter`, `react native`, `ios`, `swift`, `java`, `python`) y años (`1+ years`, `5+ years`).
- **Solo es «de Android» si la descripción habla de Android/Kotlin/Compose**, no si la palabra sale
  una vez en un listado de beneficios. Clasificar cada oferta antes de decir «esto te encaja».
- **Comprobar `Basic Qualifications` y el tipo de puesto**: un mismo tablón trae «New Grad, 1+ years»
  (encaja) y «5+ years, Dart/Flutter» (no encaja) — años primero, stack después.

### Términos de LinkedIn

El propio SKILL.md del portal lo advierte: usa páginas públicas de LinkedIn y va contra sus términos
(§8.2). Es opt-in (`enabled: false` por defecto). Si se usa: **una pasada al día**, sin volumen, y no
se comercializa. Para el día a día, las alertas de LinkedIn y los portales con API (los de
`~/.hermes/job-search/`) no tienen ese problema.

## De «me encaja» a candidatura

1. `detail <id>` da el texto completo (rango salarial incluido, ej. Motorola 73.800-97.600 $).
2. Evaluar contra el perfil: requisitos básicos, años, stack, autorización. Decir el hueco con número.
3. CV: copiar el HTML de `~/Documents/cv/`, cambiar titular y skills al vocabulario del anuncio y
   reordenar bullets sin inventar nada; render con el Chromium de Playwright; `pdfinfo | grep Pages` = 1.
   No se usa LaTeX salvo que se quiera el formato del repo.
4. Carta: 200-250 palabras, tres párrafos de hechos y un cierre con el código a la vista.
5. Jorge aplica (nunca automatizar el envío).

El perfil de comportamiento del repo se rellena con la autoevaluación y las reglas de honestidad:
no seniority, no inglés nativo, no años que no tiene.
