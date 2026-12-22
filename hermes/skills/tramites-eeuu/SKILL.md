---
name: tramites-eeuu
description: "Trámites de EE. UU.: SSA, USCIS, asilo y registros."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ssa, uscis, tramites, registros, inmigracion]
    category: departments
    requires_toolsets: [web, terminal]
---

# Trámites de EE. UU. (SSA, USCIS, registros oficiales)

## When to Use

- «No me ha llegado la tarjeta del Social», «¿dónde llamo?», «¿qué formulario es?»
- Cualquier gestión federal o estatal que bloquea trabajo, banco o impuestos: SSN, EAD, green card,
  licencia de conducir, cambio de dirección.
- Comprobar si una persona o una empresa existe en un registro público (colegio profesional,
  licencias, Sunbiz).

## Regla de oro: la fuente es la agencia, no el artículo

Los artículos de «el Gobierno da X gratis» suelen ser ciertos en el fondo y falsos en lo que importa:
la página oficial existe, pero el recurso está congelado desde hace quince años. **Se abre la fuente
primaria antes de recomendarla** y se mira la fecha del contenido y del propio recurso.

Caso que fija la regla: USA Learns (`usalearns.org`) es real, gratis y financiado por el Departamento de
Educación, pero su interfaz es de 2008 y su material llega a intermedio bajo. La noticia era verdad y
la recomendación era mala. Para Jorge, que ya trabaja en inglés, lo útil era otra cosa: **Mango
Languages con el carnet de la biblioteca de Miami-Dade**, VOA Learning English y hablar con una IA por voz.

## Procedimiento para cualquier agencia

1. **Localizar la página del trámite, no la del organismo.** El plazo oficial casi siempre está en una
   página de «frequently asked questions» o en la del formulario, no en la portada.
2. **Apuntar tres cosas antes de llamar o escribir**: el nombre exacto del formulario, el plazo que la
   agencia publica y el canal que la agencia reconoce para casos individuales (teléfono, cita,
   formulario web). Un correo genérico de soporte no es un canal de caso.
3. **Preparar la llamada con una pregunta que se pueda contestar con un dato**: estado del trámite,
   dirección de envío, si está retenido. No «¿qué pasa con mi caso?».
4. **Pedir siempre lo mismo**, para que la respuesta sirva: ¿se emitió?, ¿a qué dirección?, ¿está
   retenido por verificación de otra agencia?
5. **Dejar rastro por escrito** de lo que se pueda: número de caso, fecha de la cita, resguardo. Si
   luego hay que reclamar, eso es la prueba.

## La tarjeta del Social Security (SSN)

- **Plazo oficial: 14 días** desde que se recibe el documento de inmigración o desde la cita. Pasado
  ese plazo, la propia agencia manda contactar con la oficina local — no hay que esperar más.
- **Teléfono: 1-800-772-1213**, lunes a viernes, 7:00–19:00 (TTY 1-800-325-0778). A las 7:00 entra
  mejor; por la tarde la espera es larga.
- **Guion de la llamada** (una sola pregunta, tres respuestas que se piden):
  «I applied for a Social Security card at the Miami office on <fecha>. I was told it would arrive in
  about ten days and it hasn't. Can you check the status of my application and confirm the mailing
  address you have on file?» Y que contesten: emitida / pendiente / devuelta, a qué dirección, y si está
  retenida por verificación de inmigración (sistema SAVE).
- **La dirección mal escrita es la causa más común**: la tarjeta vuelve y nadie avisa. Se coteja calle,
  número y apartamento antes de colgar.
- **Si se emitió y se perdió: duplicado gratis** con el formulario SS-5, en persona el mismo día. Nadie
  debe cobrar por esto. El duplicado online exige licencia de conducir o ID estatal de EE. UU. y
  dirección en el país.
- **Formulario de contacto por escrito: `https://secure.ssa.gov/emailus/EmailUs.action`.** Existe y
  responde, pero es soporte general: sirve para **dejar constancia con fecha**, no para resolver el
  caso (la respuesta típica es «llame»). No hay correo por oficina. En ese formulario no se mandan
  números de documento ni datos de inmigración: nombre, fecha de nacimiento, teléfono y dirección bastan
  para que localicen el trámite.
- **En persona**: cita en `ssa.gov/locator` con el código postal. Lunes por la mañana es el peor día de
  la semana; martes o miércoles, mejor. Se lleva pasaporte, documento de inmigración y el resguardo de
  la cita original.

### Para qué hace falta y para qué no

- **I-9**: la tarjeta del Social **no** es obligatoria para verificar identidad y autorización; con
  otros documentos de la lista se completa, salvo que la empresa use E-Verify.
- **Nómina y 1099**: el **número** sí hace falta, para el W-4 y para que el pagador emita el 1099. Si el
  número no llega antes de enero, el problema deja de ser administrativo y pasa a ser fiscal.
- Por eso en la cita se pide el número el mismo día, aunque la tarjeta tarde semanas: el número llega
  antes que el plástico.

## Comprobar a una persona o empresa en un registro público

Cuando la pregunta es «¿existe fulano como abogado/médico/empresa contratista?», se responde con el
registro oficial y con un número, no con un directorio comercial. Recetas (Colegio de Abogados de
Florida, licencias DBPR, Sunbiz) en `references/registros-publicos.md`.

Reglas que valen para todos:

- **La ortografía decide el resultado.** «Gonzales» y «Gonzalez» son búsquedas distintas: se prueban las
  dos y se dice cuál se usó. Un «no hay resultados» con una tilde o una letra de diferencia no es un no.
- **Distinguir coincidencia exacta de «suena parecido».** Varios buscadores devuelven por fonética
  cuando no hay exacta; el total incluye homónimos y hay que leer el aviso, no solo el número.
- **Se entrega con número identificador** (colegiado, licencia, documento) y con la fecha de consulta,
  porque es lo que permite volver a comprobarlo.
- **Un directorio comercial no es un registro.** Avvo, Martindale o ZoomInfo sirven para descubrir un
  nombre; la existencia se confirma en el colegio o en la agencia.

### Abogado de inmigración: qué prueba la licencia y qué no

- **Inmigración es derecho federal**: un abogado admitido en cualquier estado puede llevar un caso en la
  corte de inmigración de Miami. No estar en el Colegio de Florida no lo descalifica — pero tiene que
  poder decir en qué estado está admitido y su número de colegiado, que se comprueba en el buscador de
  ese colegio estatal.
- **«Esq.» no es un título habilitante y los seguidores no son credenciales.** Un perfil de red social
  con «immigration lawyer» en la bio no dice nada: la pregunta es estado y número, o el roster si no es
  abogado.
- **Si no es abogado**, tiene que ser representante acreditado por el DOJ y figurar en el roster de
  organizaciones reconocidas y representantes acreditados del EOIR.
- **Señal de alarma**: despacho que solo existe en una red social y en el mensaje privado, sin dirección
  física ni teléfono; y el notario cobrando por asesoría legal (Fla. Stat. 454.23).

## Caso de asilo (I-589 / corte de inmigración)

Cuando alguien de la familia prepara una solicitud de asilo, el trabajo es de **organización y prueba**,
no de opinión: ordenar la historia, fechar cada hecho y decir con qué documento se prueba. Método completo
—estructura de la narrativa, índice de anexos por bloques, fuentes documentales cubanas y errores que
hunden la credibilidad— en `references/caso-asilo.md`.

Reglas que van siempre en la respuesta:

- **No soy abogado y esto no es asesoría legal.** Se dice en la primera respuesta y en cada entrega, sin
  que haga falta que el usuario lo pregunte. El documento se entrega como material para el abogado.
- **Los plazos son la parte que pierde casos**: un año desde la entrada para el I-589 (8 CFR 208.4),
  cambio de dirección ante la corte en 5 días (EOIR-33) y orden de deportación en ausencia si no se
  comparece.
- **La primera comparecencia resuelve forma, no fondo**: solicitud radicada, dirección, representación e
  intérprete. Hay que llegar con eso cerrado.
- **Representación gratuita o de bajo costo** en Miami: Americans for Immigrant Justice, (305) 573-1106;
  Catholic Legal Services. Los **notarios no pueden dar asesoría legal** (Fla. Stat. 454.23).
- **Las reglas y las cuotas de inmigración cambian**: verificar la página oficial del formulario el mismo
  día de presentar, no un artículo de hace dos años.

## Pitfalls

- **No dar por hecho que un plazo se cumple solo.** «Me dijeron diez días» no es el plazo oficial: se
  busca el que publica la agencia y se compara con la fecha del trámite.
- **El trámite olvidado caduca.** Los borradores de portales (Taleo y compañía) y las citas sin usar se
  pierden; lo que se dejó «para cuando llegue el documento» se retoma con fecha.
- **No mezclar tarjeta con número.** La tarjeta es un plástico que se repone gratis; el número es el
  dato que bloquea nómina e impuestos.
- **Las páginas del Gobierno se mueven.** Antes de citar una URL, comprobar que responde 200 y que el
  contenido es el del trámite, no una redirección a la portada.
