# Perfil Android (Kotlin · Compose · MVVM Clean · modular)

Stack objetivo: **una sola Activity**, Jetpack Compose, MVVM + Clean Architecture por
módulos Gradle, Room para persistencia y Retrofit para red.

## Baseline: de dónde salen estas reglas

Este perfil ya no es genérico: está calcado del proyecto **CRM** (`~/StudioProjects/crm`), que es
la arquitectura de referencia de la factoría. Los dos documentos canónicos son del repo CRM:

- `docs/ARCHITECTURE.md` — análisis del código real (módulos, capas, flujo de datos, navegación,
  dependencias, deuda técnica). 91 KB, sin afirmaciones sin fichero detrás.
- `docs/ARCHITECTURE-BASELINE.md` — contrato normativo para apps nuevas: árbol de módulos, reglas
  de capas, anatomía de un feature, contratos de ViewModel y repositorio, checklist de PR.

La copia que la factoría inyecta en los prompts vive en `docs/android-baseline.md` de este repo.
Si cambia el original, vuelve a copiarla.

## Cómo se activa

En la spec:

```toml
stack = "android"
modules = [":feature:login", ":core:ui"]     # lo máximo que puede tocar
files_owned = ["feature/login/src/main/kotlin/.../LoginViewModel.kt"]
```

Eso enciende tres cosas:

1. **Convenciones en el prompt.** `depts/android.md` se inyecta delante del prompt del
   implementador y del revisor: Compose-only, una Activity, `StateFlow` + `collectAsStateWithLifecycle`,
   sin `LiveData` nuevo, sin tocar `build.gradle.kts` salvo que la spec lo diga.
2. **Checks por defecto** si la spec no declara los suyos: `:app:testDebugUnitTest`,
   `:app:lintDebug`, `detekt`.
3. **Gate de límites** (`lib/stack_android.py`), que lee el `settings.gradle.kts` del repo.

## El gate de límites

Lee los módulos declarados y clasifica cada uno por convención de nombre:

| módulo | capa |
|---|---|
| `:app` | app |
| `:feature:*` | feature |
| `:core:domain` / `:core:model` | domain |
| `:core:data` / `:core:repository` | data |
| `:core:network` / `:core:remote` | network |
| `:core:database` / `:core:local` / `:core:datastore` | database |
| `:core:ui` / `:core:designsystem` | ui |
| `:core:notifications` / `:core:common` / `:core:<otro>` | common |

Reglas que aplica, escaneando los `import` de cada fichero cambiado y resolviendo el
paquete a su módulo:

- `domain` no puede importar `data`, `network`, `database`, `ui`, `feature`, `app` ni `di`, y
  tampoco frameworks de datos: `retrofit2`, `okhttp3`, `androidx.room`, `com.google.gson`
  (`domain_imports_retrofit|okhttp|room|gson`).
- `data`, `network` y `database` no pueden importar `ui`, `feature` ni `app`.
- `ui` no puede importar `data`, `network`, `database`, `app` ni otro `feature`.
- un `feature` no puede importar otro `feature` (`feature_isolation`) ni las capas de datos
  `data`, `network`, `database` (`feature_imports_network`): un feature habla con los puertos
  del dominio y con `:core:ui`, nunca con Retrofit o Room.
- un fichero fuera de `modules` falla con `module_scope`.

Esto es lo que el compilador **no** detecta: `:feature:login` importando `:feature:home`
compila perfectamente y arruina la arquitectura en silencio.

## Qué NO cubre este gate (y con qué se cubre)

| hueco | herramienta |
|---|---|
| reglas de declaración: nombres, sufijos, visibilidad, KDoc | **Konsist** (`assertArchitecture`, tests JUnit dentro del build) |
| imports prohibidos a nivel de compilación | **detekt** `ForbiddenImport` o regla propia |
| que la UI se vea bien | **Roborazzi** o **Paparazzi** (screenshot tests en JVM, sin emulador) |
| migraciones de Room | `MigrationTestHelper` + export de esquemas en `app/schemas` |
| Flows y estados intermedios | **Turbine** en los tests de ViewModel |
| cobertura de lo que el agente escribió | **Kover** con umbral por módulo |

Konsist es el complemento natural: mi gate es un linter de imports escrito en Python sin
dependencias; Konsist vive en el build, entiende el AST de Kotlin y puede además exigir que
todo `*ViewModel` termine en `ViewModel` o que los casos de uso vivan en `..domain.usecase..`.
Si quieres una sola fuente de verdad arquitectónica, pon las reglas en Konsist y deja el gate
de Python como red rápida que falla antes de arrancar Gradle.

## Skills y material de referencia investigados

- **rcosteira79/android-skills** — colección madura de skills para Claude Code, Codex y
  Copilot CLI: arquitectura, Compose, corrutinas/flows, red, persistencia, DI. La más
  completa de las que encontré (187 commits, actualizada en septiembre de 2026).
- **wenubey/claude-android-skills** — skills para apps Android productivas con Compose y
  testing moderno; más pequeña, útil como segunda opinión.
- **dpconde/claude-android-skill** — sigue en WIP, pero parte de la guía oficial de
  arquitectura de Google.
- **abuzaid.me** — flujo Claude Code + Android CLI para construir, ejecutar y testear en
  dispositivo; la parte interesante es el ciclo build/run/test, no la generación de código.
- **Now in Android** (Google) — la referencia canónica de modularización + Compose + Room +
  DataStore. Si tu app se parece a esto, las specs se escriben casi solas.
- Docs: *Guide to app modularization* y *Common modularization patterns* de developer.android.com.

## Límites honestos

- El gate no arranca Gradle: es análisis estático de imports. Un cambio puede pasar el gate
  y no compilar; de eso se encargan los `checks`.
- `./gradlew --offline` en `factory.toml` asume un wrapper ya cacheado. En una máquina limpia
  la primera ejecución necesita red: quita `--offline` o precalienta el build una vez.
- Los tests instrumentados (`connectedDebugAndroidTest`) necesitan emulador: no van en la
  fábrica por defecto. Déjalos fuera o móntalos en un runner con dispositivo.
