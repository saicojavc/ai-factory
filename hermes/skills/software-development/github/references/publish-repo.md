# Publicar un repo que era privado

Antes de darle un remoto, el repo tiene que estar limpio: lo que se publica no es el árbol de trabajo,
es **todo el historial**.

## 1. Inventario de lo versionado

```bash
git ls-files | cut -d/ -f1 | sort | uniq -c | sort -rn     # qué pesa en el repo
# secretos y datos personales en lo que se publica:
git grep -nIE "sk-[A-Za-z0-9]{10,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|api[_-]?key\s*=\s*['\"][^'\"]{12,}|/home/[a-z]+" -- .
```

Separar tres cosas: código de la herramienta (se publica), documentos personales o de negocio (fuera) y
specs con rutas absolutas de la máquina (fuera o relativizadas). Copiar lo que se saca a un directorio
privado antes de borrarlo, y respaldar el `.git` entero (`cp -a .git /tmp/<repo>-git-backup`) porque el
siguiente paso reescribe la historia.

## 2. Sacarlo del árbol

```bash
git rm -r --cached docs/privado && printf '\ndocs/privado/\n' >> .gitignore
git add -A && git commit -m "fuera del repo los documentos personales"
```

## 3. Purgarlo del historial

`git filter-repo` es el camino corto: reescribe en segundos, borra rutas y además sustituye valores
sueltos. Viene en un solo fichero de Python, así que no hace falta pip (que en venvs de Hermes suele
faltar):

```bash
mkdir -p ~/.local/bin
curl -sL -o ~/.local/bin/git-filter-repo \
  https://raw.githubusercontent.com/newren/git-filter-repo/main/git-filter-repo
chmod +x ~/.local/bin/git-filter-repo
```

Trabajar sobre un **espejo en /tmp**, no sobre el repo del usuario: así su árbol y sus ramas quedan
intactos hasta que el push esté verificado, y el mirror trae todas las ramas de golpe.

```bash
git clone --mirror https://x-access-token:$GITHUB_TOKEN@github.com/<owner>/<repo>.git /tmp/<repo>-clean
cd /tmp/<repo>-clean
~/.local/bin/git-filter-repo --force \
  --invert-paths --path .env --path docs/privado \
  --replace-text /tmp/claves.txt
git remote add origin https://x-access-token:$GITHUB_TOKEN@github.com/<owner>/<repo>.git
git push --force --mirror origin          # todas las ramas, no solo main
```

`filter-repo` borra el remoto `origin` al terminar: hay que volver a añadirlo antes del push.

Alternativa sin dependencias nuevas (más lenta, y solo para rutas): `git filter-branch`.

```bash
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f \
  --index-filter 'git rm -r --cached --ignore-unmatch docs/privado specs/privado.toml' \
  --prune-empty HEAD
```

**El paso que casi todo el mundo olvida**: `filter-branch` deja los commits viejos vivos en
`refs/original/`, así que `git log --all -- docs/privado` sigue devolviéndolos y un push puede
arrastrarlos. Hay que borrar esas refs y vaciar el reflog:

```bash
git for-each-ref --format='%(refname)' refs/original | xargs -r -n1 git update-ref -d
git reflog expire --expire=now --all && git gc --prune=now
```

## 3b. Cuando lo que hay que borrar es un valor, no un fichero

Una clave dentro de un fichero que sí se publica (config de Firebase, un `local.properties` que además
tiene rutas útiles) no se arregla borrando el fichero: se redacta el valor en todo el historial.

```bash
git log --all -p | grep -aoE 'AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9]{20,}' | sort -u \
  | sed 's/$/==>REDACTED/' > /tmp/claves.txt
~/.local/bin/git-filter-repo --force --replace-text /tmp/claves.txt
```

Extraer las claves a un fichero sin imprimirlas en la conversación: el patrón va al `grep`, no la clave.
Y decirle al usuario que **rote la clave igualmente** si estuvo expuesta: limpiar el historial no la
invalida.

## 4. Verificar antes de publicar

```bash
git log --all --oneline -- docs/privado                    # sin líneas = limpio
git log --all --name-only --pretty=format: | grep -cE '(^|/)\.env$'   # 0
git log --all -p | grep -ac 'AIza'                          # 0
git rev-list --all --count                                  # anota cuántos commits quedan
git status --short                                          # árbol limpio
```

Y **después** de publicar, la prueba que vale no es la API con token: es clonar sin credenciales, como
cualquiera. Así se verifica a la vez que el repo es público y que el historial quedó limpio.

```bash
git clone --mirror https://github.com/<owner>/<repo>.git /tmp/chk && cd /tmp/chk
git log --all --name-only --pretty=format: | grep -cE '(^|/)\.env$'
curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/<owner>/<repo>   # 200 sin token
curl -s https://api.github.com/repos/<owner>/<repo>/readme | grep -o '"size":[0-9]*'
```

El contenido sigue en el sistema de ficheros (solo se sacó del índice): si la herramienta lo necesita en
local, dejarlo en `.gitignore` y no volver a añadirlo.

## 5. Dejar el repo presentable

- `LICENSE` (MIT por defecto si el usuario no dice otra cosa) y `README.md` con **requisitos explícitos**:
  versión de Python/lenguaje, dependencias (mejor «ninguna de terceros» si es cierto), qué CLI externo
  necesita y qué configuración no se versiona.
- Una sección de estructura y otra de límites conocidos: es lo que hace que otro agente lo use sin leer
  el código.
- En GitHub, marcar **Template repository** si la herramienta se va a copiar en vez de clonar.

## 6. Crear el remoto

```bash
gh repo create <nombre> --public --source=. --push     # con gh autenticado
git remote add origin git@github.com:<usuario>/<nombre>.git && git push -u origin main
```

Si `gh` no está instalado y el usuario prefiere no instalar nada, dejar los dos comandos y el nombre
sugerido en la respuesta: crear el repo vacío en la web y empujar es un minuto para él.

## 7. Cuando el token lo pone el usuario: son DOS permisos, no uno

Un token *fine-grained* puede **crear** el repositorio y aun así **no poder empujar**. Pasa porque son
permisos distintos y la pantalla del token los muestra juntos:

| Acción | Permiso que exige |
|---|---|
| `POST /user/repos` (crear el repo) | **Administration**: read and write |
| `git push` (subir el contenido) | **Contents**: read and write |
| `PATCH /repos/{o}/{r}` con `is_template: true` | **Administration**: read and write |
| Temas | `PUT /repos/{o}/{r}/topics` — mismo Administration. `PATCH /repos` acepta el campo `topics` y lo devuelve vacío: usar el PUT dedicado y releer |

Síntoma exacto del caso «tiene Administration pero Contents es read-only»: el repo se crea vacío y el
push muere con

```
remote: Permission to <owner>/<repo>.git denied to <owner>.
fatal: unable to access '...': The requested URL returned error: 403
```

Ese mensaje parece un problema de propiedad del repo y es un problema de scope del token: el mismo
usuario aparece como dueño y como denegado. No regenerar el token ni pedir otro: pedir **Contents: read
and write** sobre ese permiso existente.

**No fiarse de `permissions` en la respuesta del repo.** `GET /repos/{o}/{r}` devuelve
`{"push": true, "admin": true, ...}` con los derechos **del usuario**, no los del token; con lectura
solamente sigue diciendo `push: true` y el `PUT /contents/...` devuelve 403. La prueba que vale es la
escritura: un `PUT /contents/.probe` o el propio `git push`.

**El token no se guarda en el repo.** Con el token en `~/.hermes/.env` (600), empujar con un helper que
lo lea del entorno, no incrustado en la URL — así no queda en `.git/config` ni en `ps`:

```bash
set -a; . ~/.hermes/.env; set +a
git remote add origin https://github.com/<usuario>/<repo>.git
git -c credential.helper='!f() { echo username=x-access-token; echo password=$GITHUB_TOKEN; }; f' \
  push -u origin main
git ls-remote --heads origin        # verificación: un sha por rama
```

**Antes de decir «no hay nada que subir» hay que preguntar al remoto, no al ref local**: `git rev-parse
HEAD` contra `git ls-remote origin refs/heads/main`. El `origin/main` de la copia puede estar viejo y
`git log origin/main..HEAD` responde «0 pendientes» sin haber tocado la red —o al contrario, dar por
subido algo que nunca salió. Si hay que afirmar el estado del remoto, la fuente es `ls-remote` o la API.

Y al terminar, decirle al usuario que **baje el permiso de Administration** (solo hizo falta una vez)
o que revoque el token; el de Contents, si va a seguir empujando.

## 8. Después del force-push: los clones locales mienten

Reescribir el historial no toca las copias que ya existen. La del usuario sigue apuntando a los commits
viejos y su `git push` fallará con `non-fast-forward` — que es lo correcto, pero deja una rama local con
el secreto dentro. Sincronizar **todas** las ramas, no solo la de trabajo:

```bash
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  git fetch origin "$b" && git branch -f "$b" "origin/$b"
done
git reset --hard origin/$(git rev-parse --abbrev-ref HEAD)
git reflog expire --expire=now --all && git gc --prune=now
git log "$b" -p | grep -ac 'AIza'      # 0 en cada rama
```

Y decirlo explícito: **cualquier otro clon** (portátil de Windows, carpeta vieja en Descargas) hay que
borrarlo y volver a clonar. Un push desde él reintroduce el secreto en el remoto y deshace el trabajo.

## 9. Config de cliente que no debe versionarse

`google-services.json` (Firebase Android) lleva la API key del proyecto y se publica con el repo si
nadie lo mira. Sacarlo del índice, dejar plantilla y documentarlo:

```bash
git rm --cached app/google-services.json
printf '\n# Config local de Firebase\napp/google-services.json\n' >> .gitignore
# crear app/google-services.example.json con placeholders y el package real
```

En el README hay que explicar por qué no es un agujero: la key de cliente está en cada APK por diseño y
lo que protege los datos son las reglas del servidor (Firestore rules), no el fichero. Sacarlo del
árbol no lo borra del historial; si se quiere limpio del todo, se redacta con el paso 3b.
