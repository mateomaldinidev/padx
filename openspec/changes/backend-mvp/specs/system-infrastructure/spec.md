# System Infrastructure Specification

## Purpose

Resend email service, cron auto-cancel of unpaid reservations, idempotent seed data, waitlist capture, standardized error handling, and Railway health checks.

## Data Model

- `Waitlist`: id (UUID PK), email (text, unique-indexed), nombre_club (text nullable), created_at, updated_at.
- Uses existing `Reserva.email_enviado` (bool) for delivery tracking and `Club.trial_expira_en` for the trial-warning cron.

## Requirements

### Requirement: Email Service

The system MUST send emails via Resend REST API from `reservas@padx.com.ar` using the padx. design-system templates (dark theme, Syne/Space Mono, verde #4ade80). Two transactional templates MUST exist: (1) `booking_confirmation` containing slot data and a cancellation link `{PUBLIC_URL}/cancelar/{token}`; (2) `trial_warning` containing the expiration date and continuation instructions.

#### Scenario: Email dispatch on confirmed booking
- GIVEN a reservation transitions to `confirmada` and `jugador_email` is present
- WHEN the confirmation handler runs
- THEN the system MUST send the `booking_confirmation` email
- AND MUST set `Reserva.email_enviado = true` only after a successful Resend API response (HTTP 2xx)

#### Scenario: Resend API failure
- GIVEN the Resend API returns HTTP 5xx
- WHEN the handler attempts to send
- THEN the reservation MUST remain `confirmada`
- AND `email_enviado` MUST remain `false`
- AND the system MUST log the failure but MUST NOT throw to the caller

### Requirement: Cron — Unpaid Reservation Auto-Cancel

The system MUST run an asyncio loop scheduled on Uvicorn `startup` that every 5 minutes queries `Reserva` rows with `estado=pendiente_pago` whose `created_at < now - minutos_para_cancelar_sin_pago` (per-club threshold) and transitions them to `cancelada`, appending a `ReservaEvent` with tipo `cancelada_sistema`. The job MUST start on `startup` and cancel itself on `shutdown`. Failures MUST be logged and the loop MUST continue.

#### Scenario: Per-club timeout respected
- GIVEN Club A has `minutos_para_cancelar_sin_pago = 10` and Club B = 30
- WHEN a reservation created 20 minutes ago in Club A and another in Club B are scanned
- THEN Club A's reservation MUST be cancelled
- AND Club B's reservation MUST remain `pendiente_pago`

#### Scenario: Shutdown cancels loop
- GIVEN the cron loop is running
- WHEN Uvicorn emits the `shutdown` event
- THEN the loop task MUST be cancelled within 5 seconds and no further ticks MUST execute

### Requirement: Seed Data

The system MUST provide `app.seed` runnable via `uv run python -m app.seed`. It MUST be idempotent: if club `complejo-central` exists it MUST be reused; existing reservas/turnos_fijos/franjas MUST be deleted before reinserting to avoid duplicates. It MUST create Club "Complejo Central" (Mar del Plata, trial activo), 3 canchas, franjas (L-V 08-12 $3.500, L-V 12-18 $4.500, L-V 18-23 $5.500, S-D 09-14 $5.000, S-D 14-22 $6.000), 2 turnos fijos, reservas in every estado (confirmadas hoy/mañana, pendientes hace 10 min, canceladas ayer, completadas ayer, origen_publico=false), pagos + tokens for non-cancelled ones.

#### Scenario: Re-running seed keeps single club
- GIVEN the seed has run once
- WHEN the seed runs again
- THEN the count of clubs with `slug=complejo-central` MUST remain 1
- AND reservas MUST be replaced, not duplicated

### Requirement: Waitlist API

The system MUST expose `POST /api/waitlist` accepting `{ email: str, nombre_club?: str }` with Pydantic email validation. If the email already exists the endpoint MUST return 200 with the same success payload (no leak). On new email MUST insert into `waitlist` and return 200. Rate limiting SHOULD be applied (max 3 requests per IP per 10 minutes).

#### Scenario: Duplicate email is silent success
- GIVEN `email = "a@b.com"` already exists
- WHEN `POST /api/waitlist` is called with that email
- THEN the system MUST return 200 with the standard success payload
- AND MUST NOT reveal duplication

### Requirement: Standardized Error Handling

The system MUST return a consistent error envelope for all non-2xx responses:

```json
{ "error": { "code": "ERROR_CODE", "message": "...", "status": 4xx, "details?: {} } }
```

Common codes and HTTP statuses:

| Code | HTTP | Usage |
|------|------|-------|
| `CLUB_NOT_FOUND` | 404 | Unknown slug |
| `TOKEN_INVALIDO` | 401 | Missing/invalid JWT |
| `ADMIN_SIN_CLUB` | 403 | Valid JWT, no club association |
| `CLUB_INVALIDO` | 403 | Cross-club access |
| `TRIAL_EXPIRADO` | 402 | Trial over, admin blocked |
| `VALIDACION_CAMPO` | 422 | Pydantic validation |
| `FRANJA_SOLAPADA` | 422 | Price band overlap |
| `SLOT_OCUPADO` | 409 | Double-booking |
| `TRANSICION_INVALIDA` | 409 | Invalid state machine transition |
| `FIRMA_INVALIDA` | 401 | Webhook signature mismatch |
| `MP_NO_CONFIGURADO` | 409 | Missing MP credentials |
| `ERROR_INTERNO` | 500 | Unexpected server error |

500 responses MUST NOT include stack traces; they MUST be logged server-side with a correlation id echoed in `error.details.correlation_id`.

#### Scenario: 500 hides internals
- GIVEN an unhandled exception in a route
- WHEN the global exception handler catches it
- THEN the response MUST use code `ERROR_INTERNO` with no stack trace
- AND `error.details.correlation_id` MUST be present

### Requirement: Health Check Endpoints

The system MUST expose `GET /healthz/live` returning 200 `{ "status": "ok" }` without DB access (liveness) and `GET /healthz/ready` returning 200 with a successful DB `SELECT 1` round-trip for Railway readiness probes; failure MUST return 503.

#### Scenario: DB unreachable
- GIVEN the DB connection is down
- WHEN `GET /healthz/ready` is called
- THEN the system MUST return 503 with `{ "status": "not_ready", "db": "unreachable" }`
- AND `/healthz/live` MUST still return 200