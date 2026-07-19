# Club Infrastructure Specification

## Purpose

Club onboarding, configuration (info, courts, price bands, payment, reservation rules, account), day blocking, and free trial management for a padel club on padx.

## Data Model (SQLAlchemy)

- `Club`: id (UUID PK), nombre, slug (unique), direccion, telefono, logo_url, admin_user_id (UUID, Auth0 sub), tipo_cobro (enum: total|senia|sin_cobro, default sin_cobro), porcentaje_senia (int 0-100, default 50), duracion_turno_minutos (default 90), anticipacion_maxima_semanas (default 4), minutos_para_cancelar_sin_pago (default 30), mp_access_token, mp_webhook_secret, en_periodo_prueba (bool, default true), trial_expira_en (timestamptz), activo (bool default true), created_at, updated_at.
- `Cancha`: id, club_id FK, nombre, descripcion, orden (int), activa (bool default true), created_at, updated_at.
- `FranjaPrecio`: id, cancha_id FK, dias_semana (csv string), hora_inicio (time), hora_fin (time), precio_centavos (int), created_at, updated_at.
- `DiaBloqueado`: id, club_id FK, fecha (date), motivo (text), created_at.

All prices in centavos (int). Soft delete via `activo`/`activo` flags. UUIDs as PKs.

## Requirements

### Requirement: Club Onboarding Wizard

The system MUST present a first-time onboarding wizard for any admin whose club has zero active canchas, generate a unique URL-friendly slug from the club name, and require at least one cancha before completion.

#### Scenario: First-time detection
- GIVEN an admin with an existing club and zero canchas
- WHEN the admin opens `/admin`
- THEN the system MUST redirect to the onboarding wizard

#### Scenario: Slug auto-generation with collision
- GIVEN the admin enters "Complejo Central"
- WHEN the wizard generates the slug
- THEN slug MUST be `complejo-central` if free, else `complejo-central-2`, `complejo-central-3`, ...
- AND the admin MAY edit the slug before confirming

#### Scenario: Cannot finish without a cancha
- GIVEN the wizard has no cancha created
- WHEN the admin attempts to confirm
- THEN the system MUST reject with `CAMPO_REQUERIDO` until at least one cancha exists

### Requirement: Club Information Settings

The system MUST allow editing nombre, slug (with uniqueness validation), direccion, telefono, and logo_url; slug rename MUST NOT break historical links (old slugs MAY redirect, default behavior: 404 with hint).

#### Scenario: Duplicate slug rejected
- GIVEN an admin renames club slug to an in-use value
- WHEN the request is submitted
- THEN the system MUST return 422 `SLUG_DUPLICADO`

### Requirement: Court CRUD and Ordering

The system MUST support create, update name/description, soft-delete (`activa=false`), and reorder of canchas; ordering MUST define the agenda tab order.

#### Scenario: Soft delete preserves history
- GIVEN a cancha with past reservations
- WHEN the admin deactivates it
- THEN `activa=false` MUST hide it from the public agenda
- AND historical reservations MUST remain queryable

### Requirement: Price Bands (Franjas)

The system MUST allow creating franjas per cancha with dias_semana, hora_inicio, hora_fin, precio_centavos, and MUST reject any franja whose [hora_inicio, hora_fin[ overlaps another franja sharing the same cancha and at least one weekday.

#### Scenario: Overlap rejected
- GIVEN cancha 1 has franja L-V 08:00-12:00
- WHEN admin attempts L-V 10:00-14:00 on cancha 1
- THEN the system MUST return 422 `FRANJA_SOLAPADA`

#### Scenario: Bulk copy to all canchas
- GIVEN cancha 1 has 5 franjas
- WHEN admin clicks "Aplicar a todas las canchas"
- THEN the system MUST replace ALL existing franjas on every other active cancha of the club with copies of cancha 1's franjas
- AND the operation MUST be atomic (all-or-nothing)

### Requirement: Payment Settings

The system MUST store `tipo_cobro`, `porcentaje_senia` (1-100), and MP credentials per club. Activating advance payment without `mp_access_token` and `mp_webhook_secret` MUST be rejected with `MP_CREDENCIALES_FALTANTES`.

### Requirement: Reservation Rules

The system MUST store `duracion_turno_minutos` (15-240), `anticipacion_maxima_semanas` (1-26), and `minutos_para_cancelar_sin_pago` (1-180).

### Requirement: Day Blocking

The system MUST allow the admin to mark any future date as blocked for the whole club, affecting every cancha. Blocked days MUST NOT generate slots, MUST skip turnos fijos for that date, and MUST remain visible for existing reservations (no auto-cancellation).

#### Scenario: Existing reservations on blocked day
- GIVEN a confirmed reservation exists on a date that becomes blocked
- WHEN the day is blocked
- THEN the slot generation MUST mark that slot as occupied (not available)
- AND the reservation MUST NOT be auto-cancelled

### Requirement: Free Trial Management

The system MUST set `en_periodo_prueba=true` and `trial_expira_en = now + 30 days` on club creation, MUST reject all admin API requests after expiration via middleware, and MUST send a warning email 48 hours before expiration.

#### Scenario: Expired trial rejects requests
- GIVEN a club with `trial_expira_en < now` and `en_periodo_prueba=true`
- WHEN any admin API request is made
- THEN the middleware MUST return 402 `TRIAL_EXPIRADO`
- AND public routes MUST continue to function (read-only)

#### Scenario: 48h warning email
- GIVEN a club whose trial expires in 47 hours
- WHEN the scheduled check runs
- THEN the system MUST send one warning email to the admin's Auth0 email