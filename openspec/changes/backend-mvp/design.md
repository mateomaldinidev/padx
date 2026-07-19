# Design: Backend MVP — padx. FastAPI REST API

## Technical Approach

Layered async FastAPI monolith: thin routers validate input via Pydantic, delegate to services (business logic), which call repositories (SQLAlchemy 2.0 async) against a single PostgreSQL. Auth0 JWT guards `/admin` and `/api/admin` routes via FastAPI `Depends`. MercadoPago, Auth0 JWKS, and Resend are called via `httpx` — zero SDK dependencies. Slot generation is computed in-memory per request. Cron auto-cancel runs as an asyncio task on Uvicorn's lifespan. Deployed as a single Docker container on Railway.

## Architecture Decisions

| Decision | Choice | Alternatives | Rationale |
|----------|--------|-------------|-----------|
| Layer separation | Routers → Services → Repositories → SQLAlchemy models | Fat routers, Active Record | Thin routers keep HTTP concerns isolated; services are independently testable; repos abstract query details |
| Concurrency control | Unique partial index on `reservas(cancha_id, inicio) WHERE estado NOT IN ('cancelada')` | `SELECT FOR UPDATE`, advisory locks | Database-enforced uniqueness is simpler, no lock management, fails fast with IntegrityError → 409 |
| Slot generation | Single async query fetches franjas + reservas + turnos_fijos + dias_bloqueados; compute grid in-memory | Cached materialized grid, per-slot queries | Minimal DB round-trips, stateless, easy to reason about; cache later if needed |
| Async session lifecycle | `async_sessionmaker` per-request via FastAPI `Depends`; session committed/rolled back in dependency `finally` | Global session, manual session per route | Automatically closed, no leaks; request-scoped consistency |
| External services | Direct `httpx` async calls; no SDK | MercadoPago SDK, auth0-python, resend-python | Fewer dependencies, full control over HTTP behavior, consistent error handling |
| Auth model | Single `Club.admin_user_id = Auth0 sub`; `get_current_admin` Depends validates JWT → resolves club → injects `current_club` | Multi-tenant Auth0 organizations, custom user table | Simpler for MVP single-admin-per-club; organization model can be layered later |
| Email templates | Jinja2 with inline styles matching DESIGN-SYSTEM.md (Syne/Space Mono, #4ade80) | React Email, MJML, hand-rolled HTML | Familiar Python ecosystem, no Node dependency, easy to iterate |
| Migrations | Alembic async with `alembic revision --autogenerate`; run `alembic upgrade head` on Railway start command | Raw SQL migration files, manual DDL | Autogenerate from SQLAlchemy models reduces drift; async driver preserves stack consistency |
| Error envelope | `{ "error": { "code": "...", "message": "...", "status": N, "details": {} } }` — single FastAPI exception handler | Per-route try/except, middleware-only | Centralized, spec-consistent, correlation_id on 500 from middleware |
| Configuration | `pydantic-settings.BaseSettings` reading `.env`; `Settings` singleton injected via `Depends` | `os.environ` directly, config file | Type-safe, validated at startup, `.env.example` committed |

## Data Flow

```
HTTP → Router (Pydantic validate) → Service (business logic) → Repository (SQLAlchemy) → PostgreSQL
  │         │                           │
  │         └── Depends: get_db()       └── Depends: get_settings(), get_current_admin()
  │
  └── Middleware: correlation_id, trial check, error envelope
```

## Project Structure

```
backend/
├── pyproject.toml          # uv project config, dependencies, ruff/pyright config
├── .env.example
├── Dockerfile
├── alembic.ini
├── alembic/
│   ├── env.py              # async engine, metadata import
│   └── versions/
├── src/
│   ├── __init__.py
│   ├── main.py             # FastAPI app factory, lifespan, middleware registration
│   ├── core/
│   │   ├── config.py       # pydantic-settings: Settings class
│   │   ├── security.py     # Auth0 JWT validator, JWKS fetch, get_current_admin dependency
│   │   ├── database.py     # async engine, async_sessionmaker, get_db dependency
│   │   ├── exceptions.py   # AppError base, all domain exceptions
│   │   └── enums.py        # EstadoReserva, EstadoPago, TipoCobro, DiaSemana, TipoEvento
│   ├── models/
│   │   ├── base.py         # SQLAlchemy DeclarativeBase, UUID mixin, timestamp mixin
│   │   ├── club.py         # Club
│   │   ├── cancha.py       # Cancha
│   │   ├── franja.py       # FranjaPrecio
│   │   ├── reserva.py      # Reserva
│   │   ├── pago.py         # Pago
│   │   ├── token_cancelacion.py
│   │   ├── turno_fijo.py
│   │   ├── waitlist.py
│   │   ├── dia_bloqueado.py
│   │   └── reserva_evento.py
│   ├── schemas/
│   │   ├── common.py       # Pagination, error envelope
│   │   ├── club.py, cancha.py, franja.py, reserva.py, pago.py, ...
│   ├── repositories/
│   │   ├── club.py, cancha.py, franja.py, reserva.py, pago.py, ...
│   ├── services/
│   │   ├── club.py, cancha.py, franja.py
│   │   ├── slot_engine.py  # Slot generation algorithm
│   │   ├── booking.py      # Booking orchestration (MP + email + token)
│   │   ├── payment.py      # MercadoPago preference creation, refunds
│   │   ├── email.py        # Resend dispatch, Jinja2 rendering
│   │   ├── cron.py         # Auto-cancel unpaid, trial warning
│   │   └── seed.py         # Idempotent seed data
│   ├── routers/
│   │   ├── public.py       # GET /{slug}, POST /{slug}/reservar, POST /api/reservas/cancelar/{token}
│   │   ├── admin.py        # All /api/admin/* routes
│   │   ├── webhooks.py     # POST /api/webhooks/mercadopago/{clubId}
│   │   ├── waitlist.py     # POST /api/waitlist
│   │   └── health.py       # GET /healthz/live, /healthz/ready
│   └── templates/
│       └── email/
│           ├── booking_confirmation.html.j2
│           └── trial_warning.html.j2
└── tests/
    ├── conftest.py          # async fixtures: test DB, client, seed helpers
    ├── unit/
    │   ├── test_slot_engine.py
    │   ├── test_franja_overlap.py
    │   └── test_state_machine.py
    └── integration/
        ├── test_public_agenda.py
        ├── test_booking.py
        ├── test_auth.py
        ├── test_webhook.py
        └── test_admin_reservations.py
```

## Database Tables (10 total, all UUID PKs, timestamptz `created_at`/`updated_at`)

| Table | Key columns | Indexes |
|-------|-------------|---------|
| `clubs` | nombre, slug UNIQUE, admin_user_id UNIQUE, tipo_cobro ENUM, duracion_turno_minutos, mp_access_token, mp_webhook_secret, en_periodo_prueba, trial_expira_en, activo | slug, admin_user_id |
| `canchas` | club_id FK, nombre, orden, activa | club_id, (club_id, orden) |
| `franjas_precio` | cancha_id FK, dias_semana TEXT (CSV), hora_inicio TIME, hora_fin TIME, precio_centavos INT | cancha_id |
| `reservas` | cancha_id FK, jugador_nombre, jugador_whatsapp, inicio TIMESTAMPTZ, fin TIMESTAMPTZ, estado ENUM, origen_publico BOOL | (cancha_id, inicio) partial UNIQUE, cancha_id, inicio, jugador_nombre |
| `pagos` | reserva_id FK, mp_pago_id UNIQUE, mp_estado, estado ENUM, monto_centavos | mp_pago_id, reserva_id |
| `tokens_cancelacion` | reserva_id FK, token UUID UNIQUE, expira_en, usado | token |
| `turnos_fijos` | cancha_id FK, dia_semana ENUM, hora_inicio, hora_fin, inicio_vigencia, activo | cancha_id |
| `waitlist` | email UNIQUE, nombre_club | email |
| `dias_bloqueados` | club_id FK, fecha DATE | club_id, (club_id, fecha) |
| `reserva_eventos` | reserva_id FK, tipo ENUM, descripcion | reserva_id |

## Booking Flow (Payment)

```
Player  →  POST /{slug}/reservar  →  booking_service.create()
           │                              │
           │                          1. validate_slot() — overlap check
           │                          2. INSERT reserva (estado=pendiente_pago)
           │                          3. POST MP /checkout/preferences (httpx)
           │                          4. INSERT pago (estado=pendiente, mp_preferencia_id)
           │                              │
           ←── { init_point, reserva_id } ─┘
           │
MP redirect  →  Player pays on MP  →  MP calls webhook
           │                              │
           │  POST /api/webhooks/mercadopago/{clubId}
           │                          1. HMAC-SHA256 validate x-signature
           │                          2. GET MP /v1/payments/{id} (real state)
           │                          3. UPDATE pago.estado, reserva.estado
           │                          4. Send confirmation email (Resend)
           │                          5. INSERT reserva_evento
           │                              │
           ←── 200 OK                     ┘
```

## Concurrency — Double-Booking Prevention

A unique partial index on `reservas(cancha_id, inicio) WHERE estado != 'cancelada'` prevents overlapping insertions at the DB level. The booking service catches `IntegrityError` → raises `AppError(SLOT_OCUPADO, 409)`. Simpler and more reliable than advisory locks or `SELECT FOR UPDATE` for this use case. The `inicio` column represents the slot's exact start timestamp — no overlap check needed because slot durations are uniform and aligned to price band boundaries.

## Testing Strategy

| Layer | What | Approach |
|-------|------|----------|
| Unit | Slot engine, franja overlap, state machine, validation | Pure Python, no DB |
| Integration | API endpoints + real test DB | `pytest-asyncio`, `httpx.AsyncClient`, transaction rollback per test |
| Auth | JWT validation, cross-club isolation | Mocked JWKS, real token flow |

## Open Questions

- [ ] Should the cron auto-cancel loop use a dedicated worker thread or stay in the asyncio event loop?
- [ ] Redis for rate limiting on waitlist endpoint, or in-memory sliding window?
