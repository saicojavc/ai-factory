package __PKG__.core.common.di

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
