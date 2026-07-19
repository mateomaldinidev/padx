# Admin Reservations Specification

## Purpose

Auth0 admin authentication, admin layout, "Hoy" dashboard, admin agenda, reservations list/detail, manual booking, fixed bookings (turnos fijos), and admin cancellation with refund options.

## Data Model

- `TurnoFijo`: id, cancha_id FK, dia_semana (enum lunes..domingo), hora_inicio (time), hora_fin (time), jugador_nombre, jugador_telefono (nullable), notas_internas (nullable), inicio_vigencia (date), activa (bool default true), created_at, updated_at.
- `ReservaEvent`: id, reserva_id FK, tipo (enum: creada|pago_aprobado|email_enviado|cancelada_jugador|cancelada_admin|completada|no_show|marcada_pagada|reembolso), descripcion (text), created_at, created_by (UUID nullable, admin or null for system).
- Uses existing `Club.admin_user_id` (Auth0 `sub`) and `Reserva`.

## Requirements

### Requirement: Auth0 Integration

The system MUST validate JWTs from the Auth0 tenant JWKS on every route under `/admin` and `/api/admin`, MUST reject missing/invalid tokens with 401 `TOKEN_INVALIDO`, MUST look up `Club` by `admin_user_id = sub` and return 403 `ADMIN_SIN_CLUB` if none exists, and MUST attach the resolved `club_id` to the request context.

#### Scenario: Token valid but no club
- GIVEN a valid JWT whose `sub` is not in any `Club.admin_user_id`
- WHEN the request reaches an admin route
- THEN the system MUST return 403 `ADMIN_SIN_CLUB`

#### Scenario: Cross-club access blocked
- GIVEN admin A requests reservation belonging to club B
- WHEN the route resolves the reservation
- THEN the system MUST verify `reserva.club_id == request.club_id`
- AND MUST return 403 `CLUB_INVALIDO` otherwise

### Requirement: Admin Layout Data

The system MUST expose `GET /api/admin/me` returning club nombre, logo_url, admin email (from JWT), and sidebar nav items (Hoy, Agenda, Reservas, Configuración) with their route paths.

### Requirement: Dashboard "Hoy"

The system MUST expose `GET /api/admin/hoy` returning: `turnos_confirmados_hoy` (count), `ingresos_hoy` (sum of `precioTotalCentavos` for reservas confirmadas/completadas with `inicio` today), `canchas_ocupadas_ahora` (count where `inicio <= now <= fin` and estado in confirmada/completada), `proximo_turno` (next reservation starting after now), and `turnos_del_dia` list ordered by `inicio` with horario, cancha nombre, jugador_nombre, estado badge, pago badge.

### Requirement: Admin Agenda

The system MUST expose `GET /api/admin/agenda?semana=...&cancha=...` returning the same slot grid as the public agenda but enriched: `ocupado` slots MUST include `jugador_nombre` and `pago_estado`; `fijo` slots MUST include `turno_fijo_id`. The payload MUST include a `+ Reserva` action URL.

### Requirement: Reservations List

The system MUST expose `GET /api/admin/reservas` with query params: `fecha_desde`, `fecha_hasta`, `cancha_id`, `estado`, `busqueda` (partial, case-insensitive on `jugador_nombre`), `pagina` (default 1), `por_pagina` (default 20, max 50). Response MUST include items (fecha, horario, cancha, jugador_nombre, estado, pago estado, monto_centavos, `wa.me/{whatsapp}` link) and pagination metadata `total`, `pagina`, `por_pagina`, `total_paginas`.

#### Scenario: Page size cap
- GIVEN a request with `por_pagina=100`
- WHEN the system processes the request
- THEN the system MUST clamp to 50 and return 200 with the capped result

### Requirement: Reservation Detail

The system MUST expose `GET /api/admin/reservas/{id}` returning full reservation, jugador data, payment data, and `eventos` (chronological ReservaEvent log). Available actions per state:

| estado | Acciones |
|--------|----------|
| pendiente_pago | cancelar, marcar_pagada (manual) |
| confirmada | cancelar (con reembolso), marcar_no_show |
| cancelada | ninguna (solo lectura) |
| completada | ninguna (solo lectura) |
| no_show | ninguna (solo lectura) |

Every state change MUST append a `ReservaEvent` entry.

### Requirement: Manual Booking

The system MUST expose `POST /api/admin/reservas` allowing the admin to create reservations for any available slot, bypassing `anticipacion_maxima_semanas`, with optional `notas_internas`, optional payment link generation (returns `init_point` for the admin to share, no auto-redirect), and `origen_publico=false`.

#### Scenario: Admin books beyond public anticipation
- GIVEN a slot 12 weeks ahead
- WHEN admin creates the reservation
- THEN the system MUST NOT enforce `anticipacion_maxima_semanas`
- AND `origen_publico` MUST be `false`

### Requirement: Fixed Bookings (Turnos Fijos)

The system MUST expose CRUD for turnos fijos: create with cancha_id, dia_semana, hora_inicio, hora_fin, jugador_nombre (required), jugador_telefono (optional), notas_internas, `inicio_vigencia` (required, default today). Read MUST include a 30-day preview of affected dates. Update MUST allow nombre/telefono/notas; hora fields MUST NOT be modified after creation (delete + recreate required). Soft delete (`activo=false`) MUST be supported; hard delete MUST be rejected with 409 `TURNO_FIJO_CON_RESERVAS` if any reservation with `origen_publico=false` references the slot.

#### Scenario: Fixed booking blocked on blocked day
- GIVEN a turno fijo on martes 18:00-19:30 and the club has a `DiaBloqueado` on that martes
- WHEN the slot engine generates the grid
- THEN the slot MUST NOT render as `fijo`
- AND no reservation MUST be generated

### Requirement: Admin Cancellation

The system MUST expose `POST /api/admin/reservas/{id}/cancelar` with body `{ tipo_reembolso: total|parcial|ninguno, monto_parcial_centavos?, motivo?, notificar_whatsapp?: bool }`. `total`/`parcial` MUST trigger the MP refund API; on success MUST set `Reserva.estado=cancelada`, update `Pago.estado` to `reembolsado` or `reembolso_parcial`, append a `cancelada_admin` event with `motivo` and refund info, and release the slot.

#### Scenario: WhatsApp notification link
- GIVEN `notificar_whatsapp = true` on a successful cancellation
- WHEN the cancellation completes
- THEN the response MUST include a `wa.me/{jugador_whatsapp}?text=...` link with a pre-armed cancellation message