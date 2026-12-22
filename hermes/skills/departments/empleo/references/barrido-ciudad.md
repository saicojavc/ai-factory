# Barrido de una ciudad: encontrar empresas y sus vacantes

Cuando la petición es «búscame empresas en Miami que hagan móvil» —o «en toda la ciudad, no solo un
barrio»— el trabajo son dos barridos y un cruce. El primero da **quién existe**; el segundo, **quién
contrata hoy**. Ninguno de los dos sirve solo: el mapa devuelve agencias y landings SEO, los tablones
devuelven empresas que no tienen oficina en la ciudad.

## 1. Places API por zonas (quién existe)

`GOOGLE_MAPS_API_KEY` en `~/.hermes/.env`, endpoint nuevo:

```
POST https://places.googleapis.com/v1/places:searchText
X-Goog-Api-Key: <clave>
X-Goog-FieldMask: places.displayName,places.formattedAddress,places.websiteUri,places.internationalPhoneNumber
{"textQuery": "mobile app development company in Brickell Miami", "maxResultCount": 20}
```

- **Cruzar zonas × términos, no una consulta por ciudad.** Diez zonas (Brickell, Downtown, Miami Beach,
  Doral, Coral Gables, Wynwood, Aventura, Kendall, Sunny Isles, Design District) por cuatro términos
  (mobile app development, software development, flutter, android) dieron **216 empresas únicas** de
  las que 196 tenían web. Una sola consulta «Miami» devuelve las mismas diez agencias de siempre.
- **Deduplicar por dominio**, guardando en qué zonas apareció cada una: una agencia con landing por
  barrio sale cuatro veces con cuatro direcciones distintas.
- Pausa de ~0,4 s entre llamadas; el cupo gratuito son 5.000 al mes y este barrido gasta 40.

## 2. Filtro HTTP del listado (quién sigue vivo)

Antes de perfilar nada, pedir la portada de cada dominio con `timeout=12` y guardar título, menciones
de stack (`android`, `kotlin`, `flutter`, `ios`, `swift`, `react native`), enlaces que contengan
`career|jobs|join|empleo` y presencia de ATS en el HTML
(`boards.greenhouse.io`, `jobs.lever.co`, `jobs.ashbyhq.com`, `apply.workable.com`, `ats.rippling.com`,
`*.teamtailor.com`, `recruitee.com`, `breezy.hr`, `smartrecruiters`, `workday`, `icims`, `bamboohr`).
Con 10 hilos tarda ~4 minutos para 196 dominios. Medido: 174 vivas, 100 declaraban móvil, **solo 7
con ATS**.

Lo que ese filtro descarta y no hay que lamentar:
- **Landing SEO de agencia offshore.** Se delata por el teléfono (prefijo de otra ciudad o de otro país)
  y por la distancia real de la dirección frente al barrio que anuncia.
- **Dominio reciclado.** Apex que sirve casino, apuestas o spam en otro idioma: la empresa cerró. Se
  anota descartada con la fecha del último rastreo propio (Wayback) y no se escribe.
- **Suite compartida.** Seis fichas con «Suite 2201» y un proveedor de espacios en la misma dirección
  son buzones con recepción, no oficinas.

## 3. Tablones por ciudad y stack (quién contrata hoy)

La fuente con más rendimiento no es el ATS de cada empresa, es el agregado por ciudad y tecnología:

- **Built In**: `https://builtin.com/jobs/<ciudad>/dev-engineering/android` — 25 tarjetas activas para
  Miami, cada una con el slug de la empresa (`/company/<slug>`) y el título. Se parsea el HTML con
  `re.split(r'data-id="job-card"', html)` y de cada bloque se sacan slug y título. Filtrar después a
  mano: la mitad son multinacionales que listan la ciudad como punto de contratación.
- **Variantes**: `/ios`, `/senior`, `/entry-level`, `/remote/<ciudad>/...`.
- **Búsquedas por ATS en el índice**: `site:job-boards.greenhouse.io "Miami" android engineer` y
  `site:jobs.ashbyhq.com Miami mobile engineer`.
- **Búsqueda por título + ciudad** para lo que no está en agregados: `"android developer" jobs Miami`,
  `"flutter developer" Miami job`.

**Adivinar tokens de ATS no rinde.** Probar 45 nombres plausibles contra las APIs de Greenhouse, Lever
y Ashby devolvió 8 tablones y **cero vacantes móviles**: el token rara vez coincide con el nombre
comercial. Solo se usa cuando ya se conoce el token por el HTML de su página de empleo.

## 4. Verificar el portal antes de recomendarlo

Pedir la URL de empleo y leer el **código de estado**, que significa cosas distintas:

| Código | Significado | Acción |
|---|---|---|
| **200** | portal vivo | vale, se anota |
| **403** | vivo pero protegido (Cloudflare) | vale; se busca la vacante por índice, no por `curl` |
| **404** | esa URL no existe, puede existir otra | buscar el enlace real en la portada (`grep -oE 'href="[^"]*career[^"]*"'`) |
| **500 / 520** | su web está rota | es un dato para escribir al fundador, no un portal |
| **301 a otro dominio** | la empresa fue **adquirida** | el empleo se decide en el ATS del grupo |

## 5. Entregar en dos tramos

1. **Vacantes abiertas hoy** con empresa, puesto, ciudad y enlace.
2. **Empresas de la ciudad con portal vivo** (producto propio primero, agencias después), con la
   advertencia de cuáles son offshore con dirección comercial.

Y decir en la primera línea cuántas se revisaron y cuántas quedaron, porque el número es el que
justifica el listado: «216 empresas encontradas, 174 vivas, 25 vacantes Android abiertas hoy».

## Ficheros que deja

`data/places-<ciudad>.json` (crudo), `data/places-<ciudad>-scan.json` (con estado, stack, ATS),
`data/ats-<ciudad>.json` (barrido de ATS) y el dossier `data/<ciudad>-barrido-<fecha>.md`.
Los scripts viven en `~/.hermes/scripts/` (`places_miami.py`, `scan_miami.py`, `ats_sweep.py`,
`careers_check.py`) y se reutilizan cambiando zonas y términos.
