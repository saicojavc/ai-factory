# Registro Represores Cubanos (FHRC)

Base de datos pública de funcionarios y agentes acusados de represión, consultable por API. Es la fuente
que evita responder de memoria con nombres inventados.

## API

```
https://data.represorescubanos.com/general
https://data.represorescubanos.com/repressor/filter?country_id=1&provinces_id=9&municipalities_id=&name=&lastname=&nickname=&number_plate=&institution_catalog_id=&campus_catalog_id=&repressor_type_id=&day=&month=&year=&event_id=&people_id=&is_identifies=Identificado
```

- `/general` → `data.municipalities`, `institutions`, `campus`, `provincies`, `countries`: los catálogos
  para traducir `id` a nombre.
- `/repressor/filter?...` → `data.repressors` (lista completa de campos, incluido `physical_description`
  con la ficha entera) y `meta`.
- Ficha en la web: `represorescubanos.com/repressor-detail/<id>`.

## Cómo consultarlo sin pelearse con la interfaz

La web encadena país → provincia → municipio en `<select>` y solo pagina de 12 en 12. La API acepta los
ids directamente y devuelve todo de una vez:

```python
import json, urllib.request
g = json.load(urllib.request.urlopen("https://data.represorescubanos.com/general"))["data"]
mun = {m["id"]: m["municipality_name"] for m in g["municipalities"]}
inst = {i["id"]: i["name"] for i in g["institutions"]}
camp = {c["id"]: c["name"] for c in g["campus"]}
q = ("https://data.represorescubanos.com/repressor/filter?country_id=1&provinces_id=9&municipalities_id="
     "&name=&lastname=&nickname=&number_plate=&institution_catalog_id=&campus_catalog_id="
     "&repressor_type_id=&day=&month=&year=&event_id=&people_id=&is_identifies=Identificado")
rs = json.load(urllib.request.urlopen(q))["data"]["repressors"]
for r in rs:
    print(r["name"], r["lastname"], "|", mun.get(r["municipalities_id"]), "|", inst.get(r["institution_catalog_id"]))
```

Ids vistos: Cuba `country_id=1`; Sancti Spíritus `provinces_id=9`; municipio Trinidad `95`. **Comprobar los
ids en `/general` en cada consulta** en vez de fiarse de estos.

## Pitfalls

- **Filtrar por municipio devuelve solo las fichas que tienen ese campo relleno.** Un agente del
  municipio puede estar catalogado solo con la provincia; además de filtrar, buscar el nombre del pueblo
  dentro de `physical_description`.
- Las fichas se construyen con testimonios de víctimas y testigos; la institución asume la
  responsabilidad de la exactitud y el sitio ofrece revisión y retirada. **Citar como acusación.**
- Campos útiles: `institution_catalog_id` (MININT, DSE, Fiscalía, Tribunales…), `campus_catalog_id`
  (unidad: BRR, Sección 21, Contrainteligencia…), `nickname` (alias), `number_plate`.
- Para corroborar rango o destino, cruzar con Gaceta Oficial (condecoraciones y acuerdos del Consejo de
  Estado) y prensa provincial oficial. Eso confirma la persona y el órgano, no los hechos.
- La descripción suele traer el hecho concreto (una fecha, una golpiza, una condena): de ahí sale la
  frase citable, y el resto se atribuye al registro.
