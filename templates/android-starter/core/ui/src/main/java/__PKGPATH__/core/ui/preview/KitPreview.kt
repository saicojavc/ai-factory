package __PKG__.core.ui.preview

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import __PKG__.core.ui.components.AppButton
import __PKG__.core.ui.components.AppTextField
import __PKG__.core.ui.components.ButtonVariant
import __PKG__.core.ui.components.InfoRow
import __PKG__.core.ui.components.PanelKind
import __PKG__.core.ui.components.Rule
import __PKG__.core.ui.components.SectionHeader
import __PKG__.core.ui.components.StatePanel
import __PKG__.core.ui.theme.AppTheme
import __PKG__.core.ui.theme.LocalSpacing

@Preview(name = "Kit · claro", showBackground = true, widthDp = 380, heightDp = 900)
@Composable
private fun KitPreviewLight() = KitShowcase(dark = false)

@Preview(name = "Kit · noche", showBackground = true, widthDp = 380, heightDp = 900)
@Composable
private fun KitPreviewDark() = KitShowcase(dark = true)

@Composable
 fun KitShowcase(dark: Boolean) {
    AppTheme(darkTheme = dark) {
        Surface(color = MaterialTheme.colorScheme.background, modifier = Modifier.fillMaxSize()) {
            val spacing = LocalSpacing.current
            Column(
                modifier = Modifier
                    .verticalScroll(rememberScrollState())
                    .padding(spacing.screen),
                verticalArrangement = Arrangement.spacedBy(spacing.xl),
            ) {
                SectionHeader(
                    eyebrow = "Proyectos · 03",
                    title = "Lo que he construido",
                    accent = "construido",
                    subtitle = "Tres apps, dos publicadas, una en pruebas internas.",
                )
                Rule()
                InfoRow(label = "Stack", value = "Kotlin · Compose · Room · Hilt")
                InfoRow(label = "Estado", value = "En pruebas internas en Play")
                AppTextField(
                    value = "",
                    onValueChange = {},
                    label = "Correo",
                    placeholder = "tu@correo.com",
                )
                AppTextField(
                    value = "no es un correo",
                    onValueChange = {},
                    label = "Correo",
                    error = "Falta la arroba.",
                )
                AppButton(text = "Descargar el CV", onClick = {}, trailing = "↓")
                AppButton(text = "Ver el proyecto", onClick = {}, variant = ButtonVariant.Secondary)
                AppButton(text = "Cancelar", onClick = {}, variant = ButtonVariant.Ghost)
                StatePanel(
                    kind = PanelKind.Empty,
                    title = "Todavía no hay lista",
                    message = "Cuando alguien añada el primer producto aparecerá aquí.",
                    actionLabel = "Añadir producto",
                    onAction = {},
                )
                StatePanel(
                    kind = PanelKind.Error,
                    title = "No se pudo cargar",
                    message = "Parece que no hay conexión.",
                    actionLabel = "Reintentar",
                    onAction = {},
                )
                Text(
                    text = "Texto de cuerpo. La lectura manda: 16 sp, interlineado 25 sp, columna de 620 dp como máximo.",
                    style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurface,
                )
            }
        }
    }
}
