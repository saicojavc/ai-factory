package __PKG__.core.ui.theme

import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/**
 * Una sola escala de espacio. Todo margen y todo hueco salen de aquí:
 * si un número no está en esta lista, es un error, no una decisión.
 */
data class Spacing(
    val xxs: Dp = 2.dp,
    val xs: Dp = 4.dp,
    val sm: Dp = 8.dp,
    val md: Dp = 12.dp,
    val lg: Dp = 16.dp,
    val xl: Dp = 24.dp,
    val xxl: Dp = 32.dp,
    val xxxl: Dp = 48.dp,
    /** márgenes laterales de pantalla: 20 dp en móvil, el mismo valor en tablet dentro del contenedor */
    val screen: Dp = 20.dp,
    /** ancho máximo de una columna de lectura, en dp */
    val readingWidth: Dp = 620.dp,
)

val LocalSpacing = staticCompositionLocalOf { Spacing() }
