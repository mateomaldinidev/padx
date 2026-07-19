# ROADMAP.md — padx. · Plan por fases

> Este archivo es la guía de qué construir y en qué orden.
> Seguir el orden estrictamente. No avanzar sin aprobación de Mateo.
> Para los detalles de cada feature, ver FEATURES.md.

---

## Principios del roadmap

1. **Una feature a la vez** — terminar y aprobar antes de empezar la siguiente.
2. **Primero estático, después dinámico** — construir la UI con datos hardcodeados, luego conectar a la DB.
3. **Deploy continuo** — cada feature aprobada va a Railway inmediatamente.
4. **El diseño manda** — consultar DESIGN-SYSTEM.md antes de escribir cualquier CSS.
5. **Explicar todo** — Mateo aprende el stack mientras construye. Explicar cada decisión.
6. **Desarrollo por casos de uso** — cada funcionalidad se construye de punta a punta para que Mateo pueda probarla visualmente, en código y con datos reales.

---

## Estructura del desarrollo

El MVP se divide en 6 fases:

```
Fase 1 — Setup técnico + landing con waitlist
Fase 2 — Entidades base del negocio
Fase 3 — Casos de uso del jugador
Fase 4 — Casos de uso del admin
Fase 5 — Sistema, calidad y polish
Fase 6 — Lanzamiento
```

Cada fase tiene subfases. Cada subfase tiene pasos concretos. No hay estimaciones de tiempo: el ritmo lo define Mateo según su disponibilidad.

---

## FASE 1 — Setup técnico + landing con waitlist

**Objetivo:** tener el proyecto corriendo localmente y en Railway, con el stack completo instalado, y una landing con waitlist online para empezar a captar interés mientras se desarrolla.

### Subfase 1.1 — Entorno local

**Objetivo:** instalar las herramientas base y crear el proyecto.

**Pasos:**

1. Instalar fnm (Fast Node Manager).
2. Instalar la versión LTS de Node.
3. Instalar pnpm.
4. Crear el proyecto con `pnpm create tanstack-app@latest padx`.
5. Seleccionar React, TypeScript, TanStack Start, TailwindCSS.
6. Crear archivo `.node-version` con la versión de Node.
7. Instalar dependencias iniciales con `pnpm install`.
8. Verificar que `pnpm dev` funcione en `http://localhost:3000`.

**Por qué:** sin el entorno local no se puede desarrollar. fnm asegura que todos usen la misma versión de Node y pnpm es el gestor de paquetes del proyecto.

### Subfase 1.2 — Configuración de opencode y estructura de carpetas

**Objetivo:** tener la estructura de agentes y carpetas del proyecto lista.

**Pasos:**

1. Crear carpetas `.opencode/agents/` y `.opencode/skills/`.
2. Crear carpeta `docs/reference/` si no existe.
3. Crear `opencode.json` con instrucciones y placeholders de MCP.
4. Crear `.opencode/README.md` explicando qué va en agents/ vs skills/.
5. Crear estructura base del proyecto:
   - `app/stores/`
   - `app/lib/crons/`
   - `app/lib/validations/`
   - `app/components/admin/`
   - `app/components/agenda/`
   - `app/components/reservas/`
6. Crear `.gitignore` que excluya `.env.local`, `node_modules/`, `.DS_Store`, tokens.

**Por qué:** la estructura de carpetas define cómo se organiza el código. Hacerlo al principio evita mover archivos después.

### Subfase 1.3 — Instalación del stack completo

**Objetivo:** tener todas las dependencias del stack instaladas.

**Pasos:**

1. Inicializar shadcn/ui (`pnpm dlx shadcn@latest init`).
2. Agregar componentes de shadcn: button, dialog, form, input, label, select, switch, table, badge, card, tabs, textarea, separator.
3. Instalar dependencias de base de datos: `drizzle-orm`, `@supabase/supabase-js`, `postgres`.
4. Instalar dependencias de desarrollo: `drizzle-kit`.
5. Instalar validación y formularios: `zod`, `@tanstack/zod-form-adapter`, `@tanstack/react-form`, `@t3-oss/env-core`.
6. Instalar estado: `zustand`.
7. Instalar fechas: `date-fns`.
8. Instalar pagos: `mercadopago@^3`.
9. Instalar email: `resend`.
10. Instalar crons: `node-cron`, `@types/node-cron`.
11. Instalar testing: `vitest`, `@testing-library/react`, `@testing-library/jest-dom`.
12. Instalar utilidades: `@types/node`, `tsx`.
13. Instalar Biome: `@biomejs/biome`.

**Por qué:** instalar todo junto al principio evita interrumpir el desarrollo después para agregar librerías. El stack es cerrado: nada se agrega sin consultar a Mateo.

### Subfase 1.4 — Configuración de Biome

**Objetivo:** tener el linter y formateador listo para usar.

**Pasos:**

1. Crear `biome.json` en la raíz.
2. Configurar reglas de linter y formatter.
3. Agregar scripts en `package.json`:
   - `format`: `biome format --write .`
   - `lint`: `biome lint .`
   - `check`: `biome check --write .`
4. Correr `pnpm biome check --apply .` una vez para formatear el proyecto base.

**Por qué:** Biome asegura que todo el código tenga el mismo estilo y detecta errores antes de que rompan algo.

### Subfase 1.5 — Supabase, variables de entorno y t3-env

**Objetivo:** conectar el proyecto con Supabase y validar las variables de entorno.

**Pasos:**

1. Crear cuenta en supabase.com.
2. Crear nuevo proyecto y guardar la contraseña de la base de datos.
3. Copiar Project URL, anon key y service_role key desde Settings → API.
4. Copiar Connection string (mode: Transaction) desde Settings → Database.
5. Crear `.env.example` con todos los nombres de variables sin valores.
6. Crear `.env.local` con los valores reales.
7. Crear `app/lib/env.ts` con t3-env validando todas las variables.
8. Verificar que la app no arranque si falta alguna variable.

**Variables de entorno del proyecto:**

```bash
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# Base de datos (para Drizzle)
DATABASE_URL=

# MercadoPago
MP_ACCESS_TOKEN=
MP_WEBHOOK_SECRET=

# Resend
RESEND_API_KEY=

# App
APP_URL=http://localhost:3000
```

**Por qué:** sin variables de entorno correctas, nada funciona. t3-env obliga a tener todo configurado antes de que la app arranque.

### Subfase 1.6 — Drizzle, schema y primera migration

**Objetivo:** tener el schema de base de datos creado y aplicado en Supabase.

**Pasos:**

1. Crear `drizzle.config.ts`.
2. Crear `app/lib/db/index.ts` con la conexión a PostgreSQL.
3. Crear `app/lib/db/schema.ts` con todas las tablas del MVP.
4. Generar la primera migration con `pnpm drizzle-kit generate`.
5. Revisar el SQL generado antes de aplicarlo.
6. Aplicar la migration con `pnpm drizzle-kit migrate`.
7. Verificar en Drizzle Studio que las tablas existen.

**Por qué:** el schema es la base de todo. Hacerlo bien al principio evita refactorizaciones dolorosas después.

### Subfase 1.7 — Seed de datos de prueba

**Objetivo:** tener datos de prueba para desarrollar sin depender de datos reales.

**Pasos:**

1. Crear `drizzle/seed.ts`.
2. Crear un club de prueba: "Complejo Central".
3. Crear 3 canchas de prueba.
4. Crear franjas de precio de ejemplo.
5. Crear algunas reservas de prueba.
6. Correr el seed con `pnpm tsx drizzle/seed.ts`.
7. Verificar los datos en Drizzle Studio.

**Por qué:** desarrollar con datos reales de prueba permite que Mateo vea cómo queda la UI antes de tener clientes reales.

### Subfase 1.8 — Fuentes y design system en código

**Objetivo:** tener la identidad visual cargada en el proyecto.

**Pasos:**

1. Agregar en el HTML raíz el link a Google Fonts (Syne y Space Mono).
2. Crear `app/styles/globals.css` con las variables CSS del design system.
3. Verificar que las fuentes carguen correctamente.
4. Crear componentes base de shadcn adaptados al design system (button, input, card, badge).

**Por qué:** todo lo que se construya después hereda estos estilos. Definirlos primero asegura consistencia visual.

### Subfase 1.9 — Landing page con waitlist

**Objetivo:** tener una página pública que capture emails de interesados mientras se desarrolla el producto.

**Pasos:**

1. Construir la página `app/routes/index.tsx`.
2. Diseñar hero con tagline y propuesta de valor.
3. Agregar formulario de waitlist: email obligatorio, nombre del club opcional.
4. Crear server function para guardar el email en tabla `waitlist`.
5. Manejar email duplicado sin mostrar error.
6. Mostrar mensaje de confirmación post-registro.
7. Asegurar que se vea bien en mobile y desktop.
8. No mostrar precios ni planes.

**Por qué:** captar interés desde el día uno valida que hay demanda y da una lista de contactos para el lanzamiento.

### Subfase 1.10 — Primer commit y deploy en Railway

**Objetivo:** tener el código en GitHub y el proyecto deployado.

**Pasos:**

1. Inicializar git.
2. Hacer commit inicial con todo el setup.
3. Crear repositorio en GitHub y subir el código.
4. Crear proyecto en railway.app.
5. Conectar el repositorio de GitHub.
6. Cargar todas las variables de entorno en Railway.
7. Deployar y verificar que la URL de Railway funcione.
8. Probar que la landing con waitlist funciona en producción.

**Por qué:** deployar temprano obliga a resolver problemas de producción antes de que el producto sea complejo. Además, la landing ya puede empezar a captar emails.

### Criterio de aprobación — Fase 1

- [ ] `pnpm dev` corre sin errores en `http://localhost:3000`.
- [ ] `pnpm biome check --apply .` no reporta errores.
- [ ] El schema está creado en `app/lib/db/schema.ts`.
- [ ] Las tablas existen en Supabase.
- [ ] El seed corrió y hay datos de prueba.
- [ ] La estructura de `.opencode/` está creada.
- [ ] `opencode.json` existe con instrucciones y placeholders de MCP.
- [ ] `.gitignore` excluye `.env.local` y `node_modules/`.
- [ ] El código está en GitHub.
- [ ] El proyecto está deployado en Railway.
- [ ] La landing con waitlist funciona en producción.

---

## FASE 2 — Entidades base del negocio

**Objetivo:** que el club, las canchas, los precios y las reglas de reserva existan y sean configurables.

### Subfase 2.1 — Onboarding del club

**Objetivo:** que un admin nuevo pueda configurar su club por primera vez.

**Pasos:**

1. Construir UI estática del onboarding (B-12) con datos hardcodeados.
2. Mateo aprueba el diseño.
3. Conectar con la base de datos:
   - Guardar nombre, slug y dirección en `clubs`.
   - Validar que el slug sea único.
4. Crear las canchas en `canchas`.
5. Generar automáticamente el slug a partir del nombre.
6. Detectar si es la primera vez (club sin canchas) y mostrar onboarding.
7. Después del onboarding, redirigir al dashboard.

**Feature relacionada:** F3.

### Subfase 2.2 — Configuración del club

**Objetivo:** que el admin pueda modificar la configuración completa del club.

**Pasos:**

1. Construir UI estática de la pantalla de configuración (B-11).
2. Mateo aprueba el diseño.
3. Implementar sección "Información del club".
4. Implementar sección "Canchas": CRUD de canchas.
5. Implementar sección "Horarios y precios": tabla de franjas por cancha.
6. Implementar sección "Cobros y pagos": toggle, tipo de cobro, porcentaje de seña.
7. Implementar sección "Reglas de reserva": anticipación, duración, cancelación automática.
8. Implementar sección "Cuenta": email, cambiar contraseña, logout.
9. Validar cada sección con Zod antes de guardar.
10. Mostrar feedback de éxito al guardar.

**Feature relacionada:** F4.

### Criterio de aprobación — Fase 2

- [ ] El onboarding crea el club y las canchas correctamente.
- [ ] El slug se genera y valida correctamente.
- [ ] La configuración guarda todos los cambios en la base de datos.
- [ ] Los precios se guardan en centavos y se muestran en pesos.
- [ ] El tipo de cobro y porcentaje de seña son configurables.
- [ ] La duración del turno es configurable.

---

## FASE 3 — Casos de uso del jugador

**Objetivo:** que un jugador pueda ver la agenda, reservar, pagar, recibir confirmación y cancelar.

### Subfase 3.1 — Agenda pública estática

**Objetivo:** que Mateo vea cómo queda la agenda del jugador antes de conectarla con datos reales.

**Pasos:**

1. Construir la página pública `app/routes/$slug.tsx`.
2. Crear componente Header del club.
3. Crear componente Tabs de canchas.
4. Crear componente Navegador de semana.
5. Crear componente Grilla de slots.
6. Crear componente Leyenda.
7. Crear componente Footer.
8. Usar datos totalmente hardcodeados.
9. Verificar mobile (375px) y desktop.

**Feature relacionada:** F5.

### Subfase 3.2 — Agenda pública con datos reales

**Objetivo:** que la agenda muestre disponibilidad real desde la base de datos.

**Pasos:**

1. Crear server function para obtener club por slug.
2. Crear server function para obtener canchas, franjas, reservas y turnos fijos.
3. Implementar función `generarSlotsParaSemana` que combine franjas, reservas y turnos fijos.
4. Conectar el loader de la página con la base de datos.
5. Sincronizar datos del loader con el store de Zustand.
6. Implementar Supabase Realtime para actualizar la grilla sin recargar.
7. Manejar estados: club no existe (404), sin franjas (empty state), semana pasada.

**Feature relacionada:** F6.

### Subfase 3.3 — Modal de reserva

**Objetivo:** que el jugador pueda completar sus datos y crear una reserva.

**Pasos:**

1. Construir UI estática del modal A-02.
2. Mateo aprueba el diseño.
3. Crear store de Zustand para el estado del modal.
4. Implementar formulario con TanStack Form + Zod.
5. Mostrar resumen del turno y seña si aplica.
6. Implementar server function para crear reserva.
7. Verificar disponibilidad del slot antes de crear (control de concurrencia).
8. Crear token de cancelación.
9. Si no hay cobro, confirmar directamente y mostrar A-03.

**Feature relacionada:** F7.

### Subfase 3.4 — Integración MercadoPago

**Objetivo:** que el jugador pueda pagar la reserva con MercadoPago.

**Pasos:**

1. Configurar cuenta de vendedor de prueba en MercadoPago.
2. Guardar credenciales de prueba en `.env.local`.
3. Crear `src/lib/mercadopago.ts` con `MercadoPagoConfig` y `Preference` del SDK v3.
4. Crear server function para crear preferencia de pago.
5. Calcular monto correcto (total o seña).
6. Redirigir al jugador al `init_point` de MP (Checkout Pro).
7. Crear rutas de retorno de MP (`/reserva/{id}/exito`, `/reserva/{id}/error`, `/reserva/{id}/pendiente`).
8. Implementar webhook en `/api/webhooks/mercadopago`.
9. Verificar firma del webhook con `WebhookSignatureValidator` del SDK v3.
10. Actualizar reserva y pago según el estado.
11. Enviar email de confirmación cuando el pago sea aprobado.

**Features relacionadas:** F12, F13, F15.

### Subfase 3.5 — Cancelación de reservas por el jugador

**Objetivo:** que el jugador pueda cancelar su reserva desde el email.

**Pasos:**

1. Crear página `app/routes/cancelar.$token.tsx`.
2. Verificar que el token sea válido, no usado y no expirado.
3. Mostrar datos de la reserva.
4. Mostrar política de cancelación según configuración del club.
5. Si se cobró seña, informar que el club retiene la seña.
6. Si no se cobró seña, cancelar sin cargo.
7. Al confirmar, cambiar estado de reserva a `cancelada`.
8. Liberar el slot.
9. Mostrar pantalla de confirmación de cancelación.

**Feature relacionada:** F14.

### Criterio de aprobación — Fase 3

- [ ] La agenda pública muestra slots correctos según franjas de precio.
- [ ] Los slots ocupados y fijos se distinguen visualmente.
- [ ] El modal de reserva valida y crea la reserva.
- [ ] El pago con MercadoPago funciona end-to-end en sandbox.
- [ ] El webhook actualiza correctamente el estado de la reserva.
- [ ] El email de confirmación se envía con el link de cancelación.
- [ ] El link de cancelación funciona y aplica la política correcta.

---

## FASE 4 — Casos de uso del admin

**Objetivo:** que el dueño del club pueda gestionar todo desde el panel admin.

### Subfase 4.1 — Auth del admin

**Objetivo:** que el admin pueda iniciar sesión de forma segura.

**Pasos:**

1. Construir UI estática del login (B-01).
2. Mateo aprueba el diseño.
3. Conectar con Supabase Auth (`signInWithPassword`).
4. Implementar protección de rutas `/admin/*`.
5. Construir UI de recupero de contraseña (B-02).
6. Implementar flujo de recupero con Supabase.
7. Manejar token expirado con pantalla C-04.

**Feature relacionada:** F2.

### Subfase 4.2 — Layout del admin

**Objetivo:** tener una estructura consistente para todas las pantallas del panel.

**Pasos:**

1. Crear componente AdminLayout.
2. Crear topbar con logo, nombre del club y avatar.
3. Crear sidebar con navegación: Hoy, Agenda, Reservas, Configuración.
4. Crear área de contenido.
5. Asegurar que el layout solo se vea bien en desktop.
6. En mobile, mostrar mensaje "El panel de administración está optimizado para desktop".

### Subfase 4.3 — Dashboard / Hoy

**Objetivo:** que el admin vea el resumen del día al entrar.

**Pasos:**

1. Construir UI estática del dashboard (B-03).
2. Mateo aprueba el diseño.
3. Calcular stats: turnos confirmados, ingresos del día, canchas ocupadas ahora.
4. Obtener reservas del día desde la base de datos.
5. Renderizar tabla de turnos del día.
6. Resaltar turno en curso.
7. Reducir opacidad de turnos pasados.
8. Link "Ver" a detalle de reserva.

**Feature relacionada:** F8.

### Subfase 4.4 — Agenda del admin

**Objetivo:** que el admin vea su agenda con información completa.

**Pasos:**

1. Reutilizar componentes de la agenda pública.
2. Adaptar para mostrar nombre del jugador en slots ocupados.
3. Mostrar estado de pago en cada slot ocupado.
4. Agregar botón "+ Reserva".
5. Click en slot disponible: abrir creación manual (F17).
6. Click en slot ocupado: abrir detalle de reserva (F11).
7. Click en slot fijo: abrir detalle de turno fijo (F16).

**Feature relacionada:** F9.

### Subfase 4.5 — Lista de reservas

**Objetivo:** que el admin tenga un historial completo con filtros.

**Pasos:**

1. Construir UI estática de la lista (B-05).
2. Mateo aprueba el diseño.
3. Implementar filtros: fecha, cancha, estado.
4. Implementar búsqueda por nombre de jugador.
5. Implementar paginación (20 por página).
6. Mostrar teléfono como link a WhatsApp.
7. Link "Ver" a detalle de reserva.

**Feature relacionada:** F10.

### Subfase 4.6 — Detalle de reserva

**Objetivo:** que el admin vea todo sobre una reserva y pueda actuar.

**Pasos:**

1. Construir UI estática del detalle (B-07).
2. Mateo aprueba el diseño.
3. Mostrar datos del turno y del jugador.
4. Mostrar historial de eventos.
5. Implementar acción "WhatsApp" (link a wa.me).
6. Implementar acción "Marcar pagada".
7. Implementar acción "Cancelar reserva" (abre F14 admin).

**Feature relacionada:** F11.

### Subfase 4.7 — Cancelación por el admin

**Objetivo:** que el admin pueda cancelar una reserva con opciones de reembolso.

**Pasos:**

1. Construir UI estática del modal B-09.
2. Mateo aprueba el diseño.
3. Mostrar resumen de la reserva.
4. Opciones de reembolso: total, parcial, sin reembolso.
5. Checkbox para notificar al jugador por WhatsApp.
6. Procesar reembolso vía API de MercadoPago si aplica.
7. Actualizar estado de reserva y pago.
8. Liberar el slot.

**Feature relacionada:** F14.

### Subfase 4.8 — Turnos fijos

**Objetivo:** que el admin pueda bloquear slots recurrentes.

**Pasos:**

1. Construir UI estática de creación de turno fijo (B-10).
2. Mateo aprueba el diseño.
3. Construir UI estática de detalle de turno fijo (B-08).
4. Implementar creación en tabla `turnos_fijos`.
5. Mostrar vista previa del bloqueo recurrente.
6. Afectar la generación de slots de la agenda.
7. Implementar edición de nota interna.
8. Implementar eliminación con confirmación.

**Feature relacionada:** F16.

### Subfase 4.9 — Nueva reserva manual

**Objetivo:** que el admin pueda cargar reservas que llegan por fuera de la web.

**Pasos:**

1. Construir UI estática del modal B-06.
2. Mateo aprueba el diseño.
3. Permitir seleccionar cancha, fecha y horario disponible.
4. Formulario de datos del jugador.
5. Toggle para activar cobro anticipado por MP.
6. Guardar reserva con `origenPublico = false`.
7. Si activa cobro, generar link de MP para copiar.

**Feature relacionada:** F17.

### Criterio de aprobación — Fase 4

- [ ] El login protege las rutas del admin.
- [ ] El dashboard muestra datos reales y correctos.
- [ ] La agenda del admin muestra nombres y estados de pago.
- [ ] La lista de reservas tiene filtros y paginación funcionales.
- [ ] El detalle de reserva muestra todo y permite acciones.
- [ ] El admin puede cancelar con opciones de reembolso.
- [ ] Los turnos fijos bloquean slots en la agenda.
- [ ] Las reservas manuales aparecen correctamente.

---

## FASE 5 — Sistema, calidad y polish

**Objetivo:** que el producto esté pulido, maneje errores correctamente y tenga tests básicos.

### Subfase 5.1 — Páginas de error

**Objetivo:** que cada error tenga una pantalla clara y amigable.

**Pasos:**

1. Implementar 404 para club inexistente (C-01 variante A).
2. Implementar 404 para ruta admin inválida (C-01 variante B).
3. Implementar 500 (C-02).
4. Implementar mantenimiento (C-03).
5. Implementar link expirado (C-04).
6. Asegurar que nunca se muestren stack traces al usuario.

**Feature relacionada:** F18.

### Subfase 5.2 — Estados de carga

**Objetivo:** que el usuario vea skeletons en lugar de spinners.

**Pasos:**

1. Crear componente base Skeleton.
2. Implementar skeleton de la agenda pública.
3. Implementar skeleton del dashboard.
4. Implementar skeleton de la lista de reservas.
5. Implementar estados de carga en botones.
6. Implementar empty states para todas las pantallas.

**Feature relacionada:** F19.

### Subfase 5.3 — Testing

**Objetivo:** tener tests automatizados de las funciones críticas.

**Pasos:**

1. Configurar Vitest.
2. Escribir tests para `generarSlug`.
3. Escribir tests para `generarSlotsParaSemana`.
4. Escribir tests para `calcularPrecio`.
5. Escribir tests para validaciones Zod.
6. Correr `pnpm test` y asegurar que pasen.

### Subfase 5.4 — Polish general

**Objetivo:** revisar que todo se vea y funcione bien.

**Pasos:**

1. Revisar todas las pantallas contra los wireframes.
2. Verificar mobile (375px) para todas las pantallas del jugador.
3. Verificar desktop (1280px) para todas las pantallas del admin.
4. Revisar que todos los estados de carga tengan skeleton.
5. Revisar que todos los errores muestren mensajes claros.
6. Eliminar `console.log` de debug.
7. Correr `pnpm typecheck` sin errores.
8. Correr `pnpm biome check --apply .`.
9. Correr `pnpm build` y verificar que no falle.

### Criterio de aprobación — Fase 5

- [ ] Las páginas 404 y 500 existen y tienen buen diseño.
- [ ] La página de mantenimiento se puede activar.
- [ ] Todos los estados de carga tienen skeleton.
- [ ] Todas las pantallas tienen empty states.
- [ ] Los tests pasan.
- [ ] TypeScript no tiene errores.
- [ ] Biome no reporta errores.
- [ ] El build de producción funciona.

---

## FASE 6 — Lanzamiento

**Objetivo:** lanzar el producto, conseguir el primer cliente y estabilizar.

### Subfase 6.1 — Landing final

**Objetivo:** reemplazar la landing de waitlist por una landing más completa.

**Pasos:**

1. Diseñar landing final con hero, propuesta de valor y cómo funciona.
2. No mostrar precios ni planes.
3. Incluir formulario de contacto/demo.
4. Seguir guardando emails en `waitlist`.
5. Deployar.

**Feature relacionada:** F20.

### Subfase 6.2 — Preparación para el primer cliente

**Objetivo:** estar listos para onboardear al primer club real.

**Pasos:**

1. Crear usuario de admin manualmente en Supabase Auth.
2. Preparar checklist de onboarding en persona.
3. Tener credenciales de MercadoPago de producción listas.
4. Configurar dominio `padx.com.ar` apuntando a Railway.
5. Probar flujo completo con datos reales de prueba.

### Subfase 6.3 — Onboarding del primer cliente

**Objetivo:** que el primer cliente use el sistema en producción.

**Pasos:**

1. Ir en persona a la cancha.
2. Hacer el onboarding junto al dueño.
3. Anotar cada fricción, pregunta o confusión.
4. Configurar precios, canchas y cobros.
5. Dejar el sistema funcionando.
6. Asegurar que el dueño tenga el link de su agenda.

### Subfase 6.4 — Estabilización

**Objetivo:** corregir lo que aparezca en producción con el primer cliente.

**Pasos:**

1. Monitorear reservas reales.
2. Responder rápido a cualquier problema.
3. Corregir bugs con prioridad máxima.
4. Anotar features que pida el cliente para evaluar después.
5. No comprometerse a nada fuera del MVP.

### Subfase 6.5 — Preparación para Product Hunt

**Objetivo:** preparar el lanzamiento en Product Hunt.

**Pasos:**

1. Crear cuenta en Product Hunt.
2. Participar como usuario antes de lanzar.
3. Buscar un hunter con seguidores.
4. Preparar assets: logo, capturas, GIF del flujo de reserva.
5. Preparar descripción en inglés.
6. Avisar en redes 48 horas antes.
7. Lanzar y responder cada comentario.

**Nota:** Product Hunt no es para conseguir clientes de pádel, sino para validación pública y audiencia indie hacker global.

### Criterio de aprobación — Fase 6

- [ ] La landing final está online.
- [ ] El primer cliente está usando el sistema.
- [ ] Se recibió al menos una reserva real.
- [ ] Los bugs del onboarding están corregidos.
- [ ] El sistema está deployado con `padx.com.ar`.
- [ ] El lanzamiento en Product Hunt se preparó (o se ejecutó).

---

## Comandos de referencia rápida

```bash
# Desarrollo
pnpm dev                        # arrancar servidor de desarrollo

# Base de datos
pnpm drizzle-kit generate       # generar migration
pnpm drizzle-kit migrate        # aplicar migrations
pnpm drizzle-kit studio         # abrir UI de la DB
pnpm tsx drizzle/seed.ts        # correr el seed

# Verificación
pnpm typecheck                  # verificar tipos de TypeScript
pnpm test                       # correr tests con Vitest
pnpm biome check --apply .      # formatear, lintear y organizar imports
pnpm build                      # build de producción

# Deploy
git push origin main            # deploy automático en Railway
```

---

## Señales de que algo está mal (parar y consultar antes de continuar)

- TypeScript tiene errores que no podés resolver en 15 minutos.
- Una migration cambió algo que no debería haber cambiado.
- El webhook de MercadoPago no recibe llamadas.
- Supabase Realtime no está funcionando.
- El build de Railway falla con errores raros.
- Una tabla de la base de datos tiene datos incorrectos.

Ante cualquiera de estos casos, parar, describir el problema con detalle y pedirle ayuda a Mateo o buscar en la documentación oficial antes de intentar soluciones creativas.
