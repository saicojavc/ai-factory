# Licitaciones públicas (SAM.gov): veredicto y API

Canal evaluado cuando Jorge vio un reel sobre «encontrar contratos del gobierno con IA».
Veredicto: real pero lento — no es ingreso de este mes. Y la parte útil, si algún día lo quiere:

## Lo que es verdad

- SAM.gov es público y gratis. Para **pujar** en federal hace falta empresa registrada, **UEI activo**
  en SAM.gov, código NAICS y, según el caso, certificaciones (8(a), HUBZone, WOSB, SDVOSB) que tardan
  meses. Registrarse no es pujar.
- Set-asides para pequeñas empresas existen; la mayoría de contratos de software son servicios con
  propuesta, piden experiencia previa (past performance) y a veces clearance.
- Pagos: Prompt Payment Act, 30 días legales — en la práctica 30-60 y a veces más (capital de trabajo).
- La puerta realista para un solo dev: micro-compras (<10.000 $) y set-asides pequeños (NAICS 541511
  programación a medida, 541512 diseño de sistemas, 541519 otros servicios informáticos).

## La API que funciona sin key

El endpoint oficial (`https://api.sam.gov/opportunities/v2/search`) **exige API key**. El buscador
público del portal sí responde sin credenciales:

```
https://sam.gov/api/prod/sgs/v1/search/?index=opp&q=software&isActive=true&sort=-modifiedDate&size=25&naics=541511
```

- `sort=-modifiedDate` funciona (devuelve activos y recientes); `sort=-publishDate` **no** — devuelve
años viejos.
- `naics=541511` filtra de verdad (varios valores → una consulta por NAICS).
- `isActive` y `placeOfPerformanceState` **se ignoran**: filtrar en local por `isActive == True`,
  `publishDate` reciente, `type.value` accionable y `placeOfPerformance[0].state`.
- Campos útiles: `_id` (URL `https://sam.gov/opp/<_id>/view`), `title`, `type.value`, `publishDate`,
  `responseDate`, `naics[].code`, `solicitation.setAside.value`, `organizationHierarchy[].name`.
- Tipos accionables: Solicitation, Combined Synopsis/Solicitation, Presolicitation, Sources Sought.
  Fuera Award Notice, Justification y Special Notice (la mayoría es ruido: piezas, licencias,
  PeopleSoft, Oracle, SAP, hardware).
- Volumen real de un día cualquiera: 300 avisos revisados en los tres NAICS → ~25 válidos → a veces 0
  en Florida. El cron corre a las 8:05 (después del radar de empleo), `no_agent`, script
  `~/.hermes/scripts/sam_radar.py`, estado en `~/.hermes/state/sam-radar.json`.

## Siguiente paso si Jorge quiere entrar

Alta en SAM.gov paso a paso y una **capability statement** de una página para responder a *Sources
Sought* (se puede responder sin UEI; presentar oferta no).
