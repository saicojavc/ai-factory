# Android / Kotlin conventions (injected into every agent working on an Android spec)

Derived from the CRM project (`cu.xetid.crm`: 25 Gradle modules, one Activity, Compose + Hilt +
paging), which is this factory's normative baseline. The full contract lives in
`docs/android-baseline.md` (copy of `docs/ARCHITECTURE-BASELINE.md` in the CRM repo, in Spanish).
If the task touches new modules, layers or navigation, read it before writing code.

The target is an Android app with this shape and nothing else:

- **UI**: Jetpack Compose only. No XML layouts, no Fragments, no `setContentView`.
- **Activity**: exactly one (`MainActivity`). It hosts the `NavHost`, registers every feature
  graph and mounts the `NavigatorHandler` next to the `NavController`. Navigation lives in
  Compose, never in a second activity.
- **Modules**: `:app`, `:core:{common,model,domain,data,network,database,datastore,ui,notifications}`,
  `:feature:*`. One module per responsibility; a feature never depends on another feature.
- **Ports in the domain**: repository and datasource interfaces plus use cases in
  `:core:domain`, which only knows `:core:model` and `:core:common`. Repository implementations
  live in `:core:data`; the adapters (Retrofit, Room, DataStore) in `:core:network`,
  `:core:database`, `:core:datastore`. No Retrofit, Room or DataStore type crosses the domain
  boundary — and `:core:domain` never imports those frameworks.
- **Domain result**: `ResultValue.Success` / `ResultValue.Error` from `:core:model`. The domain
  does not throw toward the presentation layer.
- **Persistence**: Room (entities, DAOs, `RoomDatabase`) exposed as `Flow` from the DAO up, plus
  Preferences DataStore for session and flags. Match the project's existing serialization
  library; never introduce a second JSON stack.
- **DI**: Hilt (`@HiltAndroidApp`, `@AndroidEntryPoint`, `@HiltViewModel`); one `@Module` per
  layer inside the module that owns the implementation; `@Binds` for contracts, `@Provides` for
  third-party clients. One new dependency per spec is the maximum, and only if a requirement
  demands it.
- **State**: `data class XScreenUiState` with defaults (or `sealed interface` when states are
  mutually exclusive) + `private val _uiState: MutableStateFlow<...>` with a read-only backing
  property, collected with `collectAsStateWithLifecycle()`. No `LiveData` in new code.
- **Navigation**: ViewModels never take `NavController` or navigation lambdas — they inject
  `Navigator` and emit a `NavigationCommand`. Route strings live in `:core:ui`
  (`navigation/routes`); each feature exposes its graph as a `NavGraphBuilder` extension.
- **Paging**: `Flow<PagingData<T>>` out of the repository, `cachedIn(viewModelScope)` in the
  ViewModel, `collectAsLazyPagingItems()` in Compose.
- **Tests**: JVM unit tests for ViewModels (coroutines via `runTest`, Turbine for flows), use
  cases and mappers. Nothing that needs an emulator unless the spec asks for it.

Hard rules for this stack:

1. Never touch `build.gradle.kts` files unless the spec says so — a Gradle change is a
   module change and must be its own spec.
2. No new module unless the spec declares it. If the work does not fit the modules you were
   given, stop and report instead of inventing `:core:misc`.
3. Public API of a `core` module is its interfaces. Do not leak implementation types
   (Response, Entity, DAO, Dto) through a domain interface.
4. A feature imports `:core:domain`, `:core:model` and `:core:ui`. Importing another feature, or
   `:core:data` / `:core:network` / `:core:database` / `:core:datastore`, is a gate failure, not
   a style opinion.
5. Compose functions are `@Composable`, stateless where possible, and take state + lambdas.
   No business logic in composables.
6. Naming: `XScreen`, `XViewModel`, `XUiState`, `XUseCase`, `XRepository` (interface) /
   `XRepositoryImpl`, `XEntity` + `XMapper` in data, `XDto` in network, `xGraph()` for the
   navigation graph, plus `Route` objects in `:core:ui`. Respect the project's base package.
7. Do not add `@Suppress` to silence a lint or detekt finding that the gate will report.
