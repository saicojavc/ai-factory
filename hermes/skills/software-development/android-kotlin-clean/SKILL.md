---
name: android-kotlin-clean
description: Kotlin/Compose Clean Architecture rules and gate gaps.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [android, kotlin, compose, clean-architecture, modularization]
    category: software-development
---

# Android / Kotlin (Compose + MVVM Clean, modular)

## When to Use

- Writing or reviewing specs for Jorge's Android app (single Activity, Compose, MVVM+Clean, Room, Retrofit).
- Deciding whether a change respects module boundaries.
- Choosing which tool covers a gap the factory gates do not cover.

## Baseline obligatorio: el proyecto CRM

El estándar de Jorge para cualquier app Android nueva sale de su proyecto **CRM**
(`~/StudioProjects/crm`, rama `dev`), que es su mejor arquitectura y la referencia de la
factoría. Antes de escribir o revisar código de una app nueva, leer:

- `~/StudioProjects/crm/docs/ARCHITECTURE-BASELINE.md` — contrato normativo (árbol de módulos,
  reglas de capas, anatomía de feature, contratos de ViewModel/repositorio, checklist de PR).
- `~/StudioProjects/crm/docs/ARCHITECTURE.md` — análisis del código real, con deuda técnica y
  desviaciones justificadas.
- `~/ai-factory/docs/android-baseline.md` (copia para inyectar) y `~/ai-factory/depts/android.md`
  (convenciones que la factoría mete en cada prompt con `stack = "android"`).

Los cuatro rasgos que definen ese estilo, y que hay que reproducir sin discutirlos:

1. **Puertos en `:core:domain`** (interfaces de repositorio y de datasource + casos de uso),
   implementaciones de repositorio en `:core:data`, adaptadores en `:core:network` /
   `:core:database` / `:core:datastore`.
2. **`ResultValue.Success` / `ResultValue.Error`** en `:core:model` como único tipo de resultado;
   el dominio no lanza hacia la UI.
3. **Navegación por comandos**: los ViewModel inyectan `Navigator` y emiten `NavigationCommand`;
   solo `NavigatorHandler` (junto al `NavHost` de la `MainActivity`) toca el `NavController`; las
   cadenas de ruta viven en `:core:ui/navigation/routes`.
4. **`data class XScreenUiState` + `MutableStateFlow` privado + `StateFlow` público** y
   `collectAsStateWithLifecycle()` en Compose.

## The stack, as facts

One Activity hosting Compose. Gradle modules: `:app`, `:feature:*`, `:core:*`. MVVM with
Clean: `:core:domain` holds entities, repository interfaces and use cases; `:core:data`
implements them and is the only layer that knows Retrofit and Room. State via
`StateFlow` + `collectAsStateWithLifecycle`. DI is whatever the project already uses.

## Layer rules that matter (and that the compiler will not enforce)

- `domain` must not import `data`, `network`, `database`, `ui`, `feature`, `app`, `di`, nor the
  data frameworks `retrofit2`, `okhttp3`, `androidx.room`, `com.google.gson`.
- `data` / `network` / `database` must not import `ui`, `feature`, `app`.
- `ui` must not import `data`, `network`, `database`, `app`, or a `feature`.
- `feature` must not import another `feature` — this compiles fine and rots the app — nor
  `:core:data` / `:core:network` / `:core:database`: a feature talks to the domain ports.
- Never leak implementation types (`Response`, `Entity`, DAO) through a domain interface.

In the factory (`~/ai-factory`) this is enforced by `lib/stack_android.py` when a spec sets
`stack = "android"`: it reads `settings.gradle.kts`, classifies modules by name convention
(`:core:domain` → domain, `:feature:x` → feature…), resolves each import's package to its
module and fails the run. Rules are reported as `module_scope`, `feature_isolation`,
`feature_imports_<layer>`, `domain_imports_<framework>` and `<layer>_imports_<layer>`.
A doc-only spec (no Kotlin produced) must declare its own `[checks]`: EL contrato de documentos
reutilizable es `~/ai-factory/scripts/verify_arch_doc.py <repo> <contract.json>`, que comprueba
secciones, tokens obligatorios, que todos los módulos de `settings.gradle.kts` aparezcan y que
cada ruta `.kt` citada exista de verdad.

## Arrancar una app nueva (los fallos que solo salen al compilar)

`~/ai-factory/templates/android-starter` es un proyecto completo de 10 módulos (los ocho core,
`:feature:home`, `:app`) que ya cumple el baseline, y `bin/factory scaffold <app> --package <pkg>`
lo instancia sustituyendo paquete y nombre y validando las capas. Editable a mano, pero el
generador (`scripts/gen_android_starter.py`) es la fuente de verdad.

Tres fallos no los ve el gate estático y rompen `assembleDebug`:

- **El plugin de Hilt exige su procesador en CADA módulo** donde se aplica. Sin
  `ksp(libs.hilt.compiler)` la configuración falla con *"The Hilt Android Gradle plugin is applied
  but no com.google.dagger:hilt-compiler dependency was found"*. Añadirlo en el mismo bloque que
  el plugin, no solo en `:app`.
- **Dagger rechaza nombres de método que son palabra reservada de Java.** Un
  `@Provides fun default()` da `not a valid name: default` desde KSP y el error aparece atribuido
  a `kspDebugKotlin`, no a la anotación. Usar `provideDefault`, `provideIo`, `provideMain`.
- **Un módulo de dominio puro necesita `javax.inject` explícito.** Si `:core:domain` no depende de
  Hilt a propósito (para no meter frameworks), `@Inject` no resuelve: `Unresolved reference
  'inject'`. Añadir `implementation(libs.javax.inject)` sin meter Hilt.

La verificación es `:app:assembleDebug` más el test de dominio, no el gate de importaciones: un
árbol limpio de capas puede no compilar. Compilar exige JDK 17 en `JAVA_HOME` (el wrapper no
trae JVM); dejarlo en `~/.bashrc` para que valga también al cron.

## Revisar una app que ya existe (lo que de verdad aparece)

Barrido en este orden; primero lo que filtra datos, después lo que miente al usuario, después lo que
cuesta dinero. Se reporta con severidad, fichero y mecanismo, y se empieza diciendo lo que sí está
bien con evidencia (módulos, cero `GlobalScope`, transacciones donde tocan).

**Si la app usa Firebase, las reglas van antes que el código.** `firestore.rules` es la superficie real:
`allow read` incluye `list`, así que un `allow read: if isAuthenticated()` sobre una colección raíz
es un volcado completo, y un `allow create, update, delete: if isAuthenticated()` sobre `members` deja
entrar en cualquier grupo sin conocer el código de invitación. Patrones, cadena de ataque,
comprobaciones de cliente (App Check, claves compiladas, backup, logging) y formato del informe:
`references/firestore-security-audit.md`.

**Se audita el remoto, no el clon local**: `git fetch` + `git worktree add /tmp/<app>-master
origin/master`, y contar ahí. Un clon atrasado un commit cambia las cifras que luego van al portfolio
(un módulo de menos, mil líneas más). Y **el README no es evidencia**: describe la intención y puede
contradecir las reglas publicadas; cada propiedad que se afirme se abre en el fichero que la implementa.

**En una app publicada, el cumplimiento de Play es una superficie aparte del código y suele dar los
hallazgos más caros.** FitLog tenía el cliente mejor que Mi mercado —dominio casi puro, R8, sin
`build/` versionado, RTDB cerrada a anónimos— y a la vez una página de términos de 921 bytes, ninguna
política de privacidad y cero forma de borrar la cuenta: eso retira la ficha, no un bug. Checklist,
sondas desde fuera (restricción de la clave de Maps, lectura anónima de RTDB, ficha de Play) y qué no
se puede verificar sin consola: `references/play-listing-compliance.md`.

- **Secretos**: `git ls-files` —no el árbol de trabajo— para ver si un `.env` está versionado. Que el
  `.gitignore` lo mencione no borra el commit: hay que sacarlo del índice y **rotar la clave**.
- **Logging de red sin condicionar**: `HttpLoggingInterceptor.Level.HEADERS` en el cliente singleton
  escribe en logcat de release las cabeceras de cada petición, incluida la `X-Api-Key` y el
  `Authorization` de Firebase. Va dentro de `if (BuildConfig.DEBUG)`, `NONE` en release.
- **Error convertido en vacío**: `if (error != null) trySend(emptyList())` borra la diferencia entre
  «no hay datos» y «falló la lectura o el permiso». El usuario cree que perdió sus datos. El flujo debe
  emitir un estado de error distinguible del vacío.
- **Tests que prueban Kotlin**: `assertEquals("x", state.copy(q = "x").q)` no instancia el ViewModel ni
  verifica comportamiento; mide que `copy` funciona. Exigir al menos un test que construya el ViewModel
  con un repositorio falso y compruebe una transición de estado.
- **Módulo muerto**: declarado en `settings.gradle.kts`, dependido por dos módulos, cero fuentes.
  Quitarlo: infla el grafo y sugiere una capa (Room, offline) que la app no tiene.
- **N+1 listeners**: un listener por documento para contar hijos (ítems por lista) multiplica lecturas
  y reemisiones. Denormalizar el contador en el documento padre y actualizarlo en la misma transacción
  que inserta el hijo.
- **Invariante aplicada en lectura**: deduplicar en el mapper («keep one MAIN») oculta datos malos sin
  arreglarlos; si además borra duplicados fuera de transacción, dos dispositivos deciden cosas distintas.
  El invariante va en la escritura, con transacción.
- **Presentación en la capa de datos**: literales en un idioma fijo y colores hex por defecto dentro del
  mapper de Firestore/Retrofit. El mapper devuelve modelo; el texto y el color son de la UI.

## Tooling shortlist (researched, in order of value)

1. **Konsist** — architecture/declaration tests inside the build (`assertArchitecture`,
   `reserveClass`, naming and visibility rules). Kotlin's ArchUnit. Best single source of
   truth if you want architecture as code. Complement, not replacement, for the fast Python gate.
2. **detekt** + `ForbiddenImport` — compile-level import bans; custom rules for dependency
   direction. Already a default check in the Android profile.
3. **Roborazzi / Paparazzi** — JVM screenshot tests for Compose. Unit tests cannot see
   rendering; a UI change that "passes tests" can still be broken.
4. **Turbine** — Flow assertions for ViewModel state sequences.
5. **RoomMigrationTestHelper** + exported schemas — the only real gate for DB changes.
6. **Kover** — coverage threshold per module, so "agent wrote tests" is measured, not claimed.
7. Reference: **Now in Android** (Google) for modularization; developer.android.com
   *modularization patterns* for module types and dependency inversion.

External agent-skill repos worth reading: `rcosteira79/android-skills` (most complete, active),
`wenubey/claude-android-skills`, `dpconde/claude-android-skill` (WIP, follows Google guidance).

## Pitfalls

- `./gradlew --offline` in the factory profile assumes a warm Gradle cache; on a clean machine
  the first run needs network. Drop `--offline` or pre-warm once.
- Never run `connectedDebugAndroidTest` in the factory: it needs a device/emulator.
- A Gradle file change is a module change — give it its own spec, never bundle it with a feature.
- The Python gate is static import analysis: a change can pass it and not compile. The Gradle
  checks are what catch that.
- Feature-to-feature coupling often hides behind `:core:ui` or a shared `:core:common` module;
  moving code there is an architecture decision, not a cleanup.
