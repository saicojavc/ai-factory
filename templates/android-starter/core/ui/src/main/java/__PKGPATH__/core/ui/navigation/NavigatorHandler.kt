package __PKG__.core.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.navigation.NavHostController

/** Único sitio que toca el NavController. */
@Composable
fun NavigatorHandler(navigator: Navigator, navController: NavHostController) {
    LaunchedEffect(navigator, navController) {
        navigator.commands.collect { command ->
            when (command) {
                is NavigationCommand.To -> navController.navigate(command.route)
                NavigationCommand.Back -> navController.popBackStack()
            }
        }
    }
}
