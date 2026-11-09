package __PKG__.core.ui.theme

import androidx.compose.ui.graphics.Color

/**
 * Los colores crudos del sistema editorial: papel, tinta y un solo acento.
 *
 * Regla: ningún componente usa un hex directamente. Todo pasa por los roles
 * de MaterialTheme (primary, background, onSurface…). Si un color no está aquí,
 * no existe.
 */
object Palette {
    // —— papel
    val Paper = Color(0xFFF6F3EC)
    val PaperDeep = Color(0xFFEFEBE1)
    val PaperSunk = Color(0xFFE9E4D8)

    // —— tinta
    val Ink = Color(0xFF14110F)
    val InkSoft = Color(0xFF2A241E)
    val InkMuted = Color(0xFF57504A)

    // —— acento: teja. Uno. Para lo que hay que mirar.
    val Teja = Color(0xFFA8442A)
    val TejaDark = Color(0xFF8A3722)
    val TejaWash = Color(0xFFF3E4DE)

    // —— filetes y bordes
    val Rule = Color(0xFFE3DED4)
    val Outline = Color(0xFFB9B2A6)

    // —— error (no es el acento: un error no es una marca)
    val Error = Color(0xFFB3261E)

    // —— noche: el papel se convierte en tinta, no al revés
    val Night = Color(0xFF14110F)
    val NightSurface = Color(0xFF1D1916)
    val NightInk = Color(0xFFF6F3EC)
    val NightMuted = Color(0xFFB9B2A6)
    val NightRule = Color(0xFF3A332D)
}
