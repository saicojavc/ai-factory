package __PKG__.core.model

/** Único tipo de resultado del dominio: los repositorios no lanzan excepciones hacia arriba. */
sealed interface ResultValue<out T> {
    data class Success<T>(val data: T) : ResultValue<T>
    data class Error(val throwable: Throwable, val message: String? = null) : ResultValue<Nothing>
}

inline fun <T, R> ResultValue<T>.map(transform: (T) -> R): ResultValue<R> = when (this) {
    is ResultValue.Success -> ResultValue.Success(transform(data))
    is ResultValue.Error -> this
}

inline fun <T> ResultValue<T>.onSuccess(action: (T) -> Unit): ResultValue<T> = apply {
    if (this is ResultValue.Success) action(data)
}

fun <T> ResultValue<T>.getOrNull(): T? = (this as? ResultValue.Success)?.data
