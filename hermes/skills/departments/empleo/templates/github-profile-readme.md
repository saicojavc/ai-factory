<!--
Plantilla de README de perfil de GitHub para búsqueda de empleo.
Copiar, sustituir [corchetes] y borrar este comentario.

Reglas que no se negocian:
- **El diseño va en un banner SVG como archivo del repo**, no en texto: GitHub borra el SVG en línea y
  no admite CSS, así que sin imagen el README se ve como un documento sin maquetar (y eso es lo que
  Jorge llama «muy feo, no tiene nada de diseño»). Se generan con `scripts/github-banner.py`, se suben a
  `assets/` y se referencian con `<picture>` para que cambien con el tema claro/oscuro.
- Sin badges, sin SVG de máquina de escribir, sin tarjetas de estadísticas, sin racha, sin pie animado.
  Un gráfico de actividad con huecos dice «no programa» más alto que cualquier badge. Nada que dependa
  de un servicio de terceros: si el dominio cae, la portada aparece con huecos rotos.
- La estética tiene que ser la del portfolio: si la web es papel y tinta, el perfil no puede ser cian.
- Cada enlace apunta a algo que existe. Nunca un botón «View repo» que lleve al perfil.
- Un repo privado no se enlaza: se cuenta en el portfolio o se enseña en la entrevista.
- Primera línea: rol, ciudad y autorización de trabajo sin patrocinio.
- **Verificar el render antes de entregar**: `POST https://api.github.com/markdown` con
  `{"text": "<contenido>", "mode": "gfm"}` devuelve el HTML que produce GitHub. Se abre ese HTML en
  el navegador y se mira: así se detectan tablas y bloques centrados que en el editor se ven bien y en
  el perfil no.
-->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <img src="./assets/banner-light.svg" alt="[Nombre completo] — Android engineer, [ciudad]" width="100%">
</picture>

**Android engineer · [ciudad]** — Kotlin, Jetpack Compose, Clean Architecture.
[N] years shipping native Android. Authorized to work in the US, no sponsorship needed.

[Portfolio](https://SITIO) · [CV](https://SITIO/cv) · [LinkedIn](https://linkedin.com/in/...)
[correo](mailto:...)

</div>

---

Una o dos frases sobre cómo construye: una sola fuente de estado, capa de dominio probable sin
emulador, y una respuesta clara a qué pasa sin red. Nada de «apasionado por la tecnología».

---

## Building

**[[Proyecto público](https://github.com/USUARIO/REPO)]** — qué problema resuelve en una frase, y
luego los detalles que se pueden defender: fuente de datos pública, entrada por cámara, modelo de
datos compartido. Estado real: «in internal testing», «in development».
`Stack` · `Stack`

## Shipped

**[[App en producción](https://play.google.com/store/apps/details?id=...)]** — lo que hace, con la
parte técnica que da conversación (motor en dominio con pruebas, servicios en primer plano, export).
`Stack` — [live on Google Play](...) · [case study](https://SITIO/projects/slug)

**[[Trabajo de cliente](https://SITIO/projects/slug)]** — arquitectura y decisión que la sostiene.
Sin repo público: se dice, no se disimula.

## How I work

- La regla que decide lo que ve el usuario vive en el dominio, no en el ViewModel.
- Un módulo de funcionalidad es una caja cerrada; si dos necesitan hablarse, falta un contrato.
- Una pantalla no está terminada hasta saber qué hace sin red, a 60 fps, en un móvil de gama media.

## Stack

`Kotlin` · `Coroutines / Flow` · `Jetpack Compose` · `Hilt` · `Room` · `Retrofit` · `Firebase` ·
`Gradle KTS` · `CI`
