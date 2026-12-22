# CV: ATS de verdad

Un CV no se diseña: se fabrica para que una máquina lo lea y una persona lo escanee en veinte
segundos. Todo lo que hay aquí se comprueba con comandos, no a ojo.

## Qué mira un ATS

| Capa | Correcto | Cómo se comprueba |
|---|---|---|
| Texto | Capa de texto real, sin imágenes | `pdftotext cv.pdf -` devuelve todo |
| Estructura | Una columna, sin tablas ni cajas de texto | `pdftotext -layout` sale lineal |
| Fuentes | Estándar y embebidas (Arial, Calibri, Liberation, DejaVu) | `pdffonts` → `emb yes` en todas |
| Imágenes | Ninguna | `pdfimages -list` vacío |
| Secciones | `PROFESSIONAL SUMMARY`, `TECHNICAL SKILLS`, `PROFESSIONAL EXPERIENCE`, `EDUCATION`, `CERTIFICATIONS` | literal en el texto |
| Fechas | Un solo formato (`January 2025 – Present`) | — |
| Fichero | `Nombre-Apellido-Puesto.pdf` | — |

Un PDF de LibreOffice/Word con párrafos reales ya cumple casi todo; el problema casi nunca es el
formato, es **lo que el texto dice**.

## Auditoría en cinco comandos

```bash
pdfinfo cv.pdf | grep -E "Pages|Page size|Tagged"
pdffonts cv.pdf
pdfimages -list cv.pdf | head
pdftotext -layout cv.pdf - | head -40     # lo que ve una persona
pdftotext cv.pdf - | head -25             # lo que lee el ATS (orden real)
```

Si `pdftotext` sin `-layout` sale desordenado, el ATS también lo recibirá desordenado.

## Los fallos que no se ven en el PDF

1. **Enlaces sin URL visible.** «Portfolio · GitHub · LinkedIn» como hipervínculos: el ATS no guarda
   la URL y quien imprime el CV no la ve. Escribirlas como texto.
2. **Secciones que prometen algo que no contienen.** Una sección «Testing» que lista `StateFlow`,
   `AlarmManager` y `SystemClock` no tiene ni un test: un ATS que busca `JUnit` no encuentra nada y un
   entrevistador técnico lo nota. Cada sección lleva términos de su categoría.
3. **Falta la autorización de trabajo** en EE. UU.: `Authorized to work in the United States — no
   sponsorship required`. Es el primer filtro y el primer alivio del reclutador.
4. **Palabras que el buscador usa y no están**: *Android Engineer* y *Android Developer* (las dos,
   porque cubren búsquedas distintas), Kotlin, Jetpack Compose, Coroutines, MVVM, MVI, Clean
   Architecture, Hilt, Room, Retrofit, JUnit, Espresso, Play Console, REST, Git.
5. **Dos páginas con tres años de experiencia**, y la segunda con cinco líneas. Una página; si sobra
   poco, recortar antes de reducir cuerpo por debajo de 9,4 pt.
6. **Afirmaciones absolutas** («100 % accuracy») y cifras que el dueño no quiere destacar.
7. **Educación sin fecha**: un ATS que pide año se queda sin él. Si falta el dato, pedírselo al dueño,
   no inventarlo.
8. **Verbos de dirección que no se sostienen.** «Dirigí la migración» cuando solo participó en ella, o
   «modernicé la arquitectura» como coletilla de un cambio que no lideró. Es lo primero que se pregunta
   en la llamada y, al caerse, arrastra todo lo demás del CV: se escribe «participé» y se quita la
   coletilla que implica mando. Cada *led / dirigí / owned* se confirma con Jorge antes de publicarlo.

## La regla dura: no listar lo que no está en el código

Antes de poner una herramienta en el CV, buscarla en los repos. Si no aparece, no va: en la
entrevista se pregunta y ahí se cae todo.

```bash
for repo in ~/StudioProjects/*/; do
  for k in mockk turbine "github actions" workmanager; do
    printf "%-14s %-40s %s\n" "$k" "$repo" "$(grep -ril "$k" "$repo" --include='*.kt' --include='*.kts' --include='*.yml' 2>/dev/null | grep -vc build/)"
  done
done
```

Lo que sí aparece en todos los proyectos de Jorge: JUnit, Compose UI Test, Espresso, Navigation
Compose, Hilt, Room, Retrofit. Lo que no: MockK, Turbine, WorkManager, CI.

## Consistencia entre lo que circula

El CV, el portfolio, LinkedIn y el README de GitHub cuentan la misma historia. Lo que se decide quitar
del sitio —una plataforma de freelanceo, una cifra de descargas, el nombre de una empresa— se quita
también del PDF que se manda por correo, o la primera llamada empieza con una contradicción.

## Cómo recortar hasta una página

El orden importa: cada paso cuesta menos legibilidad que el siguiente.

1. **Fuera las secciones que repiten la experiencia.** Un «Selected Projects» con los mismos tres
   proyectos que ya están en el trabajo se va entero, y con él sus URLs, que ya están en la cabecera.
2. **Fundir viñetas**: dos bullets del mismo proyecto en uno de dos líneas, empezando por el verbo.
3. **Comprimir educación y certificados a una línea cada uno.** Diez cursos en tres viñetas es media
   página de ruido para un ATS y para quien escanea.
4. **Ajustar la caja, no el cuerpo**: márgenes a 12/15/11/15 mm, separación de sección a 2,9 mm,
   viñetas a 0,55 mm. Eso rescata cinco o seis líneas sin tocar el tamaño del texto.
5. **El cuerpo al final**, y nunca por debajo de 9,4 pt.

Después de cada paso se regenera el PDF y se mira `pdfinfo | grep Pages`. No se estima de memoria: una
versión «que ya cabe» que sigue en dos páginas con cinco líneas en la segunda es el fallo más repetido.

Una URL partida a mitad de línea (`…/projects/mi-` + `mercado`) no se puede copiar y parece un error.
Si no cabe detrás del texto, la URL va sola en su propia línea.

## La versión en español

Existe, y es el mismo documento traducido, no reescrito: mismos bullets, mismas fechas, mismos datos.
Los términos que no se traducen (Kotlin, Compose, Hilt, Room, Play Console, Clean Architecture) se
quedan en inglés; traducirlos es lo que hace que un CV parezca amateur.

- **Para quién**: un interlocutor hispanohablante lo lee; se manda junto al inglés para que pueda
  reenviarlo a un cliente americano o a un contrato federal. Los dos adjuntos, una sola línea de texto.
- **El español ocupa más**: cuesta una línea más por bloque y se va a dos páginas con el CSS del inglés.
  Se ajusta la caja del español (cuerpo 9,3 pt, interlineado 1,26, márgenes 11/15/10/15 mm), nunca se
  recorta contenido de uno solo de los dos.
- **Nombre de fichero sin acentos**: `Nombre-Apellido-Desarrollador-Android.pdf`, junto al inglés
  `Nombre-Apellido-Android-Engineer.pdf`.
- **Los dos se verifican igual**: `pdfinfo` = 1 página y `pdftotext` con la frase corregida dentro. Un
  cambio en un idioma obliga a regenerar el otro.

## Producir el PDF

HTML + CSS de impresión → `Page.printToPDF` por CDP. La receta está en la skill `pdf`, referencia
`html-to-pdf-chrome`. Reglas de maquetación:

- Cuerpo 9,4-9,7 pt, interlineado 1,29-1,33, márgenes 12-15 mm.
- Títulos de sección en mayúsculas, 9,4-9,6 pt, con filete de 0,6 pt debajo.
- Todo en negro; sin color, sin iconos, sin barra lateral, sin foto.
- El rol y las fechas en la misma línea que el puesto para no romper el orden de lectura.
- Guardar el `.html` junto al `.pdf` para poder editar y regenerar.

Verificación final: `pdfinfo` = 1 página, `pdffonts` embebidas, `pdftotext` legible, y una captura a
72 dpi para el ojo. Las dos cosas, no una.
