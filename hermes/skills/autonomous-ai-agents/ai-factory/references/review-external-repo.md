# Auditar un repo existente con el factory

Para "que el factory revise" código que **no** se construyó con el factory (un repo del usuario,
una rama concreta, un MVP heredado). `factory run` no sirve: siempre ejecuta el departamento de
implementación primero, así que modificaría el código que quieres auditar. Lo que se reutiliza es
el **departamento de review**, invocado a mano con su misma rúbrica.

## Procedimiento

1. **Clonar la rama real y confirmar que existe.**

   ```bash
   TOKEN=$(grep -m1 '^GITHUB_TOKEN=' ~/.hermes/.env | cut -d= -f2-)
   curl -s -H "Authorization: Bearer $TOKEN" \
     https://api.github.com/repos/<owner>/<repo>/branches | grep '"name"'
   ```

   Si la rama que pide el usuario no aparece, el trabajo está en otra (normalmente `main`). Se
   audita lo que existe y se dice explícitamente; no se inventa una rama.

2. **Recoger evidencia ejecutando, no leyendo.** Mínimo:
   - `git log --oneline -12` y árbol de ficheros con líneas (`find ... | xargs wc -l`).
   - Tests del proyecto: `flutter analyze`, `flutter test`, `python3 -m unittest discover -v`…
   - Greps que desmienten o confirman la promesa: `grep -rn "http\|urllib\|requests\|dio" <dir>`
     para verificar que **existe** la llamada de red que el proyecto dice hacer.
   - Arrancar el servicio y pegar respuestas reales (`/health`, `/events`, `/sources`).

3. **Montar el prompt**: `cat depts/reviewer.md` + un bloque con (a) el spec o la promesa, en
   formato de `intent`/`requirements`; (b) el inventario y la evidencia con las salidas reales;
   (c) el formato de salida JSON (`verdict` / `blockers` / `notes`).

4. **Invocar el mismo binario que usa el factory**, en background porque tarda ~1 min:

   ```bash
   hermes chat --query-file prompt.md -Q --max-turns 8 --run-budget 620
   ```

5. **Contrastar el veredicto con tu propia lectura.** El reviewer solo ve lo que le pegaste: si
   no le diste el `grep` de red, no puede saber que la ingesta no existe. Sus blockers son útiles
   como segunda opinión, no como fuente de verdad.

## Evidencia que decide según el tipo de app

- **App que llama APIs de terceros desde el cliente** (Flutter Web, SPA): lo primero es el **CORS**.
  Sin `access-control-allow-origin` la arquitectura es un blocker aunque el código sea perfecto:

  ```bash
  curl -s -o /dev/null -D - -H "Origin: https://<dominio-del-usuario>" "<endpoint>?per_page=1" \
    | grep -iE "^(HTTP|access-control)"
  ```

  Muchos WordPress/Tribe reflejan el origen y los Localist devuelven `*`: en ese caso quitar el
  backend es una decisión defendible y hay que decirlo, en vez de marcarlo como error por inercia.
- **Promesa de "datos reales"**: `grep` del cliente HTTP y, si existe, mirar cuántas filas
  sobreviven a cada filtro. Un `DEBUG: raw=250 / deduped=228 / freeOnly=228` demuestra que el
  filtro de gratis no descarta nada; el log del test es evidencia, no ruido.
- **Filtros que dependen de un campo opcional**: si el campo llega vacío y el código lo trata como
  "gratis/abierto", el filtro es decorativo. Se comprueba con cuántos eventos **quita**, no con que
  exista la línea del `where`.
- **Funciones simuladas**: `grep -rn "Future.delayed\|time.sleep" lib/` en controllers delata el
  "éxito" falso (suscripción, pago, envío). Si la UI no avisa de que es una simulación, es blocker
  de producto, no nota de estilo.
- **Ficheros borrados**: `git log --diff-filter=D --name-only origin/main..HEAD` dice qué promesas
  se construyeron y se tiraron (una rama llamada "fase5-boletin" puede no tener ya generador de
  boletín). Se recuperan con `git show <sha>:<ruta>` y así se le ofrece al usuario el código que ya
  existía en vez de reescribirlo.

## Pitfalls

- **Una llamada larga a `hermes chat` puede promocionarse a proceso en segundo plano** cuando el
  timeout pedido pasa del límite: no la relances, consulta su log y sigue (relanzarla duplica el
  coste y el ruido).
- **No pegues el repo entero**: 6-8 k caracteres de evidencia seleccionada (extractos con la
trampa dentro) dan mejor revisión que 200 k de código, y no revientan el presupuesto.
- **Un `grep` vacío es evidencia de primer nivel.** "No hay cliente HTTP" es el hallazgo más
  importante y se demuestra con la búsqueda vacía, no con una opinión.
- **Comprueba que el puerto es tuyo antes de creerte el `/health`.** Si `8080` ya está ocupado,
  el servidor falla con `Address already in use` y el `curl` responde desde el otro servicio
  (`{"status": true}` de un SPA, por ejemplo). Usa un puerto libre explícito y verifica que la
  respuesta trae tus campos.
- **Fixtures que no prueban nada**: un fixture commiteado que ningún test importa, o que filtra a
  cero resultados, da falsa cobertura. Cuenta lo que contiene (`eventos`, `free: true`, coordenadas)
  antes de darlo por bueno.
- **El veredicto del reviewer no cierra la auditoría**: es un `block`/`pass` sobre el spec que le
  diste. Si el spec era vago, el veredicto será vago.
