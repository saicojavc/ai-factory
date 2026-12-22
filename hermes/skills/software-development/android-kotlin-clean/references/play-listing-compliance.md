# Cumplimiento de Play y sondas desde fuera

Una app publicada se audita en dos planos: el código (ver `firestore-security-audit.md`) y la ficha
de Play. El segundo da los hallazgos que retiran la app y no aparece en ningún `grep` de seguridad.

## Checklist de ficha y política

- **Política de privacidad**: URL viva en *Contenido de la app* y enlazada dentro de la app. Se
  descarga y se mide: una página de «Términos y condiciones» de menos de 1 KB, con solo el título, es
  peor que no tenerla — da por cumplido algo que no existe. Contenido mínimo: qué se recoge, para qué,
  dónde se guarda (Firebase/Google y otros terceros), cuánto tiempo, cómo se borra y contacto real.
- **Borrado de cuenta**: obligatorio si hay cuentas (Google Sign-In ya cuenta). Hace falta **dentro de
  la app** y una **URL pública** de eliminación declarada en la consola. `grep deleteUser|deleteAccount`
  vacío es el hallazgo entero. El borrado en código limpia primero los datos (`users/{uid}` en RTDB,
  Room, DataStore) y después `user.delete()`, que exige login reciente → reautenticar si falla.
- **Data Safety vs lo que la app hace de verdad**: cruzar el formulario con lo que el código envía.
  Rutas GPS sincronizadas a la nube, peso, edad y actividad son «ubicación precisa» y «salud»; si no
  están declaradas, es discrepancia grave, no un aviso.
- **Permisos que Play restringe**: `SCHEDULE_EXACT_ALARM` (solo alarmas y calendario: un recordatorio
  de entrenamiento va con `WorkManager` o `setWindow`), `FOREGROUND_SERVICE_HEALTH` y
  `ACTIVITY_RECOGNITION` (declaración de caso de uso), `QUERY_ALL_PACKAGES`, `ACCESS_BACKGROUND_LOCATION`.
- **Terceros que reciben datos**: Crashlytics, Analytics, publicidad. Si están en el binario, van en la
  política y en Data Safety aunque no haya `log()` propio.

## Sondas que sí se pueden hacer desde fuera

```bash
# 1. RTDB abierta a anónimos (401 = cerrada; 200 con datos = volcado)
curl -s -o /dev/null -w "%{http_code}\n" "https://<proj>-default-rtdb.firebaseio.com/.json?shallow=true"

# 2. Clave de Maps: ¿restringida por API? (403 not authorized = solo SDK Android)
KEY=$(grep -oE 'AIza[0-9A-Za-z_-]{20,}' app/src/main/AndroidManifest.xml | head -1)
curl -s "https://maps.googleapis.com/maps/api/staticmap?center=0,0&zoom=1&size=100x100&key=$KEY"

# 3. Ficha de Play: privacidad declarada, descargas, enlaces publicados
curl -s -A "Mozilla/5.0" "https://play.google.com/store/apps/details?id=<pkg>&hl=es" \
  | grep -oiE "https?://[a-z0-9.-]*(privacy|privacidad)[a-z0-9./-]*" | sort -u

# 4. La página de términos que enlaza la app: tamaño y texto real
curl -s -L "<url>"; # < 2 KB con solo el título = vacía
```

## Reglas de Realtime Database (cuando el backend es RTDB)

El patrón sano es el mismo que en Firestore: cada árbol cuelga del uid y la regla lo comprueba.

```json
{ "rules": { "users": { "$uid": {
  ".read":  "auth != null && auth.uid === $uid",
  ".write": "auth != null && auth.uid === $uid" } } } }
```

Si todo lo que escribe la app cuelga de `users/{uid}` (incluidos los `updateChildren`), esa sola regla
cubre el árbol. Sin `database.rules.json` ni `firebase.json` en el repo las reglas viven solo en la
consola: no se pueden auditar ni reproducir, y eso **es** el hallazgo; el arreglo es versionarlas y
`firebase deploy --only database`.

## Android que no se ve en el código de negocio

- **Receiver `exported="true"` con extras propios** (`notification_type`): cualquier app instalada se
  los envía. Los broadcasts del sistema (`BOOT_COMPLETED`, `MY_PACKAGE_REPLACED`) se entregan igual con
  `exported="false"`.
- **`runBlocking` en `onReceive`**: bloquea el hilo principal con un presupuesto de segundos; con varias
  notificaciones a la vez es un ANR. `goAsync()` o mover la lectura a `WorkManager`.
- **`allowBackup="true"` con los XML de plantilla**: la base Room con peso, edad y rutas acaba en la
  copia de Google Drive. Excluir `databases/<app>.db` y los `sharedpref` de sesión.
- **Sin `signingConfig` de release**: `assembleRelease` produce un APK sin firmar y obliga a «Generate
  Signed Bundle»; se nota el día que se quiere automatizar.
- **Paquete/nombre de módulo corrupto** (`com.saico.lfeature.ogin`): compila, pero en un repo público
  se lee como descuido.

## Lo que las sondas NO prueban

Decirlo en el informe, en su propia sección, en vez de darlo por bueno:

- Que un usuario autenticado no pueda leer `users/{otroUid}`: el 401 anónimo no lo dice. Solo se
  comprueba con la regla delante o con dos cuentas reales.
- Que la clave de Maps esté atada a paquete + SHA-1: el 403 de Static Maps solo demuestra restricción
  por API. Sin atarla, cualquiera la mete en su APK y consume la cuota.
- Qué se declaró en Data Safety: es un formulario de la consola, no del repo.
- Si las reglas del repo son las desplegadas: en Firebase se despliegan aparte del commit.
