# Ficha individual de un represor: qué se lee y qué no se publica

Complemento de `registro-represores.md` para cuando ya se tiene el `id` de una persona concreta.

## Endpoints

```
https://data.represorescubanos.com/repressor/<id>          → data.repressor[0] con la ficha completa
https://data.represorescubanos.com/event/repressor/<id>    → data.events[] con la acusación
```

`event` trae lo citable: `case_name`, `case_description`, `event_date`, `event_address`, `reference`.
La web equivalente es `represorescubanos.com/repressor-detail/<id>` (renderiza en cliente: `curl` devuelve
un cascarón vacío, hay que usar el navegador o la API).

## Campos útiles

- `birthdate` → edad. Sirve para descartar fichas por antigüedad cuando el usuario busca a alguien activo.
- `place_birth` / `municipalities_id` → **el municipio de la ficha puede ser el de nacimiento, no el de
  operación**. Cruzar con la dirección y con prensa antes de decir «el de Trinidad».
- `institution_catalog_id`, `campus_catalog_id` → órgano y unidad (MININT, DSE, BRR, Sección 21,
  Contrainteligencia), traducidos con `/general`.
- `physical_description` → el hecho concreto y la frase citable.
- `ubication_country_iso` → puede marcar el exterior mientras el texto dice que sigue operando en Cuba.
  Contradicción a señalar, no a resolver por conveniencia.

## Lo que NO se reproduce en la respuesta

`represor_address` (calle y número), `description` (que repite dirección, teléfonos fijos y móviles,
perfiles de Facebook y el nombre del cónyuge con su cargo), y cualquier familiar sin acusación pública.

Se dice: «la ficha publica domicilio, teléfonos y redes; no los copio». Enlazar la ficha y dejar que el
usuario decida. La única excepción razonable es que el propio usuario pida el dato para una diligencia
concreta — y aun así, preguntar antes para qué.

## Corroboración externa que sube el valor de la ficha

- **Prensa contemporánea**: una nota de los días siguientes al hecho vale más que una ficha de 2024.
  Buscar el nombre exacto y sus variantes en cubanosporelmundo, Cubanet, 14ymedio, Diario de Cuba.
- **Prensa oficial provincial** (Escambray, Radio Reloj) y **Gaceta Oficial** (condecoraciones, acuerdos
  del Consejo de Estado): confirman rango, cargo y órgano. No confirman los hechos.
- Si el nombre no aparece en ningún medio independiente, decirlo: «la única mención pública es la del
  registro».
