package __PKG__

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
import __PKG__.core.ui.navigation.Navigator
import __PKG__.core.ui.navigation.NavigatorHandler
import __PKG__.core.ui.navigation.Routes
import __PKG__.core.ui.theme.StarterTheme
import __PKG__.feature.home.homeGraph
import dagger.hilt.android.AndroidEntryPoint
import javax.inject.Inject

/** Única Activity: hospeda el árbol Compose y un solo NavHost. */
@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    @Inject
    lateinit var navigator: Navigator

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { AppContent() }
    }

    @Composable
    private fun AppContent() {
        StarterTheme {
            val navController = rememberNavController()
            NavigatorHandler(navigator = navigator, navController = navController)
            Scaffold { padding ->
                NavHost(
                    navController = navController,
                    startDestination = Routes.Home.route,
                    modifier = Modifier.padding(padding),
                ) {
                    homeGraph()
                }
            }
        }
    }
}
