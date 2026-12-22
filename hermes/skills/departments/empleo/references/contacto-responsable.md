# Escribir al responsable de la contratación (no a la oferta genérica)

Cuando Jorge ya aplicó (o va a aplicar) y quiere dirigirse a la persona que decide o al
reclutador, no al formulario. Un mensaje directo pesa más que otra postulación.

## 1. Encontrar a la persona (LinkedIn primero)

- Buscar `"<título del puesto>" "<empresa>"` en `site:linkedin.com` o con el buscador interno
  (con sesión ve más). Los titulares reales: *Help Desk Manager*, *Manager, Desktop Support*,
  *Director of IT*, *Executive Director, IT Client Success*, *Sr. Recruiter*, *AVP Talent
  Acquisition*.
- Dos objetivos por vacante: **el gestor del equipo** (decide) y **un reclutador** (mueve el
  proceso). No escribir a cinco.
- Si el email no se ve en LinkedIn, buscar el directorio público de la institución.

## 2. El correo real sale del directorio, no de inventar el patrón

En universidades y organismos públicos hay directorio con correo oficial:

- Miami (UM): `https://people.miami.edu/search/search-results.html?q=<Nombre>` → perfil
  `people.miami.edu/profile/<hash>` con `mailto:` y el cargo exacto. La búsqueda del sitio
devuelve mucho ruido: abrir el perfil que lleve el nombre.
- El formato NO es fiable por intuición: la ficha de *Stacy E. Ramos* (Manager, Help Desk —
  Central) da **s.ramos4@miami.edu**, no `sramos@miami.edu` ni `s.ramos@`. Si se adivina, se
  rebota o se escribe a otra persona.
- Las listas por departamento (`people.miami.edu/administration/information-technology/`)
  cargan por lotes con un botón *LOAD MORE*; en el HTML los correos van en entidades
  hexadecimalas UTF-16, pero en `document.body.innerText` (browser) salen legibles.

## 3. Verificar el dominio antes de escribir

- `curl -sL -o /dev/null -w "%{http_code}" https://rdap.verisign.com/com/v1/domain/<dominio>`:
  **404 = no registrado** (dirección imposible); 200 = existe.
- `dig +short MX <dominio>`: sin MX no hay buzón; MX de Google Workspace es señal de correo real.
- Un dominio que no resuelve en DNS o que no está en RDAP es **errata o suplantación** (p. ej.
  `trylogyed.com` frente al real `trilogyed.com`). Antes de creer una dirección rara, comprobar
  el TLD y la «i» que falta; si la empresa cambió de dueño (Trilogy → 2U → edX), el dominio viejo
  puede estar vivo solo para el correo aunque la web dé 503.
- Si el remitente escribe desde un dominio que no existe, responder en el hilo no llega: mandar
  correo nuevo al dominio correcto y confirmar en el texto «solo para verificar, ¿sigue en
  <empresa>?».

## 4. El mensaje

- LinkedIn: nota de conexión ≤300 caracteres con **título del puesto + requisición** y una
  prueba de encaje.
- Correo: asunto con el título del puesto (y nº de requisición si lo hay), 5-6 líneas, texto
  plano, sin ganchos. Mencionar a quién recomendó (si fue el caso).
- Adjuntar CV solo si lo piden, o tras su respuesta.
- Primer contacto: no pedir plaza, pedir la conversación («¿es usted la persona adecuada o me
  puede orientar?»).

## Límites

- No mandar SSN, cuenta bancaria, documentos de identidad ni pagar «formaciones» antes de una
  oferta por escrito.
- Un gestor y un reclutador por vacante; nada de correos masivos a toda la plantilla.
