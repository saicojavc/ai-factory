package __PKG__.feature.home

import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import __PKG__.core.ui.navigation.Routes

/** Cada feature publica su grafo; el NavHost de :app solo lo conecta. */
fun NavGraphBuilder.homeGraph() {
    composable(Routes.Home.route) { HomeRoute() }
}
