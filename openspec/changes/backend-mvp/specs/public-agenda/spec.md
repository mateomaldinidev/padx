# Public Agenda Specification

## Purpose

Player-facing public agenda at `/{slug}`, the slot generation engine, the booking form, direct (no-payment) booking, and player self-cancellation.

## Data Model

Uses `Cancha`, `FranjaPrecio`, `Reserva` (estado: pendiente_pago|confirmada|cancelada|completada|no_show), `TurnoFijo`, `DiaBloqueado`, `TokenCancelacion` (id, reserva_id FK, token UUID unique, expira_en timestamptz, usado bool, usado_en timestamptz, created_at).

## Requirements

### Requirement: Public Agenda Endpoint

The system MUST expose `GET /{slug}?semana=YYYY-MM-DD&cancha={canchaId}` returning club header (logo, nombre, direccion), tabs of active canchas ordered by `orden`, week navigator range (today → today + `anticipacion_maxima_semanas` weeks), and the slot grid for the selected cancha. Past weeks MUST be returned as read-only.

#### Scenario: Club not found
- GIVEN slug `no-existe`
- WHEN `GET /no-existe`
- THEN the system MUST return 404 `CLUB_NOT_FOUND`

#### Scenario: Inactive cancha hidden
- GIVEN a club with cancha 1 active and cancha 2 inactive
- WHEN `GET /{slug}`
- THEN the response tabs MUST include only cancha 1

### Requirement: Slot Generation Engine

The system MUST compute, per cancha and week, slots of `duracion_turno_minutos` stepping from each franja's `hora_inicio` to `hora_fin`. Slot states: `disponible` (no reservation, no turno fijo, not past, not blocked), `ocupado` (matches a reservation in estado pendiente_pago/confirmada), `fijo` (matches a turno fijo with `inicio_vigencia <= slot date` and `activo=true`), `pasado` (slot start < now), `bloqueado` (date is in `dias_bloqueados`). All comparisons MUST be performed in UTC; Argentina timezone (America/Argentina/Buenos_Aires) is used only for display boundaries.

#### Scenario: Slot partially covered by reservation
- GIVEN a reservation 18:00-19:30 and a 90-min slot 18:00-19:30
- WHEN the engine evaluates the slot
- THEN state MUST be `ocupado` (full slot blocked)

#### Scenario: Past slot on current day
- GIVEN current time is 17:00 and the slot is 14:00-15:30 today
- WHEN the engine evaluates the slot
- THEN state MUST be `past` (not available)

#### Scenario: Midnight boundary franja
- GIVEN a franja 22:00-02:00
- WHEN the engine generates slots
- THEN slots crossing midnight MUST be assigned to the start-date day and MUST NOT leak into the next day's grid

#### Scenario: Day blocked by admin
- GIVEN the club has a `DiaBloqueado` on the slot's date
- WHEN the engine evaluates any slot on that date
- THEN state MUST be `bloqueado` regardless of franjas or reservations

### Requirement: Booking Form Validation

The system MUST validate: `jugador_nombre` (min 2 chars, required), `jugador_whatsapp` (required, Argentine format `+5491XXXXXXXX` or `+549XXXXXXXX`), `jugador_email` (optional; if present, must be a valid email). Invalid input MUST return 422 with field-level `VALIDACION_CAMPO`.

#### Scenario: Invalid WhatsApp format
- GIVEN `jugador_whatsapp = "123"`
- WHEN the form is submitted
- THEN the system MUST return 422 `WHATSAPP_INVALIDO`

### Requirement: Direct Booking (No Payment)

When `tipo_cobro = sin_cobro`, the system MUST create a `Reserva` with `estado=confirmada`, generate a `TokenCancelacion` with `expira_en = reserva.inicio - 2h`, send a confirmation email if `jugador_email` is present, and return a success payload including the slot data and a pre-filled `wa.me/{club.whatsapp}` link with message "Hola, reservé para el {dia} a las {hora} en {cancha}. Mi nombre es {nombre}."

#### Scenario: No email provided
- GIVEN `jugador_email` is null and `tipo_cobro = sin_cobro`
- WHEN the booking is created
- THEN the reservation MUST be confirmed
- AND `email_enviado` MUST remain `false`
- AND `email_enviado` MUST NOT be sent

### Requirement: Player Cancellation

The system MUST expose `POST /api/reservas/cancelar/{token}` (no auth) that validates the token exists, is not `usado`, and `expira_en > now`. On success MUST transition `Reserva.estado` to `cancelada`, mark `TokenCancelacion.usado=true` and `usado_en=now`, release the slot, and return the cancelled reservation data with a `wa.me` notification link.

#### Scenario: Token already used
- GIVEN a token with `usado=true`
- WHEN `POST /api/reservas/cancelar/{token}` is called
- THEN the system MUST return 410 `TOKEN_YA_USADO`

#### Scenario: Token expired
- GIVEN `expira_en < now`
- WHEN the endpoint is called
- THEN the system MUST return 410 `TOKEN_EXPIRADO` and MUST NOT change reservation state

#### Scenario: Cancel already-cancelled reservation
- GIVEN `Reserva.estado = cancelada` already
- WHEN the token is used
- THEN the system MUST return 409 `RESERVA_YA_CANCELADA`