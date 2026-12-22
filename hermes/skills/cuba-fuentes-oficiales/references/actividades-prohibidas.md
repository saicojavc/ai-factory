# Actividades no autorizadas por cuenta propia (Cuba)

Caso trabajado: **¿dónde se prohíbe al arquitecto ejercer por cuenta propia?** Respuesta corta: en un
decreto, por remisión a un código, y no en la Constitución.

## La cadena

1. **Decreto 49/2021** del Consejo de Ministros, «De las actividades a realizar por las micro, pequeñas y
   medianas empresas privadas, cooperativas no agropecuarias y trabajadores por cuenta propia», Gaceta
   Oficial **nº 94 Ordinaria del 19 de agosto de 2021**, publicada junto al **Decreto-Ley 44/2021** del
   trabajo por cuenta propia.
2. **Artículo 2.1**: son lícitas todas las actividades **excepto** las del listado anexo.
3. **Anexo, Sección L** (actividades profesionales, científicas y técnicas), **apartado 72**, literal:

> «72. Actividades profesionales y técnicas (6910, 6920, 7010, 7020, **7110**, 7120, 7210, 7220, 7310,
> 7320, 7490, 7500). Se exceptúa la teneduría de libros; diseño, decoración y fotografía; programadores
> de equipos de cómputo; los traductores de documentos y traductores e intérpretes certificados y los
> veterinarios de animales de compañía.»

4. **CNAE clase 7110** = «actividades de arquitectura e ingeniería y actividades conexas de consultoría
   técnica» (réplica de ISIC/CIIU rev. 4, UNSD). Comprende consultoría de arquitectura, diseño de
   edificios y planos, planificación urbana y paisajismo, y el diseño de ingeniería (civil, hidráulica,
   de tráfico, eléctrica, etc.).

**Consecuencia**: la palabra «arquitectura» no aparece ni una vez en las 175 páginas de esa Gaceta
(`grep -ic` → 0). La profesión queda fuera porque su código está en el anexo, no porque se la nombre.

## Los matices que se discuten mal

- La excepción del mismo apartado permite **«diseño, decoración y fotografía»**: es diseño gráfico y de
  interiores, no diseño de edificios ni firma de proyectos.
- La **Constitución de 2019 no lo prohíbe**: reconoce el trabajo y remite a la ley. El límite es
  administrativo, y por eso los colegios profesionales piden modificar el decreto, no la Constitución.

## Dónde está el documento

- Gaceta completa (175 págs., capa de texto): el visor de `gacetaoficial.gob.cu` y el espejo usado para
  trabajar, `media.cubadebate.cu/wp-content/uploads/2021/08/goc-2021-o94-Actores-Economicos.pdf`.
- El apartado 72 cae en las **páginas 72-73 del PDF**, folios impresos **2761-2762**, y continúa en la
  página siguiente: marcar las dos.
- Definición internacional del código: `unstats.un.org/unsd/classifications/Econ/Detail/EN/27/7110`.

## Entrega

PDF de la Gaceta con la página marcada + texto extraído del apartado + ficha de una página con la
cadena. Procedimiento y trampas en la skill `pdf`, `references/marcar-pagina-documento-oficial.md`.
