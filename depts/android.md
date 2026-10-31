# Android / Kotlin conventions (injected into every agent working on an Android spec)

The target is an Android app with this shape and nothing else:

- **UI**: Jetpack Compose only. No XML layouts, no Fragments, no `setContentView`.
- **Activity**: exactly one (`MainActivity`), hosting the Compose tree. Navigation lives in
  Compose, never in multiple activities.
- **Architecture**: MVVM + Clean, split by Gradle modules: `:app`, `:feature:*`, `:core:*`.
  `:core:domain` holds entities, repository interfaces and use cases — it must not import
  `:core:data`, `:core:network`, `:core:database`, `:core:ui`, or Android framework code.
  `:core:data` implements the domain interfaces and is the only place that knows about
  Retrofit and Room. Features depend on `:core:domain` and `:core:ui`; features never
  import each other.
- **Persistence**: Room (entities, DAOs, `RoomDatabase`), exposed as `Flow` from the DAO up.
- **Network**: Retrofit + OkHttp with kotlinx.serialization (or Moshi if the project already
  uses it — match what exists, never introduce a second JSON library).
- **DI**: whatever the project already uses (Hilt or Koin). One new dependency per spec is
  the maximum, and only if a requirement demands it.
- **State**: `sealed interface UiState` + `StateFlow` in the ViewModel; collect with
  `collectAsStateWithLifecycle()`. No `LiveData` in new code.
- **Tests**: JVM unit tests for ViewModels (coroutines via `runTest`, Turbine for flows) and
  use cases. Compose UI logic goes in screenshot tests if the module already has them.

Hard rules for this stack:

1. Never touch `build.gradle.kts` files unless the spec says so — a Gradle change is a
   module change and must be its own spec.
2. No new module unless the spec declares it. If the work does not fit the modules you were
   given, stop and report instead of inventing `:core:misc`.
3. Public API of a `core` module is its interfaces. Do not leak implementation types
   (Response, Entity, DAO) through a domain interface.
4. Compose functions are `@Composable`, stateless where possible, and take state + lambdas.
   No business logic in composables.
5. Do not add `@Suppress` to silence a lint or detekt finding that the gate will report.
