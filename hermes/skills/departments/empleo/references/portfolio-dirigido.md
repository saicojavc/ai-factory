# Portfolio dirigido a una vacante (una hoja)

Cuándo: hay una oferta concreta que merece la pena ganar y el CV genérico no basta. No es un CV —el CV
pasa filtros de máquina— ni una carta: es **una hoja que contesta en cuarenta segundos «¿este sabe lo
que pedimos?»**, y se lee en diagonal con la oferta al lado.

**Van juntos y son dos ficheros distintos**: esta hoja diseñada se manda **a la persona** (el CTO, el jefe
de desarrollo) y el CV plano de una columna se sube **al portal**. Mandar la hoja al ATS no funciona —dos
columnas, etiquetas de color y serif se parsean mal— y mandar el CV plano a la persona desaprovecha la
única pieza donde se puede argumentar. Se entregan los dos en el mismo mensaje, con la frase de qué va
dónde.

## Anatomía, en orden y con pesos

1. **Cabecera**: ciudad, rol, nombre, teléfono, portfolio y la línea de autorización de trabajo. Sin
   foto, sin barra de habilidades, sin valoraciones.
2. **Frase de apertura (2-3 líneas, serif grande)**: dónde está la profundidad, qué más hay, y —si la
   oferta lo pide— lo que él ya hace de esa lista. Es lo único que se lee entero si hay prisa.
3. **01 · Dónde está la profundidad — ~40 % de la hoja.** El stack fuerte, con las pruebas **desarmadas en
   piezas verificables**: cuántos módulos, cuántos ficheros tiene el módulo de dominio, qué decisión de
   arquitectura se tomó y por qué. Un CTO de móvil lee eso y sabe en diez segundos si es de verdad.
   Los adjetivos («apasionado», «sólidos conocimientos») no ocupan espacio aquí.
4. **02 · El resto del stack, con etiqueta de nivel.** Cada tecnología con su etiqueta —`working
   knowledge`, `shipped`— y una prueba al lado: qué se construyó con ella y de qué tamaño. Y la frase que
   impide la repregunta incómoda: «no tengo años de X en producción, y no lo voy a decir».
5. **03 · Lo que la oferta pide y no es su stack principal.** Se copia el lenguaje de la oferta en el
   subtítulo y se responde en 4 viñetas con hechos propios. En una vacante que pide «AI y automatización
   para reducir tareas manuales», ahí van los agentes, el RAG y los pipelines que corren solos.
6. **04 · Cómo trabaja — opcional, y lo primero que él manda quitar.** Arquitectura por capas, tests como
   parte del cambio, revisión de código. Describe en vez de demostrar, así que en cuanto hay que limpiar
   o él pide quitar peso («quita el 05 también»), este bloque desaparece y la hoja se queda en
   experiencia, educación e idiomas. Cuando se queda, va en una línea dentro de la experiencia, nunca
   como bloque numerado con su propio título.
7. **Pie**: «Prepared for the `<puesto>` role · `<empresa>`, `<ciudad>`». Cuesta una línea y demuestra que
   la hoja no es una plantilla reciclada.

## Reglas que no se saltan

- **El titular no nombra un stack que la vacante no pide.** Escribirse «Android developer» en una oferta
  de C#, React y Flutter es la vía rápida al descarte: el reclutador tiene el texto delante.
- **Lo que no sabe lo dice él primero**, en una línea y sin dramatizar. Se lee como honestidad; que lo
  descubran ellos, como ocultación.
- **Nada de prueba social inventada**: ni descargas, ni cifras de usuarios, ni testimonios. Si la app
  tiene pocos usuarios, no se menciona el número.
- **Etiquetas honestas antes que promesas**: «working knowledge» con prueba vale más que «proficient»
  sin ella, y en la entrevista no hay que recular.
- **La experiencia de trabajo va dentro, con fechas.** Una hoja sin historial laboral es un folleto:
  quien la lee no sabe dónde ha trabajado, cuándo ni haciendo qué, y lo pide explícitamente («no pone mi
  experiencia de trabajo en ningún lado»). Página 1: profundidad, resto del stack y lo que pide la oferta.
  Página 2: **experiencia con fechas y viñetas por proyecto**, educación, idiomas y autorización de
  trabajo. **Nada más.** («Cómo trabaja» solo si él lo pide: es el primer bloque que manda quitar.) Jorge ha mandado quitar dos veces la sección inventada del final
  («qué miraría el primer mes», «lo que aprendería») con un «no pongas nada raro»: si no hay contenido
  real que poner, la página no se rellena. Se reparte con aire —cuerpo un poco mayor, más margen entre
  secciones— hasta que la última línea llega cerca del pie, y se comprueba en la imagen.
- **El hueco no lleva sección propia.** Nada de «The one thing I would learn» con C# y .NET en su propio
  bloque: una sección titulada así señala el agujero y ocupa el sitio donde el lector busca lo que sí hay.
  La admisión vive en **el correo al que decide**, en una línea («C# and .NET are the part of your stack I
  haven't touched»), y en la hoja no aparece. Quitarla no es mentir: es no poner el hueco en portada.
- **El nivel se escribe como capacidad, no como proceso.** «Dart and Flutter SDK installed and configured
  in my environment; I have built an app end to end and compiled it to an APK» se lee como haber hecho un
  tutorial —Jorge lo rechaza así— y pone a la defensiva antes de que pregunten. Se escribe qué se hace
  dentro de un código Flutter: «Dart, widget composition, state handling and Android builds. Enough to
  pick up a feature in a Flutter codebase and carry it to release». Y debajo una línea de etiquetas
  (`Dart · widgets · state · Android build`) para que esa columna no quede más corta que la de al lado.
  La misma regla vale para cualquier tecnología secundaria: cero «instalé, probé, compilé».
- **Una o dos páginas; nunca se recorta la experiencia para que quepa en una.** Si todo cabe en una, una.
  Si sobra hueco en una página, se sube el cuerpo 0,15 pt y el interlineado; nunca se rellena con relleno.
  Si falta, se recorta prosa, no el tamaño de la letra por debajo de 9 pt.

## Render y comprobación

```bash
# el binario está en chromium-<build>/chrome-linux64/chrome (no chrome-linux/chrome): localizarlo
CH=$(find ~/.cache/ms-playwright -type f -name chrome | head -1)
$CH --headless --disable-gpu --no-sandbox --hide-scrollbars \
  --run-all-compositor-stages-before-draw --virtual-time-budget=5000 \
  --no-pdf-header-footer --print-to-pdf=hoja.pdf file://$PWD/hoja.html

pdfinfo hoja.pdf | grep -E "Pages|Page size"   # 1 o 2, según lo que se haya decidido
pdftotext hoja.pdf - | head -5                 # texto real: si sale vacío, es una imagen
pdftoppm -png -r 120 -singlefile hoja.pdf preview   # y mirarla antes de entregar
```

- Sin `--virtual-time-budget` las fuentes web no llegan a cargar y la hoja sale con la sans por defecto.
- **Borra las capturas viejas antes de generarlas, y usa un nombre nuevo en cada pasada.** `pdftoppm` no
  limpia y la herramienta de visión puede devolver la imagen anterior si se repite la ruta: mirar el
  nombre viejo enseña el render de hace dos versiones y se da por bueno lo que no se ha tocado. `rm -f
  *.png` antes de cada pasada y prefijo con número o marca de tiempo (`vista2.png`, no `preview.png`).
- **Si un cambio de tamaño o de márgenes no aparece en el PDF, el culpable es el CSS, no el navegador.**
  Una regla con la clase de la página (`.page.dense .item p{font-size:8.95pt}`) sobrevive a los ajustes
  posteriores y deja el fichero idéntico byte a byte: parece caché del render y se pierde media hora
  regenerando. `grep -n "page\.dense" hoja.html` y borrar la regla que pisa los `p` antes de tocar nada
  más.
- **Un `***` en la salida de `grep` o `pdftotext` no siempre está en el fichero.** La salida por consola
  puede enmascarar un fragmento (un `</b>`, una dirección) y hacer creer que el PDF salió roto. Antes de
  «arreglarlo», mirar los bytes reales con `od -c` sobre la línea del HTML: si ahí está bien, no hay nada
  que corregir.
- **Si cambias el cuerpo de letra, mira las dos páginas.** Cada `.page` tiene altura fija y
  `overflow:hidden`: lo que no cabe no empuja a la página siguiente, se sale por encima del pie y se
  solapa con la firma. Para una página con más contenido, una clase propia (`.page.dense`) con su tamaño e
  interlineado, no bajar la global.
- **La cabecera no se parte.** La línea de autorización de trabajo, alineada a la derecha, se rompe en dos
  renglones y descuadra el bloque del nombre: etiqueta corta («Authorized to work in the US») y
  `white-space:nowrap`.
- **Para dos páginas**, cada una en su `<div class="page">` con `height:11in`, el padding dentro del div y
  `page-break-after:always` salvo en la última: así el pie de cada página queda pegado abajo con
  `position:absolute; bottom:` y el salto no parte un párrafo por la mitad.
- La imagen se revisa **buscando hueco raro al final, texto cortado y desequilibrio**, no solo que exista.
- Se guarda en `~/Documents/<empresa>/` con un nombre que diga para quién es, y el HTML junto al PDF para
  poder retocar una frase sin rehacerlo.

## Qué se entrega en el chat

El PDF, y tres o cuatro líneas con las decisiones tomadas: qué se puso arriba y por qué, qué se dejó
fuera, y qué se admitió como pendiente. Jorge corrige mejor sobre una hoja con criterio explicado que
sobre una hoja sin explicación.
