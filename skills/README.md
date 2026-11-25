# Skills de diseño

Copias de trabajo de las skills de diseño, en el formato abierto **Agent Skill**
(`<nombre>/SKILL.md` + `references/`). Las cargan los agentes de IDE (Antigravity soporta el
estándar) y el departamento `design` del factory.

| skill | para qué | cuándo es obligatoria |
|---|---|---|
| `compose-design` | sistema de diseño y movimiento en Compose | cualquier UI de Android |
| `color-palettes` | roles de color, contraste y armonía en OKLCH | cualquier paleta nueva |
| `design-md` | tokens en el formato DESIGN.md de Google | cuando hay que entregar tokens |
| `impeccable` | tipografía, contraste, jerarquía, crítica de UI | revisión de interfaz |
| `animate` | decidir si animar y cómo (web) | UI web con movimiento |

## Cómo se usan

- **Agente de IDE**: abre `skills/<nombre>/SKILL.md` antes de diseñar. En Antigravity basta con
  pedirlo por nombre; el estándar de skills hace el resto.
- **Departamento de diseño**: `depts/design.md` obliga a leer las skills y devuelve un briefing
  (`runs/<spec>/design.md`) que el implementador recibe como contrato vinculante.
- **Spec**: `design = true` activa ese departamento antes de implementar.

## Reglas que vienen de Jorge

- Nada decorativo: si un elemento no comunica, fuera.
- El movimiento va compaginado con lo que se narra; un elemento fijo durante segundos se lee
  como cartel, no como interfaz.
- Contraste medido (ratio escrito), no estimado a ojo.
- Dirección editorial: tipografía con carácter, papel y tinta por encima de degradados.

## Mantenimiento

Estas copias vienen de `~/.hermes/skills/creative/`. Si la original cambia, se recopia el
`SKILL.md` y sus `references/`; no se editan aquí a mano.
