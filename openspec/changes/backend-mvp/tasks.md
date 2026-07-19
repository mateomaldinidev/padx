# Tasks: Backend MVP — padx. FastAPI REST API

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~4000-5000 |
| 1200-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | PR 1 (Bootstrap+DB+Auth) → PR 2 (Club Infra) → PR 3 (Public Agenda) → PR 4 (Payments) → PR 5 (Admin) → PR 6 (System+Tests) |
| Delivery strategy | force-chained |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Bootstrap + DB foundation + Auth/Middleware | PR 1 | Core infra: uv init, models, enums, config, database, auth, health, error handling. Base = main |
| 2 | Club Infrastructure | PR 2 | Club CRUD, court CRUD, franjas with overlap, day blocking, trial middleware. Base = main |
| 3 | Public Agenda + Slot Engine | PR 3 | Slot generation engine, public GET /{slug}, booking form, direct booking, player cancellation. Base = main |
| 4 | Payment Integration | PR 4 | MP preference creation, webhook with signature validation, refunds, payment state machine. Base = main |
| 5 | Admin Panel | PR 5 | Admin agenda, dashboard Hoy, reservations list/detail, manual booking, fixed bookings, admin cancellation. Base = main |
| 6 | System Services + Testing | PR 6 | Email (Resend), cron auto-cancel, seed data, waitlist API, unit + integration tests. Base = main |

## Batch 1: Project Bootstrap

- [x] **T-001** — `uv init`, `pyproject.toml` with all deps (FastAPI, SQLAlchemy[asyncio], alembic, asyncpg, httpx, pydantic-settings, Jinja2, pytest-asyncio, ruff, pyright), `uv sync`
- [x] **T-002** — Create `src/` package tree: `core/`, `models/`, `schemas/`, `repositories/`, `services/`, `routers/`, `templates/email/`, with `__init__.py` files
- [x] **T-003** — `src/core/config.py`: `Settings` class via `pydantic-settings` reading `.env` (DB, Auth0, MP, Resend, PUBLIC_URL, etc.)
- [x] **T-004** — `src/core/database.py`: async engine from `Settings`, `async_sessionmaker`, `get_db` FastAPI dependency with commit/rollback/close in `finally`
- [x] **T-005** — `src/main.py`: FastAPI app factory, lifespan (create_engine → dispose), middleware registration placeholder, root redirect
- [x] **T-006** — Create `Dockerfile` (uv + Python 3.12 slim), `alembic.ini`, `alembic/env.py` (async engine, metadata import), `.env.example`
- [x] **Verify**: `uv run uvicorn src.main:app` starts, `GET /` returns 200 → ✅ Confirmed

## Batch 2: Database Foundation

- [x] **T-007** — `src/core/enums.py`: `EstadoReserva`, `EstadoPago`, `TipoCobro`, `DiaSemana`, `TipoEvento` (Python `StrEnum`)
- [x] **T-008** — `src/models/base.py`: `DeclarativeBase`, `UUIDMixin` (UUID PK + default), `TimestampMixin` (created_at, updated_at)
- [x] **T-009** — `src/models/club.py`, `cancha.py`, `franja.py`, `dia_bloqueado.py`: all columns per spec, FKs, indexes (slug unique, admin_user_id unique)
- [x] **T-010** — `src/models/reserva.py`, `pago.py`, `token_cancelacion.py`: columns, partial unique index on `reservas(cancha_id, inicio) WHERE estado != 'cancelada'`, FKs
- [x] **T-011** — `src/models/turno_fijo.py`, `waitlist.py`, `reserva_evento.py`: columns, FKs, unique index on waitlist.email
- [x] **T-012** — Run `alembic revision --autogenerate -m "initial"`, verify migration SQL, run upgrade
- [ ] **Verify**: `alembic upgrade head` creates all 10 tables; `alembic downgrade -1` drops them → ⏳ Requires PostgreSQL running

## Batch 3: Auth & Middleware

- [x] **T-013** — `src/core/security.py`: Auth0 JWKS fetch + cache, JWT decode + validate, `get_current_admin` dependency (resolves Club by `admin_user_id = sub`, injects `current_club`)
- [x] **T-014** — `src/core/exceptions.py`: `AppError` base (code, message, status, details), all domain exception classes (ClubNotFound, TokenInvalido, TrialExpirado, FranjaSolapada, SlotOcupado, etc.)
- [x] **T-015** — Error middleware in `src/main.py`: global exception handler → error envelope `{ error: { code, message, status, details } }`, 500 logs with correlation_id
- [x] **T-016** — Middleware: correlation_id injection, trial check (reject admin routes if trial_expired), CORS
- [x] **T-017** — `src/routers/health.py`: `GET /healthz/live` (200, no DB) and `GET /healthz/ready` (200 DB ping or 503)
- [ ] **Verify**: `GET /healthz/live` → 200; `/healthz/ready` → 200 with DB; request without token to admin route → 401 → ⏳ `/healthz/live` ✅; `/healthz/ready` returns 503 (no DB); auth requires running app with Auth0 configured

## Batch 4: Club Infrastructure

- [ ] **T-018** — `src/schemas/club.py`, `cancha.py`, `franja.py`, `dia_bloqueado.py`: Pydantic models for request/response, nested schemas (ClubWithCanchas)
- [ ] **T-019** — Repositories: `repositories/club.py` (CRUD + lookup by slug/admin_user_id), `cancha.py` (CRUD + reorder + soft-delete), `franja.py` (CRUD + bulk copy + overlap query), `dia_bloqueado.py` (CRUD + date range query)
- [ ] **T-020** — Services: `services/club.py` (onboarding wizard logic: slug generation with collision handling, cancha requirement), `services/cancha.py` (soft-delete logic, order management), `services/franja.py` (overlap validation on insert/update, atomic bulk copy to all canchas), `services/dia_bloqueado.py`
- [ ] **T-021** — `src/schemas/common.py`: pagination schema, error envelope schema
- [ ] **T-022** — Admin config router: `GET/PUT /api/admin/club` (read + update club info), `GET/PUT /api/admin/club/payment-settings`, `GET/PUT /api/admin/club/reservation-rules`
- [ ] **T-023** — Admin court router: `GET/POST /api/admin/canchas`, `PUT/DELETE /api/admin/canchas/{id}`, `PUT /api/admin/canchas/reorder`
- [ ] **T-024** — Admin franja router: `GET/POST /api/admin/canchas/{id}/franjas`, `PUT/DELETE /api/admin/franjas/{id}`, `POST /api/admin/canchas/{id}/franjas/copy-to-all`
- [ ] **T-025** — Admin day-blocking router: `GET /api/admin/dias-bloqueados`, `POST /api/admin/dias-bloqueados` (single date), `DELETE /api/admin/dias-bloqueados/{id}`
- [ ] **Verify**: Create club → auto-generate slug; create franja with overlap → 422; copy franjas → all canchas get copies; block day → slot engine hides it

## Batch 5: Public Agenda & Booking

- [ ] **T-026** — `src/services/slot_engine.py`: single function `generate_grid(cancha, week_start, settings)` fetching franjas + reservas + turnos_fijos + dias_bloqueados in one query; compute slot states (disponible/ocupado/fijo/pasado/bloqueado); handle midnight-crossing franjas; UTC comparisons
- [ ] **T-027** — `src/schemas/reserva.py`: Pydantic models for booking request (nombre, whatsapp, email optional), slot grid response, cancellation response
- [ ] **T-028** — `src/repositories/reserva.py`: CRUD + overlap check via IntegrityError catch, query by date/cancha/estado, pagination, search by nombre
- [ ] **T-029** — `src/repositories/token_cancelacion.py`: CRUD, lookup by token
- [ ] **T-030** — Public agenda router: `GET /{slug}` → club lookup → slot grid response; `GET /{slug}?semana=YYYY-MM-DD&cancha={id}`; `GET /{slug}?semana=YYYY-MM-DD` (all canchas)
- [ ] **T-031** — `src/services/booking.py` (direct booking): validate slot, create Reserva (estado=confirmada if sin_cobro), generate TokenCancelacion, send confirmation email if email provided, return wa.me link
- [ ] **T-032** — Public booking router: `POST /{slug}/reservar` → validate form → booking_service.create() → return success
- [ ] **T-033** — Player cancellation: `POST /api/reservas/cancelar/{token}` → validate token (not used, not expired) → cancel reserva → mark token usado → return wa.me link
- [ ] **Verify**: `GET /complejo-central` returns grid; `POST /complejo-central/reservar` with valid data creates reservation; cancellation token works

## Batch 6: Payment Integration

- [ ] **T-034** — `src/schemas/pago.py`: Pydantic models for payment state, refund request
- [ ] **T-035** — `src/repositories/pago.py`: CRUD by reserva_id, by mp_pago_id, update estado
- [ ] **T-036** — `src/services/payment.py`: MP preference creation via httpx POST to `/checkout/preferences` with club's mp_access_token; back_urls, notification_url, external_reference
- [ ] **T-037** — `src/services/payment.py` (refunds): POST `/v1/payments/{mp_pago_id}/refunds` via httpx for full refund; POST with amount for partial
- [ ] **T-038** — Payment state machine in `src/services/payment.py`: validate transitions, reject invalid with `TRANSICION_INVALIDA`
- [ ] **T-039** — Webhook handler: `POST /api/webhooks/mercadopago/{clubId}` → HMAC-SHA256 x-signature validation → GET real payment state from MP → update Pago + Reserva → idempotency guard by mp_pago_id unique index
- [ ] **T-040** — Update `services/booking.py`: integrate MP flow (create preference → return init_point) when tipo_cobro is total/senia
- [ ] **Verify**: Booking with `tipo_cobro=total` returns `init_point`; webhook with invalid sig → 401; webhook for approved payment updates reserva to confirmada; duplicate webhook → 200 idempotent

## Batch 7: Admin Panel

- [ ] **T-041** — `src/schemas/turno_fijo.py`, `reserva_evento.py`: Pydantic schemas
- [ ] **T-042** — `src/repositories/turno_fijo.py`: CRUD, 30-day preview query, soft-delete, reject hard-delete with existing reservations
- [ ] **T-043** — `src/repositories/reserva_evento.py`: insert + list by reserva_id
- [ ] **T-044** — `src/services/admin_reservas.py`: manual booking (bypass anticipacion_maxima, payment link generation), admin cancellation with refund routing (total/partial/ninguno)
- [ ] **T-045** — Admin auth router: `GET /api/admin/me` (club info + sidebar nav)
- [ ] **T-046** — Dashboard "Hoy": `GET /api/admin/hoy` → turnos_confirmados_hoy, ingresos_hoy, canchas_ocupadas_ahora, proximo_turno, turnos_del_dia
- [ ] **T-047** — Admin agenda: `GET /api/admin/agenda` → enriched slot grid with jugador_nombre, pago_estado; `+ Reserva` action URL
- [ ] **T-048** — Reservations list: `GET /api/admin/reservas` with date/cancha/estado filters, search by nombre, pagination (max 50 per page)
- [ ] **T-049** — Reservation detail: `GET /api/admin/reservas/{id}` → full reserva + pagos + eventos + available actions per state
- [ ] **T-050** — Manual booking: `POST /api/admin/reservas` → create reserva (origen_publico=false, bypass anticipacion), optional payment link
- [ ] **T-051** — Fixed bookings CRUD: `GET/POST /api/admin/turnos-fijos`, `GET/PUT/DELETE /api/admin/turnos-fijos/{id}` (soft-delete only)
- [ ] **T-052** — Admin cancellation: `POST /api/admin/reservas/{id}/cancelar` with refund type; MP refund call if needed; append evento; return wa.me link
- [ ] **T-053** — Admin reservation actions: `POST /api/admin/reservas/{id}/marcar-pagada`, `POST /api/admin/reservas/{id}/marcar-no-show`
- [ ] **Verify**: Admin can see dashboard stats; admin agenda shows player names; create manual booking → bypasses week limit; cancel with refund → MP API called; fixed booking blocks recurring slot

## Batch 8: System Services

- [ ] **T-054** — `src/services/email.py`: Jinja2 template rendering (booking_confirmation.html.j2, trial_warning.html.j2) with padx. design system (dark theme, Syne/Space Mono, #4ade80); Resend dispatch via httpx POST to `/emails`; error logging without throw
- [ ] **T-055** — `src/templates/email/booking_confirmation.html.j2`: slot data + cancellation link + wa.me link; inline styles matching DESIGN-SYSTEM.md
- [ ] **T-056** — `src/templates/email/trial_warning.html.j2`: expiration date + continuation instructions
- [ ] **T-057** — `src/services/cron.py`: asyncio loop on lifespan startup → every 5 min query pending_pago reservas expired per-club timeout → cancel → append evento; cancel on shutdown within 5s
- [ ] **T-058** — `src/services/seed.py`: idempotent seed — create Complejo Central (MDP, 3 canchas, 5 franjas, 2 turnos fijos, reservas in all estados, pagos + tokens); re-run safe
- [ ] **T-059** — `src/routers/waitlist.py`: `POST /api/waitlist` → Pydantic email validation → upsert waitlist (silent on duplicate) → 200; in-memory rate limit (3 req/IP/10min)
- [ ] **T-060** — Wire all routers in `src/main.py`: public, admin, webhooks, waitlist, health; ensure middleware stack is correct (cors → correlation → trial → auth where needed)
- [ ] **Verify**: Email sends via Resend (mock in dev); cron cancels expired reservations; `uv run python -m src.services.seed` creates seed data idempotently; waitlist dedup returns 200

## Batch 9: Testing & Polish

- [ ] **T-061** — `tests/conftest.py`: async fixtures — test engine + session (transaction rollback per test), httpx AsyncClient for FastAPI, seed helpers, mock JWKS/Auth0
- [ ] **T-062** — Unit: `tests/unit/test_slot_engine.py` — grid generation, slot states, midnight-crossing, blocked day, past slots
- [ ] **T-063** — Unit: `tests/unit/test_franja_overlap.py` — overlapping, non-overlapping, same-day different-hours, boundary times
- [ ] **T-064** — Unit: `tests/unit/test_state_machine.py` — valid/invalid transitions for Reserva + Pago states, terminal states
- [ ] **T-065** — Integration: `tests/integration/test_public_agenda.py` — GET /{slug} → grid, 404 for unknown slug, inactive cancha hidden
- [ ] **T-066** — Integration: `tests/integration/test_booking.py` — direct booking (sin_cobro), booking with MP preference, invalid whatsapp → 422, double-booking → 409
- [ ] **T-067** — Integration: `tests/integration/test_auth.py` — missing token → 401, valid token no club → 403, cross-club access → 403, trial expired → 402
- [ ] **T-068** — Integration: `tests/integration/test_webhook.py` — invalid signature → 401, valid payment approved → confirmada, idempotent replay → 200
- [ ] **T-069** — Integration: `tests/integration/test_admin_reservations.py` — hoy stats, admin agenda enrichment, filter/search/paginate, manual booking, admin cancel with/without refund
- [ ] **T-070** — Ruff format + lint pass; pyright strict pass; final `uv run pytest` all green; README section with setup/run/test instructions
- [ ] **Verify**: `uv run pytest` — all tests pass; `uv run ruff check .` — no errors; `uv run pyright` — no type errors
