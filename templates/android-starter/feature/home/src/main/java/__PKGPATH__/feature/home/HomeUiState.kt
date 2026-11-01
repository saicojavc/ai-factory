package __PKG__.feature.home

import __PKG__.core.model.User

/** Estado de pantalla: data class con valores por defecto. */
data class HomeUiState(
    val isLoading: Boolean = true,
    val users: List<User> = emptyList(),
    val error: String? = null,
)
