# Guías de preparación de entrevista: qué exigirles

Sirve para escribir una guía desde cero o para revisar una que llega hecha (PDF, documento del usuario,
material de un curso). Una guía no se mide por páginas sino por si se puede **practicar** con ella.

## Auditoría de coherencia (primero, siempre)

Cada proyecto, cifra y empresa que aparezca en la guía tiene que existir también en el portfolio, el CV
en PDF y Play Store. Se comprueba cruzando nombre por nombre, no de memoria.

- Un dato que solo vive en la guía (una app que no está en el portfolio, un número de módulos distinto)
  obliga a contradecirse en la entrevista y a explicarlo en caliente.
- Si el proyecto es real y solo falta en el portfolio, **el error está en el portfolio**: una app de 11
  módulos es media hora de conversación que se está regalando.
- El vocabulario tiene que ser uno: el mismo nombre para el mismo motor o la misma app en los tres
  sitios (web, CV, boca).
- Las notas de empresa con datos de terceros («quieren contratar a 3.000 personas», «el proceso es
  ligero») se marcan como estimación; si te lo preguntan y no lo sostienes, resta.

## Cobertura mínima para un Android mid/senior

1. Kotlin: nulabilidad, sealed, data class, genéricos y varianza, `inline`/`reified`, delegación, DSL,
   `Sequence` frente a colecciones.
2. Corrutinas y Flow: `suspend` real, `launch`/`async`, dispatchers, concurrencia estructurada,
   `supervisorScope`, `StateFlow`/`SharedFlow`, operadores, manejo de excepciones.
3. Compose: declarativo frente a vistas, recomposición, `remember`/`rememberSaveable`/`derivedStateOf`,
   state hoisting, side effects, estabilidad y *skippability*, fases (composición, medida, dibujo), orden
   de `Modifier`, `LazyColumn` con `key`, Paging, animaciones.
4. Arquitectura: Clean, MVVM/MVI, UDF, repositorio, casos de uso, modularización y su coste, navegación
   entre módulos sin dependencias cruzadas.
5. Inyección: Hilt, componentes y scopes, `@Provides` frente a `@Binds`, cualificadores, errores típicos.
6. Persistencia: Room (entidad, DAO, migraciones seguras, relaciones, Flow), DataStore.
7. Pruebas: JUnit, MockK, `coroutines-test`, Turbine, test de Compose, pirámide y qué no se prueba.
8. Release: firma, AAB, R8 y qué rompe, despliegue por fases, Vitals, fallos y ANR, versionado.
9. Plataforma: muerte de proceso y `SavedStateHandle`, WorkManager, notificaciones, deep links,
   permisos, edge-to-edge y `targetSdk`, Paging.
10. Rendimiento: fugas de memoria, ANR, arranque, herramientas (Profiler, Layout Inspector, Perfetto).
11. Seguridad: Keystore, cifrado en reposo, certificate pinning, almacenamiento de tokens.
12. Diseño para móvil: offline-first, sincronización y conflictos, paginación, push, qué pasa sin red.
13. Proceso americano: autorización, live coding en voz alta, negociación, background check, «no tengo
    experiencia en EE. UU.».
14. Behavioral: 5-6 historias propias en formato situación-acción-resultado, reutilizables en varias
    preguntas.

Si falta un bloque entero, la guía no cubre lo que promete aunque tenga 70 preguntas.

## Lo que la hace usable

- **Ejercicios, no solo respuestas**: 5 live coding con enunciado y solución, cronometrados.
- **Preguntas numeradas** e índice navegable: poder saltar a «parte 6, pregunta 3».
- **Respuestas en primera persona de Jorge**, no genéricas de manual; y una nota de «di esto con tus
  palabras» donde haya guion.
- **Drill**: 90 segundos por respuesta, en voz alta o grabándose; tres pasadas espaciadas en dos semanas
  con casillas de progreso.
- **Preguntas para el entrevistador** al final de cada bloque: sin ellas, la entrevista se lee como
  interrogatorio.

## Cuartilla antes de una llamada concreta

Cuando ya hay día y hora con una persona —no un proceso con ATS— la guía larga estorba: se prepara **una
página** con las frases que se van a decir, no con teoría. Se entrega en PDF de una página, se lee el día
antes y otra vez diez minutos antes, y tiene que caber entera: si ocupa dos, se recorta el texto, no el
tamaño de la letra.

Seis bloques, en este orden:

1. **La pregunta incómoda, con su frase literal.** «¿Por qué freelance?» se contesta con un dato y un
   hecho: «no podía trabajar legalmente hasta que salió el permiso; en ese tiempo publiqué una app y
   construí X». La fórmula es **«no podía trabajar legalmente»**, nunca «no encontré trabajo»: lo primero
   es un hecho, lo segundo es una excusa.
2. **La historia técnica de dos minutos**, siempre la misma y en cinco pasos: qué es, la decisión de
   arquitectura, lo difícil, el gancho, el cierre. El gancho que puntúa es el que demuestra criterio sobre
   el propio código —haber auditado sus reglas de seguridad y haber cerrado un agujero encontrado por él—,
   no el que enumera módulos. Cierre: «lo que me interesa no es que funcione, es que aguante».
3. **Lo que no sabe, con fecha.** «Lo he tocado, no lo he publicado en producción; con dos semanas de
   trabajo serio entro». Nunca un «sí» a lo que no se entrega la semana siguiente, y si insisten, pedir una
   prueba pequeña.
4. **El dinero**, con la jugada previa de preguntar el rango (tabla en `proceso-eeuu.md`).
5. **Las cuatro que caen seguro**: empezar ya, referencias, inglés, por qué ellos. Respuestas de una línea.
6. **Cierre con paso concreto**, nunca «quedo pendiente»: «¿le mando el portfolio y me dice si paso por la
   oficina esta semana?».

Y tres cosas que no se hacen: hablar mal del país o del empleador anterior, decir que necesita el trabajo
aunque sea verdad, y prometer velocidad que no ha medido.

## Defectos de producción que restan

Entidades HTML sin convertir (`&mdash;`), PDF sin marcadores, páginas que cortan una respuesta a la
mitad, y etiquetar como «senior» material que se va a usar en mid-level. Son cinco minutos de arreglo y
se notan antes que el contenido.
