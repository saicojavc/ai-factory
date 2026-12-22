---
name: media-en-tv
description: "Servir medios del PC a la TV: Jellyfin, DLNA, SMB."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [jellyfin, dlna, samba, smart-tv, google-tv, docker]
    category: media
---

# Ver en la TV lo que hay en el ordenador

## When to Use

- «quiero ver en la tele las películas que tengo en el portátil», «no me aparece el servidor en la TV»,
  «Jellyfin dice que la configuración no está completa».
- Cualquier montaje de biblioteca casera entre un PC Linux y un televisor o caja Android TV.

## Decidir el camino antes de instalar nada

| Situación | Camino | Coste |
|---|---|---|
| Ya hay Samba sirviendo la carpeta | **SMB + VLC en la TV** — abrir «Red local», IP del PC, usuario y contraseña de Samba | 2 minutos, cero instalación |
| Biblioteca con carátulas, series, varias personas | **Jellyfin** (servidor + app en la TV) | 15 minutos |
| Ver una pestaña del navegador o un vídeo suelto | **Cast de pestaña desde Chrome** | 10 segundos |

Comprobar lo que ya existe antes de proponer: `systemctl is-active smbd` y `ss -tlnp | grep -E ':(445|8096)'`.
Si Samba ya comparte la carpeta, el problema es de la TV, no del PC.

## Jellyfin sin tocar sudo (Docker)

En una máquina cuyo usuario esté en el grupo `docker`, el servidor se levanta entero sin contraseña ni
paquetes del sistema — y eso importa cuando `sudo` pide clave y no la tienes:

```bash
docker version --format '{{.Server.Version}}'        # prueba de acceso al daemon
mkdir -p ~/Media/Peliculas ~/Media/Series ~/jellyfin/{config,cache}
docker run -d --name jellyfin --restart unless-stopped \
  -p 8096:8096 \
  -v /home/<usuario>/jellyfin/config:/config \
  -v /home/<usuario>/jellyfin/cache:/cache \
  -v /home/<usuario>/Media:/media:ro \
  --device /dev/dri:/dev/dri \
  jellyfin/jellyfin:latest
```

- `:ro` en el montaje de medios: el servidor no necesita escribir ahí y un borrado accidental de la
  biblioteca duele.
- `--device /dev/dri` solo si existe (`ls /dev/dri`); habilita transcodificación por hardware, que se
  activa después en Ajustes → Reproducción.
- Verificación: `curl -s -o /dev/null -w '%{http_code}' localhost:8096/health` → 200, y
  `System/Info/Public` responde con `StartupWizardCompleted`.

## El asistente se completa en un navegador, no en la app de la TV

La app del televisor, al conectar por primera vez, contesta «La configuración del servidor no ha sido
completada… ábrelo en un navegador». No es un fallo de red ni de la IP: Jellyfin no deja iniciar sesión
hasta que se crea el usuario administrador en la web. Se abre `http://<ip>:8096` **desde el PC o el
móvil** en la misma red, se crea el usuario y en el mismo asistente se añaden las bibliotecas
apuntando a `/media/Peliculas` y `/media/Series` (rutas **dentro** del contenedor, no del host).

La cuenta de administrador la crea el dueño, no el agente: es su credencial y la va a usar él.

## Trampas que cuestan una ronda

- **TV y PC en la misma red.** Si el televisor está en la Wi-Fi de invitados o en otra VLAN no ve el
  servidor por mucho que el puerto escuche. Se comprueba antes de tocar el cortafuegos.
- **La IP del PC cambia con el DHCP.** Para la TV, fijar reserva en el router o usar el nombre; una IP
  que cambia convierte la biblioteca en «servidor no encontrado» a las dos semanas.
- **Nombres de fichero con año y título** (`Pelicula (2024).mkv`): el emparejado de carátulas depende
  de eso, no de la carpeta.
- **`/home/<usuario>` en 750 no impide el montaje por Docker** (el daemon resuelve la ruta como root),
  pero sí bloquea un servidor instalado como servicio del sistema con otro usuario: ahí hay que añadir
  ese usuario al grupo del dueño o abrir el bit de paso.
- **Al mover la biblioteca, reescanear** desde la web; copiar ficheros con el servidor corriendo no
  dispara el escaneo salvo que la vigilancia de carpetas esté activa.
