# Añadir una firma manuscrita a un PDF ya existente

Procedimiento probado para poner una firma (real o simulada) sobre una línea de firma de un
documento escaneado o generado, sin tocar el resto de la página.

## 1. Rasterizar en alta resolución

```bash
pdftoppm -png -r 300 -singlefile doc.pdf page300
```

300 dpi es el mínimo para que la firma no salga pixelada al imprimir. Trabajar a 150 dpi vale para
medir, no para el resultado final.

## 2. Localizar la línea de firma

Contar píxeles oscuros por fila en el tercio inferior (`<150` de gris) y buscar la fila con un run
largo y continuo. Barrer después **hacia arriba** fila a fila en el rango de x de esa línea para
saber cuánto hueco libre hay: ahí va la firma, y ese hueco manda el tamaño máximo.

Ojo: un documento puede tener dos o tres líneas (jefe de turno, secretario, sello). Medir cada una
por separado; el hueco libre no es el mismo (a la derecha suele haber un sello encima).

## 3. Dibujar la firma

Sin fuente cursiva a mano, se sintetiza con Pillow: una curva larga con lazos (senos de distinta
frecuencia), grosor variable, subrayado con floreo y punto final, en azul tinta `(22,26,58,205)`,
con `GaussianBlur(0.4)`. Semilla distinta por firma para que no salgan iguales. Rotar −3° / +2°
para que no parezca vectorial.

Dibujar dentro del lienzo: sin descendentes fuera del área o la firma pisa el texto de debajo.

## 4. Pegar y exportar

```python
page.alpha_composite(sig, (cx - sig.width // 2, linea_y - sig.height - 6))
flat.save("out.pdf", "PDF", resolution=300.0)
```

## 5. Verificar (el paso que no se puede saltar)

**No comparar contra el PDF re-rasterizado**: al volver a renderizar cambian los antialiasing y el
diff sale por toda la página, dando falsos positivos de «ha cambiado el texto». Guardar además un
`preview.png` del mismo raster compuesto y comparar `page300.png` con él: el bbox del diff debe
contener solo las firmas, todas por encima de su línea y sin tocar la banda de texto inferior.

Comprobar en el bbox: altura de la firma, separación a la línea y que no invade la zona del sello.
