---
name: qr-art
description: "Use when making an artistic QR that must still scan."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [qr, arte, controlnet, segno, zxing, portfolio, tarjeta]
---

# QR con arte (y que escanee)

## When to Use

- Piden un QR «artístico», «temático», «que lleve arte» o «como el de ese vídeo».
- El QR va a una tarjeta física, al portfolio, a un escaparate o a un cartel donde la
  estética importa tanto como que se lea.
- Hay que decidir entre un QR estilizado (paramétrico) y uno generado con difusión.

No aplica a un QR de uso interno o de prueba: para eso basta `segno` sin arte.

Un QR artístico es un artefacto con dos requisitos que se pelean: que el arte se
reconozca y que el código se lea. Toda decisión de este skill sale de ese conflicto.

## Regla del usuario antes que nada

**El arte tiene que representar el negocio o el tema de la web, no solo su paleta.**
Un QR bonito con los colores del portfolio pero con palmeras genéricas se rechaza: se
lee como plantilla. Para el portfolio de Jorge el tema es **desarrollo de software**
—androide, teclado, escritorio de trabajo, móvil con interfaz— no Miami de postal.
Si el tema no está claro, se pregunta o se propone uno concreto antes de gastar
minutos de generación.

## Dos técnicas, elegir por lo que pide el usuario

| Técnica | Cuándo | Coste |
|---|---|---|
| **Paramétrica** (`segno` + Pillow: módulos contiguos, ojos, filetes, etiquetas) | Piden un QR «con estilo», tarjeta o algo limpio y predecible; o ya rechazaron el arte generado | Segundos. Escanea si se respetan las cuatro reglas de abajo |
| **Difusión** (ControlNet *QR Monster*) | Piden arte real, «como el del vídeo», una escena | 4-5 min/imagen en CPU |

La paramétrica no lleva arte de verdad: si el usuario ya rechazó un QR por soso, no se
le vuelve a ofrecer la paramétrica con otro degradado.

## Paramétrica: las cuatro reglas que la hacen leer

1. **Módulos contiguos, sin aire entre ellos.** Cada módulo oscuro ocupa su celda entera y
   toca al vecino. Un hueco de 1-2 px se ve más limpio y **rompe el código**: el lector mide
   la rejilla por los bordes compartidos. Todo adorno va *dentro* del módulo, nunca entre
   módulos. Es el fallo número uno y no se ve mirando: solo se detecta decodificando.
   Ojo con las coordenadas de Pillow, que son **inclusivas**: `rectangle([px, py, px+CELL-1,
   py+CELL-1])`. Escribir `px+CELL` mete un píxel de más que invade el módulo claro vecino y
   rompe los patrones de sincronía aunque la rejilla parezca correcta.
2. **Geometría exacta, sin resto.** Fijar `CELL` y calcular `lado = (n + 2*margen) * CELL`.
   Hacerlo al revés —`CELL = lado // (n + 2*margen)` sobre un lienzo redondo— deja un resto
   (1024 con 41 celdas usa 984), el margen sale asimétrico y el lector falla por el quiet
   zone aunque el diseño sea correcto.
3. **Contraste por luminancia, no por marca.** El acento del portfolio (`#A8442A`) sobre el
   papel da 5,4:1: vale para texto, escaso para una cámara con poca luz. Los módulos van en
   el tono oscuro del acento (`#7A2E1A`, 8,5:1) y el acento vivo se reserva para filetes,
   etiquetas y cifras. Medir el par antes de pintar, no suponerlo.
4. **Verificar al tamaño de uso, no solo al original.** Reducir al 33 % y volver a decodificar:
   eso simula una tarjeta impresa. Si a ese tamaño no lee, no sirve.

La pieza se entrega **compuesta, no como QR suelto**: papel de fondo, etiqueta en mono con
tracking, un filete, el nombre en serif y la URL en mono. **El marco de ventana de terminal
—barra de título, tres puntos, `~/portfolio`— es el que Jorge eligió entre todas las variantes
probadas**: presentarlo como opción, no descartarlo por «decorativo». Lo que sí sobra en una
tarjeta pequeña son los adornos que compiten con el código dentro del mismo plano, no el marco
que lo separa del texto. Medidas y receta en `references/parametrico-editorial.md`; generador
listo en `scripts/qr_parametrico.py`.

## Flujo de difusión (el que produce arte real)

1. **QR de control limpio**: `segno.make(url, error="h")` a 512 px, margen 4, negro sobre
   blanco. Es la imagen que guía al modelo.
2. **Modelo**: `monster-labs/control_v1p_sd15_qrcode_monster` (v1) con base
   `stable-diffusion-v1-5/stable-diffusion-v1-5`. La **v2 no es accesible** (401):
   comprobar el repo antes de escribir el pipeline, no después de descargar 4 GB.
3. **Escala de control 1.85** como punto de partida: es donde el arte se ve y el código
   aún se puede rescatar. Por debajo de 2.0 la imagen es bonita y **no escanea**; a 2.5
   escanea pero se convierte en un QR con textura.
4. **Refuerzo de módulos** (ver `references/diffusion-qr-monster.md`): superponer la
   matriz real con alfa creciente (0.30, 0.38, 0.46) y quedarse con **el menor alfa que
   decodifica**. Conserva el arte; el refuerzo global a 0.60+ lo aplasta.
5. **Verificar con dos lectores y exigir que coincidan.** `zxingcpp` compara el texto exacto
   con la URL; `cv2.QRCodeDetector` es el segundo. Ninguno es autoridad única: sobre arte al
   límite uno pasa y el otro falla, y no siempre el mismo. Si discrepan, la pieza está en el
   borde y **no se entrega**: se baja el arte o se sube el refuerzo. Solo `zxing-cpp` como
   prueba mínima si no hay otra cosa, y se dice en la entrega.
6. **Entregar** la versión verificada en primer lugar. Si se manda también la artística
   sin refuerzo, decir en la misma frase que **no decodifica** —no presentarla como
   acabada—.

Script ejecutable: `scripts/qr_art_local.py` (genera, refuerza y verifica en una pasada).

## Arte dentro de los módulos (lo que aguanta y lo que no)

Meter dibujo **dentro** de los módulos es lo que pide quien trae una referencia con objetos
dibujados en el código. El presupuesto de error es pequeño y se mide, no se estima: cada
prueba se decodifica con los dos lectores.

| Recurso | Límite verificado | Mecanismo |
|---|---|---|
| Detalle claro en el **centro** del módulo | 0 % | el lector muestrea el centro: un punto de papel lo convierte en módulo apagado |
| Trazos claros cruzando módulos | ~12 % de cobertura | cada módulo tocado invalida su palabra de código completa |
| **Muescas** de papel en las esquinas | **30 %** de los módulos (al 45 % ya falla) | el centro queda intacto y el daño se reparte |
| **Medallón** central con logo | ~3 celdas de radio con EC H | patrón estándar: el código reconstruye esa zona |
| **Icono macizo en tono medio** sobre la masa oscura (`#C08560` sobre `#7A2E1A`) | radio ≈ 4,2 celdas, trazo ≈ 0,26 celda | rellena el módulo en vez de aclararlo: el escáner sigue viendo oscuro donde muestrea |
| **Iconos sustituyendo módulos** (píxeles 1:1) | 1 icono ≈ 40 módulos, 2 ≈ 56; 79 ya falla, 119 muere | cada módulo cambiado invalida su palabra de código |
| Módulos con **esquinas redondeadas** | no | recorta las cuatro esquinas del módulo y tumba la lectura aunque el centro esté limpio |

Orden que funciona: módulos cuadrados y contiguos + **un icono macizo dibujado dentro de la
tinta** (forma sólida en un tono más claro que el módulo pero aún oscuro, con trazo grueso) +
muescas de esquina opcionales + la escena **alrededor** del código, fuera de la rejilla. Todo el
arte que no cabe en ese presupuesto va en el cartel, no en los módulos.

Los límites de la tabla son **bordes, no valores de trabajo**: en el último escalón que aún
decodifica el resultado cambia entre lectores y entre ejecuciones (el mismo 30 % de muescas pasó
zxing y falló OpenCV en una pasada, y al día siguiente al revés). Se elige **un escalón por
debajo** del último que pasa y se comprueba a los cuatro tamaños; si dos lectores discrepan en
un ajuste, ese ajuste no es el bueno aunque uno de los dos lo acepte.

El icono tiene que ser **una masa sólida, no un dibujo a línea**: con trazo fino el código lee
perfecto pero nadie ve nada —ni el usuario ni un modelo de visión—, y el trabajo se rechaza por
«no tiene arte dentro». Silueta rellena, ojos recortados en el tono del módulo, radio de 4-5
celdas. Generador listo en `scripts/qr_icono_macizo.py` (tarjeta + QR suelto + verificación a
cuatro tamaños); parámetros y medidas en `references/arte-dentro-de-modulos.md`.

## Pitfalls que cuestan tiempo

- **Decodificar la referencia antes de imitarla.** Un QR «de Gemini», «de un vídeo» o «de un
  competidor» puede ser una ilustración con forma de QR que no escanea. Comprobarlo con los
  dos lectores y decirlo con la prueba delante: copiar el aspecto de algo que no funciona es
  entregar una tarjeta muerta con buena factura. Si la referencia sí lee, sus módulos y su
  contraste son la meta, no su estética.

- **Decodificar no es ver.** Que un icono pase los dos lectores no significa que se distinga:
  unas líneas finas dentro de la masa oscura decodifican y desaparecen a la vista. Antes de
  entregar, mirar la pieza (o preguntar a un modelo de visión) y confirmar que el motivo se
  nombra solo. Si no se nombra, engordar la forma o subir el tono; no añadir más iconos.

- **Escenas con mucho texto o líneas finas fallan.** Un «editor de código» sale como un
  amasijo de barras de colores; un escritorio con objetos distinguibles (portátil,
  teclado, taza, androide) sale legible. Pedir objetos de formas grandes y pocas, no
  tramas.
- **Cupo de los Spaces de Hugging Face**: los que corren en ZeroGPU limitan por IP y el
  Space oficial puede estar en `RUNTIME_ERROR`. Si el primer intento agota cupo, no se
  insiste: se pasa a local.
- **URL larga = más módulos = más difícil.** Si el destino lo permite, acortar la URL
  antes de generar; 33 módulos con arte es el límite práctico.
- **Nunca invertido** (claro sobre oscuro): falla en muchos móviles aunque el lector de
  escritorio lo acepte.
- **Corrección H y margen 4 siempre**: el arte ya se come módulos, no hay margen para
  bajar el nivel de corrección.
- **Un paramétrico que no lee casi siempre es geometría, no diseño.** Antes de rehacer el
  arte, comprobar en este orden: módulos contiguos, lienzo exacto sin resto, contraste ≥7:1
  del par módulo/fondo. Los tres se comprueban decodificando, no mirando.
- **Escribir el generador a un fichero** y ejecutarlo; los heredoc largos de terminal
  pueden quedar bloqueados por el guardián de ciclo de vida.

## Verificación mínima antes de entregar

```
zxingcpp.read_barcode(Image.open(salida)).text == url
```

Se comprueba a tamaño completo y **al 50 %, 33 % y 25 %** (el 25 % es tarjeta de visita
impresa). Y se comprueba también **el recorte del QR solo**: si el cartel lee y el recorte no,
el fallo está en la geometría del recorte, no en el arte.

Cuando haga falta saber si el arte se percibe —no solo si el código lee—, un modelo de visión
local sirve y no gasta cupo: `ollama pull moondream` (1,7 GB) y una petición a
`http://127.0.0.1:11434/api/generate` con la imagen en base64. La prueba es que describa el
motivo sin que se lo nombres («¿qué hay dibujado dentro del QR?»). Si dice «ningún dibujo»,
no está.

Si no hay `zxing-cpp` instalado: `pip install zxing-cpp` (wheel con librería incluida,
no necesita `libzbar` ni permisos de sistema).
