package __PKG__.core.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.text.style.TextOverflow
import __PKG__.core.ui.theme.LocalSpacing

/**
 * Tres variantes y nada más:
 *  - Primary   → la acción que el usuario debería hacer. Una por pantalla.
 *  - Secondary → la alternativa. Filete, no relleno.
 *  - Ghost     → acciones terciarias y "cancelar". Sin caja.
 *
 * No hay variante "destructiva": si algo borra, se pide confirmación con Primary,
 * porque un botón rojo en un sistema de un solo acento rompe la jerarquía.
 */
enum class ButtonVariant { Primary, Secondary, Ghost }

@Composable
fun AppButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    variant: ButtonVariant = ButtonVariant.Primary,
    enabled: Boolean = true,
    fullWidth: Boolean = false,
    trailing: String? = null,
) {
    val spacing = LocalSpacing.current
    val ancho = if (fullWidth) modifier.fillMaxWidth() else modifier

    // Button, OutlinedButton y TextButton esperan un contenido con RowScope
    val contenido: @Composable androidx.compose.foundation.layout.RowScope.() -> Unit = {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(spacing.sm),
        ) {
            Text(
                text = text,
                style = MaterialTheme.typography.titleMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            trailing?.let {
                Text(text = it, style = MaterialTheme.typography.labelMedium)
            }
        }
    }

    when (variant) {
        ButtonVariant.Primary -> Button(
            onClick = onClick,
            modifier = ancho,
            enabled = enabled,
            shape = MaterialTheme.shapes.small,
            colors = ButtonDefaults.buttonColors(
                containerColor = MaterialTheme.colorScheme.primary,
                contentColor = MaterialTheme.colorScheme.onPrimary,
                disabledContainerColor = MaterialTheme.colorScheme.outlineVariant,
                disabledContentColor = MaterialTheme.colorScheme.onSurfaceVariant,
            ),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(
                horizontal = spacing.xl, vertical = spacing.md,
            ),
            content = contenido,
        )

        ButtonVariant.Secondary -> OutlinedButton(
            onClick = onClick,
            modifier = ancho,
            enabled = enabled,
            shape = MaterialTheme.shapes.small,
            border = BorderStroke(1.dp, MaterialTheme.colorScheme.onSurface),
            colors = ButtonDefaults.outlinedButtonColors(
                contentColor = MaterialTheme.colorScheme.onSurface,
                disabledContentColor = MaterialTheme.colorScheme.onSurfaceVariant,
            ),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(
                horizontal = spacing.xl, vertical = spacing.md,
            ),
            content = contenido,
        )

        ButtonVariant.Ghost -> TextButton(
            onClick = onClick,
            modifier = ancho,
            enabled = enabled,
            colors = ButtonDefaults.textButtonColors(
                contentColor = MaterialTheme.colorScheme.primary,
                disabledContentColor = MaterialTheme.colorScheme.onSurfaceVariant,
            ),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(
                horizontal = spacing.sm, vertical = spacing.sm,
            ),
            content = contenido,
        )
    }
}
