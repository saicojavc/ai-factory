package __PKG__.core.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

internal val LightColors = lightColorScheme(
    primary = Palette.Teja,
    onPrimary = Palette.Paper,
    primaryContainer = Palette.TejaWash,
    onPrimaryContainer = Palette.TejaDark,

    secondary = Palette.InkSoft,
    onSecondary = Palette.Paper,
    secondaryContainer = Palette.PaperDeep,
    onSecondaryContainer = Palette.Ink,

    tertiary = Palette.InkMuted,
    onTertiary = Palette.Paper,

    background = Palette.Paper,
    onBackground = Palette.Ink,
    surface = Palette.Paper,
    onSurface = Palette.Ink,
    surfaceVariant = Palette.PaperDeep,
    onSurfaceVariant = Palette.InkMuted,
    surfaceContainer = Palette.PaperDeep,
    surfaceContainerHigh = Palette.PaperSunk,

    outline = Palette.Outline,
    outlineVariant = Palette.Rule,

    error = Palette.Error,
    onError = Palette.Paper,
)

internal val DarkColors = darkColorScheme(
    primary = Palette.Teja,
    onPrimary = Palette.Paper,
    primaryContainer = Palette.TejaDark,
    onPrimaryContainer = Palette.Paper,

    secondary = Palette.NightMuted,
    onSecondary = Palette.Night,
    secondaryContainer = Palette.NightSurface,
    onSecondaryContainer = Palette.NightInk,

    background = Palette.Night,
    onBackground = Palette.NightInk,
    surface = Palette.Night,
    onSurface = Palette.NightInk,
    surfaceVariant = Palette.NightSurface,
    onSurfaceVariant = Palette.NightMuted,
    surfaceContainer = Palette.NightSurface,

    outline = Palette.NightMuted,
    outlineVariant = Palette.NightRule,

    // sobre negro, el error necesita más luz para leerse
    error = Color(0xFFE28B84),
    onError = Palette.Night,
)
