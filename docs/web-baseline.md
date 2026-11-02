# Baseline de arquitectura web (MVC) para proyectos de la factoría

Documento **normativo**. No describe una app concreta: fija cómo se construye un sistema web
nuevo con esta factoría. Lo que no cumpla, el PR se rechaza. Convención: **OBLIGATORIO**,
**PROHIBIDO**, **RECOMENDADO**.

Base de partida (2026): OWASP **ASVS 5.0** (17 capítulos, 345 requisitos, numeración nueva),
**Core Web Vitals** con LCP ≤ 2,5 s · INP ≤ 200 ms · CLS ≤ 0,1, **WCAG 2.2 AA** y **Node 22 LTS**.

---

## 1. Principios

1. **MVC con capas explícitas, no "MVC de carpeta".** Modelo (datos y reglas), Vista (plantilla),
   Controlador (traducción HTTP). Entre controlador y repositorio hay **siempre un servicio**: es
   donde vive el caso de uso y lo que se puede testear sin levantar HTTP.
2. **Render en servidor por defecto.** Express 5 + EJS. Una SPA se justifica por escrito en el
   spec; no es la opción por defecto.
3. **TypeScript `strict`.** `any` está prohibido en código nuevo; se usa `unknown` y se estrecha.
4. **Validar en la frontera.** Todo dato externo (body, query, params, cabeceras, env) pasa por un
   schema Zod antes de tocar lógica.
5. **Denegar por defecto.** Cada ruta declara quién puede entrar; sin declaración, no entra nadie.
6. **Un sitio para cada cosa**: SQL en repositorios, `process.env` en config, HTTP en
   controladores, HTML en vistas. Si algo no encaja, la capa está mal pensada.
7. **Medible o no existe.** Un requisito sin test o sin puerta que lo verifique es una intención.

---

## 2. Árbol obligatorio

```
src/
  config/        env tipado (Zod) + logger. ÚNICA lectura de process.env
  routes/        cableado URL -> middleware -> controlador
  middleware/    auth, autorización, errores, rate limit, request-id
  controllers/   req validado -> servicio -> { vista | JSON }
  services/      casos de uso y transacciones
  repositories/  Kysely y SQL parametrizado
  models/        entidades y tipos de dominio
  schemas/       Zod por caso de uso
  views/         EJS: presentación y nada más
  types/         tipos de TS compartidos (no de dominio)
migrations/      versionadas con el migrator de Kysely
tests/           unit · integration (supertest) · e2e (playwright)
```

**OBLIGATORIO**: las siete capas existen desde el primer commit, aunque alguna arranque vacía.
**PROHIBIDO**: carpetas `utils`/`helpers`/`misc` que mezclen capas; si algo no encaja, sube a
`lib` con una responsabilidad clara.

---

## 3. Reglas de capas (lo que la puerta `lib/stack_web.py` hace cumplir)

| Capa | Puede importar | No puede importar |
|---|---|---|
| `controllers` | services, schemas, types | repositories, models, config, views |
| `services` | repositories, models, types | controllers, routes, views, Express |
| `repositories` | models, types, cliente de BD | services, controllers, routes, views |
| `models` | nada del proyecto | cualquier capa |
| `routes` | controllers, middleware | repositories, models, views |
| `middleware` | services, config, types | repositories, models, views |
| `schemas` | types | controllers, services, repositories, views |
| `views` | nada (recibe un objeto) | todo el código del proyecto |
| `config` | types | cualquier capa hacia arriba |
| `lib` / `utils` | types | controllers, services, repositories, routes, views |

Además, comprobaciones de contenido:

- **`sql_in_controller`** — un controlador con `SELECT/INSERT/UPDATE/DELETE` es un fallo.
- **`sql_in_view`** y **`logic_in_view`** — la plantilla no consulta, no importa y no lee entorno.
- **`express_in_service`** — servicios, repositorios y modelos no conocen `Request`/`Response`.
- **`env_outside_config`** — `process.env` solo en `src/config`.
- **`console_log_in_src`** — se usa el logger, con nivel y request-id.

---

## 4. Contratos

- **Errores**: `AppError` con `status`, `code` y mensaje de usuario. Un middleware central los
  convierte en HTML de error o `application/problem+json`. Nunca se devuelve el stack.
- **Validación**: el controlador parsea con Zod; un fallo es **400 con la lista de campos**, no
  una excepción genérica que acabe en 500.
- **Autorización**: middleware por ruta; la vista no decide permisos.
- **Transacciones**: las abre el servicio cuando el caso de uso toca más de una tabla.
- **Idempotencia** en operaciones de escritura que puedan reintentarse (formularios con token).

---

## 5. Seguridad: ASVS 5.0 nivel 2, aterrizado

| Capítulo ASVS 5.0 | Regla práctica en esta factoría |
|---|---|
| 01 Encoding and Sanitization | `<%= %>` por defecto en EJS; `<%- %>` solo con HTML propio y justificado |
| 02 Validation and Business Logic | Zod en toda entrada; reglas de negocio en el servicio, no en la plantilla |
| 03 Web Frontend Security | CSP explícita con Helmet, sin `unsafe-inline` en scripts; sin secretos en HTML |
| 04 API and Web Service | Si hay JSON, contrato estable y errores con el mismo formato |
| 05 File Handling | Validar tipo real y tamaño; guardar fuera del árbol servido |
| 06 Authentication | Hash con argon2/bcrypt; rate limit; sin mensajes que revelen si el usuario existe |
| 07 Session Management | Cookie `HttpOnly; Secure; SameSite=Lax`; rotación al iniciar sesión |
| 08 Authorization | Denegar por defecto; comprobación en el servidor, nunca solo en la UI |
| 13 Configuration | Config validada al arrancar; sin secretos en el repo ni en logs |
| 14 Data Protection | Datos personales mínimos; nada sensible en URL ni en logs |
| 15 Secure Coding | SQL parametrizado siempre; sin `eval`; dependencias auditadas |
| 16 Logging and Error Handling | Errores con request-id; sin datos personales en el log |

**OBLIGATORIO** además: CSRF con token por sesión en todo formulario que cambie estado, HSTS en
producción y cabeceras de seguridad verificadas por test.

---

## 6. Testing y puertas de calidad

| Puerta | Umbral | Comando |
|---|---|---|
| Tipos | 0 errores, `strict` | `npm run typecheck` |
| Lint | 0 errores y 0 warnings nuevos | `npm run lint` |
| Unitarias + integración | verde, cobertura ≥ 75 % global y ≥ 85 % en `services/` | `npm test -- --run --coverage` |
| HTTP | un test con Supertest por controlador nuevo | incluido arriba |
| e2e | el flujo crítico del spec, con Playwright | `npm run test:e2e` |
| Seguridad | sin SQL concatenado, sin secretos, sin `any` nuevos | revisión + `npm audit` |

La pirámide que se espera: muchas de servicio y repositorio, varias de controlador, pocas e2e.

---

## 7. Rendimiento y accesibilidad

- **Core Web Vitals** en móvil sobre la ruta principal: LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1.
- HTML inicial ≤ 100 KB; CSS crítico en línea; imágenes con dimensiones y `lazy` salvo la del LCP.
- **WCAG 2.2 AA**: HTML semántico, un `h1`, etiquetas, foco visible, contraste ≥ 4,5:1, teclado.

---

## 8. Operación

- Config por entorno; `GET /healthz` (sin BD) y `GET /readyz` (con BD).
- Logs estructurados con request-id, nivel y duración; sin datos personales.
- Apagado ordenado: dejar de aceptar conexiones, cerrar el pool, salir.
- Migraciones al desplegar, nunca a mano en producción.

---

## 9. Fuera de alcance por defecto

- Microservicios, colas y event sourcing: solo si el spec lo justifica.
- SPA con React/Vue sobre un backend renderizado: solo si el spec lo justifica por escrito.
- ORM con "magia" (Prisma incluido) salvo decisión explícita: la factoría usa Kysely con SQL
  visible en el repositorio, que es lo que el gate puede auditar.

---

## 10. Cómo se aplica en la factoría

1. El spec declara `stack = "web"`, sus `modules` (capas) y `files_owned`.
2. La factoría inyecta `depts/web.md` en los prompts de implementación y revisión.
3. Tras implementar, corre `lib/stack_web.py` sobre los ficheros producidos: si hay violación de
   capa o de contenido, el run se bloquea antes de la revisión (determinista, sin LLM).
4. Después, `npm run typecheck`, `npm run lint` y `npm test` según `[profiles.web]`.
5. La revisión solo puede rechazar por corrección, seguridad o requisito incumplido; el estilo
   va en notas.
