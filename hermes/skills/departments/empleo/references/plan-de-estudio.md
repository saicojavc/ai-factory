# Estudiar en paralelo sin dispersarse

Cuando hay varios documentos de estudio abiertos (entrevistas, un stack nuevo, otro stack, tests) y
una búsqueda de empleo en marcha, el error no es estudiar poco: es tratarlos como **planes
paralelos**. Cuatro calendarios y un par de manos producen cuatro cosas a medias.

## La jerarquía

| Frente | Papel | Tiempo |
|---|---|---|
| Un plan con secuencia (p. ej. backend .NET, 12 semanas) | **Columna vertebral**: el único con orden estricto | 8 h/semana |
| Tests | **Dentro** de la columna: cada semana añade sus pruebas a lo construido | 2 h/semana |
| Entrevistas | Práctica corta y continua + sprint cuando hay una real | 1-2 h/semana |
| Cualquier otro stack (Flutter, React Native, otro lenguaje) | **En espera**, 0 h, hasta que un disparador lo abra | 0 h |

Las horas no se reparten: se apilan. Un frente activo además de la columna, y como máximo uno de
apoyo. Si se está estudiando tres cosas la misma semana, se perdió la columna.

## Disparadores cerrados

Cambiar de plan solo está justificado por una lista corta: te contestan una oferta, una empresa
concreta propone hablar, aparece una vacante del stack nuevo, o una entrevista real falló en algo
puntual. Si no es uno de esos casos, se sigue donde se estaba.

## Reglas que evitan el desbordamiento

- **Si una semana se cae, se recorta el alcance; no se acumula.** El orden importa, el ritmo no.
- **Revisión de 20 minutos los viernes**: qué se hizo, qué quedó, qué se corta la semana siguiente.
  Sin ese repaso, en un mes se va tres semanas por detrás.
- **Una hora al mes** para rehacer el plan: semanas hechas de verdad, frente abandonado, candidaturas
  enviadas y respuestas. Si la respuesta a «¿he aplicado este mes?» es «no», el problema no es el
  temario: es el pipeline.
- **Mapa de solapes**: arquitectura, concurrencia, permisos y testing aparecen en varios documentos.
  Se estudian **una vez**, en la columna, y en los demás solo se lee el índice para anotar la
diferencia. Releer lo mismo en tres sitios es la forma más cómoda de no avanzar.
- **Los documentos que no son de secuencia no se leen de principio a fin**: se usan como referencia
  (consulta puntual) y como drills (20 minutos, en voz alta y en inglés).

## Lo que se cae primero cuando aprieta el tiempo

En orden: el stack en espera, lo más vistoso y menos preguntado, las lecturas secundarias de un día, y
los drills (se bajan a uno cada quince días). Lo que **no** se cae: la columna hasta el punto en que
hay algo desplegable y enseñable.

## Un plan sin material no es un plan

Un documento que dice «semana 4: ASP.NET Core Web API» y debajo «mira Microsoft Learn» no sirve: manda
a Jorge a índices de cuarenta páginas y la semana se va en navegar. El plan se entrega con el
**contenido dentro** y la fuente apuntada con precisión. Cada unidad lleva cinco partes, en este
orden:

1. **Lo que hay que entender** — el contenido explicado, 20-30 minutos. El modelo mental y el punto
donde se suele pinchar, no un resumen de la documentación. Cuando viene de otro lenguaje, la analogía
con lo que ya domina (Kotlin) es lo que hace corto el documento: `Task` ≈ `Deferred`, `record` ≈
`data class`, `Singleton/Scoped/Transient` ≈ `@Singleton`/`@ActivityScoped`.
2. **Dónde estudiarlo** — dos a cinco fuentes en orden, cada una con **qué sección** y **cuánto
cuesta**. «A tour of C#, 2 h, entero» o «Use The Index, Luke, solo *The Where Clause* y *Sorting*».
Si una fuente es para quien empieza de cero, decirlo y marcarla como opcional para no gastar una
semana en lo que ya sabe.
3. **Ejercicio** — lo que se teclea, la mayor parte del tiempo.
4. **Sabes esto cuando** — preguntas que se contestan en voz alta. Si no salen, está leído, no
aprendido.
5. **La trampa** — el error que comete todo el mundo en ese tema, al final, cuando ya ha fallado.

Regla de oro que se le dice al lector: el contenido es el mapa, no el viaje. Si algo no se entiende
con el documento, se busca **solo ese concepto** en la fuente, no el tema entero.

### Verificar las fuentes antes de escribirlas

Las URLs se comprueban con una petición real, una por una, antes de entrar en el documento. Un slug
adivinado de `learn.microsoft.com` devuelve 404 con toda naturalidad y se queda dentro del PDF.

- Mirar el **`<title>`** de la respuesta, no solo el código: un 200 puede ser una redirección a otra
cosa o una página de «no encontrado» con 200.
- Buscar la buena por el **título** de la página, no por la ruta que uno recuerda.
- Un 403 en un `curl` no invalida el enlace (Cloudflare en documentación de terceros, portales de
Oracle): significa que hay que citarlo sin comprobación automática, no que esté roto.
- Los enlaces de pago (libros) se citan por título, autor y editorial, sin URL si el sitio no la
mantiene estable.

El PDF resultante conserva los enlaces como anotaciones clicables (`/URI`); conviene contarlas al
terminar para saber que no se quedaron como texto plano.

### Entrega

El documento se entrega como `.md` (para editar) y **PDF maquetado** con pie de página numerado —la
receta está en la skill `pdf`, con `scripts/md2pdf.py` ya escrito—. Antes de darlo por bueno:
`pdfinfo` para las páginas, un vistazo a una página con bloque de código (que no se corte por la
derecha) y el recuento de `/URI`. Un documento de estudio sin índice ni paginación se lee mal y se
abandona antes de la mitad.

## La regla final

Estudiar es lo que se hace **entre candidatura y candidatura**, no en lugar de ellas. Un plan de doce
semanas que deja doce semanas sin enviar nada es un fracaso disfrazado de disciplina.
