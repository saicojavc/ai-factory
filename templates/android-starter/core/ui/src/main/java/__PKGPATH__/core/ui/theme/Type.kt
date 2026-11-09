package __PKG__.core.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

/**
 * Tres familias, tres trabajos:
 *  - serif  → titulares. Es la voz del sistema.
 *  - sans   → texto. Nunca protagoniza.
 *  - mono   → etiquetas, cifras y metadatos.
 *
 * Los tamaños siguen una escala fija; no se inventan tamaños sueltos en las pantallas.
 * Si el proyecto incluye Instrument Serif / Inter / JetBrains Mono en res/font, se cambian
 * aquí las tres familias y no hay que tocar ninguna pantalla.
 */
object AppType {
    val Display = FontFamily.Serif
    val Text = FontFamily.SansSerif
    val Label = FontFamily.Monospace
}

internal val AppTypography = Typography(
    displayLarge = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 48.sp, lineHeight = 50.sp, letterSpacing = (-0.5).sp),
    displayMedium = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 38.sp, lineHeight = 40.sp, letterSpacing = (-0.4).sp),
    displaySmall = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 30.sp, lineHeight = 33.sp, letterSpacing = (-0.3).sp),

    headlineLarge = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 26.sp, lineHeight = 30.sp),
    headlineMedium = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 22.sp, lineHeight = 27.sp),
    headlineSmall = TextStyle(fontFamily = AppType.Display, fontWeight = FontWeight.Normal, fontSize = 19.sp, lineHeight = 24.sp),

    titleLarge = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Medium, fontSize = 18.sp, lineHeight = 24.sp),
    titleMedium = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Medium, fontSize = 15.sp, lineHeight = 21.sp),
    titleSmall = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Medium, fontSize = 13.sp, lineHeight = 18.sp),

    bodyLarge = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Normal, fontSize = 16.sp, lineHeight = 25.sp),
    bodyMedium = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Normal, fontSize = 14.sp, lineHeight = 22.sp),
    bodySmall = TextStyle(fontFamily = AppType.Text, fontWeight = FontWeight.Normal, fontSize = 12.sp, lineHeight = 18.sp),

    labelLarge = TextStyle(fontFamily = AppType.Label, fontWeight = FontWeight.Medium, fontSize = 12.sp, lineHeight = 16.sp, letterSpacing = 1.2.sp),
    labelMedium = TextStyle(fontFamily = AppType.Label, fontWeight = FontWeight.Normal, fontSize = 11.sp, lineHeight = 14.sp, letterSpacing = 1.0.sp),
    labelSmall = TextStyle(fontFamily = AppType.Label, fontWeight = FontWeight.Normal, fontSize = 10.sp, lineHeight = 13.sp, letterSpacing = 1.4.sp),
)

/** El acento en cursiva, para una sola palabra del titular. */
val AccentItalic = TextStyle(
    fontFamily = AppType.Display,
    fontStyle = FontStyle.Italic,
    fontWeight = FontWeight.Normal,
)
