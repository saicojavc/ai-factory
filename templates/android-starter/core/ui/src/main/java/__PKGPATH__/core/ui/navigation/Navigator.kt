package __PKG__.core.ui.navigation

import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import javax.inject.Inject
import javax.inject.Singleton

/** Los ViewModel piden navegación; no conocen el NavController. */
sealed interface NavigationCommand {
    data object Back : NavigationCommand
    data class To(val route: String) : NavigationCommand
}

@Singleton
class Navigator @Inject constructor() {
    private val _commands = MutableSharedFlow<NavigationCommand>(extraBufferCapacity = 8)
    val commands: SharedFlow<NavigationCommand> = _commands.asSharedFlow()

    fun navigate(command: NavigationCommand) {
        _commands.tryEmit(command)
    }
}
