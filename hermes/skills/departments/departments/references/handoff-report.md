# Informe del sistema para revisión externa

Sirve cuando Jorge pide «un informe con todo lo que hemos desarrollado, para dárselo a alguien y que
lo revise». El lector no conoce el proyecto, no ha visto la conversación y su trabajo es encontrar
los fallos: el documento se escribe para que los pueda encontrar.

## Estructura que funciona

1. **Qué quiero de ti, revisor.** Tres avisos: todo es verificable en la máquina, el documento está
   escrito por el propio agente (por tanto sesgado) y no es un producto. Sin esto, el revisor
   devuelve elogios.
2. **Contexto** en un párrafo: quién lo usa, para qué, en qué máquina y con qué modelo.
3. **Arquitectura** con un diagrama de bloques en ASCII y, debajo, el flujo de un turno paso a paso.
4. **Inventario con cifras**: skills, scripts, cron, proyectos, tamaños. Un revisor no audita sin
   saber qué hay.
5. **El patrón que más cambió el sistema**, con tabla antes/después medida.
6. **Decisiones de diseño con las alternativas descartadas**: es lo que separa un informe de una
   lista de features.
7. **Errores cometidos**, numerados, con la lección de cada uno. Es la sección que hace creíble el
   resto.
8. **Limitaciones conocidas** y **métricas con el comando que las produce**.
9. **Preguntas para el revisor** (8-10), incluida «¿qué sobra?» y «¿qué te hace desconfiar del
   sistema entero?».
10. **Anexos**: rutas y configuración relevante, sin claves.

## Reglas

- **Verifica cada cifra antes de publicarla, contra el artefacto, no contra la memoria.** Las que más
  se desfasan son el número de tests y el de registros de datos: se cuentan en el momento
  (`unittest discover`, contar filas del CSV) y se corrigen en el documento antes de enviarlo.
- **Números o nada.** Cada afirmación de rendimiento lleva el comando o la tabla de donde sale.
- **Sin credenciales, sin tokens, sin claves**; las rutas internas se avisan al dueño antes de
  enviar y se ofrecen en versión redactada si el revisor es de fuera.
- **Las limitaciones van en el documento, no en un apartado aparte.** Un informe que solo enumera
  aciertos no se puede revisar: el revisor gastará su tiempo descubriendo lo que ya sabías.
- **Escribe en español y en tercera persona sobre el sistema**; el dueño es «Jorge» o «el operador»,
  el agente es «el agente».
