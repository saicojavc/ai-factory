# Aparición de contenido al hacer scroll

La receta completa —parámetros, CSS, hook y las trampas que lo dejan muerto— está en la skill de
clase **`web-editorial-redesign`**, en `references/motion-scroll-reveal.md`, con el hook listo para
copiar en `templates/useScrollReveal.js`.

Puntos que no se negocian al aplicarla: el hook depende del estado de carga (si no, observa 0
elementos), el selector se ancla a `main` y no a `section`, hace falta un `MutationObserver` para
las rutas de detalle, y la clase que oculta solo se pone desde el JS.
