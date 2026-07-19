# Payment Integration Specification

## Purpose

MercadoPago Checkout Pro integration, webhook handling with HMAC-SHA256 signature validation and idempotency, refund API, the payment state machine, and concurrency control to prevent double-booking.

## Data Model

- `Pago`: id (UUID PK), reserva_id FK, mp_preferencia_id, mp_pago_id (unique-indexed for idempotency), mp_estado, mp_estado_detalle, monto_centavos (int), estado (enum: pendiente|aprobado|rechazado|reembolsado|reembolso_parcial), pagado_en (timestamptz), created_at, updated_at.
- `Reserva.estado` enum: pendiente_pago|confirmada|cancelada|completada|no_show. When `tipo_cobro=senia` and the seña is paid, the reservation represents the `seña` state via `pago.estado=aprobado` + remaining amount tracked on `Reserva.precio_senia_centavos`.

## Requirements

### Requirement: Checkout Pro Preference Creation

The system MUST create a MercadoPago preference using the club's own `mp_access_token` with: item title "Turno {cancha} — {dia} {horario}", amount = total or seña centavos, `external_reference = reserva.id`, `notification_url = {PUBLIC_URL}/api/webhooks/mercadopago/{clubId}`, `back_urls` (success/failure/pending), `auto_return = approved`. The system MUST return the `init_point` URL to the caller.

#### Scenario: Preference for seña
- GIVEN a club with `tipo_cobro = senia` and `porcentaje_senia = 50` and slot price $4.000
- WHEN the player submits the booking form
- THEN the system MUST create the reservation with `estado=pendiente_pago`
- AND the preference amount MUST be $2.000 (200000 centavos)
- AND `precio_senia_centavos` MUST be stored as 200000

#### Scenario: Credentials missing
- GIVEN the club has no `mp_access_token`
- WHEN a booking attempts payment flow
- THEN the system MUST return 409 `MP_NO_CONFIGURADO`

### Requirement: Webhook Handler

The system MUST expose `POST /api/webhooks/mercadopago/{clubId}` that validates the `x-signature` header against the club's `mp_webhook_secret` using HMAC-SHA256 in constant time, fetches the real payment state from MercadoPago API (never trusting the notification payload alone), and updates `Reserva` and `Pago` accordingly.

#### Scenario: Invalid signature
- GIVEN the `x-signature` header does not match the HMAC recomputed
- WHEN the webhook is called
- THEN the system MUST return 401 `FIRMA_INVALIDA` and MUST NOT touch any record

#### Scenario: Idempotent processing
- GIVEN a `Pago` with `mp_pago_id = X` and `estado = aprobado` already
- WHEN MP sends a second notification for `mp_pago_id = X`
- THEN the system MUST return 200 and MUST NOT duplicate or revert state

#### Scenario: Payment approved
- GIVEN a valid webhook with payment state `approved`
- WHEN the handler validates and queries MP
- THEN the system MUST set `Pago.estado = aprobado`, `Reserva.estado = confirmada`, set `pagado_en`, and send the confirmation email

#### Scenario: Payment rejected
- GIVEN webhook reports `rejected`
- WHEN the handler runs
- THEN `Pago.estado = rechazado` and `Reserva` stays `pendiente_pago` awaiting cron auto-cancel

### Requirement: Refund Processing

The system MUST support full refunds (`POST /v1/payments/{mp_pago_id}/refunds` via httpx) and partial refunds (with explicit amount in centavos). On success MUST transition `Pago.estado` to `reembolsado` or `reembolso_parcial`, set `Reserva.estado = cancelada`, and release the slot.

#### Scenario: Partial refund under seña model
- GIVEN a reservation with seña paid ($2.000 of $4.000)
- WHEN admin selects "Sin reembolso"
- THEN `Pago.estado` MUST remain `aprobado`
- AND `Reserva.estado` MUST become `cancelada`
- AND `Pago.estado` MUST NOT change
- AND the seña MUST be retained by the club (no platform commission)

### Requirement: Payment State Machine

The system MUST enforce valid transitions and reject invalid ones with 409 `TRANSICION_INVALIDA`:

| From | Allowed To |
|------|------------|
| pendiente_pago | confirmada, cancelada |
| confirmada | cancelada, completada, no_show |
| cancelada | (terminal) |
| completada | (terminal) |
| no_show | (terminal) |

#### Scenario: Cannot re-confirm cancelled
- GIVEN `estado = cancelada`
- WHEN a webhook reports `approved`
- THEN the system MUST return 409 `TRANSICION_INVALIDA` and keep `cancelada`

### Requirement: Concurrency Control (Double-Booking Prevention)

The system MUST prevent two players from booking the same slot simultaneously. The booking transaction MUST acquire a row-level or advisory lock keyed by (cancha_id, slot_start) — or use a unique partial index on `Reservas(cancha_id, inicio)` filtered to non-cancelled states — and the second concurrent attempt MUST fail with 409 `SLOT_OCUPADO`.

#### Scenario: Two simultaneous bookings
- GIVEN two requests targeting the same cancha and slot arrive concurrently
- WHEN both transactions attempt to insert a reservation
- THEN exactly one MUST succeed and the other MUST receive 409 `SLOT_OCUPADO`

### Requirement: No Platform Commission

The system MUST NOT compute, retain, or expose any platform commission on any payment or refund. The full charged amount belongs to the club minus only what MercadoPago itself retains. The flat monthly fee (out of MVP scope) is the only commercial model.