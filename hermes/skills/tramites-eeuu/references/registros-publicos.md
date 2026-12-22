# Registros públicos: cómo se cuenta y se verifica

Recetas verificadas para responder «¿cuántos X hay registrados?» o «¿existe esta persona/empresa?»
con el registro oficial delante.

## Colegio de Abogados de Florida (The Florida Bar)

Buscador: `https://www.floridabar.org/directories/find-mbr/`

**La página es JavaScript y los campos no tienen `name`.** Construir la URL a mano con parámetros
adivinados (`?first-name=…&last-name=…`) devuelve *«Too many results. Please enter additional search
parameters»*: el sitio ignora lo que no reconoce y lista todo. El botón real es
`<input class="btn btn-primary form-btn" onclick="executeSearch()">`.

Receta que funciona, desde el navegador:

```python
goto_url("https://www.floridabar.org/directories/find-mbr/"); wait_for_load()
fill_input("#last-name-input", "Gonzalez")
fill_input("#first-name-input", "Jorge")
# opcional: filtrar por ciudad (C) o condado (T)
js("""(() => {
  const sel = document.querySelector('#location-type-selector');
  const opt = [...sel.options].find(o => /city/i.test(o.text));
  sel.value = opt.value; sel.dispatchEvent(new Event('change',{bubbles:true}));
  const inp = document.querySelector('#location-name-input');
  inp.value = 'Miami'; inp.dispatchEvent(new Event('input',{bubbles:true}));
})()""")
js("executeSearch()")
```

La URL resultante lleva los parámetros reales, y con ellos ya se puede navegar directo:

```
?lName=Gonzalez&fName=Jorge&locType=C&locValue=Miami&sdx=N&eligible=N&deceased=N&pageNumber=1&pageSize=25
```

- `locType=C` ciudad, `locType=T` condado.
- `sdx` = búsqueda por fonética; `eligible` y `deceased` filtran por situación.
- `pageSize=25` evita paginar para contar.

**Cómo se lee el resultado.** La línea `Showing 1 - 10 of 12 results` da el total. Si además aparece
`Exact name match not found`, el total **no** son coincidencias exactas: son nombres que suenan
parecido, y hay que decirlo así al usuario.

Medido en una consulta real: `Jorge Gonzales` → **0 exactos** en todo el estado (12 fonéticos);
`Jorge Gonzalez` → **10** en Florida, **3** en la ciudad de Miami, **6** en Miami-Dade; apellido
`Gonzales` solo → **15**; apellido `Gonzalez` solo → **450**.

La ficha de cada colegiado trae nombre completo, **número de colegiado**, situación (`Member in Good
Standing`, `Retired`), dirección, teléfono, correo y despacho. El número es lo que se entrega: con él
se confirma la existencia en un segundo.

## Otras fuentes oficiales de Florida

| Qué | Dónde | Qué devuelve |
|---|---|---|
| Licencias profesionales (médicos, contratistas, agentes) | `myfloridalicense.com` (DBPR) | Número de licencia, estado, titular, fechas |
| Sociedades y LLC | `sunbiz.org` | Número de documento, estado, agente registrado, oficiales |
| Colegiados de otros estados | buscador del bar de cada estado | Mismo patrón: nombre → número |

Las tres son JavaScript también: se usan desde el navegador rellenando el formulario real, no montando
URLs a mano.

## Reglas de entrega

1. **Ortografía probada y dicha**. Se buscan las variantes razonables (Gonzales/González/Gonzalez) y se
   informa cuál dio qué. Un 0 con una letra distinta no es un 0.
2. **Exacto ≠ fonético**. Si el buscador avisa de que no hay coincidencia exacta, el número que se da es
   el fonético, con la etiqueta puesta.
3. **Número + fecha**. Colegiado, licencia o documento, y la fecha de la consulta.
4. **Contexto arriba, detalle después**: primero «cero con esa ortografía, tres con la otra en Miami»,
   luego la tabla. Jorge decide con la primera línea.
5. **Un directorio comercial no confirma nada.** Avvo o ZoomInfo sirven para descubrir un nombre; la
   existencia se prueba en el colegio, en la agencia o en Sunbiz.
