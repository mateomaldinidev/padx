# DATABASE.md — padx. · Schema de base de datos

> Leé este archivo antes de crear o modificar cualquier tabla, columna o relación.
> El schema es la base de todo — si se cambia mal, rompe todo lo que está encima.

---

## Principios del schema

1. **Nombres en snake_case**: `created_at`, `club_id`, `jugador_nombre`.
2. **Tablas en plural**: `clubs`, `canchas`, `reservas`.
3. **Siempre UUID como primary key**: nunca integers autoincrementales.
4. **Siempre `created_at` y `updated_at`** en todas las tablas.
5. **Nunca borrar datos**: usar soft delete con campo `deleted_at` o campo `activo`.
6. **Nunca modificar la DB manualmente**: siempre a través de migrations de Drizzle.

---

## Diagrama de relaciones

```
clubs
  └── canchas (club_id)
        ├── franjas_precio (cancha_id)
        ├── reservas (cancha_id)
        │     ├── pagos (reserva_id)
        │     └── tokens_cancelacion (reserva_id)
        └── turnos_fijos (cancha_id)

waitlist (tabla independiente para emails de la landing)
```

---

## Schema completo — Drizzle ORM

```typescript
// app/lib/db/schema.ts

import {
  pgTable,
  text,
  timestamp,
  boolean,
  integer,
  uuid,
  numeric,
  pgEnum,
  time,
  date,
  index,
  uniqueIndex,
} from 'drizzle-orm/pg-core'
import { relations } from 'drizzle-orm'

// ─── ENUMS ────────────────────────────────────────────────────────────────────

export const estadoReservaEnum = pgEnum('estado_reserva', [
  'pendiente_pago',   // reserva creada, esperando pago
  'confirmada',       // pago recibido, turno confirmado
  'cancelada',        // cancelada por el jugador o el admin
  'completada',       // el turno ya ocurrió
  'no_show',          // el jugador no apareció
])

export const estadoPagoEnum = pgEnum('estado_pago', [
  'pendiente',
  'aprobado',
  'rechazado',
  'reembolsado',
  'reembolso_parcial',
])

export const tipoCobroEnum = pgEnum('tipo_cobro', [
  'total',     // se cobra el precio completo al reservar
  'senia',     // se cobra un porcentaje al reservar, el resto en cancha
  'sin_cobro', // sin cobro anticipado
])

export const diaSemanaEnum = pgEnum('dia_semana', [
  'lunes', 'martes', 'miercoles', 'jueves',
  'viernes', 'sabado', 'domingo'
])

// ─── CLUBS ────────────────────────────────────────────────────────────────────

export const clubs = pgTable('clubs', {
  id: uuid('id').primaryKey().defaultRandom(),

  // Datos del club
  nombre: text('nombre').notNull(),
  slug: text('slug').notNull(),          // URL-friendly: "complejo-central"
  direccion: text('direccion'),
  telefono: text('telefono'),
  logoUrl: text('logo_url'),

  // Auth — el admin del club tiene un usuario en Supabase Auth
  adminUserId: uuid('admin_user_id').notNull(),

  // Configuración de cobros
  tipoCobro: tipoCobroEnum('tipo_cobro').notNull().default('sin_cobro'),
  porcentajeSenia: integer('porcentaje_senia').default(50), // 0-100

  // Configuración de reservas
  duracionTurnoMinutos: integer('duracion_turno_minutos').notNull().default(90),
  anticipacionMaximaSemanas: integer('anticipacion_maxima_semanas').default(4),
  minutosParaCancelarSinPago: integer('minutos_para_cancelar_sin_pago').default(30),

  // MercadoPago
  mpAccessToken: text('mp_access_token'),    // token del vendedor

  // Estado
  activo: boolean('activo').notNull().default(true),

  // Timestamps
  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  slugIdx: uniqueIndex('clubs_slug_idx').on(table.slug),
  adminUserIdx: index('clubs_admin_user_idx').on(table.adminUserId),
}))

// ─── CANCHAS ──────────────────────────────────────────────────────────────────

export const canchas = pgTable('canchas', {
  id: uuid('id').primaryKey().defaultRandom(),
  clubId: uuid('club_id').notNull().references(() => clubs.id, { onDelete: 'cascade' }),

  nombre: text('nombre').notNull(),          // "Cancha 1", "Cancha Techada"
  descripcion: text('descripcion'),
  orden: integer('orden').notNull().default(1),

  activa: boolean('activa').notNull().default(true),

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  clubIdx: index('canchas_club_idx').on(table.clubId),
}))

// ─── FRANJAS_PRECIO ───────────────────────────────────────────────────────────

export const franjasPrecio = pgTable('franjas_precio', {
  id: uuid('id').primaryKey().defaultRandom(),
  canchaId: uuid('cancha_id').notNull().references(() => canchas.id, { onDelete: 'cascade' }),

  // Qué días aplica esta franja, guardados como texto separado por comas
  diasSemana: text('dias_semana').notNull(), // "lunes,martes,miercoles,jueves,viernes"

  horaInicio: time('hora_inicio').notNull(),  // "08:00"
  horaFin: time('hora_fin').notNull(),        // "12:00"

  // Precio en centavos para evitar decimales problemáticos
  precioCentavos: integer('precio_centavos').notNull(),

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  canchaIdx: index('franjas_cancha_idx').on(table.canchaId),
}))

// ─── RESERVAS ─────────────────────────────────────────────────────────────────

export const reservas = pgTable('reservas', {
  id: uuid('id').primaryKey().defaultRandom(),
  canchaId: uuid('cancha_id').notNull().references(() => canchas.id),

  // Datos del jugador (no hace login — guardamos sus datos directamente)
  jugadorNombre: text('jugador_nombre').notNull(),
  jugadorWhatsapp: text('jugador_whatsapp').notNull(),
  jugadorEmail: text('jugador_email'),  // opcional

  // Horario del turno
  inicio: timestamp('inicio', { withTimezone: true }).notNull(),
  fin: timestamp('fin', { withTimezone: true }).notNull(),

  // Precio en centavos
  precioTotalCentavos: integer('precio_total_centavos').notNull(),
  precioSeniaCentavos: integer('precio_senia_centavos'),  // null si no hay seña

  // Estado
  estado: estadoReservaEnum('estado').notNull().default('pendiente_pago'),

  // Origen: cómo se creó la reserva
  origenPublico: boolean('origen_publico').notNull().default(true), // false = creada por el admin

  // Notas internas del admin
  notasInternas: text('notas_internas'),

  // Email de confirmación enviado
  emailEnviado: boolean('email_enviado').notNull().default(false),

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  canchaIdx: index('reservas_cancha_idx').on(table.canchaId),
  inicioIdx: index('reservas_inicio_idx').on(table.inicio),
  estadoIdx: index('reservas_estado_idx').on(table.estado),
  canchaInicioIdx: index('reservas_cancha_inicio_idx').on(table.canchaId, table.inicio),
}))

// ─── PAGOS ────────────────────────────────────────────────────────────────────

export const pagos = pgTable('pagos', {
  id: uuid('id').primaryKey().defaultRandom(),
  reservaId: uuid('reserva_id').notNull().references(() => reservas.id, { onDelete: 'cascade' }),

  // Datos de MercadoPago
  mpPreferenciaId: text('mp_preferencia_id'),
  mpPagoId: text('mp_pago_id'),
  mpEstado: text('mp_estado'),
  mpEstadoDetalle: text('mp_estado_detalle'),

  // Monto cobrado en centavos
  montoCentavos: integer('monto_centavos').notNull(),

  // Estado local
  estado: estadoPagoEnum('estado').notNull().default('pendiente'),

  // Fecha del pago
  pagadoEn: timestamp('pagado_en', { withTimezone: true }),

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  reservaIdx: index('pagos_reserva_idx').on(table.reservaId),
  mpPagoIdx: index('pagos_mp_pago_idx').on(table.mpPagoId),
}))

// ─── TOKENS_CANCELACION ───────────────────────────────────────────────────────

export const tokensCancelacion = pgTable('tokens_cancelacion', {
  id: uuid('id').primaryKey().defaultRandom(),
  reservaId: uuid('reserva_id').notNull().references(() => reservas.id, { onDelete: 'cascade' }),

  token: uuid('token').notNull().defaultRandom().unique(), // el token que va en la URL

  // Fecha de expiración: configurable por club, por defecto 2 horas antes del inicio
  expiraEn: timestamp('expira_en', { withTimezone: true }).notNull(),

  // Si ya fue usado
  usado: boolean('usado').notNull().default(false),
  usadoEn: timestamp('usado_en', { withTimezone: true }),

  createdAt: timestamp('created_at').defaultNow().notNull(),
}, (table) => ({
  tokenIdx: uniqueIndex('tokens_cancelacion_token_idx').on(table.token),
  reservaIdx: index('tokens_cancelacion_reserva_idx').on(table.reservaId),
}))

// ─── TURNOS_FIJOS ─────────────────────────────────────────────────────────────

export const turnosFijos = pgTable('turnos_fijos', {
  id: uuid('id').primaryKey().defaultRandom(),
  canchaId: uuid('cancha_id').notNull().references(() => canchas.id, { onDelete: 'cascade' }),

  // Jugador habitual
  jugadorNombre: text('jugador_nombre').notNull(),
  jugadorTelefono: text('jugador_telefono'),

  // Cuándo ocurre el turno fijo
  diaSemana: diaSemanaEnum('dia_semana').notNull(),
  horaInicio: time('hora_inicio').notNull(),  // "18:00"
  horaFin: time('hora_fin').notNull(),        // "19:30"

  // Notas del admin
  notasInternas: text('notas_internas'),

  // Desde cuándo aplica
  inicioVigencia: date('inicio_vigencia').notNull(),

  activo: boolean('activo').notNull().default(true),

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  canchaIdx: index('turnos_fijos_cancha_idx').on(table.canchaId),
}))

// ─── WAITLIST ─────────────────────────────────────────────────────────────────

export const waitlist = pgTable('waitlist', {
  id: uuid('id').primaryKey().defaultRandom(),

  email: text('email').notNull().unique(),
  nombreClub: text('nombre_club'),  // opcional, para saber de qué cancha viene el interés

  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
}, (table) => ({
  emailIdx: uniqueIndex('waitlist_email_idx').on(table.email),
}))

// ─── RELATIONS ────────────────────────────────────────────────────────────────

export const clubsRelations = relations(clubs, ({ many }) => ({
  canchas: many(canchas),
}))

export const canchasRelations = relations(canchas, ({ one, many }) => ({
  club: one(clubs, {
    fields: [canchas.clubId],
    references: [clubs.id],
  }),
  franjasPrecio: many(franjasPrecio),
  reservas: many(reservas),
  turnosFijos: many(turnosFijos),
}))

export const franjasPrecioRelations = relations(franjasPrecio, ({ one }) => ({
  cancha: one(canchas, {
    fields: [franjasPrecio.canchaId],
    references: [canchas.id],
  }),
}))

export const reservasRelations = relations(reservas, ({ one, many }) => ({
  cancha: one(canchas, {
    fields: [reservas.canchaId],
    references: [canchas.id],
  }),
  pagos: many(pagos),
  tokensCancelacion: many(tokensCancelacion),
}))

export const pagosRelations = relations(pagos, ({ one }) => ({
  reserva: one(reservas, {
    fields: [pagos.reservaId],
    references: [reservas.id],
  }),
}))

export const tokensCancelacionRelations = relations(tokensCancelacion, ({ one }) => ({
  reserva: one(reservas, {
    fields: [tokensCancelacion.reservaId],
    references: [reservas.id],
  }),
}))

export const turnosFijosRelations = relations(turnosFijos, ({ one }) => ({
  cancha: one(canchas, {
    fields: [turnosFijos.canchaId],
    references: [canchas.id],
  }),
}))
```

---

## Configuración de Drizzle

```typescript
// drizzle.config.ts
import { defineConfig } from 'drizzle-kit'
import { env } from './app/lib/env'

export default defineConfig({
  schema: './app/lib/db/schema.ts',
  out: './drizzle/migrations',
  dialect: 'postgresql',
  dbCredentials: {
    url: env.DATABASE_URL,
  },
  verbose: true,
  strict: true,
})
```

---

## Conexión a la base de datos

```typescript
// app/lib/db/index.ts
import { drizzle } from 'drizzle-orm/postgres-js'
import postgres from 'postgres'
import * as schema from './schema'
import { env } from '~/lib/env'

const client = postgres(env.DATABASE_URL, {
  prepare: false,  // necesario para Supabase Transaction pooling
})

export const db = drizzle(client, { schema })
```

---

## Comandos de migrations — paso a paso

### Flujo completo de trabajo con el schema

**1. Modificar el schema en `app/lib/db/schema.ts`**

Por ejemplo, agregar un campo nuevo a la tabla `clubs`:

```typescript
logoUrl: text('logo_url'),
```

**2. Generar la migration**

```bash
pnpm drizzle-kit generate
```

Esto crea un archivo en `drizzle/migrations/` con el SQL de los cambios.

**3. Revisar la migration generada**

Abrí el archivo SQL que se creó y verificá que tiene sentido. Debería decir algo como:

```sql
ALTER TABLE "clubs" ADD COLUMN "logo_url" text;
```

**4. Aplicar la migration**

```bash
pnpm drizzle-kit migrate
```

Esto ejecuta el SQL en la base de datos de Supabase.

**5. Verificar en Drizzle Studio**

```bash
pnpm drizzle-kit studio
```

Abre una UI en `http://localhost:4983` donde podés ver las tablas y los datos.

---

## Queries frecuentes — referencia rápida

### Buscar club por slug (para la página pública)

```typescript
const club = await db.query.clubs.findFirst({
  where: eq(schema.clubs.slug, slug),
  with: {
    canchas: {
      where: eq(schema.canchas.activa, true),
      orderBy: asc(schema.canchas.orden),
    }
  }
})
```

### Obtener slots de una cancha para una semana

```typescript
import { and, gte, lte, eq, or } from 'drizzle-orm'
import { startOfWeek, endOfWeek } from 'date-fns'

const semanaInicio = startOfWeek(fecha, { weekStartsOn: 1 })
const semanaFin = endOfWeek(fecha, { weekStartsOn: 1 })

const reservasOcupadas = await db.query.reservas.findMany({
  where: and(
    eq(schema.reservas.canchaId, canchaId),
    gte(schema.reservas.inicio, semanaInicio),
    lte(schema.reservas.inicio, semanaFin),
    or(
      eq(schema.reservas.estado, 'pendiente_pago'),
      eq(schema.reservas.estado, 'confirmada'),
    )
  )
})

const turnosFijosActivos = await db.query.turnosFijos.findMany({
  where: and(
    eq(schema.turnosFijos.canchaId, canchaId),
    eq(schema.turnosFijos.activo, true),
  )
})
```

### Crear una reserva nueva

```typescript
const [nuevaReserva] = await db.insert(schema.reservas).values({
  canchaId,
  jugadorNombre,
  jugadorWhatsapp,
  jugadorEmail,
  inicio: new Date(inicio),
  fin: new Date(fin),
  precioTotalCentavos: precio * 100,
  precioSeniaCentavos: senia ? senia * 100 : null,
  estado: 'pendiente_pago',
  origenPublico: true,
}).returning()

// Crear el token de cancelación
const expiracion = subHours(nuevaReserva.inicio, 2)
await db.insert(schema.tokensCancelacion).values({
  reservaId: nuevaReserva.id,
  expiraEn: expiracion,
})
```

### Confirmar pago (llamado desde el webhook de MP)

```typescript
await db.transaction(async (tx) => {
  await tx.update(schema.reservas)
    .set({ estado: 'confirmada', updatedAt: new Date() })
    .where(eq(schema.reservas.id, reservaId))

  await tx.update(schema.pagos)
    .set({
      estado: 'aprobado',
      mpPagoId: mpPagoId,
      mpEstado: 'approved',
      pagadoEn: new Date(),
      updatedAt: new Date()
    })
    .where(eq(schema.pagos.reservaId, reservaId))
})
```

---

## Datos de prueba (seed)

Para desarrollar sin depender de datos reales, usamos `drizzle/seed.ts`.

```bash
pnpm tsx drizzle/seed.ts
```

El seed es **idempotente**: si el club "complejo-central" ya existe, lo reutiliza en lugar de duplicarlo. Antes de crear nuevas reservas, turnos fijos y franjas de precio, elimina los anteriores para evitar datos duplicados.

### Qué crea

- **Club**: "Complejo Central" (`slug: complejo-central`).
- **Canchas**: "Cancha 1", "Cancha 2", "Cancha Techada".
- **Franjas de precio** para cada cancha, con precios diferenciados para días de semana y fin de semana.
- **Turnos fijos** de ejemplo.
- **Reservas de prueba** en distintos estados:
  - Confirmadas
  - Pendientes de pago
  - Canceladas
  - Completadas (ayer)
  - Creadas desde la web y manualmente por el admin
- **Pagos** asociados a las reservas confirmadas/completadas.
- **Tokens de cancelación** para las reservas no canceladas.

Esto permite testear la agenda pública, el dashboard del admin, la lista de reservas y los distintos estados visuales sin depender de datos reales.

---

## Decisiones de diseño del schema

**¿Por qué UUID y no integer autoincremental?**

Los UUIDs son globalmente únicos. Con integers, alguien podría adivinar que la reserva ID 1, 2, 3 existen y hacer scraping. Los UUIDs no tienen ese problema.

**¿Por qué guardar precios en centavos?**

Los números con decimales en computadoras son imprecisos. $45.50 + $45.50 puede dar $90.9999 en ciertas operaciones. Guardando centavos (4550 + 4550 = 9100) el resultado siempre es exacto.

**¿Por qué no borrar datos (soft delete)?**

Si un dueño cancela una reserva, los datos siguen siendo útiles para:

- Historial del jugador.
- Reportes de ingresos.
- Disputas de pago con MercadoPago.

Por eso usamos `estado: 'cancelada'` en vez de borrar la fila.

**¿Por qué guardar el email y whatsapp del jugador en la reserva?**

El jugador no hace login en padx. No tiene cuenta. Sus datos se capturan en cada reserva. Esto también significa que el mismo jugador puede tener múltiples reservas con datos ligeramente distintos — eso es intencional y esperado.

**¿Por qué `dias_semana` es un string separado por comas en `franjas_precio`?**

Porque una franja puede aplicar a varios días y queremos flexibilidad sin crear una tabla de relación adicional. En el MVP esta solución es simple y suficiente. Si más adelante las franjas se vuelven más complejas, se puede normalizar.

**¿Por qué el club retiene la seña si el jugador cancela?**

Porque la seña existe justamente para garantizar el turno. Si el jugador cancela después de haber pagado la seña, el club se queda con ese monto como compensación. El porcentaje de seña es configurable por club (campo `porcentaje_senia`). Si el club no cobra seña, no hay monto retenido.

---

## Checklist antes de tocar el schema

- [ ] ¿La tabla o columna nueva está en snake_case?
- [ ] ¿La tabla tiene `created_at` y `updated_at`?
- [ ] ¿La primary key es UUID?
- [ ] ¿Agregué el índice necesario para las queries más comunes?
- [ ] ¿No estoy borrando datos sin un campo `activo` o `estado`?
- [ ] ¿Generé la migration con `pnpm drizzle-kit generate`?
- [ ] ¿Revisé el SQL generado antes de aplicarlo?
