# Auditoría de seguridad de una app Android con Firestore

El cliente Kotlin suele estar bien y las reglas mal. Se empieza por las reglas y se acaba en el
cliente, no al revés: una regla abierta anula toda la separación por usuario que el código da por
hecha.

## 0. Auditar el remoto, no el clon

```bash
git fetch origin
git worktree add /tmp/<app>-master origin/master     # árbol limpio del commit publicado
```

Un clon local puede estar uno o varios commits por detrás: en una auditoría real las cifras del clon
(«16 módulos») no coincidían con el remoto («15», porque el último commit borraba un módulo). Todo lo
que se afirme —módulos, líneas, si existe `firestore.rules`— se mide en el worktree del remoto.

**El README no es evidencia.** Describe la intención y puede contradecir el código: un README que
declaraba «los códigos de invitación no se pueden listar» convivía con `allow read` sobre `joinCodes`.
Cada propiedad que se cite en un informe o en el portfolio se abre en el fichero que la implementa.

## 1. Patrones de reglas que abren la puerta

| Patrón | Qué permite de verdad | Arreglo |
|---|---|---|
| `allow read: if isAuthenticated()` en una colección raíz | `read` = `get` **+ `list`**: cualquiera autenticado vuelca la colección entera | `allow get:` con la condición de pertenencia, `allow list: if false` |
| `allow create, update, delete: if isAuthenticated()` en `members/{uid}` | Auto-alta en cualquier grupo y borrado o cambio de rol de otros | `request.auth.uid == memberId` **y** que el documento traiga el código (`request.resource.data.joinCodeUsed == get(/households/$(hid)).data.joinCode`); con solo `uid == memberId` basta conocer el id del grupo para entrar |
| Código de invitación duplicado en el documento del grupo | Aunque `joinCodes` esté cerrado, el `joinCode` viaja en el listado del grupo | no guardar el código en el documento raíz, o cerrar su lectura a miembros |
| Ninguna regla mira el rol | «los menores no borran» es cosmético: se salta llamando a la API | condición sobre el rol en `lists`/`items` |
| Ninguna validación de forma | documentos de megabytes (coste) y datos que rompen a los demás clientes | `request.resource.data.nombre is string && ...size() < 120` |

La cadena de ataque típica, que es lo que hay que probar: listar la colección de grupos → leer el
código → crear `members/{miUid}` bajo ese grupo → leer y escribir sus listas.

## 1b. Reglas que rompen la app al aplicarlas

Una regla correcta en seguridad y equivocada en forma deja la app sin poder crear nada. Antes de
proponer el diff, mirar **cómo escribe el cliente**, no cómo suena la regla:

- **No cerrar el juego de claves con `hasOnly([...])` en documentos que se crean con `set()` de un data
  class.** Una lista se guarda con `set(ShoppingList(...))` y lleva `coverTheme` (mapa), `createdBy` y
  `createdAt`; un `hasOnly(['name','type','updatedAt'])` rechaza el alta entera. En esos casos se valida
  tipo y longitud de los campos, no la lista de claves.
- **`.size()` no es lo que parece sobre un mapa**: para limitar campos es `request.resource.data.keys().size() <= N`.
  `.size()` sobre un map no expresa el número de claves.
- **`get()` dentro de una regla no pasa por las reglas** (equivale a admin), y por eso sirve para leer el
  grupo desde la regla de `members`; pero si el documento del grupo aún no existe en el orden de
  escritura del cliente, ese `create` falla. Comprobar el orden real (grupo → miembro → código) en el
  repositorio antes de dar la regla por buena.
- **`allow update` con validación de campos**: en un `update("cantidad", n)` `request.resource.data` es
  el documento fusionado completo, así que exigir `nombre` o `addedBy` sigue funcionando; lo que no
  funciona es exigir campos que ese flujo nunca escribe.

## 2. Comprobaciones en el cliente

- **App Check**: sin él las reglas solo exigen un ID token válido, y un script con la API key del
  `google-services.json` escribe sin pasar por la app. Play Integrity en release, proveedor de debug en
  desarrollo.
- **Claves de terceros compiladas**: `buildConfigField` con una clave sacada de `.env` acaba dentro del
  APK (`jadx` la extrae). O se pasa por una Cloud Function, o se asume pública y se asume la cuota.
- **`allowBackup="true"`** con los XML de plantilla: la caché de Firestore y las preferencias viajan a
  Google Drive y al cambio de dispositivo. Excluir `databases/` y los `sharedpref` con sesión.
- **Logging**: `Level.NONE` en release es el suelo; en debug `BODY` imprime `api_key` y `Authorization`.
  Un interceptor que redacte esas dos cosas antes del logger.
- **Cloud Functions**: leer qué path y qué campo esperan y cruzarlo con lo que escribe la app (una
  función que leía `households/{id}/users.deviceToken` mientras la app escribía `users/{uid}.fcmToken`
  no se ejecutaba nunca). Y que no registren datos personales.
- **Superficie expuesta**: `exported`, deep links, receivers; HTTPS en todas las `baseUrl`; timeouts.

## 3. Cómo se prueba

Dos cuentas, una dentro del grupo y otra fuera, y desde la de fuera:

```js
await getDocs(collection(db, 'households'))       // debe fallar o venir vacío
await setDoc(doc(db, 'households', id, 'members', myUid), { role: 'ADULT' })  // debe fallar
await getDoc(doc(db, 'joinCodes', code))          // solo con código conocido
```

Alternativa sin desplegar: el simulador de reglas (`firebase emulators:start --only firestore`) con
pruebas en `@firebase/rules-unit-testing`. Desplegar reglas es `firebase deploy --only firestore:rules`
y **hay que hacerlo**: un `firestore.rules` en el repo no cambia nada en producción.

## 4. El informe

Por severidad —crítico, alto, medio, bajo—, cada hallazgo con la regla citada, el mecanismo («por qué
esto permite X») y el arreglo en código. Se empieza por lo que está bien **con evidencia** (dominio sin
Android, transacciones, R8, timeouts) porque eso es lo que calibra el resto. Y se cierra con un orden de
trabajo: primero el agujero que da acceso a datos ajenos, después el rol, después App Check, después el
resto.

Antes de proponer el cambio de reglas, decir qué se rompe si se aplica: `allow list: if false` mal puesto
deja al usuario sin poder unirse a un grupo. Se entrega el diff para revisión, no se despliega sin que el
dueño lo lea.
