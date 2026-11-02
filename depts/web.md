# Web / TypeScript-MVC conventions (injected into every agent working on a web spec)

This is the factory's normative baseline for web systems. The full contract, in Spanish and
with the reasoning, lives in `docs/web-baseline.md`. If the task touches layers, security or
testing, read it before writing code.

The target is a **server-rendered MVC application** and nothing else. Not an SPA, not a
microservice mesh, not a framework of the week.

## Stack

- **Node 22 LTS + TypeScript `strict`** (`noUncheckedIndexedAccess`, `noImplicitOverride`,
  `exactOptionalPropertyTypes`). `any` is banned in new code; use `unknown` + narrowing.
- **Express 5** for HTTP and routing, **EJS** for views (server-side render).
- **Zod** for every input that crosses the boundary (body, query, params, env).
- **PostgreSQL + Kysely** (typed query builder) and its migrator; SQL only in repositories.
- **Vitest** for unit/integration, **Supertest** for HTTP, **Playwright** for the critical paths.
- **ESLint + Prettier**, `tsc --noEmit` as the type gate. `node --watch` locally: no nodemon.

## Layout and layers

```
src/
  config/        env tipado y validado con Zod; ÚNICA puerta a process.env
  routes/        cablea URL -> controlador y middleware
  middleware/    auth, autorización, errores, rate limit, request-id
  controllers/   traducen HTTP <-> caso de uso. Reciben req validado, devuelven vista o JSON
  services/      reglas de negocio, transacciones de caso de uso. Sin Express, sin SQL
  repositories/  acceso a datos. Único sitio con el cliente de BD y las consultas
  models/        entidades y tipos de dominio, sin dependencias
  schemas/       Zod por caso de uso
  views/         EJS. Sin lógica, sin SQL, sin imports
  types/         tipos compartidos de TS (no de dominio)
migrations/      versionadas, nunca editadas después de aplicadas
tests/           unit, integration (supertest), e2e (playwright)
```

Rules the gate enforces (and review must reject):

- **Un controlador no importa repositorios, modelos ni configuración.** Habla con un servicio.
- **Un servicio no importa Express ni SQL.** Recibe datos ya validados y devuelve modelos o
  lanza errores de dominio.
- **Un repositorio no importa servicios, controladores ni rutas.** Es el único que conoce Kysely.
- **Un modelo no importa nada del proyecto.** Son tipos puros.
- **Una vista no importa código, no ejecuta SQL y no lee configuración.** Recibe un objeto ya
  listo y usa `<%= %>` (escapado) por defecto; `<%- %>` solo con HTML propio y justificado.
- **`process.env` solo en `src/config`.** El resto recibe configuración tipada por inyección.
- **Nada de `console.log`** en `src/`: logger con niveles y request-id.

## Contratos

- **Errores**: un `AppError` con `status`, `code` y mensaje para el usuario; un middleware
  central los convierte en respuesta (HTML o `application/problem+json`). Nunca se filtra el
  stack ni el mensaje interno al cliente. Un error inesperado se registra con el request-id.
- **Validación**: el controlador valida con un schema Zod y pasa un objeto tipado al servicio.
  Un fallo de validación es 400 con la lista de campos, no una excepción genérica.
- **Autorización**: denegar por defecto. Cada ruta declara quién puede entrar; comprobar en
  middleware, no dentro de la vista.
- **Transacciones**: las abre el servicio (`db.transaction`) cuando el caso de uso toca más de
  una tabla. Un repositorio nunca abre una transacción por su cuenta.

## Seguridad (base OWASP ASVS 5.0, nivel 2)

- Consultas **siempre parametrizadas**; concatenar SQL es un blocker de review.
- `helmet` con CSP explícita (sin `unsafe-inline` en scripts), `X-Content-Type-Options`,
  `Referrer-Policy`, HSTS en producción.
- Cookies de sesión `HttpOnly; Secure; SameSite=Lax` (o `Strict` si no hay flujo externo).
- **CSRF**: token por sesión en todo formulario que cambie estado; SameSite no basta solo.
- Rate limit en login, registro y recuperación de contraseña.
- Secretos solo por entorno; nunca en el repo, en logs ni en el HTML.
- Ficheros subidos: validar tipo real, tamaño y nombre; guardar fuera del árbol servido.

## Testing y puertas de calidad (lo que debe pasar para mergear)

| Puerta | Umbral |
|---|---|
| `npm run typecheck` | sin errores, `strict` |
| `npm run lint` | 0 errores, 0 warnings nuevos |
| `npm test` | verde; cobertura de líneas ≥ 75 % global, ≥ 85 % en `services/` |
| Integración HTTP | cada controlador nuevo tiene al menos un test con Supertest |
| e2e | el flujo crítico que toca el spec, en Playwright, si añade una pantalla |
| Seguridad | sin SQL concatenado, sin secretos, sin `any` nuevos |

Un spec no está terminado por compilar: está terminado cuando esas puertas pasan.

## Rendimiento y accesibilidad (presupuesto, no deseos)

- **Core Web Vitals** en móvil, sobre la ruta principal: **LCP ≤ 2,5 s**, **INP ≤ 200 ms**,
  **CLS ≤ 0,1**.
- HTML de la respuesta inicial ≤ 100 KB; CSS crítico en línea y el resto diferido; sin JS de
  bloqueo; imágenes con `width`/`height` y `loading="lazy"` salvo la del LCP.
- **WCAG 2.2 AA**: HTML semántico, un `h1` por página, etiquetas en todos los campos, foco
  visible, contraste ≥ 4,5:1, navegable con teclado.

## Operación

- Config por entorno (12-factor), `GET /healthz` que no consulta la BD y `GET /readyz` que sí.
- Logs estructurados con `request-id`, nivel y duración; nada de datos personales en claro.
- Apagado ordenado: dejar de aceptar conexiones, cerrar el pool, salir.
- Migraciones aplicadas en el arranque del despliegue, nunca a mano en producción.

## Lo que NO se hace en un spec web

- Añadir un framework nuevo, un ORM distinto o un bundler si el repo no lo tiene.
- Meter React/Vue en una app server-rendered "porque queda moderno".
- Escribir SQL en controladores, vistas o migraciones de negocio.
- Dejar un `TODO` sin issue. Dejar código muerto o comentado.
