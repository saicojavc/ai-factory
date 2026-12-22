---
name: desarrollo
version: 1.0.0
description: "Desarrollo: factory, Android, web y vídeo."
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [development, android, web, factory]
    category: departments
    requires_toolsets: [terminal, file]
---

# Departamento de desarrollo

## When to Use

- Feature nueva, refactor, bug difícil, migración o revisión de arquitectura.
- Tocar la fábrica (`~/ai-factory`), el template Android, el perfil web o el motor de vídeo.
- Cualquier encargo que implique spec, gate o PR.

Todo lo que se construye: la fábrica (`~/ai-factory`), las apps Android, los sistemas web y el motor
de vídeo (`~/video-lab`). Se **delega a `deepseek-v4-pro`**: aquí están los encargos que necesitan
razonamiento largo sobre varios archivos.

## La fábrica

`~/ai-factory`. Flujo obligatorio: **spec → gate → review → PR**. No se escribe código sin spec y no
se da por bueno sin gate.

- `bin/factory spec <intent>` produce el TOML con archivos, capas y checks.
- `bin/factory run <spec>` ejecuta con gates; `bin/factory scaffold` crea un Android desde el template.
- `bin/factory assess <doc>` pasa una propuesta por el departamento de producto de la fábrica.
- Departamentos: `depts/{android,web,spec,implementer,reviewer,product-review}.md`.
- Perfiles: `lib/stack_android.py` y `lib/stack_web.py` (8 capas, 6 reglas de arquitectura).
- Smoke: `tests/smoke.sh` — 36/36. Si toca la fábrica, el smoke es obligatorio antes de decir «hecho».

## Baseline Android (contrato)

Fuente: `~/StudioProjects/crm` (rama `dev`), `docs/ARCHITECTURE.md`. Contrato inyectado:
`~/ai-factory/docs/android-baseline.md` + `depts/android.md`. Gate: `lib/stack_android.py`.
Template conforme: `templates/android-starter` — 10 módulos, una Activity, Compose, Hilt, Room,
Retrofit, DataStore.

**Compilar exige `JAVA_HOME=~/.jdks/jdk-17.0.21+9`**; sin él Gradle falla.

Reglas de arquitectura que no se rompen: una sola Activity, Clean Architecture por capas, MVVM en
presentación, nada de lógica en la vista, dependencias hacia dentro.

## Baseline web

`docs/web-baseline.md` + `depts/web.md`. MVC con capas separadas; reglas que el gate comprueba:
controlador no importa repositorio, Express no en servicio, SQL no en vista, env fuera de config,
`console.log` fuera de `src`, modelo no importa servicio.

## Diseño y movimiento (skills del 3-nov-2026)

Antes de escribir UI nueva o de tocar animaciones, cargar la skill que toque:

- `impeccable` — vocabulario de diseño: crítica, auditoría P0-P3, tipografía, contraste, jerarquía,
  espaciado, accesibilidad, estados vacíos y responsive. Instalada **sin** su motor de detección
  (`scripts/`), que es un binario de terceros; si hace falta el detector, se instala aparte a
  sabiendas de que ejecuta código.
- `animate` — decide si algo debe animarse antes de decidir cómo.
- `remove-animations` — quita el movimiento que no aporta (el estándar de Jorge: nada decorativo).
- `review-animations` / `improve-animations` — revisar o auditar movimiento existente. Ojo:
  `improve-animations` es de solo lectura y pide **declinar** arreglos directos; para ejecutar, se usa
  el plan que produce.
- `anatomy-asset` (instalada 4-nov-2026, MIT, de Teddarific) — ilustraciones isométricas en SVG para
  landings: hero, spots, tiles. Sólidos con sombreado a cuatro tonos, orden de pintado correcto y
  movimiento CSS opcional. **Verificada en esta máquina**: sus ejemplos compilan con `node build.mjs`
  sin dependencias (3 SVG en segundos) y Node 22 supera el mínimo de 20.10. SkillSpector dio 98/100
  y DO_NOT_INSTALL, pero los 13 hallazgos son falsos positivos comprobados leyendo el texto citado:
  los siete HIGH son «referenced artifact not completely inspected» (el escáner trunca `craft.md` y
  `export.md`), el «Never refuse» de `concepts.md:79` habla de *estilo* («lenient on taste, strict on
  craft»), «without asking» se refiere a construir sin preguntar el tamaño, y `verify = false` es un
  parámetro de la API del kit, no una comprobación de seguridad desactivada. Sin llamadas de red,
  sin `exec`, sin acceso a secretos en el código. Usarla cuando el encargo pida imagen de producto o
  ilustración; no para diagramas explicativos (para eso existe `anatomy`). Antes de escribir el
  primer script, leer su `references/integration-notes.md`: contrato de `assetSvg`/`solidSvg`, cómo
  forzar la paleta (tokens en línea sobre el `<svg>`) y cuánto hueco hay que dejar entre capas
  isométricas para que no se tapen.
- `hand-drawn-svg` — diagramas y dibujos con **aspecto de boceto**: trazo tembloroso con semilla fija,
  esquinas que se pasan, letra manuscrita incrustada en el SVG y animación de trazado. Es la que se
  usa cuando el encargo pide «la arquitectura dibujada a mano»; ojo con el término: para Jorge
  «arquitectura» es la del software (flujo de la app), no edificios ni maquetas 3D.
- `color-palettes` — elegir color con criterio: roles (fondo, superficie, tinta, tinta suave, acento),
  proporción 60/30/10, rampas en OKLCH y contraste WCAG 2.2 comprobado con `scripts/palette.py`.
  `references/catalogo-reels.md` guarda ocho paletas reales con sus contrastes calculados. Cargarla
  antes de proponer colores para una web, una app o una marca; nunca elegir «tres que combinen».
- `popular-web-designs` y `claude-design` siguen siendo las de generar piezas nuevas.

Movimiento ligado al scroll (aparición de bloques al bajar) y **rediseño de una web existente**
(portfolio, landing, panel): cargar la skill de clase **`web-editorial-redesign`**, que tiene el
procedimiento, los tokens de papel, el hook listo para copiar y las trampas (Vite no recarga la
config de Tailwind, el nav tapa las anclas, prerender frágil, selectores que no alcanzan las rutas de
detalle). Los `references/web-redesign.md` y `references/scroll-reveal.md` de este departamento son
solo punteros a ella: la copia buena es la de la skill.

Si el encargo incluye un **documento del dueño** (CV en PDF, contrato, factura) que hay que actualizar:
no se regenera desde la web ni se recompone. Se parchea en su sitio o se pide la fuente — skill `pdf`,
`references/text-surgery-preserve-layout.md`.

## Formato de salida

1. **Qué se cambió**, en una línea por archivo.
2. **Salida del gate y del smoke**, pegada tal cual.
3. **Commit** (hash) y qué queda pendiente.
4. **Riesgo**: lo que no está cubierto por tests.

Artefacto: `~/.hermes/skills/departments/desarrollo/runs/<fecha>-<tema>.md`.

## Lo que este departamento NO hace

No cambia el baseline (Android ni web) sin que Jorge lo pida. No mergea a `main` sin gate verde. No
dice «funciona» sin haber ejecutado el build o los tests: si no se ejecutó, se dice.
