---
name: color-palettes
description: "Paletas de color: roles, contraste y armonía en OKLCH."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [design, color, accessibility, oklch]
    category: creative
---

# Paletas de color

## When to Use

- Hay que elegir colores para una web, app, presentación o marca nueva.
- Un diseño «no termina de verse bien» y se sospecha del color, no de la tipografía.
- Hay que comprobar si un texto se lee (contraste) o si una paleta aguanta modo oscuro.
- Llega una paleta de fuera (un reel, una captura, un cliente) y hay que juzgarla o adaptarla.

No se eligen «tres colores que combinen». Se eligen **roles** y luego se les pone color.

## El método, en orden

1. **Roles antes que colores.** Cinco piezas: `fondo`, `superficie`, `tinta`, `tinta suave`
   (metadatos), `acento`. Si el proyecto necesita más, se derivan de la rampa del acento, no se
   inventan tonos nuevos.
2. **La proporción manda: 60 / 30 / 10.** Fondo 60 % del área, superficie y texto 30 %, acento 10 %.
   Una paleta con el acento al 30 % no es una paleta: es una pared pintada.
3. **Un solo color saturado.** Dos neutros (uno claro, uno oscuro) y un acento. Si hay dos acentos,
   se separan por temperatura (cálido/frío) y **nunca comparten superficie**.
4. **Neutros teñidos, no grises.** Al fondo y a la tinta se les da la croma del acento, muy baja
   (0.005-0.04) y con su mismo tono. Eso es lo que hace que un crema, una arena y un gris plata
   parezcan de la misma familia.
5. **Rampas en OKLCH, no en HSL.** En OKLCH la L es perceptualmente uniforme: los pasos se ven
   iguales. En HSL, un amarillo y un azul con la misma L se ven uno clarísimo y otro apagado.
   Rampa estándar de 11 pasos, `50` (0.985) a `950` (0.225), croma máxima hacia el centro y baja en
   los extremos para no sacar pasteles sucios.
6. **El acento casi nunca es texto.** Es relleno, icono, subrayado o cifra grande. El texto encima
   del acento es el neutro oscuro. Cambia el medio, no el color: si el fondo es oscuro, el acento
   claro sí puede ser texto.
7. **Comprobar, no opinar.** Todo par texto/fondo tiene que pasar 4.5:1 (AA) y el principal 7:1
   (AAA). Bordes y elementos de UI, 3:1. El gris de metadatos es el que más falla en la práctica.
8. **Modo oscuro: no se invierte.** Se sube la L de las superficies (0.16-0.24), se baja la croma
   del acento un 15-25 % y se le sube la L un poco. Un acento saturado sobre negro vibra y cansa.

## La teoría, resumida en lo que cambia decisiones

El detalle está en `references/teoria-del-color.md`. Lo que hay que tener presente:

- **El color es relativo** (Albers, Chevreul): el mismo hex se ve distinto según el vecino. Un color
  no se aprueba solo, se aprueba la pareja. El contraste simultáneo es la causa del 90 % de los
  «no sé por qué no se ve».
- **Luminosidad primero** (Itten: contraste claro-oscuro es el más fiable). El tono decora; la L
  resuelve la lectura.
- **Lo saturado pesa más de lo que mide** (Helmholtz–Kohlrausch): por eso el acento va al 10 %.
- **HSL engaña, OKLCH no**: mismos pasos de L se ven iguales. Las rampas se hacen en OKLCH.
- **El significado es convención**, no biología: rojo error, verde éxito, azul enlace. La «psicología
  del color» tiene evidencia débil; se usa convención + forma + texto.
- **8 % de los hombres** no distingue rojo de verde: el color nunca va solo.

## Herramienta

`scripts/palette.py` (sin dependencias):

```bash
python3 scripts/palette.py analizar "#14213D" "#F4EDE0" "#FF6B5B"   # roles, OKLCH y matriz de contraste
python3 scripts/palette.py rampa "#FF6B5B"                          # 11 pasos 50-950
python3 scripts/palette.py comprobar "#F4EDE0" "#14213D"            # pareja suelta
python3 scripts/palette.py exportar "#A8442A" --nombre teja         # variables CSS + Tailwind
python3 scripts/palette.py generar --desde "#A8442A" --nombre teja  # paleta de 5 roles desde el acento
python3 scripts/palette.py generar --desde "#A8442A" --oscuro       # la misma en modo oscuro
```

`generar` construye los cinco roles con L objetivo (fondo .96, superficie .93, tinta .26, tinta suave
.50, acento .52), tiñe los neutros con el tono del acento y **decide si el texto sobre el acento va en
tinta o en papel** según cuál pase 4.5:1. Es el punto de partida; después se ajusta a mano.

`analizar` imprime la matriz completa y marca cada par: `A` AAA, `a` AA, `·` solo texto grande o UI,
espacio = no usable. Ese cuadro es la decisión: si el acento sale en blanco contra el fondo, no es
un color de texto.

## Cómo juzgar una paleta que llega de fuera

1. Pasar cada hex por `analizar` y mirar **L**: si dos colores comparten L (±0.05) y se tocan, no hay
   jerarquía por luminancia y hay que separarlos por otro medio.
2. Mirar **C** del acento: por debajo de 0.08 no es acento, es un neutro con un poco de tinte.
3. Mirar los **tonos**: si el acento está a menos de 20° del fondo, la paleta es monocroma y el
   contraste tiene que venir de la L. Si está a 150-180°, hay tensión: el saturado debe ser pequeño.
4. Comprobar los pares reales que va a usar el diseño, no todos contra todos.
5. Cuando la paleta llega como pareja + tercer color, mirar **de qué lado cae el tercero**: en las
   referencias que circulan, el color añadido es casi siempre el **cálido** que la pareja no tenía
   (naranja, maíz, dorado; H 35-85°). El par fija valor y temperatura; el tercero no arregla la
   legibilidad, arregla el recuerdo. Si el par ya tiene contraste, añadir un color oscuro o frío no
   suma nada: se queda en una lista de colores.

## Errores que se ven en la práctica

- **Tres colores y ningún rol**: dos claros que compiten y un oscuro que no se usa.
- **Acento como texto** sobre el fondo claro: 1.2-2.7:1, se lee mal y no pasa auditoría.
- **Gris puro** junto a colores cálidos: el gris se ve azulado y sucio. Se tiñe.
- **Modo oscuro invertido**: el mismo acento saturado sobre negro, que brilla y cansa.
- **Depender del tono**: daltónico (8 % de los hombres) no distingue rojo de verde. El color nunca
  va solo: etiqueta, icono o forma.
- **Elegir sobre el lienzo blanco**: la paleta se juzga con contenido real dentro, texto y datos,
  no en una fila de cuadrados.

## Cuándo basta la teoría y cuándo hace falta un reel

La teoría da la **estructura**: cuántos colores, con qué L, con qué croma, en qué proporción. Los
reels dan **ideas de tono y de combinación**. Un reel sin teoría produce paletas que se caen al
meter contenido; teoría sin referencias produce paletas correctas y aburridas. Se usan las dos: se
elige la estructura con el método y se busca el acento en las referencias.

## Catálogo de referencia

`references/catalogo-reels.md` recoge doce paletas reales (nov-2026) con sus hex, sus contrastes
calculados y el patrón que comparten. Sirven como **estructura** de partida: se copia la relación
(neutro oscuro / neutro claro / acento de croma alta) y se sustituye el acento por el del proyecto.

Para sacar los hex de un reel o de una captura, el procedimiento está en
`references/extraer-paletas-de-reels.md`: bajar el vídeo con `yt-dlp` en un venv, montar en una sola
imagen las franjas donde está la pila de tarjetas y leerlas de una pasada. El hex que manda es el que
está escrito en la tarjeta; el muestreo del vídeo solo confirma.

Cuando el reel **no trae códigos** —solo cuadraditos de color y maquetas— no hay nada que leer y toca
muestrear: `scripts/reel_a_paleta.py` saca la hoja de contactos y los colores dominantes de una zona
descartando el fondo por tono. Ese hex se entrega como **aproximado** (la compresión mueve 1-3 puntos)
y se dice en el informe.

## Salida

Cuando se propone una paleta, se entrega:

1. Los cinco roles con hex y su contraste contra el fondo.
2. Una rampa 50-950 del acento si el proyecto va a necesitar estados (hover, bordes, fondos suaves).
3. Las variables CSS listas para pegar.
4. Una frase con la intención: «papel cálido, tinta casi negra, teja para lo que hay que mirar».
