---
name: genealogia
description: "Genealogía familiar: apellidos, archivos y solicitudes."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [genealogia, apellidos, galicia, cuba, archivos]
    related_skills: [empleo, grounded-citations]
---

# Genealogía familiar (Cuba ↔ Galicia)

## When to Use

Cuando Jorge pide investigar sus apellidos, armar el árbol, saber de dónde viene la familia o a qué
archivo escribir. No es una tarea de búsqueda web: es investigación documental con un mapa de archivos.

## Lo primero: qué se puede y qué no

**Búsqueda abierta no encuentra a los antepasados del siglo XIX.** Los bautismos están en papel en
archivos diocesanos, el Registro Civil cubano no tiene consulta pública y las listas de pasajeros no
están indexadas por nombre completo. Decirlo en la primera respuesta, sin rodeos, y no rellenar el
hueco con un árbol plausible: un árbol inventado es peor que ninguno, porque se enseña a la familia.

Lo que sí se entrega sin archivos:

1. **Los apellidos como mapa**: cada uno dice en qué provincia mirar y con qué probabilidad.
2. **Las contradicciones del relato familiar**, que es lo que los documentos tendrán que resolver.
3. **La ruta de archivos**, en orden, con qué se pide en cada uno.

## Paso 1 — Fijar el árbol con lo que él ya sabe

Se dibuja el árbol en bloque de código (se imprime bien en PDF) y se lee en voz alta para que él corrija.
Las correcciones llegan solas: en una sesión, el bisabuelo pasó de «Benjamín Cleto Ferrán» a «Benjamín
Cleto **Angulo** Ferrán», y eso convirtió una contradicción en dos ramas distintas.

## Paso 2 — Los apellidos: de dónde mirar

Procedencia y concentración, no etimología de diccionario. Regla: **el apellido raro es la brújula** —
si lo llevan cientos de personas en una provincia, un archivero encuentra la familia con el pueblo y un
año aproximado; si lo lleva medio millón, no sirve de nada.

Comprobar concentración real antes de escribir, con el buscador de frecuencia por provincia del INE:
`ine.es/widgets/nombApell/index.shtml`.

### Los suyos, ya trabajados

| Apellido | Origen | Qué aporta a la búsqueda |
|---|---|---|
| **Abelleira** | Gallego, de *abela* (avellana), «el avellano»; nombre de casa o lugar | Raro y concentrado en **Lugo y A Coruña**: la mejor pista de toda la familia |
| **Legaspi** | Vasco, topónimo Legazpi (Gipuzkoa) | Antepasado vasco en una familia gallega: comercio o emigración |
| **Angulo** | Cántabro-vasco, lugar Angulo (Valle de Mena) | Común en Cantabria/Bizkaia y en Cuba por emigración |
| **Valdés** | Asturiano-gallego, valle de Valdés (Asturias, junto a Lugo) | Muy presente en la emigración astur-gallega a Cuba |
| **Ferrán** | Forma catalana de Fernando | En **Ferrol** apunta a la Armada: la ciudad es base naval desde el XVIII y recibió apellidos catalanes y levantinos. No darlo por gallego sin ver el registro |
| **Camacho** | Castellano-portugués, toponímico o apodo | Poco informativo |
| **Domínguez** | Patronímico de Domingo | El menos informativo: medio millón de personas |

## Paso 3 — Cazar contradicciones antes de pedir nada

Un nombre que no cierra (una abuela «Angulo Abelleira» hija de un «Ferrán」) no es un error del relato:
es la señal de un dato que falta. Las explicaciones típicas son tres —el padre llevaba dos apellidos y
se quedó con uno, la inscripción usó el apellido de la madre o de un padrastro, o ese «padre» es en
realidad un abuelo— y **solo un documento las distingue**. Se identifica ese documento y se pide ese,
no «todo lo que haya».

El documento que ordena un árbol cubano-español es siempre el mismo: **la inscripción de nacimiento del
eslabón nacido en Cuba**. Fija nombres completos de los dos padres y a partir de ahí se puede ir hacia
atrás.

## Paso 4 — Archivos, en este orden

1. **Registro Civil cubano** — certificación **literal** (no extracto) del eslabón cubano. Vía consulado
o Ministerio de Justicia (`minjus.gob.cu`). Es la piedra angular.
2. **Certificados literales de nacimiento en España** — Ministerio de Justicia, sede electrónica. Los
descendientes pueden solicitarlos con nombre, municipio y año aproximado. Es lo que **prueba** el origen
en vez de sugerirlo.
3. **Archivos diocesanos** — solo si el nacimiento es anterior a 1870, cuando no hay Registro Civil.
   Ferrol → diócesis de **Mondoñedo-Ferrol**; Lugo → diócesis de **Lugo**. Se pide por correo con
   parroquia, nombre y año; contestan tarde y no cobran.
4. **Emigración gallega** — la Xunta mantiene un servicio gratuito de **información sobre origen
   familiar** para descendientes de emigrantes, con bases de datos de emigrantes y listas de pasajeros:
   `emigracion.xunta.gal`. Está hecho exactamente para esto.
5. **FamilySearch** — gratis con cuenta; colección «España, registros parroquiales y diocesanos
   (1307-2005)» y las de Cuba. Cobertura parcial: se busca **por parroquia**, no por apellido suelto.

## Paso 5 — La entrevista familiar antes que los archivos

Ningún archivo funciona sin fechas. Cinco preguntas que abren puertas, y ninguna es «¿de dónde somos?»:

- Año y lugar de nacimiento del eslabón más antiguo que recuerden, aunque sea aproximado.
- ¿Vinieron a Cuba o ya nació allí? ¿En qué año, y solteros o casados?
- Hermanos, con nombres aunque sean apodos.
- ¿Alguien guarda cartas, fotos con dedicatoria, pasaporte, carné, Biblia con nombres?
- ¿De qué vivían allí y a qué vinieron?

## Localizar a un familiar dentro de un libro publicado

Cuando el dato no está en un archivo sino en unas memorias, un libro de historia o una lista de
presos (un tío abuelo citado por un dirigente, por ejemplo).

1. **Fijar el título exacto antes de buscar.** Los títulos de memorias se citan mal de oído: se busca
   «cómo cayó la noche» y el libro se llama «cómo llegó la noche». Confirmar autor, editorial y año.
2. **Trabajar sobre el OCR de Internet Archive, no sobre el visor.**

```bash
curl -s "https://archive.org/metadata/<item>" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['server'],d['dir']);[print(f['name']) for f in d['files'][:12]]"
curl -s "https://<server>/<dir>/<item>_djvu.txt" -o libro.txt    # texto plano, grep directo
curl -s "https://<server>/<dir>/<item>_djvu.xml" -o libro.xml    # una <OBJECT> por hoja escaneada
```

3. **Probar variantes del apellido antes de decir que no está**: s/z, b/v, ll/y, h muda, y el nombre
   con o sin segundo apellido. Un apellido que la familia escribe con S puede figurar con Z; el grep
   simple devuelve cero y se concluye en falso que el libro no lo menciona.
4. **Convertir la coincidencia en una hoja del escaneo, no en un número de página.** Partir el
   `djvu.xml` por `<OBJECT>`, quedarse con el índice y dar el enlace
   `archive.org/details/<item>/page/n<índice>`.

```python
import re, pathlib
paginas = re.split(r'<OBJECT ', pathlib.Path('libro.xml').read_text(errors='ignore'))
for i, p in enumerate(paginas):
    if re.search(r'Ezquerra', re.sub(r'<[^>]+>', ' ', p), re.I):
        print(i, f'https://archive.org/details/<item>/page/n{i}')
```

5. **Entregar la ubicación por tres vías a la vez**: enlace a la hoja, capítulo, y una palabra que se
   pueda teclear en el buscador del visor. Así lo encuentra aunque su edición pagine distinto.

### Pitfalls al citar un libro

- **El número de página no se estima por proximidad a un marcador del epub.** El marcador del ebook,
  la hoja del escaneo y la página del libro impreso son tres numeraciones distintas; dar la del epub
  como si fuera la del papel manda al usuario a buscar donde no está y vuelve a preguntar.
- **Citar la mención y una línea de contexto, nada más.** Basta para localizarla y no reproduce la
  obra. No pegar páginas enteras.
- Si la familia habla de una dedicatoria que la edición digital no trae, decirlo: las páginas de
  créditos y dedicatoria se recortan en las digitalizaciones, y una dedicatoria manuscrita solo existe
  en el ejemplar en papel. No inventar que el libro se la dedica.

## Paso 6 — Entregable

Un documento de 3-4 páginas, no un chat largo: árbol, apellidos con su provincia, contradicciones
abiertas, ruta de archivos numerada y **la lista de datos que faltan**. En `.md` y PDF maquetado. Se
guarda en `~/Documents/genealogia-<apellidos>.md`.

## Pitfalls

- **No presentar la nacionalidad española como objetivo pendiente.** Jorge ya es español: tiene pasaporte
e inscripción en el Registro de Matrícula del consulado de España en Miami. La genealogía, para él, es
curiosidad y memoria familiar, no un trámite. Mencionar la vía administrativa una vez y no volver.
- La **Ley de Nietos** (Memoria Democrática) cerró su plazo en octubre de 2025 y a finales de 2026 no hay
  reapertura anunciada. Verificar antes de afirmarlo; nunca darla por abierta.
- Un certificado de nacimiento **español suyo** no es prueba de una solicitud en curso: es la prueba de que
  ya está inscrito. Antes de explicar trámites, preguntar qué dice el papel.
- No confundir apellido con linaje: `Ferrán` en Ferrol puede ser una familia llegada por el arsenal, y eso
  cambia la pregunta que se le hace al archivero.
- **Nada de gestorías**: todo este circuito es gratis o cuesta tasas de pocos euros. Lo único que no se
  compra es el tiempo de espera.
- Las webs de los archivos bloquean peticiones automáticas (403) pero abren en navegador: comprobar los
  enlaces con `web_extract` antes de meterlos en un documento.

## Familia de Jorge (confirmado por él)

```
Jorge Adrián Valdés Camacho
├── padre:  Jorge Valdés Angulo
│   ├── su padre:  Luis Valdés González
│   └── su madre:  Berenice Amparo Angulo Abelleira
│       ├── su padre:  Benjamín Cleto Angulo Ferrán  — Ferrol, A Coruña
│       └── su madre:  Generosa Abelleira Legaspi   — Lugo
└── madre:  Dayami Camacho Domínguez
```

Dos ramas gallegas distintas (A Coruña y Lugo), no una. Falta el año y la parroquia de los dos
bisabuelos para pedir los certificados.
