# Teoría del color aplicada a interfaces

Lo que hay que saber para **decidir** colores, no para coleccionarlos. Al final, la teoría sirve para
una cosa: poder justificar por qué una paleta funciona y predecir qué va a fallar antes de verlo.

---

## 1. El color no está en el objeto

La luz es un espectro continuo; el ojo tiene tres tipos de conos (sensibles a longitudes cortas,
medias y largas) y el cerebro compara sus señales. De ahí salen tres consecuencias que se notan en
pantalla todos los días:

- **Metamerismo**: dos colores con espectros distintos pueden verse idénticos bajo una luz y distintos
  bajo otra. Un gris que se ve perfecto en tu monitor puede virar en el móvil de otra persona.
- **Constancia del color**: el cerebro descuenta la iluminación. En una foto de una camisa azul bajo
  luz cálida seguimos viendo «azul». En una web no hay contexto de escena, así que el color *es* lo
  que el vecino le hace parecer.
- **Oponencia** (Hering): el sistema visual procesa pares antagonistas —claro/oscuro, rojo/verde,
  azul/amarillo—. Por eso los complementarios juntos producen vibración y por eso un acento saturado
  sobre su complementario «zumba» en los bordes.

**Consecuencia práctica:** ningún color se juzga solo. Se juzga la pareja y el área que ocupa.

---

## 2. Los tres ejes, y por qué HSL engaña

Todo color se describe con tres dimensiones:

| Eje | Qué es | En CSS |
|---|---|---|
| **Tono** (hue) | la familia: rojo, verde, azul | ángulo 0-360° |
| **Croma / saturación** | cuánto se aparta del gris | 0 a ~0.37 en OKLCH |
| **Luminosidad / valor** | cuánta luz devuelve | 0 a 1 |

- **HSL** es cómodo y **mentiroso**: su `L` es una media aritmética, no perceptiva. `hsl(60 100% 50%)`
  (amarillo) y `hsl(240 100% 50%)` (azul) comparten L y uno se ve clarísimo y el otro casi negro. Por
  eso las paletas hechas en HSL salen con agujeros: los pasos no se ven iguales.
- **Munsell** (1905) ordena el color por *value* y *chroma* percibidos con escalas medidas por
  personas. Sirve para nombrar («5R 4/12») y sigue siendo la referencia en ciencia del color.
- **OKLCH** es el estándar práctico actual en CSS: la L sí es perceptualmente uniforme y la croma es
  predecible. Una rampa con pasos iguales de L se ve como pasos iguales. Todo el método de esta skill
  se construye ahí.

**Consecuencia práctica:** si dos colores tienen la misma L en OKLCH y se tocan, no hay jerarquía por
luminosidad; hay que separarlos por croma, por tono o con una línea.

---

## 3. Los siete contrastes de Itten (1961)

Itten ordenó las formas en que dos colores pueden contrastar. Los tres primeros son los que se usan
conscientemente; los cuatro últimos son los que se ignoran y luego se sufren.

1. **De tono**: rojo contra azul. Fuerte, agresivo si ambos están saturados.
2. **Claro-oscuro**: el más legible y el más fiable. Es el que resuelve el texto.
3. **Frío-cálido**: naranja contra azul. Tensión sin necesidad de contraste de valor.
4. **Complementario**: el par opuesto. Máxima vibración; cansa en áreas grandes.
5. **De saturación**: un color puro contra uno apagado del mismo tono. Base de las paletas «elegantes».
6. **Simultáneo**: el vecino cambia el color percibido. Un gris medio se ve oscuro sobre blanco y
   claro sobre negro. **Este es el que rompe las paletas en pantalla.**
7. **De extensión**: la cantidad importa. Un amarillo pequeño se equilibra con un violeta grande;
   al revés, el amarillo domina.

**Consecuencia práctica:** el 6 y el 7 son los que justifican el 60/30/10 y la comprobación de pares
reales en vez de la lista de colores.

---

## 4. Albers y Chevreul: el color es el más relativo de los medios

Chevreul (1839) describió el **contraste simultáneo** trabajando con tintes: dos colores yuxtapuestos
se empujan al complementario. Albers (*Interaction of Color*, 1963) lo convirtió en ejercicios: el
mismo gris parece dos grises distintos según el fondo; un color puede parecer dos.

En interfaces esto se ve en tres sitios:

- Un **borde gris** que se ve bien sobre el fondo claro y desaparece sobre la tarjeta.
- Una **tinta secundaria** que funciona en el párrafo y se lava dentro de un bloque de color.
- Un **acento** que parece apagado cuando está rodeado de neutros y estridente cuando toca su
  complementario.

**Consecuencia práctica:** cada color de la paleta se valida **en su superficie real**, no contra
blanco. Por eso `palette.py analizar` devuelve una matriz y no una lista.

---

## 5. Helmholtz–Kohlrausch: lo saturado parece más claro

Un color muy saturado se percibe más luminoso de lo que su luminancia física indica, sobre todo en
rojos y azules. Efecto medido y con nombre desde el siglo XIX.

**Consecuencia práctica:** un acento de croma 0.20 «pesa» mucho más de lo que mide su L. Por eso el
acento va al 10 % del área: al 30 % deja de ser acento y se convierte en el color del sitio. Y por eso
un lima `#C6F432` (C 0.208) solo funciona sobre negro: sobre blanco deslumbra y no deja leer.

---

## 6. Proporción: el 60/30/10

La regla viene del interiorismo (60 % dominante, 30 % secundario, 10 % acento) y en pantalla se
traduce así:

- **60 %** fondo: el papel del sitio.
- **30 %** superficies, bloques y texto: donde vive el contenido.
- **10 %** acento: lo que hay que mirar.

No es una ley física, es una proporción de **área visible**. Una web con el acento al 25 % se lee como
«web morada», no como «web con acento morado». Si el acento tiene que ocupar mucho —una cabecera
entera—, se baja la croma para que el área compense.

---

## 7. Temperatura y significado: usar convención, no mitos

- **Convenciones reales**: rojo = error/peligro en formularios, verde = éxito, azul = enlace y
  confianza corporativa, ámbar = advertencia. Son acuerdos culturales, no biología, pero están tan
  extendidos que romperlos cuesta.
- **«Psicología del color»**: la evidencia de que un color produzca una emoción concreta es débil y
  depende de cultura, contexto y marca. Lo que sí está medido es que el color **modula la atención** y
  la percepción de temperatura o peso, no que «el azul transmita confianza» por sí mismo.
- **Cultura**: el blanco es luto en partes de Asia; el verde es sagrado en algunos contextos; el
  amarillo tiene connotaciones muy distintas en Europa y en Latinoamérica. Si el producto es bilingüe,
  se comprueba el acento en los dos mercados.

**Consecuencia práctica:** el significado se elige por convención y se refuerza con forma, icono y
texto. El color solo no carga el mensaje.

---

## 8. Accesibilidad: no depender del tono

- **Prevalencia**: aproximadamente **1 de cada 12 hombres (8 %)** y **1 de cada 200 mujeres** tiene
  alguna deficiencia de visión del color. Los tipos más comunes son protanopia/deuteranopia (rojo-verde)
  y, mucho menos frecuente, tritanopia (azul-amarillo).
- **Contraste**: WCAG 2.2 pide **4.5:1** para texto normal, **3:1** para texto grande (≥24 px o ≥18.66 px
  en negrita) y **3:1** para componentes de UI y bordes. AAA sube a 7:1.
- **APCA** (Accessible Perceptual Contrast Algorithm) modela mejor la percepción —depende del tamaño y
  del peso de la letra— pero todavía no es norma; se usa como segunda opinión, no como criterio único.
- **Nunca solo color**: un error de formulario no puede ser «el borde rojo»; lleva texto, icono o
  posición. Un gráfico con dos series necesita trazo distinto, no solo dos colores.

---

## 9. Cómo lo resuelven los sistemas grandes

- **Material 3**: de un color fuente genera cinco paletas tonales, cada una con **13 tonos** de
  luminosidad (0, 10, 20… 100) y asigna roles (primary, on-primary, surface, outline…). La clave es
  que **los roles son fijos y el tono cambia** con el modo claro/oscuro.
- **Radix Colors**: 12 pasos por escala con una función clara — 1-2 fondos, 3-5 superficies, 6-8
  bordes, 9-10 rellenos sólidos, 11-12 texto. Es la traducción más útil de «rampa» a «para qué sirve
  cada paso».
- **Tailwind**: 50-950, más simple y sin semántica; obliga a decidir los roles a mano.

**Consecuencia práctica:** una paleta de proyecto son **5 roles y, si hace falta, una rampa de 11
pasos del acento** para estados. No 40 colores.

---

## 10. Modo oscuro no es invertir

- Las superficies no se van a negro puro: `#0B0B0C`–`#1A1A1C`. El negro puro sobre pantalla OLED
  produce halos al desplazar y aplana la jerarquía.
- La **croma baja** al pasar a oscuro: un acento saturado sobre negro vibra y cansa. Se baja un 15-25 %
  y se sube la L un poco para compensar.
- El **texto no es blanco puro** sobre negro (19:1 deslumbra): se usa un gris cálido o frío en L 0.93.
- Las **sombras** dejan de funcionar; la elevación se marca con L de superficie, no con `box-shadow`.

---

## 11. Procedimiento para construir una paleta desde cero

1. **Intención en una frase.** «Papel cálido, tinta casi negra, teja para lo que hay que mirar».
2. **Elegir el acento por significado y contexto**, no por gusto: qué tiene que destacar y en qué
   cultura se va a ver.
3. **Fijar el modo** (claro u oscuro) y los objetivos de L: fondo 0.96, superficie 0.93, tinta 0.26,
   tinta suave 0.52, acento 0.52 (claro) / 0.70 (oscuro).
4. **Teñir los neutros** con el tono del acento y croma 0.008-0.03. Nunca gris puro al lado de un
   color cálido.
5. **Comprobar los pares reales**: tinta/fondo ≥ 7, tinta suave/fondo ≥ 4.5, acento como relleno con
   tinta encima ≥ 4.5.
6. **Rampa del acento** 50-950 en OKLCH con la croma máxima hacia el centro.
7. **Probar con contenido dentro**: un titular largo, metadatos, un botón, un estado de error, una
   tabla. La paleta se juzga con texto real.
8. **Modo oscuro**: repetir 3-5 con L y croma ajustados, nunca invirtiendo.

```bash
python3 scripts/palette.py generar --desde "#A8442A"            # paleta clara desde un acento
python3 scripts/palette.py generar --desde "#A8442A" --oscuro   # variante oscura
python3 scripts/palette.py analizar "#F6F3EC" "#2A241E" "#A8442A"
```

---

## 12. Mitos que conviene soltar

- **«Los complementarios siempre combinan»**: juntos y saturados vibran; en áreas grandes cansan. Se
  usan con uno de los dos apagado o en proporción muy distinta.
- **«60/30/10 es una ley»**: es una proporción de área, no una fórmula. Un acento al 10 % con croma
  0.03 no se ve.
- **«El negro y el blanco puros son neutros»**: el negro puro aplana, el blanco puro deslumbra. Casi
  todas las buenas paletas usan un casi-negro y un casi-blanco teñidos.
- **«Más colores = más rico»**: la riqueza viene de la rampa y de la tipografía, no de sumar tonos.
- **«El color transmite emociones universales»**: transmite convenciones y atención. La emoción la
  pone el conjunto.

---

## Fuentes

- Johannes Itten, *The Art of Color* / *Elements of Color* — los siete contrastes.
- Josef Albers, *Interaction of Color* (1963) — relatividad y contraste simultáneo.
- Michel Eugène Chevreul, *De la loi du contraste simultané des couleurs* (1839).
- Albert Munsell, *A Color Notation* (1905) — hue, value, chroma.
- W3C, WCAG 2.2, criterio 1.4.3 *Contrast (Minimum)* — https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- APCA, *APCA in a Nutshell* — https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell.html
- Material Design 3, *How the color system works* — https://m3.material.io/styles/color/system/how-the-system-works
- Radix Colors — https://www.radix-ui.com/colors
- Colour Blind Awareness — prevalencia 1 de 12 hombres — https://colourblindawareness.org/colour-blindness
- Helmholtz–Kohlrausch effect — https://en.wikipedia.org/wiki/Helmholtz%E2%80%93Kohlrausch_effect
