#!/usr/bin/env python3
"""Genera templates/android-starter: el arranque de app Android que cumple el baseline.

El template usa tokens (`__PKG__`, `__PKGPATH__`, `__APP_NAME__`) que `factory scaffold`
sustituye. Se mantiene como generador para que un cambio de convención se aplique de una vez a
todas las apps nuevas, en lugar de arrastrar copias divergentes.

Uso:  python3 scripts/gen_android_starter.py
"""
from __future__ import annotations

import shutil
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / "templates" / "android-starter"

P = "__PKG__"          # p. ej. com.acme.foo
PP = "__PKGPATH__"     # p. ej. com/acme/foo
APP = "__APP_NAME__"

SETTINGS = """pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\\\.android.*")
                includeGroupByRegex("com\\\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "%s"

// Árbol obligatorio del baseline: los ocho core desde el primer commit.
include(":app")
include(":core:common")
include(":core:model")
include(":core:domain")
include(":core:data")
include(":core:network")
include(":core:database")
include(":core:datastore")
include(":core:ui")
include(":feature:home")
""" % APP

ROOT_BUILD = """// Plugins declarados una sola vez; cada módulo los aplica por alias.
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.ksp) apply false
    alias(libs.plugins.hilt) apply false
}
"""

GRADLE_PROPS = """org.gradle.jvmargs=-Xmx4g -Dfile.encoding=UTF-8
org.gradle.parallel=true
org.gradle.caching=true

android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
ksp.incremental=true
"""

VERSIONS = """[versions]
agp = "8.7.2"
kotlin = "2.0.21"
ksp = "2.0.21-1.0.28"
hilt = "2.52"
hiltNavigationCompose = "1.2.0"
composeBom = "2024.10.01"
activityCompose = "1.9.3"
navigationCompose = "2.8.3"
lifecycle = "2.8.7"
coreKtx = "1.15.0"
coroutines = "1.9.0"
retrofit = "2.11.0"
okhttp = "4.12.0"
room = "2.6.1"
datastore = "1.1.1"
junit = "4.13.2"

[libraries]
androidx-core-ktx = { group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }
androidx-activity-compose = { group = "androidx.activity", name = "activity-compose", version.ref = "activityCompose" }
androidx-lifecycle-runtime-compose = { group = "androidx.lifecycle", name = "lifecycle-runtime-compose", version.ref = "lifecycle" }
androidx-lifecycle-viewmodel-compose = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-navigation-compose = { group = "androidx.navigation", name = "navigation-compose", version.ref = "navigationCompose" }
compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
compose-ui = { group = "androidx.compose.ui", name = "ui" }
compose-ui-tooling-preview = { group = "androidx.compose.ui", name = "ui-tooling-preview" }
compose-material3 = { group = "androidx.compose.material3", name = "material3" }
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
hilt-compiler = { group = "com.google.dagger", name = "hilt-android-compiler", version.ref = "hilt" }
hilt-navigation-compose = { group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }
kotlinx-coroutines-core = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-core", version.ref = "coroutines" }
kotlinx-coroutines-test = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }
retrofit = { group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }
retrofit-gson = { group = "com.squareup.retrofit2", name = "converter-gson", version.ref = "retrofit" }
okhttp-logging = { group = "com.squareup.okhttp3", name = "logging-interceptor", version.ref = "okhttp" }
room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }
datastore-preferences = { group = "androidx.datastore", name = "datastore-preferences", version.ref = "datastore" }
junit = { group = "junit", name = "junit", version.ref = "junit" }
javax-inject = { group = "javax.inject", name = "javax.inject", version = "1" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
android-library = { id = "com.android.library", version.ref = "agp" }
kotlin-android = { id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }
kotlin-compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
hilt = { id = "com.google.dagger.hilt.android", version.ref = "hilt" }
"""

ANDROID_LIB_BODY = """android {
    namespace = "%s.%s"
    compileSdk = 35

    defaultConfig {
        minSdk = 24
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        consumerProguardFiles("consumer-rules.pro")
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = JavaVersion.VERSION_17.toString()
    }
}
"""

PLUGIN_ALIASES = {
    "lib": "    alias(libs.plugins.android.library)\n    alias(libs.plugins.kotlin.android)\n",
    "compose": "    alias(libs.plugins.kotlin.compose)\n",
    "ksp": "    alias(libs.plugins.ksp)\n",
    "hilt": "    alias(libs.plugins.hilt)\n",
}


def lib_gradle(ns_suffix: str, deps: list[str], plugins: tuple[str, ...] = ("lib",)) -> str:
    pl = "".join(PLUGIN_ALIASES[p] for p in plugins)
    deps = list(deps)
    # el plugin de Hilt exige el procesador en el mismo módulo o la configuración falla
    if "hilt" in plugins and not any("hilt.compiler" in d for d in deps):
        deps.append("ksp(libs.hilt.compiler)")
    dl = "\n".join(f"    {d}" for d in deps) or "    // sin dependencias externas"
    return f"plugins {{\n{pl}}}\n\n{ANDROID_LIB_BODY % (P, ns_suffix)}dependencies {{\n{dl}\n}}\n"


MANIFEST_LIB = '<manifest xmlns:android="http://schemas.android.com/apk/res/android" />\n'

# --------------------------------------------------------------------- kotlin

K = {}

K["core/common/src/main/java/%s/core/common/di/Qualifiers.kt" % PP] = f"""package {P}.core.common.di

import javax.inject.Qualifier

/** Cualificadores de dispatchers: ni el dominio ni los features crean hilos por su cuenta. */
@Retention(AnnotationRetention.RUNTIME)
@Qualifier
annotation class IoDispatcher

@Retention(AnnotationRetention.RUNTIME)
@Qualifier
annotation class DefaultDispatcher

@Retention(AnnotationRetention.RUNTIME)
@Qualifier
annotation class MainDispatcher
"""

K["core/common/src/main/java/%s/core/common/di/DispatchersModule.kt" % PP] = f"""package {P}.core.common.di

import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DispatchersModule {{

    @Provides
    @Singleton
    @IoDispatcher
    fun provideIo(): CoroutineDispatcher = Dispatchers.IO

    @Provides
    @Singleton
    @DefaultDispatcher
    fun provideDefault(): CoroutineDispatcher = Dispatchers.Default

    @Provides
    @Singleton
    @MainDispatcher
    fun provideMain(): CoroutineDispatcher = Dispatchers.Main
}}
"""

K["core/model/src/main/java/%s/core/model/ResultValue.kt" % PP] = f"""package {P}.core.model

/** Único tipo de resultado del dominio: los repositorios no lanzan excepciones hacia arriba. */
sealed interface ResultValue<out T> {{
    data class Success<T>(val data: T) : ResultValue<T>
    data class Error(val throwable: Throwable, val message: String? = null) : ResultValue<Nothing>
}}

inline fun <T, R> ResultValue<T>.map(transform: (T) -> R): ResultValue<R> = when (this) {{
    is ResultValue.Success -> ResultValue.Success(transform(data))
    is ResultValue.Error -> this
}}

inline fun <T> ResultValue<T>.onSuccess(action: (T) -> Unit): ResultValue<T> = apply {{
    if (this is ResultValue.Success) action(data)
}}

fun <T> ResultValue<T>.getOrNull(): T? = (this as? ResultValue.Success)?.data
"""

K["core/model/src/main/java/%s/core/model/User.kt" % PP] = f"""package {P}.core.model

/** Modelo de dominio: lo que cruza capas. Ni DTO de red ni entidad de Room. */
data class User(
    val id: String,
    val name: String,
    val email: String,
)
"""

K["core/domain/src/main/java/%s/core/domain/repository/HomeRepository.kt" % PP] = f"""package {P}.core.domain.repository

import {P}.core.model.ResultValue
import {P}.core.model.User
import kotlinx.coroutines.flow.Flow

/** Contrato del dominio; la implementación vive en :core:data. */
interface HomeRepository {{
    fun observeUsers(): Flow<List<User>>
    suspend fun refreshUsers(): ResultValue<List<User>>
}}
"""

K["core/domain/src/main/java/%s/core/domain/usecase/GetUsersUseCase.kt" % PP] = f"""package {P}.core.domain.usecase

import {P}.core.common.di.IoDispatcher
import {P}.core.domain.repository.HomeRepository
import {P}.core.model.ResultValue
import {P}.core.model.User
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flowOn
import javax.inject.Inject

/** Los casos de uso son la única puerta de entrada del feature al dominio. */
class GetUsersUseCase @Inject constructor(
    private val repository: HomeRepository,
    @IoDispatcher private val dispatcher: CoroutineDispatcher,
) {{
    fun observe(): Flow<List<User>> = repository.observeUsers().flowOn(dispatcher)

    suspend operator fun invoke(): ResultValue<List<User>> = repository.refreshUsers()
}}
"""

K["core/domain/src/test/java/%s/core/domain/usecase/GetUsersUseCaseTest.kt" % PP] = f"""package {P}.core.domain.usecase

import {P}.core.domain.repository.HomeRepository
import {P}.core.model.ResultValue
import {P}.core.model.User
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class GetUsersUseCaseTest {{

    private val users = listOf(User("1", "Ada", "ada@example.com"))

    private val repository = object : HomeRepository {{
        override fun observeUsers() = flowOf(users)
        override suspend fun refreshUsers(): ResultValue<List<User>> = ResultValue.Success(users)
    }}

    private val useCase = GetUsersUseCase(repository, StandardTestDispatcher())

    @Test
    fun `devuelve los usuarios del repositorio`() = runTest {{
        val result = useCase()
        assertTrue(result is ResultValue.Success)
        assertEquals(users, (result as ResultValue.Success).data)
    }}
}}
"""

K["core/network/src/main/java/%s/core/network/model/UserDto.kt" % PP] = f"""package {P}.core.network.model

/** DTO: refleja el JSON y nunca sale de :core:network. */
data class UserDto(
    val id: String,
    val name: String,
    val email: String,
)
"""

K["core/network/src/main/java/%s/core/network/StarterApi.kt" % PP] = f"""package {P}.core.network

import {P}.core.network.model.UserDto
import retrofit2.http.GET

interface StarterApi {{
    @GET("users")
    suspend fun users(): List<UserDto>
}}
"""

K["core/network/src/main/java/%s/core/network/datasource/UserRemoteDataSource.kt" % PP] = f"""package {P}.core.network.datasource

import {P}.core.network.StarterApi
import {P}.core.network.model.UserDto
import javax.inject.Inject

class UserRemoteDataSource @Inject constructor(private val api: StarterApi) {{
    suspend fun fetchUsers(): Result<List<UserDto>> = runCatching {{ api.users() }}
}}
"""

K["core/network/src/main/java/%s/core/network/di/NetworkModule.kt" % PP] = f"""package {P}.core.network.di

import {P}.core.network.StarterApi
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {{

    @Provides
    @Singleton
    fun retrofit(): Retrofit = Retrofit.Builder()
        .baseUrl("https://jsonplaceholder.typicode.com/")
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    @Provides
    @Singleton
    fun starterApi(retrofit: Retrofit): StarterApi = retrofit.create(StarterApi::class.java)
}}
"""

K["core/data/src/main/java/%s/core/data/mapper/UserMapper.kt" % PP] = f"""package {P}.core.data.mapper

import {P}.core.model.User
import {P}.core.network.model.UserDto

/** Único sitio donde un DTO se convierte en modelo de dominio. */
fun UserDto.toDomain(): User = User(id = id, name = name, email = email)
"""

K["core/data/src/main/java/%s/core/data/repository/HomeRepositoryImpl.kt" % PP] = f"""package {P}.core.data.repository

import {P}.core.data.mapper.toDomain
import {P}.core.domain.repository.HomeRepository
import {P}.core.model.ResultValue
import {P}.core.model.User
import {P}.core.network.datasource.UserRemoteDataSource
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import javax.inject.Inject

/**
 * Única implementación de HomeRepository: orquesta red y caché y no expone tipos internos.
 */
class HomeRepositoryImpl @Inject constructor(
    private val remote: UserRemoteDataSource,
) : HomeRepository {{

    override fun observeUsers(): Flow<List<User>> = flow {{
        remote.fetchUsers()
            .onSuccess {{ list -> emit(list.map {{ dto -> dto.toDomain() }}) }}
    }}

    override suspend fun refreshUsers(): ResultValue<List<User>> =
        remote.fetchUsers().fold(
            onSuccess = {{ list -> ResultValue.Success(list.map {{ dto -> dto.toDomain() }}) }},
            onFailure = {{ error -> ResultValue.Error(error, error.message) }},
        )
}}
"""

K["core/data/src/main/java/%s/core/data/di/DataModule.kt" % PP] = f"""package {P}.core.data.di

import {P}.core.data.repository.HomeRepositoryImpl
import {P}.core.domain.repository.HomeRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class DataModule {{
    @Binds
    @Singleton
    abstract fun bindHomeRepository(impl: HomeRepositoryImpl): HomeRepository
}}
"""

K["core/database/src/main/java/%s/core/database/entity/UserEntity.kt" % PP] = f"""package {P}.core.database.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "users")
data class UserEntity(
    @PrimaryKey val id: String,
    val name: String,
    val email: String,
)
"""

K["core/database/src/main/java/%s/core/database/dao/UserDao.kt" % PP] = f"""package {P}.core.database.dao

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import {P}.core.database.entity.UserEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface UserDao {{
    @Query("SELECT * FROM users")
    fun observeUsers(): Flow<List<UserEntity>>

    @Upsert
    suspend fun upsertAll(users: List<UserEntity>)
}}
"""

K["core/database/src/main/java/%s/core/database/StarterDatabase.kt" % PP] = f"""package {P}.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import {P}.core.database.dao.UserDao
import {P}.core.database.entity.UserEntity

@Database(entities = [UserEntity::class], version = 1, exportSchema = false)
abstract class StarterDatabase : RoomDatabase() {{
    abstract fun userDao(): UserDao
}}
"""

K["core/database/src/main/java/%s/core/database/di/DatabaseModule.kt" % PP] = f"""package {P}.core.database.di

import android.content.Context
import androidx.room.Room
import {P}.core.database.StarterDatabase
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {{

    @Provides
    @Singleton
    fun database(@ApplicationContext context: Context): StarterDatabase =
        Room.databaseBuilder(context, StarterDatabase::class.java, "starter.db").build()

    @Provides
    fun userDao(db: StarterDatabase) = db.userDao()
}}
"""

K["core/datastore/src/main/java/%s/core/datastore/SessionStore.kt" % PP] = f"""package {P}.core.datastore

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject

private val Context.sessionDataStore: DataStore<Preferences> by preferencesDataStore("session")

/** Flags persistidos expuestos como Flow; nunca de forma bloqueante. */
class SessionStore @Inject constructor(private val context: Context) {{

    private val loggedKey = booleanPreferencesKey("logged_in")

    val isLoggedIn: Flow<Boolean> = context.sessionDataStore.data.map {{ it[loggedKey] ?: false }}

    suspend fun setLoggedIn(value: Boolean) {{
        context.sessionDataStore.edit {{ it[loggedKey] = value }}
    }}
}}
"""

K["core/datastore/src/main/java/%s/core/datastore/di/DataStoreModule.kt" % PP] = f"""package {P}.core.datastore.di

import android.content.Context
import {P}.core.datastore.SessionStore
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DataStoreModule {{

    @Provides
    @Singleton
    fun sessionStore(@ApplicationContext context: Context) = SessionStore(context)
}}
"""

K["core/ui/src/main/java/%s/core/ui/theme/StarterTheme.kt" % PP] = f"""package {P}.core.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val Light = lightColorScheme()
private val Dark = darkColorScheme()

@Composable
fun StarterTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {{
    MaterialTheme(colorScheme = if (darkTheme) Dark else Light, content = content)
}}
"""

K["core/ui/src/main/java/%s/core/ui/navigation/Routes.kt" % PP] = f"""package {P}.core.ui.navigation

/** Las rutas viven en :core:ui: ni un literal de ruta dentro de un feature. */
sealed interface Routes {{
    val route: String

    data object Home : Routes {{
        override val route: String = "home"
    }}
}}
"""

K["core/ui/src/main/java/%s/core/ui/navigation/Navigator.kt" % PP] = f"""package {P}.core.ui.navigation

import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import javax.inject.Inject
import javax.inject.Singleton

/** Los ViewModel piden navegación; no conocen el NavController. */
sealed interface NavigationCommand {{
    data object Back : NavigationCommand
    data class To(val route: String) : NavigationCommand
}}

@Singleton
class Navigator @Inject constructor() {{
    private val _commands = MutableSharedFlow<NavigationCommand>(extraBufferCapacity = 8)
    val commands: SharedFlow<NavigationCommand> = _commands.asSharedFlow()

    fun navigate(command: NavigationCommand) {{
        _commands.tryEmit(command)
    }}
}}
"""

K["core/ui/src/main/java/%s/core/ui/navigation/NavigatorHandler.kt" % PP] = f"""package {P}.core.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.navigation.NavHostController

/** Único sitio que toca el NavController. */
@Composable
fun NavigatorHandler(navigator: Navigator, navController: NavHostController) {{
    LaunchedEffect(navigator, navController) {{
        navigator.commands.collect {{ command ->
            when (command) {{
                is NavigationCommand.To -> navController.navigate(command.route)
                NavigationCommand.Back -> navController.popBackStack()
            }}
        }}
    }}
}}
"""

K["feature/home/src/main/java/%s/feature/home/HomeUiState.kt" % PP] = f"""package {P}.feature.home

import {P}.core.model.User

/** Estado de pantalla: data class con valores por defecto. */
data class HomeUiState(
    val isLoading: Boolean = true,
    val users: List<User> = emptyList(),
    val error: String? = null,
)
"""

K["feature/home/src/main/java/%s/feature/home/HomeViewModel.kt" % PP] = f"""package {P}.feature.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import {P}.core.domain.usecase.GetUsersUseCase
import {P}.core.model.ResultValue
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val getUsers: GetUsersUseCase,
) : ViewModel() {{

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    init {{
        viewModelScope.launch {{
            getUsers.observe()
                .catch {{ error -> _uiState.value = HomeUiState(isLoading = false, error = error.message) }}
                .collect {{ users -> _uiState.value = HomeUiState(isLoading = false, users = users) }}
        }}
        refresh()
    }}

    fun refresh() {{
        viewModelScope.launch {{
            when (val result = getUsers()) {{
                is ResultValue.Success ->
                    _uiState.value = HomeUiState(isLoading = false, users = result.data)
                is ResultValue.Error ->
                    _uiState.value = HomeUiState(isLoading = false, error = result.message)
            }}
        }}
    }}
}}
"""

K["feature/home/src/main/java/%s/feature/home/HomeScreen.kt" % PP] = f"""package {P}.feature.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle

@Composable
fun HomeRoute(viewModel: HomeViewModel = hiltViewModel()) {{
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    HomeScreen(state = state)
}}

/** Stateless: recibe estado y lambdas, no conoce el ViewModel. */
@Composable
fun HomeScreen(state: HomeUiState, modifier: Modifier = Modifier) {{
    when {{
        state.isLoading -> CircularProgressIndicator(modifier = modifier.padding(24.dp))
        state.error != null -> Text(text = state.error ?: "", modifier = modifier.padding(24.dp))
        else -> LazyColumn(
            modifier = modifier.fillMaxSize().padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {{
            items(state.users) {{ user ->
                Column {{
                    Text(text = user.name, style = MaterialTheme.typography.titleMedium)
                    Text(text = user.email, style = MaterialTheme.typography.bodySmall)
                }}
            }}
        }}
    }}
}}
"""

K["feature/home/src/main/java/%s/feature/home/HomeGraph.kt" % PP] = f"""package {P}.feature.home

import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import {P}.core.ui.navigation.Routes

/** Cada feature publica su grafo; el NavHost de :app solo lo conecta. */
fun NavGraphBuilder.homeGraph() {{
    composable(Routes.Home.route) {{ HomeRoute() }}
}}
"""

K["app/src/main/java/%s/StarterApp.kt" % PP] = f"""package {P}

import android.app.Application
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class StarterApp : Application()
"""

K["app/src/main/java/%s/MainActivity.kt" % PP] = f"""package {P}

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.rememberNavController
import {P}.core.ui.navigation.Navigator
import {P}.core.ui.navigation.NavigatorHandler
import {P}.core.ui.navigation.Routes
import {P}.core.ui.theme.StarterTheme
import {P}.feature.home.homeGraph
import dagger.hilt.android.AndroidEntryPoint
import javax.inject.Inject

/** Única Activity: hospeda el árbol Compose y un solo NavHost. */
@AndroidEntryPoint
class MainActivity : ComponentActivity() {{

    @Inject
    lateinit var navigator: Navigator

    override fun onCreate(savedInstanceState: Bundle?) {{
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {{ AppContent() }}
    }}

    @Composable
    private fun AppContent() {{
        StarterTheme {{
            val navController = rememberNavController()
            NavigatorHandler(navigator = navigator, navController = navController)
            Scaffold {{ padding ->
                NavHost(
                    navController = navController,
                    startDestination = Routes.Home.route,
                    modifier = Modifier.padding(padding),
                ) {{
                    homeGraph()
                }}
            }}
        }}
    }}
}}
"""

APP_BUILD = f"""plugins {{
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.ksp)
    alias(libs.plugins.hilt)
}}

android {{
    namespace = "{P}"
    compileSdk = 35

    defaultConfig {{
        applicationId = "{P}"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
    }}

    buildTypes {{
        release {{
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }}
    }}

    compileOptions {{
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }}

    kotlinOptions {{
        jvmTarget = JavaVersion.VERSION_17.toString()
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(project(":core:common"))
    implementation(project(":core:model"))
    implementation(project(":core:domain"))
    implementation(project(":core:data"))
    implementation(project(":core:ui"))
    implementation(project(":feature:home"))

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.navigation.compose)
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)

    implementation(libs.hilt.android)
    implementation(libs.hilt.navigation.compose)
    ksp(libs.hilt.compiler)

    testImplementation(libs.junit)
}}
"""

APP_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />

    <application
        android:name=".StarterApp"
        android:allowBackup="true"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/Theme.Starter">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:theme="@style/Theme.Starter">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
"""

APP_STRINGS = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">%s</string>
</resources>
""" % APP

APP_THEMES = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.Starter" parent="android:Theme.Material.Light.NoActionBar" />
</resources>
"""

README = f"""# {APP} — starter de la factoría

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
"""


def build_files() -> dict[str, str]:
    files: dict[str, str] = {
        "settings.gradle.kts": SETTINGS,
        "build.gradle.kts": ROOT_BUILD,
        "gradle.properties": GRADLE_PROPS,
        "gradle/libs.versions.toml": VERSIONS,
        "README.md": README,
        ".gitignore": "*.iml\n.gradle/\nlocal.properties\n.idea/\nbuild/\ncaptures/\n",
        "app/build.gradle.kts": APP_BUILD,
        "app/proguard-rules.pro": "",
        "app/src/main/AndroidManifest.xml": APP_MANIFEST,
        "app/src/main/res/values/strings.xml": APP_STRINGS,
        "app/src/main/res/values/themes.xml": APP_THEMES,
    }

    mods = {
        "core/common": ("core.common", ["implementation(libs.hilt.android)",
                                        "implementation(libs.kotlinx.coroutines.core)"],
                        ("lib", "ksp", "hilt")),
        "core/model": ("core.model", [], ("lib",)),
        "core/domain": ("core.domain", ['implementation(project(":core:common"))',
                                        'implementation(project(":core:model"))',
                                        "implementation(libs.javax.inject)",
                                        "implementation(libs.kotlinx.coroutines.core)",
                                        "testImplementation(libs.junit)",
                                        "testImplementation(libs.kotlinx.coroutines.test)"],
                        ("lib",)),
        "core/network": ("core.network", ['implementation(project(":core:model"))',
                                          "implementation(libs.retrofit)",
                                          "implementation(libs.retrofit.gson)",
                                          "implementation(libs.okhttp.logging)",
                                          "implementation(libs.hilt.android)"],
                         ("lib", "ksp", "hilt")),
        "core/data": ("core.data", ['implementation(project(":core:model"))',
                                    'implementation(project(":core:domain"))',
                                    'implementation(project(":core:network"))',
                                    "implementation(libs.kotlinx.coroutines.core)",
                                    "implementation(libs.hilt.android)"],
                      ("lib", "ksp", "hilt")),
        "core/database": ("core.database", ['implementation(project(":core:model"))',
                                            "implementation(libs.room.runtime)",
                                            "implementation(libs.room.ktx)",
                                            "ksp(libs.room.compiler)",
                                            "implementation(libs.hilt.android)"],
                          ("lib", "ksp", "hilt")),
        "core/datastore": ("core.datastore", ['implementation(project(":core:model"))',
                                              "implementation(libs.datastore.preferences)",
                                              "implementation(libs.hilt.android)"],
                           ("lib", "ksp", "hilt")),
        "core/ui": ("core.ui", ['implementation(project(":core:model"))',
                                'implementation(project(":core:common"))',
                                "implementation(libs.androidx.navigation.compose)",
                                "implementation(libs.hilt.navigation.compose)",
                                "implementation(platform(libs.compose.bom))",
                                "implementation(libs.compose.ui)",
                                "implementation(libs.compose.material3)",
                                "implementation(libs.androidx.lifecycle.runtime.compose)"],
                    ("lib", "compose")),
        "feature/home": ("feature.home", ['implementation(project(":core:common"))',
                                          'implementation(project(":core:model"))',
                                          'implementation(project(":core:domain"))',
                                          'implementation(project(":core:ui"))',
                                          "implementation(libs.androidx.lifecycle.viewmodel.compose)",
                                          "implementation(libs.androidx.lifecycle.runtime.compose)",
                                          "implementation(libs.androidx.navigation.compose)",
                                          "implementation(platform(libs.compose.bom))",
                                          "implementation(libs.compose.ui)",
                                          "implementation(libs.compose.material3)",
                                          "implementation(libs.hilt.android)",
                                          "implementation(libs.hilt.navigation.compose)",
                                          "ksp(libs.hilt.compiler)",
                                          "testImplementation(libs.junit)"],
                        ("lib", "compose", "ksp", "hilt")),
    }
    for folder, (ns, deps, plugins) in mods.items():
        files[f"{folder}/build.gradle.kts"] = lib_gradle(ns, deps, plugins)
        files[f"{folder}/src/main/AndroidManifest.xml"] = MANIFEST_LIB
        files[f"{folder}/proguard-rules.pro"] = ""
        files[f"{folder}/consumer-rules.pro"] = ""

    files.update(K)
    return files


def main() -> None:
    files = build_files()
    if TPL.exists():
        shutil.rmtree(TPL)
    for rel, body in files.items():
        target = TPL / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    print(f"template generado: {len(files)} ficheros en {TPL}")


if __name__ == "__main__":
    main()
