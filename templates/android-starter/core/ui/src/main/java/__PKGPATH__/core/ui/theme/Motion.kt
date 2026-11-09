package __PKG__.core.ui.theme

import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.Easing
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.offset
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay

/**
 * Movimiento: poco, corto y con una sola curva.
 *
 *  - nada supera los 520 ms: el ojo termina de leer antes de que acabe
 *  - una sola curva para todo (la misma que usa la web)
 *  - solo opacidad y 10 dp de desplazamiento: nada de escala ni rotación
 */
object Motion {
    const val Fast = 120
    const val Base = 200
    const val Slow = 320
    const val Reveal = 520

    /** La curva del sistema: arranca rápido y frena largo. */
    val Standard: Easing = CubicBezierEasing(0.22f, 0.61f, 0.36f, 1f)

    /** Separación entre hermanos de una lista, para que se lea de arriba abajo. */
    const val Stagger = 55
}

/**
 * Aparición al entrar en composición:
 *
 *   Text("Hola", modifier = Modifier.appear(delayMillis = Motion.Stagger * index))
 */
fun Modifier.appear(
    visible: Boolean = true,
    delayMillis: Int = 0,
    durationMillis: Int = Motion.Reveal,
): Modifier = composed {
    var shown by remember { mutableStateOf(false) }
    LaunchedEffect(visible) {
        if (visible) {
            if (delayMillis > 0) delay(delayMillis.toLong())
            shown = true
        } else {
            shown = false
        }
    }
    val a by animateFloatAsState(
        targetValue = if (shown) 1f else 0f,
        animationSpec = tween(durationMillis, easing = Motion.Standard),
        label = "appear-alpha",
    )
    val dy by animateDpAsState(
        targetValue = if (shown) 0.dp else 10.dp,
        animationSpec = tween(durationMillis, easing = Motion.Standard),
        label = "appear-offset",
    )
    this.alpha(a).offset(y = dy)
}
