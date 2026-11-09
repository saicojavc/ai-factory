package __PKG__.core.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import __PKG__.core.ui.theme.LocalSpacing

/**
 * Cabecera de sección del sistema editorial: una etiqueta en mono, un titular en serif
 * y, opcionalmente, la última palabra del titular en cursiva y teja.
 *
 *   SectionHeader(eyebrow = "Proyectos", title = "Lo que he construido", accent = "construido")
 */
@Composable
fun SectionHeader(
    title: String,
    modifier: Modifier = Modifier,
    eyebrow: String? = null,
    accent: String? = null,
    subtitle: String? = null,
) {
    val spacing = LocalSpacing.current
    Column(modifier = modifier.fillMaxWidth()) {
        eyebrow?.let {
            Text(
                text = it.uppercase(),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            androidx.compose.foundation.layout.Spacer(Modifier.height(spacing.sm))
        }
        Text(
            text = buildAnnotatedString {
                if (accent != null && title.endsWith(accent, ignoreCase = true)) {
                    append(title.dropLast(accent.length))
                    withStyle(
                        SpanStyle(
                            fontStyle = FontStyle.Italic,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    ) { append(accent) }
                } else {
                    append(title)
                }
            },
            style = MaterialTheme.typography.displaySmall,
            color = MaterialTheme.colorScheme.onSurface,
        )
        subtitle?.let {
            androidx.compose.foundation.layout.Spacer(Modifier.height(spacing.sm))
            Text(
                text = it,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

/** Filete del sistema. Nunca una tarjeta: una línea. */
@Composable
fun Rule(modifier: Modifier = Modifier) {
    HorizontalDivider(
        modifier = modifier.fillMaxWidth(),
        thickness = 0.6.dp,
        color = MaterialTheme.colorScheme.outlineVariant,
    )
}

/**
 * Fila de datos: etiqueta en mono a la izquierda, valor a la derecha, separados por
 * un filete arriba. Es la pieza que sostiene listas de experiencia, stack y metadatos.
 */
@Composable
fun InfoRow(
    label: String,
    value: String,
    modifier: Modifier = Modifier,
    showRule: Boolean = true,
) {
    val spacing = LocalSpacing.current
    Column(modifier = modifier.fillMaxWidth()) {
        if (showRule) Rule()
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(vertical = spacing.md),
            horizontalArrangement = Arrangement.spacedBy(spacing.lg),
        ) {
            Text(
                text = label.uppercase(),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.weight(0.38f),
            )
            Text(
                text = value,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface,
                modifier = Modifier.weight(0.62f),
            )
        }
    }
}

/** Marca de acento: un cuadrado pequeño, sin texto. Para "live" o "nuevo". */
@Composable
fun AccentMark(color: androidx.compose.ui.graphics.Color = MaterialTheme.colorScheme.primary) {
    androidx.compose.foundation.layout.Box(
        Modifier
            .height(6.dp)
            .fillMaxWidth(0.02f)
            .background(color)
    )
}
