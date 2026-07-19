# Proposal: Backend MVP — padx. FastAPI REST API

## Intent

Build the complete FastAPI backend for padx., a B2B SaaS reservation system for padel courts in Argentina. The project has zero code — only documentation from a prior TanStack Start/TypeScript plan. We are executing a full stack migration to Python/FastAPI (backend now, Angular frontend later). Target customer: Carlos R., 47, owns 4 courts in Mar del Plata, currently managing everything via WhatsApp.

## Scope

### In Scope
- Club onboarding wizard (name → auto-generate slug → create courts)
- Public agenda page per club at `/{slug}` — weekly grid with court tabs, day nav, slot states (available/occupied/fixed)
- Booking flow — player name + WhatsApp (required), email (optional), MercadoPago Checkout Pro redirect, webhook payment confirmation with signature validation
- Player self-cancellation via unique token link sent by email (Resend)
- Auth0-protected admin panel with topbar + sidebar (Hoy, Agenda, Reservas, Configuración)
- Dashboard "Hoy" — today's stats + reservations table
- Admin agenda — same grid as public, shows player names + payment status, +Reserva button
- Reservations list with filters (date, court, status), search by player name, pagination (20/page)
- Reservation detail — event history, WhatsApp link, mark paid, cancel with refund (full/partial/none via MercadoPago API)
- Manual reservation creation (admin books for a walk-in player)
- Fixed recurring bookings (turnos fijos) — block recurring slots indefinitely
- Club configuration — name, address, phone, logo; Court CRUD; Price bands (franjas) per court per day range with overlap validation and bulk copy; Payment settings (toggle advance payment, deposit %, MercadoPago credentials); Reservation rules (duration, max weeks ahead, auto-cancel timeout); Day blocking (close full days)
- Slot generation engine — combines price bands + reservations + fixed bookings → real-time grid
- Cron job — auto-cancel unpaid pending reservations every 5 minutes
- Seed data — test club "Complejo Central", 3 courts, price bands, sample reservations
- Free trial — 30 days, flag + expiration on club
- Waitlist landing page email capture (port from existing padx-waitlist.html)
- Error pages (404, 500), loading skeletons, empty states

### Out of Scope
- Angular frontend (future phase)
- Player accounts/registration (MVP uses name+WhatsApp per booking; schema prepared for future player accounts)
- WhatsApp API integration (only pre-filled message buttons)
- Reports/metrics, configurable cancellation rules, memberships, court maintenance blocking beyond day blocking, player history, automated reminders
- Leagues, tournaments, mobile app, AI pricing
- Multiple admins per club (single adminUserId)

## Capabilities

### New Capabilities
- `club-infrastructure`: club onboarding, court CRUD, settings, trial management, day blocking
- `public-agenda`: player-facing `/slug` weekly grid, slot generation engine, booking form
- `admin-reservations`: dashboard "Hoy", admin agenda, reservations list/detail, manual booking, fixed bookings, admin cancellation with refund
- `payment-integration`: MercadoPago Checkout Pro, webhook handling with signature validation, refund API, payment settings per club
- `system-infrastructure`: Auth0 JWT auth, Resend email confirmations, cron auto-cancel, seed data, waitlist, error pages

### Modified Capabilities
- None (greenfield — no existing specs)

## Approach

Backend-first REST API: FastAPI + Uvicorn serving JSON. PostgreSQL via SQLAlchemy async sessions (asyncpg). Alembic migrations. Auth0 validates JWT for admin routes; public routes are open. MercadoPago Checkout Pro via httpx (no SDK — direct REST calls with signature validation). Resend for transactional emails. Cron tasks run inside Uvicorn process using asyncio loop scheduler. Docker container deploys to Railway.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `src/` | New | Full backend application (greenfield) |
| `openspec/specs/` | New | Five capability specs created |
| `DATABASE.md` | Port | Drizzle schema → SQLAlchemy models + Alembic migration |
| `padx-waitlist.html` | Port | Static HTML → FastAPI route + DB-backed email capture |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| MercadoPago Checkout Pro webhook delivers out of order or duplicates | Medium | Idempotency keys on payment processing, transaction-level state machine |
| Slot generation engine performance with many courts/reservations | Low | Async queries, materialize grid in-memory per request, add caching if needed |
| Auth0 multi-tenant isolation (multiple clubs, one Auth0 tenant) | Low | Single Auth0 application, club association via `adminUserId` foreign key |
| Free trial enforcement — preventing usage after expiration | Low | Middleware checks `trial_expires_at` on club lookup, reject requests for expired clubs |
| Price band overlap validation edge cases (DST, boundary times) | Low | Pure UTC comparison, comprehensive edge-case test suite for validation logic |

## Rollback Plan

- The backend is a standalone service with no existing data or users. Rollback is a full redeploy of the previous empty state.
- Database: run Alembic downgrade to baseline (empty schema) if migrations are the only change.
- If MercadoPago or Resend credentials are compromised, rotate keys in their respective dashboards and redeploy with new env vars.

## Dependencies

- **Railway PostgreSQL instance** — provisioned, connection string available
- **Auth0 tenant** — application created, JWKS endpoint accessible
- **MercadoPago app** — access token for Checkout Pro, webhook URL configured in MP dashboard
- **Resend account** — API key, verified domain (padx.com.ar or padx.ar)

## Success Criteria

- [ ] Public agenda loads at `/{slug}` showing correct weekly grid with slot states
- [ ] Player can book a slot, pay via MercadoPago, receive confirmation email with cancellation link
- [ ] Player can cancel via token link; reservation state updates correctly
- [ ] Admin logs in via Auth0, sees dashboard with today's stats
- [ ] Admin can create, view, filter, cancel (with refund), and manually create reservations
- [ ] Admin can configure courts, price bands (no overlap), payment settings, and day blocks
- [ ] Fixed bookings generate reservations automatically on schedule
- [ ] Cron cancels unpaid reservations after configured timeout
- [ ] Waitlist captures emails to database
- [ ] Seed data creates test club with full realistic dataset
- [ ] All endpoints return proper error responses for invalid/expired/unauthorized access
