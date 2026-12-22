# Radar diario de empleo — categoría oficina / IT support

Script `~/.hermes/scripts/job_radar.py` (cron `no_agent` a las 8:00, estado en
`~/.hermes/state/job-radar.json`, `--dry` no escribe estado). Usa el CLI de LinkedIn en
bun: `~/ai-job-search/.agents/skills/linkedin-search/cli/src/cli.ts search -q … -l …
--jobage 2 --limit 15 --format json`.

## Dos categorías en el mismo mensaje

- `tech` — Android / Mobile (las 7 queries originales).
- `office` — Oficina / IT support (12 queries): data entry clerk, administrative assistant,
  office assistant, billing clerk, medical records clerk, IT support technician, help desk
  technician, desktop support technician, document control clerk, claims processor, file clerk,
  intake coordinator.

Cada categoría tiene `incluye` (regex de título) y `excluye` (regex de ruido).
El resultado se imprime en dos bloques, con recuento total al pie.

## Filtros de la categoría oficina

- Entran: data entry, administrative/admin assistant, office assistant, billing, medical
  records, records/file clerk, document, IT support/help desk/service desk/endpoint, support
  technician/specialist, claims, unit clerk, intake, scheduling, accounting clerk, bookkeeping,
  contracts, compliance clerk, credentialing, transcription, scanning, indexing.
- Salen por **no cara al público** (preferencia explícita de Jorge): receptionist, front desk,
  front office, customer service, customer support, call center, cashier, sales, retail, patient
  access/registration, nurse/nursing/clinical, pharmacy, driver, warehouse, security, janitor.
- Salen por seniority (regex `JEFE`): senior, sr, principal, staff, lead, leader, director,
  head, vp, chief, manager, architect, supervisor.

## Pitfalls

- El buscador de LinkedIn casa la palabra en **toda la oferta**, no en el título: sin filtro de
  título salen farmacéuticos, marinos y técnicos de producción. El filtro por título en
  `incluye` es obligatorio.
- Los resultados repiten entre búsquedas y entre ubicaciones: deduplicar por `id` y por
  (título normalizado, empresa).
- `--dry` sirve para probar sin ensuciar `seen`; una ejecución real marca todo lo visto como
  visto y el cron siguiente ya no lo repite.
- Duración típica de la pasada completa: ~40 s (19 queries × 2 ubicaciones).
