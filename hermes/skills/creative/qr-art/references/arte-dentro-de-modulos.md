# Arte dentro de los módulos: parámetros medidos

Todo lo de aquí está comprobado decodificando, no mirando. La pregunta que responde: *¿cuánto
dibujo cabe dentro de los módulos oscuros sin que el código muera?*

## El mecanismo, primero

El lector muestrea el **centro** de cada módulo. De ahí salen las tres consecuencias:

1. Un punto claro en el centro apaga el módulo aunque el resto esté oscuro.
2. Un trazo que cruza varios módulos invalida **una palabra de código por módulo tocado**, no
   una por trazo: el daño se multiplica.
3. El presupuesto real es de palabras de código (30 % con corrección H), no de píxeles.
   Dañar poco en muchos módulos dispersos cuesta menos que dañar mucho en pocos.

## Tabla de límites (con URL de 33 módulos, EC H)

| Recurso | Límite | Decodifica |
|---|---|---|
| glifo claro centrado en el módulo | 0 % | nunca |
| trazos claros (papel) cruzando módulos | 12 % cobertura | zxing no, cv2 sí → no vale |
| muescas de esquina, 22 % del radio de celda | 30 % de módulos | ambos sí |
| mismas muescas | 45 % de módulos | cv2 no |
| módulos con esquinas redondeadas (radio 0,30·celda) | cualquiera | zxing no en el recorte |
| medallón central opaco | radio ≤ 3 celdas | ambos sí a 100 %, 50 % y 33 % |
| medallón, radio 3,4 celdas | — | inestable: a veces sí, a veces no |

Regla práctica: dejar **un** recurso grande (medallón) o **un** recurso distribuido (muescas),
y no los dos al máximo. Cuando una prueba pasa en un lector y falla en el otro, aún no está.

## Muescas de esquina (el truco que sí funciona)

Cada módulo oscuro es un cuadrado completo; en el 30 % de ellos se recorta un cuarto de
círculo de papel en **una** esquina, rotando la esquina según la posición para que la textura
no forme rayas.

```python
d.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=BASE)      # módulo entero: obligatorio
if (x * 31 + y * 17) % 100 < 30:                                    # 30 % de los módulos
    nr = int(CELL * 0.22)
    e = (x + y) % 4
    if   e == 0: d.pieslice([px, py, px + 2*nr, py + 2*nr], 180, 270, fill=PAPEL)
    elif e == 1: d.pieslice([px + CELL-2*nr, py, px + CELL, py + 2*nr], 270, 360, fill=PAPEL)
    elif e == 2: d.pieslice([px + CELL-2*nr, py + CELL-2*nr, px + CELL, py + CELL], 0, 90, fill=PAPEL)
    else:        d.pieslice([px, py + CELL-2*nr, px + 2*nr, py + CELL], 90, 180, fill=PAPEL)
```

El hash `(x*31 + y*17) % 100` reparte las muescas sin patrón visible y es determinista: el
mismo QR da la misma textura en cada regeneración.

## Medallón central (logo)

Círculo de papel con aro de acento, radio ≈ 3 celdas, y dentro un dibujo a línea. Es el patrón
que usan los QR de marca: la corrección H reconstruye la zona central. A partir de 3,4 celdas
la lectura se vuelve intermitente; no se entrega nada que funcione «a veces».

Pero el medallón de papel es **un agujero en la tinta**: se lee como logo pegado encima, no
como arte dentro del código. Cuando el encargo es «arte dentro del QR», el icono macizo del
apartado siguiente gana y además se lee mejor.

## Icono macizo en tono medio (la técnica que sí se ve)

En vez de recortar papel o añadir un logo, se **dibuja una silueta sólida en un tono más claro
que el módulo pero aún oscuro**, encima de la masa de módulos. El módulo conserva su base oscura
y el lector sigue muestreando oscuro; el ojo, en cambio, ve la forma.

```python
TONO = "#C08560"      # claro para el ojo, oscuro para el escáner; #A8442A si se quiere sobrio
d.pieslice([cx-r, cy-r, cx+r, cy+r], 180, 360, fill=TONO)          # cúpula
d.rectangle([cx-r, cy, cx+r, cy+int(r*0.55)], fill=TONO)           # cuello
w = max(6, int(CELL * 0.26))
d.line([...], fill=TONO, width=w)                                   # antenas, trazo grueso
d.ellipse([...], fill=BASE)                                         # ojos recortados en BASE
```

Parámetros medidos: `r = 4,2·CELL`, trazo `0,26·CELL`, icono centrado. Verificado con zxing y
cv2 al 100 %, 50 %, 33 % y **25 %** — pasa en los cuatro. Por encima de 4,5 celdas empieza a
comerse la zona de datos útil.

Dos tonos, dos caracteres: `#C08560` se ve a la primera (es el que se entrega por defecto);
`#A8442A` es más sobrio y más de marca, pero el dibujo se intuye en vez de verse. Se ofrecen
los dos y se dice la diferencia, no se elige por el usuario.

## Iconos de píxeles (sustituir módulos 1:1)

Alternativa: pintar el icono cambiando el valor de los módulos en la matriz. Es arte hecho
del propio código, pero cuesta caro y es menos visible que el icono macizo.

| Configuración | Módulos alterados | Resultado |
|---|---|---|
| androide 9×9 en el centro | 40 | ambos lectores OK hasta el 33 % |
| androide + símbolo de código 7×7 | 56 | ambos OK hasta el 33 % |
| androide + portátil 11×7 | 79 | falla |
| androide + código + llaves | 93 | inestable: pasa unas veces y otras no |
| cuatro iconos | 119 | falla siempre |

Techo práctico: **≈56 módulos**. Por encima, el resultado depende del reparto y no es
reproducible; no se entrega. Y aunque lea, un icono de píxeles sobre masa oscura apenas se
distingue a tamaño de tarjeta: sirve como textura, no como ilustración.


## Arte fuera de la rejilla

Lo que no cabe en el presupuesto va en el cartel: escena a línea (portátil con código,
teclado, móvil con interfaz, androide, llaves `{}`), siempre **fuera** del quiet zone. Nunca
cruzar el margen de 4 módulos: el lector lo necesita limpio para encontrar la rejilla.

## Escala de verificación

```python
for f in (1, 2, 3):
    img.resize((W//f, H//f), Image.LANCZOS).save(f"/tmp/q{f}.png")
    # decodificar /tmp/q{f}.png con zxingcpp Y cv2
```

El cartel completo suele aguantar al 33 %; el QR suelto, al 50 %. Añadir siempre el **25 %**
(tarjeta de visita): si el QR suelto no llega ahí, se sube la celda o se reduce el arte. Si el
recorte del QR falla donde el cartel pasa, el problema está en el recorte (quiet zone comida),
no en el diseño.

## Comprobar que el arte se percibe

Decodificar solo prueba que el código vive. Para saber si el dibujo se ve, se pregunta a un
modelo de visión local que lo describa sin nombrarlo:

```python
import base64, json, urllib.request
img = base64.b64encode(open(ruta, "rb").read()).decode()
req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({"model": "moondream:latest", "prompt": "Describe the image.",
                     "images": [img], "stream": False}).encode(),
    headers={"Content-Type": "application/json"})
print(json.load(urllib.request.urlopen(req, timeout=300))["response"])
```

`ollama pull moondream` son 1,7 GB y no gasta cupo de ningún proveedor. Criterio: si la
descripción nombra el motivo («a small robot head in the center»), está; si dice «no shapes or
symbols drawn inside», no está aunque decodifique perfecto. Con líneas finas pasó exactamente
eso, y con la silueta maciza dejó de pasar.
