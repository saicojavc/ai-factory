package __PKG__.core.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import __PKG__.core.ui.theme.LocalSpacing
import __PKG__.core.ui.theme.Motion
import __PKG__.core.ui.theme.appear

enum class PanelKind { Loading, Empty, Error }

/**
 * Los tres estados que toda pantalla con datos tiene y casi ninguna diseña.
 *
 * Reglas:
 *  - el vacío dice qué falta y ofrece la acción que lo arregla
 *  - el error dice qué pasó en lenguaje de persona, y ofrece reintentar
 *  - la carga no es una pantalla en blanco: es un indicador discreto con el texto de lo que espera
 */
@Composable
fun StatePanel(
    kind: PanelKind,
    title: String,
    modifier: Modifier = Modifier,
    message: String? = null,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null,
) {
    val spacing = LocalSpacing.current
    Column(
        modifier = modifier
            .fillMaxWidth()
            .padding(vertical = spacing.xxl)
            .appear(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(spacing.md),
    ) {
        if (kind == PanelKind.Loading) {
            CircularProgressIndicator(
                modifier = Modifier.size(22.dp),
                color = MaterialTheme.colorScheme.primary,
                strokeWidth = 1.5.dp,
            )
        }
        Text(
            text = title,
            style = MaterialTheme.typography.headlineSmall,
            color = MaterialTheme.colorScheme.onSurface,
            textAlign = TextAlign.Center,
        )
        message?.let {
            Text(
                text = it,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                textAlign = TextAlign.Center,
            )
        }
        if (actionLabel != null && onAction != null && kind != PanelKind.Loading) {
            AppButton(
                text = actionLabel,
                onClick = onAction,
                variant = ButtonVariant.Secondary,
            )
        }
    }
}
