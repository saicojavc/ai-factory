# Arranque de app Android desde el baseline (`factory scaffold`)

## Qué hace

```bash
cd ~/ai-factory
./bin/factory scaffold mi-app --package com.acme.miapp [--dir /ruta]
```

Copia `templates/android-starter`, sustituye `__PKGPATH__` (ruta), `__PKG__` (paquete) y
`__APP_NAME__`, escribe `local.properties` con el SDK, copia el wrapper de Gradle y **valida los
límites de capa antes de terminar**: si el árbol generado incumple el baseline sale con código 10.

El template se genera con `python3 scripts/gen_android_starter.py`; el generador es la fuente de
verdad (editar a mano funciona, pero un cambio de convención debe llegar a todas las apps nuevas).

## Árbol que crea (10 módulos, ~77 ficheros)

```
:app                MainActivity (activity única), StarterApp, NavHost
:core:common        dispatchers cualificados (@IoDispatcher…)
:core:model         ResultValue, User
:core:domain        HomeRepository, GetUsersUseCase (sin frameworks)
:core:data          HomeRepositoryImpl + @Binds
:core:network       Retrofit, UserDto, mapper, RemoteDataSource
:core:database      Room: entidad, DAO, database
:core:datastore     SessionStore (Flow)
:core:ui            tema, Routes, Navigator, NavigatorHandler
:feature:home       UiState, ViewModel, Route/Screen, grafo
```

La ruta de cada fichero Kotlin debe reflejar su paquete
(`<módulo>/src/main/java/<ruta-del-paquete>/<sufijo-del-módulo>/`): el gate de capas resuelve los
imports con `package_map`, y si la ruta no casa el módulo no se reconoce y el gate deja pasar lo
que debería bloquear.

## Los tres fallos que solo aparecen al compilar

Ninguno se ve leyendo los ficheros: los tres son de configuración de Gradle/Dagger.

1. **El plugin de Hilt exige el procesador en el mismo módulo.**
   `The Hilt Android Gradle plugin is applied but no com.google.dagger:hilt-compiler dependency
   was found`. Regla: todo módulo con `alias(libs.plugins.hilt)` lleva también
   `ksp(libs.hilt.compiler)`, aunque solo tenga `@Module`/`@InstallIn`.
2. **Dagger rechaza un método `@Provides` llamado `default`** (es palabra reservada de Java).
   KSP falla con `not a valid name: default`, un mensaje que no menciona Hilt. Nombra siempre
   `provideIo` / `provideDefault` / `provideMain`.
3. **`:core:domain` necesita `javax.inject` explícito.** Como el dominio no depende de Hilt a
   propósito (para no meter frameworks en esa capa), `@Inject` no llega por transitividad y el
   compilador dice `Unresolved reference 'Inject'`. Añade `implementation(libs.javax.inject)` al
dominio, no Hilt.

## Compilar de verdad

La máquina no traía JDK: el build aborta con
`JAVA_HOME is not set and no 'java' command could be found`. Solución instalada en el usuario
(sin root), Temurin 17 en `~/.jdks`:

```bash
mkdir -p ~/.jdks && cd ~/.jdks
curl -sL -o temurin17.tar.gz "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse"
tar xzf temurin17.tar.gz && rm temurin17.tar.gz

cd <app> && export JAVA_HOME=~/.jdks/jdk-17.0.21+9
./gradlew :app:assembleDebug :core:domain:testDebugUnitTest --console=plain
```

Resultado esperado en un starter limpio: `BUILD SUCCESSFUL`, APK de ~9,6 MB y 1 test en verde.

## Verificación mínima antes de entregar

- `bash tests/smoke.sh` del factory: incluye estructura, 10 módulos, sin tokens pendientes,
  paquete aplicado a la ruta, y una violación inyectada (`feature -> network`) que el gate debe
  cazar.
- `./gradlew :app:assembleDebug` no es opcional: un scaffold que no compila no está terminado.
