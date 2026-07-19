# Propuesta: Backend MVP — padx. API en FastAPI

> **Versión**: Mayo 2026 — actualizado Julio 2026  
> **Estado**: En planificación (fase SDD: propuesta)  
> **Stack**: Python · FastAPI · PostgreSQL · SQLAlchemy · Alembic · Auth0 · MercadoPago · Resend · Railway

---

## 📌 ¿De qué va esto?

**padx.** es un sistema de reservas para canchas de pádel en Argentina. El cliente es el dueño de la cancha — no el jugador. El jugador entra al link de la cancha, elige un horario, paga con MercadoPago y listo. El dueño deja de ser operador de WhatsApp 24/7.

Este documento es la **propuesta formal** para construir el backend completo del MVP. Es la primera fase de una migración total de stack:

| Antes (plan viejo — descartado) | Ahora |
|---|---|
| TanStack Start + TypeScript | FastAPI + Python |
| Supabase (Auth + DB + Realtime) | Auth0 + PostgreSQL propio |
| Drizzle ORM | SQLAlchemy + Alembic |
| Vercel | Railway |
| Monolito fullstack | API REST primero, Angular después |

---

## 🎯 ¿Qué vamos a construir?

### La API REST completa de padx. con 29 features

El MVP se divide en 5 capacidades. Cada capacidad agrupa funcionalidades relacionadas.

---

## 🏗️ Capacidad 1: `club-infrastructure` — El club y su configuración

Todo lo que el dueño necesita para dar de alta su club, configurar canchas, precios, reglas y gestionar su cuenta.

### F1 · Onboarding del club

**Qué hace**: cuando un dueño nuevo se registra, pasa por un wizard de configuración inicial.

**Flujo completo**:
1. El dueño entra por primera vez (club sin canchas → se detecta automáticamente)
2. **Paso 1 — Nombre del club**: ingresa el nombre. El sistema genera automáticamente un slug URL-friendly. Ejemplo: "Complejo Central" → `complejo-central`. Si ya existe, sugiere alternativas (`complejo-central-2`, `complejo-central-mdp`). El dueño puede editarlo manualmente.
3. **Paso 2 — Canchas**: crea al menos una cancha. Nombre obligatorio, descripción opcional. Puede crear varias de una. Las canchas se ordenan por el orden en que las crea.
4. **Confirmación**: resume todo y redirige al dashboard.

**Reglas de negocio**:
- El slug es único en toda la plataforma
- No se puede avanzar sin al menos una cancha
- El club queda activo automáticamente al completar el onboarding

### F2 · Configuración del club

**Qué hace**: pantalla con 6 secciones donde el admin modifica todos los aspectos de su club.

**Sección 1 — Información del club**:
- Nombre (editable)
- Slug (editable, validación de unicidad)
- Dirección (opcional)
- Teléfono (opcional)
- Logo (URL, opcional)

**Sección 2 — Canchas**:
- Ver todas las canchas del club en una lista
- Crear nueva cancha (nombre + descripción opcional)
- Editar nombre y descripción
- Desactivar cancha (soft delete: `activa = false`). Las canchas desactivadas no aparecen en la agenda pero sus datos históricos se conservan.
- Reordenar canchas (el orden define cómo aparecen en los tabs de la agenda)

**Sección 3 — Horarios y precios (franjas)**:
- Por cada cancha, una tabla de franjas de precio
- Cada franja define: qué días aplica, desde qué hora, hasta qué hora, precio
- Días: checkboxes para cada día de la semana (L, M, X, J, V, S, D). Una franja puede aplicar a varios días.
- Horario: hora de inicio y hora de fin (ej: 08:00 a 12:00)
- Precio: en pesos argentinos, se guarda en centavos para evitar errores de punto flotante ($4.500 = 450000 centavos)
- **Validación obligatoria**: no puede haber solapamiento entre franjas de una misma cancha. Si creás una franja "L-V 08:00-12:00 $4.000" y después intentás crear "L-V 10:00-14:00 $5.000", el sistema lo rechaza.
- **Botón "Aplicar a todas las canchas"**: copia la configuración de franjas de una cancha a todas las demás. Útil cuando los precios son iguales para todas las canchas.
- Sin franjas = ese horario no existe en la agenda (no se puede reservar)

**Sección 4 — Cobros y pagos**:
- Toggle: "Cobro anticipado activo" (on/off)
- Si está ON → elegir tipo: "Cobro total" o "Seña"
- Si es seña → porcentaje (ej: 50%). El jugador paga el 50% al reservar, el resto en la cancha.
- Si está OFF → el jugador reserva sin pagar. Confirmación directa.
- Credenciales de MercadoPago: `access_token` y `webhook_secret`. Sin esto, el cobro anticipado no funciona.
- Si el dueño activa el toggle de cobro pero no cargó credenciales de MP, el sistema muestra un mensaje: "Necesitás conectar tu cuenta de MercadoPago para activar el cobro anticipado."

**Sección 5 — Reglas de reserva**:
- Duración del turno en minutos (default: 90)
- Anticipación máxima en semanas (default: 4). Los jugadores no pueden reservar más allá de X semanas.
- Timeout de cancelación automática en minutos (default: 30). Si un jugador inicia una reserva y no completa el pago en X minutos, la reserva se cancela automáticamente. Esto evita slots bloqueados por gente que abandonó el checkout de MP.

**Sección 6 — Cuenta**:
- Email del admin (el que usa para login con Auth0)
- Cambiar contraseña (redirige a Auth0)
- Cerrar sesión

### F3 · Bloqueo de días

**Qué hace**: el admin puede marcar días completos como "cerrado" para todas las canchas.

**Casos de uso**:
- Feriados nacionales
- Día de mantenimiento
- Evento privado que ocupa todo el complejo
- Vacaciones del personal

**Comportamiento**:
- Se bloquea el día completo (00:00 a 23:59)
- Aplica a **todas las canchas** del club
- En la agenda pública, ese día no aparece en el navegador de semana (se saltea) o aparece como "Cerrado"
- Los turnos fijos que caen en un día bloqueado no se generan
- Si ya hay reservas para ese día, se muestran pero no se pueden crear nuevas
- Se puede desbloquear en cualquier momento
- El bloqueo se puede programar para fechas futuras

### F4 · Free trial de 30 días

**Qué hace**: los primeros 30 días son gratis para que el dueño pruebe el sistema.

**Implementación**:
- Al crear el club, se setea `en_periodo_prueba = true` y `trial_expira_en = ahora + 30 días`
- Durante el trial, el club funciona normalmente, sin restricciones
- Un middleware verifica en cada request: si `trial_expira_en` ya pasó y el club sigue en trial, se rechazan las requests con un mensaje "Tu período de prueba terminó. Contactanos para continuar."
- El admin recibe un aviso 48 horas antes de que venza el trial
- Después del trial, el dueño coordina el pago manualmente (no hay billing automático en el MVP)

---

## 🎾 Capacidad 2: `public-agenda` — Lo que ve el jugador

Todo lo que está del lado público, sin autenticación. El jugador llega al link de la cancha y desde ahí hace todo.

### F5 · Agenda pública por club

**Qué hace**: la página principal que ve el jugador cuando entra a `padx.ar/{slug-del-club}`.

**Componentes de la página (lo que devuelve la API)**:

1. **Header del club**:
   - Logo (si tiene)
   - Nombre del club
   - Dirección (si tiene)

2. **Tabs de canchas**:
   - Una tab por cada cancha activa, ordenadas según configuración
   - Solo muestra canchas con `activa = true`
   - Al cambiar de tab, cambia la grilla de slots

3. **Navegador de semana**:
   - Fecha actual resaltada
   - Flechas ← → para navegar semanas
   - Botón "Hoy" para volver a la semana actual
   - Rango visible: desde hoy hasta `anticipacion_maxima_semanas` semanas adelante
   - Semanas pasadas no se pueden navegar (o se muestran como solo lectura)

4. **Grilla de slots**:
   - Filas = horarios (cada `duracion_turno_minutos` minutos, empezando desde la primera franja)
   - Columnas = días de la semana (Lunes a Domingo)
   - Cada celda = un slot con uno de tres estados:

| Estado | Visual | Comportamiento |
|---|---|---|
| **Disponible** | Fondo verde sutil, muestra precio | Clickeable → abre modal de reserva |
| **Ocupado** | Fondo gris, texto "Ocupado" | No clickeable |
| **Turno fijo** | Fondo ámbar, texto nombre del jugador habitual | No clickeable |

5. **Leyenda**:
   - ■ Disponible ■ Ocupado ■ Turno fijo

6. **Footer**:
   - "Reservas gestionadas por padx."
   - Sin links a marketplace ni a otros clubes

**Endpoint sugerido**: `GET /{slug}?semana=2026-07-20&cancha={canchaId}`

### F6 · Motor de generación de slots

**Qué hace**: es la función más importante del sistema. Para una cancha y una semana dada, genera todos los slots posibles y determina el estado de cada uno.

**Algoritmo**:
1. Obtener las franjas de precio de la cancha
2. Obtener las reservas existentes para esa semana (estados: `pendiente_pago`, `confirmada`)
3. Obtener los turnos fijos activos de la cancha
4. Obtener los días bloqueados del club para esa semana
5. Para cada día de la semana:
   - Si el día está bloqueado → no se generan slots
   - Para cada franja de precio que aplica a ese día:
     - Generar slots de `duracion_turno_minutos` minutos desde `hora_inicio` hasta `hora_fin`
     - Para cada slot:
       - Si coincide con una reserva → estado: ocupado
       - Si coincide con un turno fijo → estado: fijo
       - Si no → estado: disponible, con el precio de la franja

**Reglas**:
- Si dos franjas se solapan (están validadas para que no pase), la primera que se definió tiene prioridad
- Los slots que empiezan en el pasado (hora ya pasada del día actual) se marcan como "pasado" y no son reservables
- Los slots parcialmente ocupados (ej: una reserva de 18:00 a 19:30 en un slot de 18:00 a 19:30) bloquean el slot completo

### F7 · Modal de reserva

**Qué hace**: cuando el jugador hace click en un slot disponible, la API devuelve los datos necesarios para armar el formulario de reserva.

**Datos que se muestran**:
- Cancha seleccionada
- Día y horario
- Precio del turno
- Si aplica seña: monto de la seña y monto restante a pagar en cancha
- Si no aplica cobro: "Reserva sin cargo. Confirmá tus datos."

**Campos del formulario**:
- Nombre completo (obligatorio, mínimo 2 caracteres)
- WhatsApp (obligatorio, validación de formato argentino: `+549...`)
- Email (opcional — si se ingresa, recibe confirmación por mail)

**Validaciones**:
- Todos los campos obligatorios con Zod/Pydantic
- WhatsApp con formato válido
- Email con formato válido si se ingresa

**Al confirmar**:
- Si el club NO cobra → la reserva se crea con estado `confirmada` directamente. Se muestra pantalla de éxito con botón de WhatsApp pre-armado.
- Si el club SÍ cobra → se crea la reserva con estado `pendiente_pago`, se genera una preferencia de MercadoPago, y se devuelve la URL de redirección (`init_point`).

### F8 · Reserva sin pago (flujo directo)

**Qué hace**: si el club tiene el toggle de cobro en OFF, el flujo es más simple.

**Flujo**:
1. Jugador elige slot → llena formulario → click en "Confirmar reserva"
2. Sistema crea la reserva con estado `confirmada`
3. Sistema crea token de cancelación (UUID, expira 2h antes del turno)
4. Sistema envía email de confirmación con link de cancelación
5. API devuelve pantalla de éxito con:
   - Datos del turno
   - Botón "Abrir WhatsApp del club" con mensaje pre-armado: "Hola, reservé para el [día] a las [hora] en [cancha]. Mi nombre es [nombre]."
   - Link de cancelación por si necesita cancelar

---

## 💳 Capacidad 3: `payment-integration` — MercadoPago

### F9 · Checkout Pro con MercadoPago

**Qué hace**: cuando el club tiene cobro activado, el jugador paga a través de MercadoPago.

**Flujo completo**:
1. Jugador completa el formulario de reserva
2. Sistema crea la reserva con estado `pendiente_pago` + registro en tabla `pagos` con estado `pendiente`
3. Sistema crea una preferencia de pago en MercadoPago:
   - Ítem: "Turno [cancha] — [día] [horario]" con el monto (total o seña)
   - `external_reference`: ID de la reserva
   - `notification_url`: webhook de padx. para recibir confirmación
   - `back_urls`: URLs de retorno (éxito, fallo, pendiente)
   - `auto_return: approved`
4. API devuelve la URL `init_point` al frontend
5. El jugador es redirigido a MercadoPago
6. Paga (o no) en la pantalla de MP
7. MP redirige al jugador de vuelta a padx. (success/failure/pending)
8. **En paralelo**, MP envía una notificación al webhook de padx. con el resultado del pago

**Credenciales por club**:
- Cada club tiene sus propias credenciales de MP (`mp_access_token`, `mp_webhook_secret`)
- Las preferencias de pago se crean usando el access token del club
- El webhook se configura en el dashboard de MP del club, apuntando a `https://padx.ar/api/webhooks/mercadopago/{clubId}`

### F10 · Webhook de MercadoPago

**Qué hace**: endpoint que recibe las notificaciones de pago de MercadoPago.

**Endpoint**: `POST /api/webhooks/mercadopago/{clubId}`

**Procesamiento**:
1. Recibe el payload y el header `x-signature`
2. Busca el `webhook_secret` del club
3. Valida la firma del webhook (HMAC-SHA256)
4. Si el evento es `payment` → obtiene el `payment_id` y consulta el estado real del pago a la API de MP (nunca confiar solo en la notificación)
5. Actualiza la reserva y el pago según el estado:
   - `approved` → reserva `confirmada`, pago `aprobado`, envía email de confirmación
   - `rejected` → pago `rechazado`. La reserva sigue `pendiente_pago` hasta que el cron la cancela.
   - `pending` → sin cambios, esperar
6. **Idempotencia**: si el mismo pago ya fue procesado, ignorar. Usar `mp_pago_id` como clave.

**Seguridad**:
- La firma del webhook se valida siempre, sin excepción
- El secreto se compara en tiempo constante para evitar timing attacks
- Si la firma no coincide → 401, no se procesa nada

### F11 · Reembolso vía API de MercadoPago

**Qué hace**: cuando el admin cancela una reserva y elige reembolsar (total o parcial), se llama a la API de MercadoPago para devolver el dinero.

**Flujo**:
1. Admin hace click en "Cancelar reserva" → modal con opciones de reembolso
2. Si elige "Reembolso total" → API de MP: `POST /v1/payments/{mp_pago_id}/refunds`
3. Si elige "Reembolso parcial" → se envía el monto a devolver
4. Si elige "Sin reembolso" → solo se cambia el estado
5. Se actualiza el estado del pago a `reembolsado` o `reembolso_parcial`
6. Se actualiza el estado de la reserva a `cancelada`
7. Se libera el slot

---

## 🔐 Capacidad 4: `admin-reservations` — El panel del dueño

Todo lo que el admin ve y hace después de loguearse. Rutas protegidas con Auth0.

### F12 · Auth0 — Login del admin

**Qué hace**: el dueño del club se autentica con Auth0.

**Flujo**:
1. Admin entra a `/admin/login`
2. Es redirigido a Auth0 (Universal Login)
3. Ingresa email y contraseña (o Google, si se configura)
4. Auth0 redirige de vuelta con un JWT (access token)
5. El frontend guarda el token y lo envía en cada request como `Authorization: Bearer {token}`
6. El backend valida el JWT contra el JWKS de Auth0 en cada request a rutas `/admin/*` y `/api/admin/*`
7. Cuando el token expira, se usa el refresh token para obtener uno nuevo

**Protección de rutas**:
- Middleware que verifica el JWT en todas las rutas bajo `/admin` y `/api/admin`
- Si no hay token o es inválido → 401
- Si el token es válido pero el `adminUserId` no pertenece a ningún club → 403
- El `clubId` se obtiene del token (claim personalizado) o se busca por `sub` en la tabla `clubs`

### F13 · Layout del admin (datos para el frontend)

**Qué devuelve la API**: datos necesarios para armar el layout del panel.

**Topbar**:
- Logo de padx.
- Nombre del club
- Avatar/email del admin

**Sidebar — navegación**:
- Hoy → `/admin/hoy`
- Agenda → `/admin/agenda`
- Reservas → `/admin/reservas`
- Configuración → `/admin/configuracion`

**Comportamiento responsive**:
- La API es la misma para mobile y desktop
- Mobile: el frontend decide mostrar mensaje "Optimizado para desktop"

### F14 · Dashboard "Hoy"

**Qué hace**: resumen del día actual para el admin.

**Datos que devuelve**:
- **Stats del día**:
  - Turnos confirmados hoy
  - Ingresos del día (suma de precios totales de reservas confirmadas y completadas de hoy)
  - Canchas ocupadas ahora (reservas cuyo `inicio <= ahora <= fin`)
  - Próximo turno (el que empieza más cerca)
- **Tabla de turnos del día**:
  - Lista de todas las reservas del día actual
  - Ordenadas por horario
  - Columnas: horario, cancha, jugador, estado (badge), pago (badge)
  - Turno en curso: resaltado visualmente
  - Turnos pasados: opacidad reducida
  - Cada fila tiene link al detalle de la reserva

### F15 · Agenda del admin

**Qué hace**: la misma grilla que la agenda pública, pero con información adicional para el admin.

**Diferencias con la agenda pública**:
- Slots ocupados muestran el **nombre del jugador** y un badge con el **estado del pago** (pendiente, aprobado, seña)
- Botón "+ Reserva" siempre visible arriba de la grilla
- Click en slot disponible → abre modal de creación manual (F18)
- Click en slot ocupado → va al detalle de la reserva (F17)
- Click en slot fijo → va al detalle del turno fijo (F19)

### F16 · Lista de reservas

**Qué hace**: historial completo de reservas con filtros, búsqueda y paginación.

**Endpoint**: `GET /api/admin/reservas`

**Parámetros de query**:
- `fecha_desde`, `fecha_hasta` — filtrar por rango de fechas
- `cancha_id` — filtrar por cancha
- `estado` — filtrar por estado (`pendiente_pago`, `confirmada`, `cancelada`, `completada`, `no_show`)
- `busqueda` — buscar por nombre del jugador (búsqueda parcial, case-insensitive)
- `pagina` — página actual (default: 1)
- `por_pagina` — resultados por página (default: 20, máximo: 50)

**Respuesta**:
- Array de reservas con datos resumidos: fecha, horario, cancha, jugador, estado, pago, monto
- Metadata de paginación: `total`, `pagina`, `por_pagina`, `total_paginas`
- Cada reserva incluye link al detalle
- El teléfono del jugador se devuelve como link `wa.me/{whatsapp}`

### F17 · Detalle de reserva

**Qué hace**: vista completa de una reserva individual.

**Datos que devuelve**:
- **Información del turno**: cancha, fecha, horario de inicio y fin, duración
- **Información del jugador**: nombre, WhatsApp (link), email (si tiene)
- **Información del pago**: monto total, monto de seña (si aplica), estado del pago, ID de pago de MP
- **Historial de eventos**: lista cronológica de todo lo que pasó con esta reserva:
  - "Creada" — fecha y hora
  - "Pago aprobado" — fecha, monto, ID de MP
  - "Email enviado" — fecha
  - "Cancelada por jugador" — fecha
  - "Cancelada por admin" — fecha, motivo, reembolso
  - "Completada" — fecha
- **Metadatos**: origen (`origen_publico` true/false), notas internas

**Acciones disponibles** (según estado actual):
| Estado actual | Acciones disponibles |
|---|---|
| `pendiente_pago` | Cancelar, Marcar pagada (manual) |
| `confirmada` | Cancelar (con opciones de reembolso), Marcar no-show |
| `cancelada` | Ninguna (solo lectura) |
| `completada` | Ninguna (solo lectura) |
| `no_show` | Ninguna (solo lectura) |

### F18 · Reserva manual (creada por el admin)

**Qué hace**: el admin puede crear una reserva manualmente para un jugador que llamó por teléfono o apareció en persona.

**Flujo**:
1. Admin hace click en "+ Reserva" o en un slot disponible de la agenda admin
2. Selecciona: cancha, fecha, horario disponible
3. Completa datos del jugador: nombre, WhatsApp, email (opcional)
4. Toggle: "¿Cobro anticipado?"
   - Si ON → selecciona tipo (total/seña) y monto. Se genera link de pago de MP para compartir.
   - Si OFF → la reserva se crea directamente con estado `confirmada`
5. Checkbox: "Notas internas" (texto libre, solo visible para admins)
6. La reserva se crea con `origenPublico = false`

**Diferencia con reserva pública**:
- El admin puede elegir cualquier slot disponible, incluso los que están fuera del rango normal de reserva pública
- No hay validación de anticipación máxima
- El admin puede dejar notas internas
- Si activa cobro, el link de MP se genera pero no se redirige automáticamente — el admin copia el link y se lo manda al jugador por WhatsApp

### F19 · Turnos fijos

**Qué hace**: el admin puede crear bloqueos recurrentes para jugadores habituales.

**Creación**:
1. Seleccionar cancha
2. Elegir día de la semana (L, M, X, J, V, S, D)
3. Definir horario de inicio y fin
4. Nombre del jugador habitual (obligatorio)
5. Teléfono del jugador (opcional)
6. Notas internas (opcional)
7. Fecha de inicio de vigencia (desde cuándo aplica)

**Vista previa**: antes de confirmar, el sistema muestra cómo quedaría la agenda con este turno fijo aplicado (los próximos 30 días).

**Comportamiento**:
- El motor de slots (F6) los incluye automáticamente al generar la grilla
- Bloquean el slot para siempre, hasta que el admin los elimine o los desactive
- Se muestran en color ámbar con el nombre del jugador
- Si el día está bloqueado (F3), los turnos fijos no se generan para ese día

**Detalle de turno fijo**:
- Datos completos del turno fijo
- Editar: nota interna, nombre del jugador, teléfono
- Desactivar (soft delete: `activo = false`)
- Eliminar definitivamente (solo si no tiene reservas asociadas)

### F20 · Cancelación por el admin

**Qué hace**: el admin puede cancelar una reserva con opciones de reembolso.

**Flujo**:
1. Admin hace click en "Cancelar reserva" desde el detalle
2. Modal con:
   - Resumen de la reserva (jugador, cancha, horario, monto)
   - Opciones de reembolso: Total, Parcial (monto a devolver), Sin reembolso
   - Checkbox: "Notificar al jugador por WhatsApp" (genera link pre-armado para que el admin copie y pegue)
   - Motivo de cancelación (nota interna)
3. Al confirmar:
   - Si hay reembolso → llama a la API de MP para devolver el dinero (F11)
   - Cambia estado de reserva a `cancelada`
   - Cambia estado de pago según corresponda (`reembolsado`, `reembolso_parcial`, sin cambios)
   - Libera el slot
   - Muestra mensaje de éxito con link de WhatsApp pre-armado para notificar al jugador

---

## ⚙️ Capacidad 5: `system-infrastructure` — Lo que mantiene todo andando

### F21 · Emails transaccionales (Resend)

**Qué hace**: envía emails automáticos relacionados con reservas.

**Emails del sistema**:
1. **Confirmación de reserva**: se envía cuando la reserva pasa a estado `confirmada` (ya sea directo sin pago o después del pago aprobado). Contiene:
   - Datos del turno
   - Link de cancelación con token único
   - Información de contacto del club
2. **Aviso de trial por vencer**: 48 horas antes de que expire el free trial. Contiene:
   - Fecha de vencimiento
   - Instrucciones para continuar

**Implementación**:
- Templates HTML con el design system de padx. (dark theme, Syne + Space Mono, verde #4ade80)
- El remitente es `reservas@padx.com.ar`
- Se usa el SDK de Resend (`resend` Python package o llamadas directas a la API REST)

### F22 · Cron jobs

**Qué hace**: tareas automáticas que corren en intervalos regulares dentro del proceso Uvicorn.

**Tarea 1 — Cancelar reservas impagas vencidas**:
- Corre cada 5 minutos
- Busca todas las reservas en estado `pendiente_pago` cuyo `created_at` tiene más de X minutos (configurado por club en `minutos_para_cancelar_sin_pago`, default: 30)
- Las cambia a estado `cancelada`
- Libera los slots

**Implementación**:
- El job se inicializa en el evento `startup` de FastAPI
- Usa `asyncio.create_task` con un loop que duerme 5 minutos entre ejecuciones
- Cada ejecución loguea: timestamp, cuántas reservas se cancelaron
- Si falla, loguea el error y continúa (no crashea el servidor)

### F23 · Seed de datos de prueba

**Qué hace**: script que popula la base de datos con datos realistas para desarrollo y testing.

**Qué crea**:
1. **Club**: "Complejo Central" con slug `complejo-central`, dirección en Mar del Plata, trial activo
2. **Canchas**: "Cancha 1", "Cancha 2", "Cancha Techada" (3 canchas activas)
3. **Franjas de precio** para cada cancha:
   - L-V 08:00-12:00 → $3.500
   - L-V 12:00-18:00 → $4.500
   - L-V 18:00-23:00 → $5.500
   - S-D 09:00-14:00 → $5.000
   - S-D 14:00-22:00 → $6.000
4. **Turnos fijos**:
   - Cancha 1: todos los martes y jueves 18:00-19:30, jugador "Lucas Fernández"
   - Cancha 2: todos los sábados 10:00-11:30, jugador "Grupo Rodríguez"
5. **Reservas de prueba** (varios estados):
   - Confirmadas para hoy y mañana
   - Pendientes de pago (creadas hace 10 min, a punto de vencer)
   - Canceladas (ayer)
   - Completadas (ayer, ya pasaron)
   - Creadas por admin (`origenPublico = false`)
6. **Pagos** asociados a las reservas confirmadas
7. **Tokens de cancelación** para reservas no canceladas

**Comportamiento**:
- **Idempotente**: si el club `complejo-central` ya existe, lo reutiliza. Si no, lo crea.
- Antes de insertar reservas, turnos fijos y franjas nuevas, elimina los anteriores para no duplicar.
- Se corre con `python -m app.seed` o `uv run python -m app.seed`

### F24 · Waitlist (landing page)

**Qué hace**: captura emails de interesados antes del lanzamiento.

**Endpoint**: `POST /api/waitlist`
- Body: `{ "email": "dueño@cancha.com", "nombre_club": "Complejo Norte" }` (nombre_club opcional)
- Validación: email con formato válido, no vacío
- Si el email ya existe: devuelve 200 como si se hubiera guardado (no revela si ya estaba)
- Si es nuevo: guarda en tabla `waitlist` y devuelve 200

**Regla de negocio**: sin doble opt-in, sin spam. "Te escribimos una sola vez cuando lancemos."

### F25 · Páginas de error

**Qué devuelve la API**:
- **404**: cuando el club no existe (`/{slug}` inválido) o una ruta admin no existe
- **401**: cuando no hay token de Auth0 o es inválido
- **403**: cuando el token es válido pero el admin no pertenece a ese club
- **422**: errores de validación de Pydantic (campos faltantes, formatos inválidos)
- **500**: errores internos del servidor (nunca muestran stack traces)

**Formato de error estándar**:
```json
{
  "error": {
    "code": "CLUB_NOT_FOUND",
    "message": "No se encontró un club con ese link.",
    "status": 404
  }
}
```

---

## 📊 Pricing — Los 3 tiers

| Tier | Canchas | Precio mensual |
|---|---|---|
| **Básico** | 1 a 3 | A definir (ARS) |
| **Intermedio** | 4 a 6 | A definir (ARS) |
| **Complejo** | 7 o más | A definir (ARS) |

**Reglas**:
- Mismas features para todos los tiers
- Precio en pesos argentinos (porque MercadoPago opera en ARS)
- Sin comisión por turno — siempre
- Free trial de 30 días para todos los tiers
- En el MVP, el billing es manual (no hay cobro automático con tarjeta)

---

## ❌ Lo que NO se construye en este MVP

| Feature excluida | Motivo |
|---|---|
| Frontend Angular | Fase separada, después de la API |
| Cuentas de jugador | MVP usa nombre+WhatsApp por reserva. El schema se diseña preparado para agregar `jugadores` después |
| WhatsApp API paga | Solo usamos botones con mensajes pre-armados y el mensaje de bienvenida gratuito de WhatsApp Business |
| Reportes y métricas | El dashboard "Hoy" cubre lo mínimo. Reportes avanzados son fase 2 |
| Reglas de cancelación configurables | Simplificamos: el club nunca retiene un porcentaje. Si el jugador canceló con anticipación, el dueño devuelve manualmente |
| Membresías / socios | Fase 2 |
| Bloqueo por cancha individual | Solo bloqueo de día completo para todas las canchas |
| Historial unificado del jugador | Fase 2 (necesita tabla `jugadores`) |
| Recordatorios automáticos por WhatsApp | Fase 2 |
| App mobile nativa | Fase 3 o nunca |

---

## 🗄️ Base de datos — Tablas del MVP

El schema se porta desde el diseño original (Drizzle/TypeScript) a SQLAlchemy/Python. Las tablas son:

| Tabla | Qué guarda | Registros clave |
|---|---|---|
| `clubs` | Datos del club, config, credenciales MP, trial | slug único, adminUserId |
| `canchas` | Canchas del club | orden, activa |
| `franjas_precio` | Precios por cancha/día/horario | validación no-overlap |
| `reservas` | Cada reserva individual | estado, origen, jugador |
| `pagos` | Pagos asociados a reservas | idempotencia por mp_pago_id |
| `tokens_cancelacion` | Tokens únicos para cancelar | UUID, expiración, usado |
| `turnos_fijos` | Bloqueos recurrentes | día_semana, activo |
| `waitlist` | Emails de interesados | único |

**Decisiones de diseño del schema**:
- Precios en **centavos** (integer) para evitar errores de punto flotante
- Nunca se borran datos (soft delete con campos `activo`, `estado`)
- UUIDs como primary keys (no integers autoincrementales — seguridad, no predecibles)
- Timestamps con timezone (`created_at`, `updated_at`) en todas las tablas
- El jugador no tiene tabla propia en el MVP (`jugador_nombre`, `jugador_whatsapp`, `jugador_email` viven en `reservas`)

---

## 🔗 Dependencias externas

| Servicio | Para qué | Qué necesitamos |
|---|---|---|
| **Railway** | Hosting de la API + PostgreSQL | Cuenta, proyecto, base de datos provisionada |
| **Auth0** | Login de admins | Tenant, aplicación SPA, JWKS endpoint |
| **MercadoPago** | Cobros y reembolsos | App de vendedor, access token, webhook secret (por club) |
| **Resend** | Emails transaccionales | API key, dominio verificado |

---

## ⚠️ Riesgos y cómo los mitigamos

| Riesgo | Probabilidad | Mitigación |
|---|---|---|
| Webhooks de MP duplicados o fuera de orden | Media | Idempotencia con `mp_pago_id`, state machine que solo permite transiciones válidas |
| Motor de slots lento con muchos datos | Baja | Queries async con asyncpg, generar grilla en memoria por request, agregar caché si hace falta |
| Aislamiento entre clubes (multi-tenant) | Baja | `clubId` en cada query, Auth0 `sub` mapeado a `adminUserId`, nunca se cruzan datos |
| Club con trial vencido sigue operando | Baja | Middleware en todas las rutas admin que chequea `trial_expira_en`, rechaza si expiró |
| Edge cases en validación de solapamiento de franjas | Baja | Tests exhaustivos con casos borde (medianoche, solapamiento parcial, días múltiples) |
| El dueño no tiene cuenta de MercadoPago vendedor | Alta | El toggle de cobro anticipado aparece desactivado por defecto. Si intenta activarlo sin credenciales, el sistema le avisa. No es responsabilidad de padx. configurarle MP. |

---

## ✅ Criterios de éxito — ¿Cómo sabemos que el MVP está listo?

- [ ] La agenda pública carga en `/{slug}` mostrando la grilla semanal correcta con slots disponibles, ocupados y fijos
- [ ] Un jugador puede reservar un slot, pagar con MercadoPago, y recibir un email de confirmación con link de cancelación
- [ ] Un jugador puede cancelar su reserva desde el link del email y el estado se actualiza correctamente
- [ ] El admin hace login con Auth0 y ve el dashboard con los stats del día
- [ ] El admin puede crear, ver, filtrar, cancelar (con reembolso) y crear manualmente reservas
- [ ] El admin puede configurar canchas, franjas de precio (sin solapamiento), ajustes de cobro y bloqueos de día
- [ ] Los turnos fijos generan automáticamente las reservas correspondientes
- [ ] El cron job cancela reservas impagas que excedieron el tiempo límite
- [ ] La waitlist captura emails y los guarda en la base de datos
- [ ] El seed de datos crea el club de prueba con datos realistas y el flujo completo funciona en desarrollo
- [ ] Todos los endpoints devuelven errores con formato consistente para casos inválidos (404, 401, 403, 422, 500)

---

## 📁 Estructura esperada del proyecto

```
padx./
├── backend/                    ← NUEVO: todo el código de la API
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            ← entrada de FastAPI
│   │   ├── config.py          ← pydantic-settings
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── session.py     ← async session factory
│   │   │   └── models/        ← SQLAlchemy models
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py        ← Dependency Injection (get_db, get_current_admin)
│   │   │   └── routes/        ← FastAPI routers
│   │   ├── services/          ← lógica de negocio
│   │   ├── schemas/           ← Pydantic schemas (request/response)
│   │   ├── crons/             ← tareas programadas
│   │   └── templates/         ← emails HTML
│   └── tests/
│       ├── conftest.py
│       └── ...
├── recursos/
│   └── ACTUALIZADO/           ← esta carpeta
├── openspec/                  ← artefactos SDD
├── DESIGN-SYSTEM.md           ← se mantiene
├── DATABASE.md                ← se reemplaza/actualiza
└── ROADMAP.md                 ← se actualiza
```

---

> **Próximo paso**: `sdd-spec` — especificaciones técnicas detalladas con endpoints, modelos de datos, reglas de validación y flujos.
