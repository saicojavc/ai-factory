package __PKG__.core.ui.navigation

/** Las rutas viven en :core:ui: ni un literal de ruta dentro de un feature. */
sealed interface Routes {
    val route: String

    data object Home : Routes {
        override val route: String = "home"
    }
}
