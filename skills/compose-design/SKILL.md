---
name: compose-design
description: Sistema de diseño y movimiento para Compose.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [android, compose, design-system, theme, motion, typography]
    category: creative
    related_skills: [android-kotlin-clean, impeccable, animate, color-palettes]
---

# Compose design · el sistema editorial en Android

## When to Use

- Escribir cualquier pantalla nueva en una app Android de Jorge.
- Revisar una pantalla que «funciona pero se ve mal» sin saber por qué.
- Decidir tipografía, color, espaciado o animación sin inventar valores.

La estructura de código (módulos, capas, DI) no está aquí: está en `android-kotlin-clean`.
Esto es solo cómo se ve y cómo se mueve.

## Dónde vive

El kit completo (tema + componentes + preview) está dentro de la plantilla:

```
~/ai-factory/templates/android-starter/core/ui/src/main/java/__PKGPATH__/core/ui/
  theme/Palette.kt  ColorScheme.kt  Type.kt  Spacing.kt  Motion.kt  AppTheme.kt
  components/AppButton.kt  AppTextField.kt  Editorial.kt  StatePanel.kt
  preview/KitPreview.kt
```

Cada app nueva lo recibe ya puesto al hacer `bin/factory scaffold <app> --package <pkg>`.
No se copia a mano: si cambia el kit, se cambia en la plantilla y se propaga.

Verificado: `:app:assembleDebug` compila desde la plantilla con el kit dentro, y el render de
referencia está en `assets/kit-claro.png` (Paparazzi, Pixel 5).

## Las cinco reglas

1. **Papel, tinta y un acento.** Ningún hex en una pantalla: todo pasa por
   `MaterialTheme.colorScheme`. El acento (teja `#A8442A`) es para lo que hay que mirar, uno por
   pantalla como mucho. El error va en `colorScheme.error`, nunca en el acento: un error no es una marca.
2. **Tres familias, tres trabajos.** Serif para titulares (`display*`, `headline*`), sans para texto
   (`body*`), mono para etiquetas y cifras (`label*`, en mayúsculas con `letterSpacing` 1.2-1.4).
   Un titular en sans o una etiqueta en serif es un error, no una variación.
3. **Una escala de espacio.** `LocalSpacing.current` (`xs` 4, `sm` 8, `md` 12, `lg` 16, `xl` 24,
   `xxl` 32, `xxxl` 48, `screen` 20). Un `16.dp` suelto en una pantalla es una decisión no tomada.
4. **Movimiento corto y con una sola curva.** `Motion.Standard`, ≤ 520 ms, solo opacidad y 10 dp de
   desplazamiento. Nada de escala, rebote ni rotación. Los hermanos de una lista entran con
   `Motion.Stagger` (55 ms) para que se lean de arriba abajo.
5. **Filetes, no tarjetas.** `Rule()` y `InfoRow()` en vez de cajas con sombra y esquinas redondeadas.
   El radio del sistema es 2-4 dp: existe para que el borde no se vea sucio, no para decorar.

## Componentes y cuándo usar cada uno

| Componente | Uso | Regla |
|---|---|---|
| `AppButton(Primary)` | la acción principal de la pantalla | una sola por pantalla |
| `AppButton(Secondary)` | la alternativa | filete, sin relleno |
| `AppButton(Ghost)` | terciarias y «cancelar» | sin caja |
| `AppTextField` | cualquier entrada | etiqueta en mono arriba, error en una línea debajo |
| `SectionHeader(eyebrow, title, accent)` | abrir una sección | `accent` pinta la última palabra en cursiva teja |
| `InfoRow(label, value)` | listas de datos, stack, metadatos | filete arriba, etiqueta 38 % / valor 62 % |
| `Rule()` | separar | 0,6 dp, `outlineVariant` |
| `StatePanel(Loading/Empty/Error)` | estados de una pantalla con datos | los tres, siempre |
| `Modifier.appear()` | entrada de contenido | `delayMillis = Motion.Stagger * index` |

**Toda pantalla con datos necesita los tres estados.** La carga no es una pantalla en blanco: es el
indicador con el texto de lo que espera. El vacío dice qué falta y ofrece la acción que lo arregla. El
error dice qué pasó en lenguaje de persona y ofrece reintentar.

## Accesibilidad que no se negocia

- Objetivo táctil ≥ 48 dp.
- Texto en `sp`, nunca en `dp`: el usuario puede escalarlo.
- Ningún estado se comunica solo por color (el error lleva texto, no solo borde rojo).
- Iconos con `contentDescription`; si es decorativo, `null` explícito.
- Contraste mínimo 4,5:1 en texto normal. La paleta ya lo cumple: teja sobre papel 5,4:1, tinta sobre
  papel 17:1. Si introduces un color nuevo, compruébalo antes de usarlo.

## Trampas de compilación (ya pagadas)

- **`Button`/`OutlinedButton`/`TextButton` esperan `@Composable RowScope.() -> Unit`**, no
  `@Composable () -> Unit`. Si el contenido se declara en una variable, hay que tiparlo con `RowScope`.
- **`1.dp`, no `1.dp()`.** `dp()` no existe; el error sale como «unresolved reference» en el borde.
- **No dupliques `StarterTheme`.** La plantilla traía su propio `StarterTheme.kt`; el kit ya define
  `StarterTheme` como alias de `AppTheme`. Dos declaraciones con el mismo nombre = error de redefinición.

## Verificar, no suponer

```bash
export JAVA_HOME=~/.jdks/jdk-17.0.21+9
./gradlew :core:ui:compileDebugKotlin      # el kit compila solo
./gradlew :app:assembleDebug               # y dentro de una app real
```

Para verlo sin emulador, captura con Paparazzi (JVM, sin dispositivo). Añadir al módulo `:core:ui`:

```kotlin
plugins { id("app.cash.paparazzi") version "1.3.5" }
// testImplementation("junit:junit:4.13.2")
```

```kotlin
class KitShotTest {
    @get:Rule val paparazzi = Paparazzi(
        deviceConfig = DeviceConfig.PIXEL_5.copy(softButtons = false),
        theme = "android:Theme.Material.Light.NoActionBar",
    )
    @Test fun kit() = paparazzi.snapshot { KitShowcase(dark = false) }
}
```

`./gradlew :core:ui:recordPaparazziDebug` deja el PNG en `core/ui/src/test/snapshots/images/`.
Ojo: añade ~100 MB de layoutlib al módulo; no se deja en la plantilla, se añade solo cuando se
quiere la captura.

Dos detalles que cuestan una pasada entera:

- **La composable que se fotografía no puede ser `private`.** El test vive en otro paquete y no la ve;
  por eso el archivo de preview expone `KitShowcase` y los `@Preview` solo lo llaman.
- **La captura mide un dispositivo, no la página.** Lo que quede por debajo del alto del Pixel no sale
  en el PNG: lo importante va arriba, o se sube el alto en `DeviceConfig`.

## Lo que falta, y cómo se hace cuando se quiera

Las fuentes reales (Instrument Serif, Inter, JetBrains Mono) no están incrustadas: el kit usa
`FontFamily.Serif/SansSerif/Monospace`. Para ponerlas, descargar los `.ttf` (licencia OFL) a
`core/ui/src/main/res/font/` y cambiar en `Type.kt`: `FontFamily(Font(R.font.instrument_serif))`.
Es un cambio de tres líneas y no toca ninguna pantalla, porque las pantallas solo conocen la escala.

## Checklist de una pantalla antes de darla por hecha

- [ ] ¿Tiene los tres estados (carga, vacío, error)?
- [ ] ¿Una sola acción primaria?
- [ ] ¿Todo el espacio sale de `LocalSpacing` y todo el color de `MaterialTheme`?
- [ ] ¿El titular dice algo o es decorativo? Si es decorativo, fuera.
- [ ] ¿Se lee con la fuente del sistema al 200 % de escala?
- [ ] ¿Alguna animación dura más de 520 ms o se repite en bucle?
