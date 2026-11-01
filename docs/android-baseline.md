<!-- Fuente canónica: ~/StudioProjects/crm/docs/ARCHITECTURE-BASELINE.md (repo CRM, rama dev).
     Copia para que la factoría la inyecte en cada spec Android. Si cambia el original,
     vuelve a copiarla aquí. Derivada del análisis ~/StudioProjects/crm/docs/ARCHITECTURE.md -->

# Baseline de arquitectura para apps Android nuevas

Este documento es **normativo**. No describe CRM: fija cómo se construye una app Android nueva
de la factoría a partir de la arquitectura que CRM ya validó en producción. Cada regla se
justifica con el fichero real de CRM que la demuestra, para que quien la discuta pueda ir a
leerlo. El análisis de ese proyecto está en `docs/ARCHITECTURE.md`; aquí solo se decide qué es
obligatorio, qué está prohibido y cómo se hace.

Convención de lectura: **OBLIGATORIO** = sin esto el PR se rechaza; **PROHIBIDO** = el PR se
rechaza si aparece; **RECOMENDADO** = se puede justificar lo contrario por escrito en el PR.

---

## 1. Principios

1. **Una sola Activity.** Toda la app vive en un `MainActivity` que hospeda el árbol Compose.
   La navegación es Compose Navigation, nunca actividades ni Fragments. Referencia:
   `app/src/main/java/cu/xetid/crm/activity/MainActivity.kt`.
2. **Solo Compose.** No hay layouts XML de pantalla ni `setContentView`. Los recursos XML se
   limitan a temas, iconos, `strings` y reglas de backup.
3. **Un feature no conoce a otro feature.** La comunicación entre flujos pasa por rutas de
   `:core:ui` o por modelos de `:core:model`. Si dos features necesitan lo mismo, ese algo sube a
   core.
4. **El dominio define contratos; los datos los implementan.** Las interfaces de repositorio
   viven en `:core:domain` y sus implementaciones en `:core:data` (red, base de datos y
   datastore, en su caso). Ningún tipo de Retrofit, Room o DataStore cruza esa frontera.
5. **`ResultValue` es el único tipo de resultado del dominio.** Los repositorios no lanzan
   excepciones hacia arriba; devuelven `ResultValue.Success` o `ResultValue.Error`.
6. **Un único `Navigator`.** Los ViewModel navegan emitiendo `NavigationCommand` por el
   `Navigator` inyectado; el `NavController` solo lo toca `NavigatorHandler`.
7. **Estado inmutable y expuesto en solo lectura.** `private val _uiState: MutableStateFlow<X>`
   + `val uiState: StateFlow<X> = _uiState.asStateFlow()`.
8. **Los flujos se recogen con `collectAsStateWithLifecycle()`.** Nunca `collectAsState()` en
   pantallas nuevas, nunca `LiveData`.
9. **Un módulo Gradle por feature y por responsabilidad de core.** Un cambio de dependencia es
   un cambio de arquitectura y va en su propio PR.
10. **Las cadenas de navegación viven en `:core:ui`.** Ni un literal de ruta dentro de un
    feature.
11. **El estado de UI se modela por pantalla con una `data class` de valores por defecto** y,
    cuando los estados son excluyentes, con un `sealed interface`.
12. **Cada capa se puede probar en la JVM.** Dominio con `runTest`, ViewModel con `runTest` +
    Turbine, mappers con tests puros. Si una pieza no se puede probar sin emulador, está mal
    separada.

---

## 2. Árbol de módulos obligatorio

Una app nueva se declara en `settings.gradle.kts` con exactamente esta forma. No se añaden ni se
quitan módulos sin un PR de arquitectura propio.

```
:app                       -> aplicación: MainActivity, CrmApp, NavHost, servicios, DI de app
:core:common               -> constantes, permisos, dispatchers, utilidades sin Android de más
:core:model                -> entidades y modelos de dominio + ResultValue + excepciones tipadas
:core:domain               -> interfaces de repositorio, casos de uso, ResultValue como retorno
:core:data                 -> implementaciones de repositorio (orquestan red + disco)
:core:network              -> Retrofit, DTOs, mappers, datasources remotos, PagingSource remoto
:core:database             -> Room: entidades, DAOs, mappers, datasources locales
:core:datastore            -> Preferences DataStore: sesión, flags, ajustes
:core:ui                   -> design system, tema, rutas, Navigator, utilidades de UI
:feature:<nombre>          -> una pantalla o un flujo completo, por feature
```

Reglas del árbol:

- **OBLIGATORIO**: los ocho módulos de core existan desde el primer commit, aunque alguno
  empiece casi vacío. Un core se crea cuando se necesita, nunca "por si acaso" con contenido
  inventado.
- **OBLIGATORIO**: `:core:data` existe y es el único sitio con implementaciones de repositorio.
  Esta es la corrección que el baseline impone sobre CRM, donde las implementaciones viven en
  `core/domain/src/main/java/cu/xetid/crm/domain/data/` (ver `docs/ARCHITECTURE.md`, 13.1).
- **OBLIGATORIO**: `:core:common` y `:core:model` no dependen de ningún otro módulo del
  proyecto.
- **PROHIBIDO**: un módulo de feature que dependa de otro módulo de feature.
- **PROHIBIDO**: un módulo "misc", "utils", "shared" o similar para meter lo que no encaja. Si
  no encaja, o sube a un core con responsabilidad clara o el feature no está bien diseñado.

### 2.1 Módulos de CRM que sirven de referencia

CRM declara estos 25 módulos en su `settings.gradle.kts`. Se copia la **forma**, no el
contenido, y se corrigen las desviaciones conocidas.

| Módulo de referencia | Qué aporta al baseline |
|---|---|
| `:app` | Contenedor único: `MainActivity`, `CrmApp`, `NavHost`, servicios en primer plano, `AppModule`. |
| `:core:common` | Constantes, permisos y cualificadores de dispatchers. Es el módulo del que tiran los demás. |
| `:core:model` | `ResultValue` y los modelos que hablan todas las capas. |
| `:core:domain` | Contratos de repositorio y casos de uso. Aquí **sí** se copia; lo que no se copia es meter implementaciones dentro. |
| `:core:network` | Patrón Retrofit + DTO + mapper + datasource remoto + `PagingSource`. |
| `:core:database` | Patrón Room + DAO + mapper + datasource local + `PagingSource` local. |
| `:core:datastore` | Patrón de flags persistidos expuestos como `Flow`. |
| `:core:ui` | Design system, tema, `WindowsSize`, rutas y `Navigator`. |
| `:core:notifications` | Ejemplo de infraestructura con socket; en apps nuevas solo si hay push real. |
| `:feature:home` | Feature de referencia completo: screen, ViewModel, UiState, grafo, components, screens. |
| `:feature:splash` | Ejemplo de pantalla que decide la primera ruta. |
| `:feature:singin` | Login con estados de formulario y `SharedFlow` de eventos. |
| `:feature:permission` | Onboarding de permisos obligatorios. |
| `:feature:requestdetail` | Detalle con argumento de ruta leído desde `SavedStateHandle`. |
| `:feature:home_notification` | Listado con `sealed interface` de estado global y Paging local. |
| `:feature:createoffer` | Formulario por pasos con componentes de segmento y vehículos. |
| `:feature:profile` | Pantalla simple con perfil y avatar; ejemplo mínimo bien hecho. |
| `:feature:about` | Pantalla estática con changelog: plantilla de feature trivial. |
| `:feature:points` | Feature con dos grafos (puntos e inspección) en el mismo módulo. |
| `:feature:setting` | Ajustes con switches persistidos. |
| `:feature:signature` | Captura de firma con componente de `:core:ui`. |
| `:feature:responsibility` | Formulario corto de transferencia; ejemplo de feature de 3 ficheros. |
| `:feature:waybill` | Flujo largo con creación, detalle y listado. **No** copiar su paquete `cu.xetid.dtvc`: el paquete debe ser `cu.xetid.<app>.waybill`. |
| `:feature:workdetail` | Detalle de trabajo. **No** copiar su dependencia de `:feature:requestdetail`. |
| `:feature:addpermission` | Contraejemplo: módulo que duplica rutas de otro feature y no está registrado en el `NavHost`. No se replica. |

---

## 3. Reglas de capas (permitido / prohibido)

| Desde | Puede depender de | No puede depender de |
|---|---|---|
| `:core:common` | nada del proyecto | cualquier otro módulo |
| `:core:model` | nada del proyecto | cualquier otro módulo |
| `:core:domain` | `:core:common`, `:core:model` | `:core:data`, `:core:network`, `:core:database`, `:core:datastore`, `:core:ui`, `:app` |
| `:core:data` | `:core:domain`, `:core:model`, `:core:common` | `:core:ui`, `:app`, cualquier `:feature:*` |
| `:core:network` | `:core:domain`, `:core:model`, `:core:common` | `:core:ui`, `:core:database`, cualquier `:feature:*` |
| `:core:database` | `:core:domain`, `:core:model`, `:core:common` | `:core:ui`, `:core:network`, cualquier `:feature:*` |
| `:core:datastore` | `:core:domain`, `:core:model`, `:core:common` | `:core:ui`, cualquier `:feature:*` |
| `:core:ui` | `:core:model`, `:core:common` | `:core:domain`, `:core:data`, cualquier `:feature:*` |
| `:feature:<x>` | `:core:domain`, `:core:model`, `:core:ui`, `:core:common` | otro `:feature:*`, `:core:network`, `:core:database`, `:core:datastore`, `:app` |
| `:app` | los demás módulos | nada |

Reglas adicionales por capa:

- **`:core:domain`** — OBLIGATORIO: interfaces de repositorio, casos de uso y modelos de
  entrada/salida. PROHIBIDO: `Response`, `Entity`, `Dao`, `Context`, `PagingData` de Android en
  firmas nuevas (si se necesita paginar, se usa `Flow<PagingData<T>>` con la dependencia
  asumida y documentada, como CRM hace en `core/domain/src/main/java/cu/xetid/crm/domain/repository/HomeRepository.kt`).
- **`:core:data`** — OBLIGATORIO: implementar las interfaces de `:core:domain` y orquestar
  datasources. PROHIBIDO: exponer sus tipos internos; toda función pública devuelve
  `ResultValue<T>`, `Flow<T>` o un modelo de `:core:model`.
- **`:core:network` / `:core:database` / `:core:datastore`** — OBLIGATORIO: implementar
  datasources y mapear DTO/entidad a modelo. PROHIBIDO: contener reglas de negocio; eso es de
  casos de uso.
- **`:core:ui`** — OBLIGATORIO: componentes stateless que reciben estado y lambdas. PROHIBIDO:
  llamar a casos de uso, leer estado global o conocer features.
- **`:feature:*`** — OBLIGATORIO: screen + ViewModel + UiState + grafo. PROHIBIDO: acceso
  directo a Retrofit, Room o DataStore, y PROHIBIDO importar clases de otro feature.
- **`:app`** — OBLIGATORIO: `MainActivity`, `NavHost`, `Application` y los servicios que
  necesiten `startForeground`. PROHIBIDO: contener lógica de negocio de un feature.

---

## 4. Anatomía de un feature (obligatoria)

Cada feature replica esta estructura. El ejemplo canónico es `:feature:home` en CRM
(`feature/home/src/main/java/cu/xetid/crm/home/`).

```
:feature:<x>
└── src/main/java/<paquete>/<x>/
    ├── <X>Screen.kt            # @Composable público, stateless salvo recogida de estado
    ├── <X>ViewModel.kt         # @HiltViewModel, expone StateFlow y funciones de intención
    ├── model/
    │   └── <X>UiState.kt       # data class con valores por defecto (+ sealed si aplica)
    ├── navigation/
    │   └── <X>Graph.kt         # fun NavGraphBuilder.<x>Graph(...)
    └── components/             # piezas del feature, en subpaquetes por zona si hay varias
```

Reglas:

- **OBLIGATORIO**: el paquete base es `cu.xetid.<app>.<x>` y coincide con el `namespace` del
  `build.gradle.kts` del módulo.
- **OBLIGATORIO**: la screen recibe el ViewModel con `viewModel: <X>ViewModel = hiltViewModel()`
  como último parámetro, para poder inyectar un doble en tests.
- **OBLIGATORIO**: la screen no decide navegación; expone lambdas que llaman a funciones del
  ViewModel, que a su vez emiten `NavigationCommand`.
- **RECOMENDADO**: si la pantalla crece, separar `Content(...)` privado y subpaquete `screens/`
  con variantes `Expanded`/`Compact` según `WindowsSize`
  (`core/ui/src/main/java/cu/xetid/crm/ui/WindowsSize.kt`).

---

## 5. Receta paso a paso: añadir un feature completo

Ejemplo: añadir `:feature:orders`. Nueve pasos, en este orden. Un PR de feature puede tocar
exactamente estos ficheros.

**Paso 1 — declarar el módulo** en `settings.gradle.kts`, en el bloque de features:

```
include(":feature:orders")
```

**Paso 2 — crear el `build.gradle.kts` del módulo** copiando el de un feature existente
(`feature/home/build.gradle.kts` es el modelo). Plugins: `com.android.library`,
`org.jetbrains.kotlin.android`, `org.jetbrains.kotlin.compose`, `com.dagger.hilt`, `ksp`.
`namespace = "cu.xetid.<app>.orders"`, `compileSdk`/`minSdk` desde el version catalog, JVM 17.
Dependencias: `:core:common`, `:core:domain`, `:core:model`, `:core:ui`, Hilt y su compilador.
**No** se añaden Retrofit, Room ni librerías nuevas: si el feature "necesita" Retrofit, la
petición va en un caso de uso y un repositorio.

**Paso 3 — declarar las rutas** en `:core:ui`, fichero nuevo
core/ui/src/main/java/cu/xetid/crm/ui/navigation/routes/orders/OrdersRoute.kt (ejemplo, no existe en CRM):

```
sealed interface OrdersRoute : Route {
    data object RootRoute : OrdersRoute {
        override val analyticsTag = "orders-flow"
        override val route = "orders"
    }
    data object OrdersScreenRoute : OrdersRoute {
        override val analyticsTag = "orders-screen-flow"
        override val route = "orders/orders-screen"
    }
}
```

Reglas: un `data object` para el flow (raíz del grafo) y otro por pantalla; `route` en
minúsculas con guiones; `analyticsTag` siempre informado. Si la pantalla necesita argumentos, se
añade una `fun getRoute(id: String): String` como en
`core/ui/src/main/java/cu/xetid/crm/ui/navigation/routes/request_detail/RequestDetailRoute.kt`.

**Paso 4 — modelo de estado** en model/OrdersUiState.kt: `data class` con valores por defecto
para cada campo, sin lógica. Si la pantalla tiene estados excluyentes, se añade un
`sealed interface OrdersGlobalState` junto a la data class (patrón de
`feature/home_notification/src/main/java/cu/xetid/crm/home_notification/model/NotificationUiState.kt`).

**Paso 5 — ViewModel** en OrdersViewModel.kt: `@HiltViewModel` con `@Inject constructor`,
casos de uso concretos (no fachadas), `Navigator` y nada de `Context`. Expone
`val uiState: StateFlow<OrdersUiState>` sobre una backing property privada, y funciones de
intención que actualizan el estado o emiten comandos.

**Paso 6 — screen** en OrdersScreen.kt: `@Composable fun OrdersScreen(viewModel: OrdersViewModel = hiltViewModel())`,
recoge estado con `collectAsStateWithLifecycle()`, dibuja y delega. Sin lógica de negocio, sin
llamadas a repositorios, sin cadenas de ruta literales (usa `OrdersRoute`).

**Paso 7 — grafo del feature** en navigation/OrdersGraph.kt:

```
fun NavGraphBuilder.ordersGraph() {
    navigation(
        startDestination = OrdersRoute.OrdersScreenRoute.route,
        route = OrdersRoute.RootRoute.route
    ) {
        composable(route = OrdersRoute.OrdersScreenRoute.route) {
            OrdersScreen()
        }
    }
}
```

**Paso 8 — registrar el grafo en el `NavHost`**: en
`app/src/main/java/cu/xetid/crm/activity/MainActivity.kt`, importar
`cu.xetid.<app>.orders.navigation.ordersGraph` y añadir `ordersGraph()` dentro del `NavHost` de
`MainContainer`. **OBLIGATORIO**: registrar exactamente un grafo por módulo de feature; un
módulo con grafo no registrado es un bug (ver el caso de `:feature:addpermission` en el
documento de arquitectura).

**Paso 9 — declarar la dependencia del módulo en la app**: en `app/build.gradle.kts`, dentro del
bloque de features,

```
implementation(project(":feature:orders"))
```

sin lo cual el grafo no compila porque `:app` no ve la función de extensión.

**Cierre**: añadir tests (sección 12) y comprobar el checklist (sección 13) antes de abrir el
PR. El PR de un feature no toca `build.gradle.kts` de otro módulo ni el version catalog.

---

## 6. Contrato de ViewModel

Un ViewModel de feature cumple, sin excepciones, estas firmas:

```
@HiltViewModel
class OrdersViewModel @Inject constructor(
    private val navigator: Navigator,
    private val getOrdersUseCase: GetOrdersUseCase,
) : ViewModel() {

    private val _uiState: MutableStateFlow<OrdersUiState> = MutableStateFlow(OrdersUiState())
    val uiState: StateFlow<OrdersUiState> = _uiState.asStateFlow()

    init { loadOrders() }

    fun onOrderClick(id: String) = viewModelScope.launch {
        navigator.navigate(NavigationCommand.NavigateTo(OrdersRoute.DetailRoute.getRoute(id)))
    }

    private fun loadOrders() = viewModelScope.launch {
        when (val result = getOrdersUseCase()) {
            is ResultValue.Error -> _uiState.update { it.copy(error = true) }
            is ResultValue.Success -> _uiState.update { it.copy(orders = result.data) }
        }
    }
}
```

Reglas del contrato:

1. **OBLIGATORIO**: `@HiltViewModel` + `@Inject constructor`. Nunca se instancia a mano
   (`OrdersViewModel()` está prohibido en código de producción; en tests se construye con
   dobles pasados por constructor).
2. **OBLIGATORIO**: el estado se expone como `StateFlow<XUiState>` de solo lectura, con backing
   property privada. PROHIBIDO exponer `MutableStateFlow` público o `var` mutable
   (contraejemplo real: `feature/splash/src/main/java/cu/xetid/crm/splash/SplashViewModel.kt`
   expone `var isReady: MutableStateFlow<Boolean?>`).
3. **OBLIGATORIO**: toda actualización es `_uiState.update { it.copy(...) }`.
4. **OBLIGATORIO**: el ViewModel inyecta el caso de uso concreto que necesita, no una fachada
   de casos de uso. (CRM tiene fachadas por área, p. ej.
   `core/domain/src/main/java/cu/xetid/crm/domain/usecase/home/HomeUseCase.kt`; el baseline las
   prohíbe para código nuevo.)
5. **OBLIGATORIO**: la navegación se emite con `navigator.navigate(NavigationCommand...)`. El
   ViewModel no recibe lambdas de navegación del Composable, no conoce `NavController` y no
   guarda cadenas de ruta propias: usa las `Route` de `:core:ui`.
6. **PROHIBIDO**: `Context`, `Activity`, `NavController`, `Resources` en el constructor del
   ViewModel. Si hace falta un recurso de cadena, el estado guarda `@StringRes Int` y la screen
   lo resuelve.
7. **PROHIBIDO**: `delay(...)` o `Thread.sleep(...)` para sincronizar estados.
8. **PROHIBIDO**: `try/catch` alrededor de casos de uso. El error ya viene como
   `ResultValue.Error`; el `when` lo hace explícito.
9. **OBLIGATORIO**: un argumento de ruta se lee de `SavedStateHandle` en el constructor, como
   `feature/requestdetail/src/main/java/cu/xetid/crm/requestdetail/RequestDetailViewModel.kt`.
10. **RECOMENDADO**: eventos de una sola vez con `MutableSharedFlow` + `asSharedFlow()` cuando
    hay que consumir algo una única vez (patrón de
    `feature/singin/src/main/java/cu/xetid/crm/singin/SignInViewModel.kt`); para navegar se usa
    el `Navigator`, no un canal de eventos.

---

## 7. Contrato de repositorio

El repositorio es la única puerta a los datos. Vive partido en dos:

**Interfaz — en `:core:domain`** (`core/domain/src/main/java/cu/xetid/crm/domain/repository/HomeRepository.kt`
como referencia de forma):

```
interface OrdersRepository {
    fun observeOrders(): Flow<List<Order>>                    // streams: Flow, nunca LiveData
    fun pagedOrders(filter: OrdersFilter): Flow<PagingData<Order>>
    suspend fun getOrder(id: String): ResultValue<Order>       // operación puntual: ResultValue
    suspend fun cancelOrder(id: String): ResultValue<Unit>
}
```

**Implementación — en `:core:data`**:

```
class OrdersRepositoryImpl @Inject constructor(
    private val remote: RemoteOrdersDataSource,
    private val local: LocalOrdersDataSource,
) : OrdersRepository {
    override suspend fun getOrder(id: String): ResultValue<Order> =
        when (val result = remote.getOrder(id)) {
            is ResultValue.Error -> result
            is ResultValue.Success -> {
                local.upsert(result.data)
                ResultValue.Success(result.data)
            }
        }
}
```

Reglas del contrato:

1. **OBLIGATORIO**: la interfaz vive en `:core:domain` y solo usa tipos de `:core:model`,
   `kotlinx.coroutines` y `ResultValue`.
2. **PROHIBIDO**: filtrar tipos de implementación por la interfaz: `Response`, `ResponseBody`,
   `Entity`, `Dao`, DTOs, `Cursor`, `Preferences`, `Context`.
3. **OBLIGATORIO**: función `suspend` → `ResultValue<T>`; función que observa → `Flow<T>` o
   `Flow<PagingData<T>>`. No se mezclan: una función no devuelve `Flow<ResultValue<T>>` salvo
   que el flujo pueda fallar de forma recuperable y se documente en el PR.
4. **OBLIGATORIO**: las excepciones se capturan en el datasource, no en el repositorio ni en el
   caso de uso (`safeApiCall` en
   `core/domain/src/main/java/cu/xetid/crm/domain/datasources/remote/RemoteDataSource.kt` es el
   patrón de captura única).
5. **OBLIGATORIO**: el repositorio no conoce ViewModel, ni rutas, ni estado de UI.
6. **QUIÉN INSTANCIA QUÉ**: Hilt es el único que instancia repositorios (`@Binds` de
   `:core:data`) y datasources (`@Binds` de `:core:network`, `:core:database`, `:core:datastore`).
   Un caso de uso recibe su repositorio por constructor; un ViewModel recibe sus casos de uso por
   constructor; un Composable **nunca** recibe un repositorio ni un caso de uso.
7. **PROHIBIDO**: un ViewModel que llame a dos repositorios distintos para completar una
   operación de negocio; eso es un caso de uso.
8. **RECOMENDADO**: un caso de uso por intención (`GetOrdersUseCase`, `CancelOrderUseCase`), con
   `operator fun invoke` y el repositorio como única dependencia, como en
   `core/domain/src/main/java/cu/xetid/crm/domain/usecase/notification/MarkAsReadUseCase.kt`.

---

## 8. `ResultValue` es obligatorio

Cada resultado de dominio usa el tipo de `:core:model`:

```
sealed class ResultValue<out T : Any?> {
    data class Success<out T>(val data: T) : ResultValue<T>()
    data class Error(val exception: Exception) : ResultValue<Nothing>()
}
```

Reglas:

- **OBLIGATORIO**: consumirlo con `when` exhaustivo, tratando `ResultValue.Error`. Un
  `is ResultValue.Error -> {}` vacío solo se admite si el PR explica por qué el error no tiene
  consecuencia visible.
- **OBLIGATORIO**: el error de red se tipa en el datasource, no en la UI. La jerarquía de
  `core/model/src/main/java/cu/xetid/crm/model/exception/NetworkResponseException.kt` con una
  excepción por código HTTP es el patrón.
- **OBLIGATORIO**: la traducción a texto ocurre una sola vez, en la capa de UI
  (`core/ui/src/main/java/cu/xetid/crm/ui/util/ResultValueUi.kt`). Un ViewModel no concatena
  mensajes de error.
- **PROHIBIDO**: `kotlin.Result`, `runCatching` o excepciones propias para representar fallos de
  negocio. Un solo tipo de resultado en toda la app.
- **PROHIBIDO**: `!!`, `requireNotNull` o `checkNotNull` sobre datos de red. Si falta un dato, es
  un `ResultValue.Error` explícito.

---

## 9. Navegación: un único `Navigator`

Componentes obligatorios, ubicados en `:core:ui`:

| Pieza | Papel | Referencia |
|---|---|---|
| `Route` | Interfaz con `analyticsTag` y `route` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/routes/Route.kt` |
| `NavigationCommand` | Vocabulario cerrado: `Idle`, `PopBackstack`, `PopBackstackUntil`, `NavigateTo` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/NavigationCommand.kt` |
| `Navigator` | Puerto con `commands`, `navigate(command)`, `onNavigated()` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/Navigator.kt` |
| `ComposeNavigator` | Implementación `internal` con `MutableStateFlow` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/ComposeNavigator.kt` |
| `NavigatorHandler` | Único consumidor de comandos; traduce a `NavController` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/NavigatorHandler.kt` |
| `NavigationModule` | `@Provides @Singleton fun providesNavigator(): Navigator` | `core/ui/src/main/java/cu/xetid/crm/ui/navigation/NavigationModule.kt` |

Reglas:

1. **OBLIGATORIO**: una sola instancia de `Navigator` en la app (`@Singleton` en
   `SingletonComponent`). PROHIBIDO crear un `Navigator` por pantalla o por feature.
2. **OBLIGATORIO**: `NavigatorHandler` se monta una sola vez, en `MainContainer` dentro de
   `app/src/main/java/cu/xetid/crm/activity/MainActivity.kt`, después del `NavHost`.
3. **OBLIGATORIO**: cada feature expone su grafo como `fun NavGraphBuilder.<x>Graph(...)`; el
   `NavHost` los compone en el mismo orden en que se declaran en `settings.gradle.kts`.
4. **OBLIGATORIO**: los literales de ruta solo existen en `:core:ui`. Un `navigate("home")` con
   cadena literal se rechaza en revisión.
5. **OBLIGATORIO**: la navegación al arrancar la decide `MainActivity` a partir del estado del
   ViewModel de arranque, no un feature por su cuenta.
6. **RECOMENDADO**: `NavigatorHandler` consume con `collectAsStateWithLifecycle()` (CRM usa
   `collectAsState()`; el baseline exige la variante con ciclo de vida).
7. **PROHIBIDO**: `NavController` en un ViewModel, en un caso de uso o en un repositorio.
   PROHIBIDO `NavHostController` pasado por constructor a cualquier pieza que no sea
   `NavigatorHandler`.

---

## 10. Estado de UI, `StateFlow` y Paging

- **OBLIGATORIO**: `data class <X>UiState` con valores por defecto por pantalla; `sealed
  interface` cuando los estados son excluyentes (cargando / error / contenido). Referencia:
  `feature/home/src/main/java/cu/xetid/crm/home/model/HomeScreenUiState.kt` y
  `feature/home_notification/src/main/java/cu/xetid/crm/home_notification/model/NotificationUiState.kt`.
- **OBLIGATORIO**: `StateFlow` privado + `asStateFlow()` público (sección 6).
- **OBLIGATORIO**: `collectAsStateWithLifecycle()` en cada Composable que recoge estado.
- **OBLIGATORIO**: con Paging, el ViewModel expone `Flow<PagingData<T>>` con `cachedIn(viewModelScope)`
  y la screen usa `collectAsLazyPagingItems()` + `LazyPagingItems<T>` como parámetro de las
  funciones de dibujo. Estados de carga con `LoadState`, nunca con un `isLoading` inventado
  paralelo.
- **PROHIBIDO**: `LiveData`, `MutableState` de Compose como fuente de verdad de pantalla, o
  estado de negocio dentro de un Composable.
- **PROHIBIDO**: `remember { viewModel }`, `remember` de ViewModel o `hiltViewModel()` dentro de
  funciones de dibujo que no son la screen.
- **RECOMENDADO**: `WindowsSize` (`core/ui/src/main/java/cu/xetid/crm/ui/WindowsSize.kt`) para
  variantes adaptativas en lugar de duplicar pantallas.

---

## 11. Hilt

- **OBLIGATORIO**: `@HiltAndroidApp` en la clase `Application` (`app/src/main/java/cu/xetid/crm/CrmApp.kt`)
  y `@AndroidEntryPoint` en `MainActivity` y en cualquier servicio o receiver que inyecte.
- **OBLIGATORIO**: un `@Module` por capa y por responsabilidad, en el paquete `di/` del módulo
  dueño: `RepositoryModule` en `:core:data`, `DataSourceModule` en `:core:network` y en
  `:core:database`, `NetworkModule` en `:core:network`, `DataStoreModule` en `:core:datastore`,
  `NavigationModule` en `:core:ui`, `AppModule` en `:app`.
- **OBLIGATORIO**: `@InstallIn(SingletonComponent::class)` para repositorios y datasources;
  `@Binds` para implementar interfaces, `@Provides` solo para objetos de terceros (OkHttp,
  Retrofit, Room, DataStore).
- **PROHIBIDO**: módulos Hilt de Activity. No hay más Activity que `MainActivity`, así que un
  `ActivityComponent` solo serviría para acoplar.
- **PROHIBIDO**: `@Provides` que devuelva una instancia mutable compartida por toda la app (un
  socket, un estado global). Ese estado va en un repositorio con su ciclo de vida explícito.

---

## 12. Tests obligatorios por feature

| Qué | Framework | Mínimo exigible |
|---|---|---|
| Caso de uso | JUnit4 + `runTest` | Un test por rama de `ResultValue` |
| ViewModel | JUnit4 + `runTest` + Turbine | Éxito, error y navegación (el comando emitido) |
| Mapper | JUnit4 | Ida y vuelta con un caso real del DTO/entidad |
| Screen | Compose UI test o screenshot test | Solo si el módulo ya tiene infraestructura |

Reglas: los dobles de repositorio se escriben a mano (clase que implementa la interfaz), sin
frameworks de mocking si no están ya en el catálogo. Los tests deben correr en la JVM, sin
emulador.

---

## 13. Checklist de PR

Arquitectura:

- [ ] El módulo respeta la tabla de la sección 3; no hay dependencias cruzadas entre features.
- [ ] No se ha añadido ni quitado ningún módulo Gradle sin PR de arquitectura.
- [ ] El feature nuevo está en `settings.gradle.kts`, en `app/build.gradle.kts` y registrado en
      el `NavHost`.
- [ ] Las rutas nuevas están en `:core:ui` y no hay literales de ruta en el feature.
- [ ] El feature no importa nada de otro feature.

Código:

- [ ] ViewModel con `@HiltViewModel`, `StateFlow` de solo lectura y `when` sobre `ResultValue`.
- [ ] Ningún `Context`, `NavController` ni `LiveData` en ViewModel o repositorio.
- [ ] Ningún tipo de Retrofit, Room o DataStore en firmas de `:core:domain`.
- [ ] Composables stateless salvo la recogida de estado; sin lógica de negocio dentro.
- [ ] `collectAsStateWithLifecycle()` en las pantallas.
- [ ] Sin `delay`, `sleep`, `println` ni `!!` nuevos.
- [ ] Sin `@Suppress` nuevo para silenciar un hallazgo de lint o detekt.

Dependencias:

- [ ] No se han añadido librerías fuera del version catalog.
- [ ] No se ha introducido una segunda librería de JSON: la del proyecto es una y no se cambia
      sin PR propio.
- [ ] Las dependencias nuevas viven en el módulo correcto (Retrofit en `:core:network`, Room en
      `:core:database`).

Pruebas:

- [ ] Hay test de caso de uso y de ViewModel para la lógica nueva.
- [ ] Los tests pasan en local (`./gradlew test`), no solo en CI.

---

## 14. Anti-patrones prohibidos

1. **Segunda Activity, Fragment o `setContentView`.** Toda pantalla es un destino del `NavHost`.
2. **Feature que importa a otro feature.** Si dos features comparten algo, sube a `:core:ui` o
   `:core:model`. Caso real a no repetir: `:feature:addpermission` y `:feature:workdetail` en
   CRM dependen de otros features.
3. **Implementaciones de repositorio dentro de `:core:domain`.** Es la desviación de CRM que este
   baseline corrige: van en `:core:data`.
4. **DTO, entidad o `Response` en una interfaz de dominio.** Rompe la capa y obliga a los
   consumidores a conocer el transporte.
5. **`Navigator` instanciado a mano o `NavController` en un ViewModel.** Un solo `Navigator`
   inyectado; un solo consumidor (`NavigatorHandler`).
6. **Cadena de ruta literal en un feature o en un ViewModel.** Siempre `Route` de `:core:ui`.
7. **ViewModel que instancia un repositorio** (`OrdersRepositoryImpl(...)` dentro del ViewModel).
   Las dependencias entran por constructor e Hilt.
8. **`MutableStateFlow` público o `var` de estado expuesto.**
9. **Estado global en `companion object` o `object`** (socket, sesión, usuario). Caso real a no
   repetir: el WebSocket de CRM vive en el `companion object` de `CrmApp` y en
   `core/notifications/src/main/java/cu/xetid/crm/notifications/socket/WebSocketHandler.kt`.
10. **Room con `allowMainThreadQueries()`** o consultas en el hilo principal.
11. **`LiveData` o `observeForever` en código nuevo.**
12. **`delay` o `sleep` para "esperar" a que llegue un dato.** Se modela el estado.
13. **Lógica de negocio en un Composable** (cálculos, filtros, llamadas a casos de uso).
14. **Módulo con grafo no registrado en el `NavHost`** o dos módulos que declaran la misma ruta.
15. **`@Suppress`, `!!`, `catch (e: Exception)` genérico o `println`** para tapar un problema.
16. **Confianza TLS total o `usesCleartextTraffic`** en una app con credenciales. CRM lo tiene
    activo (`core/network/src/main/java/cu/xetid/crm/network/di/network/NetworkModule.kt`) y es
    deuda, no modelo.
17. **Secretos leídos de un fichero dentro del repositorio.** Van fuera del árbol versionado.
18. **`api(...)` masivo en un módulo de UI** que arrastre Maps, imágenes y firma a los 16
    features: se declara lo que se usa.
19. **Tests de plantilla** (`assertEquals(4, 2 + 2)`) como única cobertura del módulo.
20. **PR que mezcla un feature con un cambio de Gradle del proyecto.** Cada cambio de build es
    su propio PR y su propio spec.

---

## 15. Definición de "hecho"

Un feature está terminado cuando: compila sin warnings nuevos, pasa `./gradlew test`, tiene
tests de caso de uso y de ViewModel, está registrado en `settings.gradle.kts`,
`app/build.gradle.kts` y el `NavHost`, sus rutas viven en `:core:ui`, no añade dependencias ni
módulos, y cumple el checklist de la sección 13 sin excepciones sin justificar.
