# __APP_NAME__ — starter de la factoría

App Android nueva generada desde `templates/android-starter`. Cumple el contrato de
`docs/android-baseline.md` desde el primer commit: una Activity, solo Compose, ocho módulos
core, `ResultValue` como único retorno del dominio y navegación por `Navigator`.

## Módulos

```
:app                 MainActivity, StarterApp, NavHost
:core:common         dispatchers cualificados
:core:model          ResultValue, User
:core:domain         HomeRepository, GetUsersUseCase
:core:data           HomeRepositoryImpl + binding Hilt
:core:network        Retrofit, DTO, mapper, RemoteDataSource
:core:database       Room: entidad, DAO, database
:core:datastore      SessionStore (Flow)
:core:ui             tema, Routes, Navigator, NavigatorHandler
:feature:home        HomeUiState, HomeViewModel, HomeRoute/HomeScreen, homeGraph
```

## Reglas cableadas

- Un feature no importa `:core:data`, `:core:network` ni `:core:database`.
- El dominio no importa Retrofit, OkHttp, Room ni Gson.
- Ningún literal de ruta dentro de un feature: todas en `Routes`.
- `collectAsStateWithLifecycle()` en las pantallas, nunca `collectAsState()`.

## Verificar

```bash
./gradlew :app:assembleDebug
./gradlew :core:domain:testDebugUnitTest
```

`local.properties` con `sdk.dir` lo escribe `factory scaffold`; no se versiona.
