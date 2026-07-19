# STACK.md — padx. · Guía del stack tecnológico

> Leé este archivo cuando tengas que instalar, configurar o entender cómo usar cualquier tecnología del proyecto.
> Está escrito asumiendo que Mateo no usó ninguna de estas tecnologías antes. Explicá cada concepto antes de usarlo.

---

## Antes de arrancar — entorno de desarrollo

### fnm (Fast Node Manager)

`fnm` es un gestor de versiones de Node.js. Permite tener múltiples versiones de Node instaladas y cambiar entre ellas por proyecto. Es más rápido que `nvm`.

**Instalación:**

```bash
# macOS con Homebrew
brew install fnm

# Agregar al shell (bash/zsh) — agregar en ~/.zshrc o ~/.bashrc
eval "$(fnm env --use-on-cd)"
```

**Uso en el proyecto:**

```bash
# El proyecto tiene un archivo .node-version en la raíz
# fnm lo lee automáticamente y usa la versión correcta
fnm use

# Si la versión no está instalada todavía
fnm install
```

**Por qué fnm y no nvm:** fnm está escrito en Rust, es mucho más rápido que nvm, y tiene soporte nativo para `.node-version`. En este proyecto siempre usamos la versión LTS más reciente de Node.

---

### pnpm

`pnpm` es el gestor de paquetes del proyecto. Es más rápido que npm y usa menos espacio en disco porque comparte dependencias entre proyectos.

**Instalación:**

```bash
# Una vez que tenés Node instalado con fnm
npm install -g pnpm
```

**Comandos que vas a usar siempre:**

```bash
pnpm install              # Instalar todas las dependencias
pnpm add [paquete]        # Agregar una dependencia
pnpm add -D [paquete]     # Agregar una dependencia de desarrollo
pnpm remove [paquete]     # Eliminar una dependencia
pnpm dev                  # Arrancar el servidor de desarrollo
pnpm build                # Build de producción
pnpm typecheck            # Verificar tipos de TypeScript
```

**Regla:** NUNCA usar `npm install` en este proyecto. Si ves un tutorial que dice `npm install algo`, traducilo a `pnpm add algo`.

**Regla:** NUNCA usar `npx` en este proyecto. Si ves un tutorial que dice `npx algo`, traducilo a `pnpm dlx algo`.

---

## TanStack Start

### ¿Qué es?

TanStack Start es el framework full-stack del proyecto. Permite construir el frontend (lo que ve el usuario) y el backend (la lógica del servidor) en el mismo proyecto con TypeScript.

Pensalo así: es como Next.js pero construido sobre las mismas bases de TanStack Router, que tiene el sistema de tipado de rutas más avanzado del ecosistema React.

### ¿Por qué TanStack Start y no Next.js?

- Tipado de rutas end-to-end: los parámetros de URL, los datos del servidor y los componentes están todos tipados de forma consistente.
- Server Functions integradas: podés llamar código del servidor desde el cliente como si fuera una función normal de TypeScript.
- Está construido sobre Vinxi (el mismo bundler que usa Solid Start).
- Corre como proceso Node.js persistente, lo cual es ideal para Railway y para tareas como node-cron.

**Nota importante:** TanStack Start está en Release Candidate (RC) a mayo 2026. Es estable para uso serio pero puede tener pequeños cambios. Si algo no funciona como dice la documentación, avisale a Mateo antes de buscar workarounds.

### Conceptos clave

**Rutas (Routes)**

En TanStack Start, cada archivo en `app/routes/` es una ruta. El nombre del archivo define la URL:

```
app/routes/index.tsx               → padx.com.ar/
app/routes/admin/hoy.tsx           → padx.com.ar/admin/hoy
app/routes/$slug.tsx               → padx.com.ar/cualquier-cosa (parámetro dinámico)
app/routes/cancelar.$token.tsx     → padx.com.ar/cancelar/TOKEN123
```

**Estructura básica de una ruta:**

```tsx
// app/routes/admin/hoy.tsx
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/admin/hoy')({
  component: HoyPage,
})

function HoyPage() {
  return <div>Hola desde el dashboard</div>
}
```

**Server Functions**

Son funciones que se ejecutan en el servidor pero se llaman desde el cliente como si fueran funciones normales:

```tsx
import { createServerFn } from '@tanstack/start'
import { z } from 'zod'

const getReservasDeHoy = createServerFn()
  .validator(z.object({ clubId: z.string() }))
  .handler(async ({ data }) => {
    const reservas = await db.query.reservas.findMany({
      where: eq(schema.reservas.clubId, data.clubId)
    })
    return reservas
  })

// Se llama desde el cliente así:
const reservas = await getReservasDeHoy({ data: { clubId: '123' } })
```

**Loaders**

Los loaders cargan datos antes de que se renderice la página:

```tsx
export const Route = createFileRoute('/admin/hoy')({
  loader: async () => {
    const reservas = await getReservasDeHoy({ data: { clubId: '...' } })
    return { reservas }
  },
  component: HoyPage,
})

function HoyPage() {
  const { reservas } = Route.useLoaderData()
  return <div>{reservas.length} turnos hoy</div>
}
```

### Instalación del proyecto base

```bash
# Crear el proyecto
pnpm create tanstack-app@latest padx
# Elegir: React, TypeScript, TanStack Start

cd padx
pnpm install
pnpm dev
```

---

## TypeScript

### ¿Qué es?

TypeScript es JavaScript con tipos. Los tipos son anotaciones que le dicen al editor y al compilador qué clase de dato espera cada variable, función o componente. Previenen errores antes de que el código corra.

### Por qué lo usamos

Sin TypeScript, si le pasás un número donde se esperaba un texto, el error aparece cuando el usuario usa la app. Con TypeScript, el error aparece mientras escribís el código.

### Conceptos que vas a ver en este proyecto

**Tipos básicos:**

```typescript
const nombre: string = 'Carlos'
const canchas: number = 4
const activo: boolean = true
const tags: string[] = ['pádel', 'mdp']
```

**Tipos de objetos:**

```typescript
type Club = {
  id: string
  nombre: string
  slug: string
  direccion: string | null
  creadoEn: Date
}
```

**Tipos de funciones:**

```typescript
function contarLetras(texto: string): number {
  return texto.length
}

async function buscarClub(id: string): Promise<Club> {
  // ...
}
```

**Configuración del proyecto:**

El archivo `tsconfig.json` tiene el modo estricto activado. Eso significa que TypeScript es más exigente — no acepta tipos ambiguos. Es más trabajo al principio pero previene muchísimos bugs.

---

## Tailwind CSS v4

### ¿Qué es?

Tailwind es un framework de CSS que usa clases utilitarias. En vez de escribir CSS separado, aplicás estilos directamente en el HTML/JSX usando clases predefinidas.

### ¿Cómo funciona?

```tsx
// Con Tailwind (todo junto)
<button className="bg-green-400 text-white px-4 py-2 rounded-md">
  Reservar
</button>
```

### Variables de diseño de padx.

En Tailwind v4, las variables del design system se definen en `app/styles/globals.css`. Ver `DESIGN-SYSTEM.md` para los valores exactos.

Ejemplo de uso:

```tsx
<div className="bg-[var(--color-bg)] text-[var(--color-text-1)]">
  <button className="bg-[var(--color-green)] text-[#0a0a0a]">
    Confirmar
  </button>
</div>
```

---

## shadcn/ui

### ¿Qué es?

shadcn/ui es una colección de componentes de UI listos para usar: botones, modales, formularios, tablas, etc. La diferencia con otras librerías es que **el código de los componentes vive en tu proyecto** — no es una dependencia externa. Podés modificar cada componente como quieras.

### ¿Por qué esto es mejor?

Con librerías como Material UI o Ant Design, si querés cambiar algo del diseño tenés que hacer workarounds complicados. Con shadcn/ui, el componente es tuyo — lo abrís y lo modificás directamente.

### Cómo agregar un componente

```bash
# Agregar el componente Button
pnpm dlx shadcn@latest add button

# Agregar el componente Dialog (modal)
pnpm dlx shadcn@latest add dialog

# Agregar varios a la vez
pnpm dlx shadcn@latest add button dialog form input table
```

Esto crea el archivo en `app/components/ui/button.tsx` que podés modificar libremente.

### Uso básico

```tsx
import { Button } from '~/components/ui/button'

function MiComponente() {
  return (
    <div>
      <Button variant="default">Confirmar reserva</Button>
      <Button variant="destructive">Cancelar</Button>
      <Button variant="outline">Ver más</Button>
    </div>
  )
}
```

---

## Supabase

### ¿Qué es?

Supabase es el backend-as-a-service del proyecto. Provee:

- **PostgreSQL**: la base de datos donde se guardan todos los datos.
- **Auth**: sistema de login y sesiones para el admin.
- **Realtime**: permite que la agenda se actualice en tiempo real sin recargar la página.

Pensalo como Firebase pero con SQL real en vez de NoSQL.

### Configuración inicial

```bash
# Instalar el cliente de Supabase
pnpm add @supabase/supabase-js
```

```typescript
// app/lib/supabase.ts
import { createClient } from '@supabase/supabase-js'
import { env } from '~/lib/env'

// Cliente para el navegador (acceso limitado)
export const supabase = createClient(
  env.SUPABASE_URL,
  env.SUPABASE_ANON_KEY
)

// Cliente del servidor (acceso total, solo usar en server functions)
export const supabaseAdmin = createClient(
  env.SUPABASE_URL,
  env.SUPABASE_SERVICE_ROLE_KEY
)
```

### Auth de Supabase

El admin del club hace login con email/contraseña. Supabase maneja todo el sistema de sesiones.

```typescript
// Login
const { data, error } = await supabase.auth.signInWithPassword({
  email: 'carlos@complejo.com',
  password: 'contraseña123'
})

// Logout
await supabase.auth.signOut()

// Obtener el usuario actual
const { data: { user } } = await supabase.auth.getUser()
```

### Realtime

Permite que cuando un jugador reserva un slot, todos los que están viendo la agenda lo vean cambiar automáticamente:

```typescript
const channel = supabase
  .channel('reservas-canal')
  .on('postgres_changes', {
    event: 'INSERT',
    schema: 'public',
    table: 'reservas',
    filter: `club_id=eq.${clubId}`
  }, (payload) => {
    // Recargar los slots
  })
  .subscribe()
```

---

## Drizzle ORM

### ¿Qué es?

Drizzle es la capa que conecta el código TypeScript con la base de datos PostgreSQL. Permite escribir consultas a la base de datos usando TypeScript en vez de SQL puro.

**¿Por qué un ORM?** Sin Drizzle tendrías que escribir SQL como strings: `"SELECT * FROM reservas WHERE club_id = '123'"`. Eso no tiene tipado, es fácil cometer errores, y es difícil de mantener. Drizzle te da tipado completo y autocompletado.

### Schema — cómo definir tablas

```typescript
// app/lib/db/schema.ts
import { pgTable, text, timestamp, boolean, integer, uuid } from 'drizzle-orm/pg-core'

export const clubs = pgTable('clubs', {
  id: uuid('id').primaryKey().defaultRandom(),
  nombre: text('nombre').notNull(),
  slug: text('slug').notNull().unique(),
  direccion: text('direccion'),
  creadoEn: timestamp('created_at').defaultNow().notNull(),
  actualizadoEn: timestamp('updated_at').defaultNow().notNull(),
})
```

### Consultas básicas

```typescript
import { db } from '~/lib/db'
import { clubs, reservas } from '~/lib/db/schema'
import { eq, and, gte, lte } from 'drizzle-orm'

// Buscar un club por slug
const club = await db.query.clubs.findFirst({
  where: eq(clubs.slug, 'complejo-central')
})

// Buscar reservas de hoy para una cancha
const hoy = new Date()
const reservasHoy = await db.query.reservas.findMany({
  where: and(
    eq(reservas.canchaId, canchaId),
    gte(reservas.inicio, startOfDay(hoy)),
    lte(reservas.inicio, endOfDay(hoy))
  ),
  with: {
    jugador: true
  }
})

// Insertar una reserva nueva
const nuevaReserva = await db.insert(reservas).values({
  canchaId: '...',
  jugadorNombre: 'Lucas Fernández',
  jugadorWhatsapp: '+5492234567890',
  inicio: new Date('2026-05-20T19:30:00'),
  fin: new Date('2026-05-20T21:00:00'),
  precioTotalCentavos: 550000,
  estado: 'confirmada'
}).returning()
```

### Migrations

Las migrations son cambios en la estructura de la base de datos. Cada vez que modificás el schema, generás una migration:

```bash
# Generar una migration nueva basada en los cambios del schema
pnpm drizzle-kit generate

# Aplicar las migrations pendientes a la base de datos
pnpm drizzle-kit migrate

# Ver el estado de las migrations
pnpm drizzle-kit studio
```

**Regla importante:** Nunca modificar la base de datos manualmente en Supabase. Siempre hacerlo a través de migrations de Drizzle para que el schema del código y la base de datos estén sincronizados.

---

## Zod

### ¿Qué es?

Zod es una librería de validación de datos. TypeScript verifica tipos en tiempo de compilación (mientras escribís código), pero no puede verificar datos que vienen de afuera: formularios, APIs, variables de entorno. Zod cubre eso.

### Por qué es esencial

Imaginá que un usuario llena un formulario y manda el campo `precio` vacío. Sin Zod, ese dato llegaría a la base de datos como `undefined` y rompería todo. Con Zod, validás antes de procesar.

### Uso básico

```typescript
import { z } from 'zod'

const ReservaSchema = z.object({
  jugadorNombre: z.string().min(2, 'El nombre necesita al menos 2 caracteres'),
  jugadorWhatsapp: z.string().regex(/^\+?549?\d{10}$/, 'Formato inválido'),
  jugadorEmail: z.string().email().optional(),
  canchaId: z.string().uuid(),
  inicio: z.date(),
})

const resultado = ReservaSchema.safeParse(datosDelFormulario)

if (!resultado.success) {
  console.log(resultado.error.issues)
} else {
  await crearReserva(resultado.data)
}

// Extraer el tipo TypeScript del schema
type Reserva = z.infer<typeof ReservaSchema>
```

---

## TanStack Form

### ¿Qué es?

TanStack Form es la librería de formularios del proyecto. Es del mismo ecosistema que TanStack Start y Router, y tiene integración nativa con Zod para validación.

### ¿Por qué TanStack Form y no react-hook-form?

- Es del mismo ecosistema que TanStack Start y Router.
- Tiene integración nativa con Zod.
- Aprender una sola familia de librerías en vez de mezclar react-hook-form con TanStack.

### Uso básico con Zod

```tsx
import { useForm } from '@tanstack/react-form'
import { zodValidator } from '@tanstack/zod-form-adapter'
import { z } from 'zod'

const ReservaFormSchema = z.object({
  jugadorNombre: z.string().min(2),
  jugadorWhatsapp: z.string().min(8),
})

function FormularioReserva() {
  const form = useForm({
    validatorAdapter: zodValidator,
    defaultValues: {
      jugadorNombre: '',
      jugadorWhatsapp: '',
    },
    onSubmit: async ({ value }) => {
      await crearReserva(value)
    },
  })

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        form.handleSubmit()
      }}
    >
      <form.Field
        name="jugadorNombre"
        validators={{
          onChange: ReservaFormSchema.shape.jugadorNombre,
        }}
      >
        {(field) => (
          <div>
            <input
              value={field.state.value}
              onChange={(e) => field.handleChange(e.target.value)}
            />
            {field.state.meta.errors.length > 0 && (
              <span>{field.state.meta.errors.join(', ')}</span>
            )}
          </div>
        )}
      </form.Field>
      <button type="submit">Enviar</button>
    </form>
  )
}
```

---

## Zustand

### ¿Qué es?

Zustand es un gestor de estado para React. Permite guardar datos que varios componentes necesitan usar sin pasar props por todos lados.

**Ejemplo simple**: imaginate que la agenda pública tiene 3 componentes: los tabs de canchas, la navegación de semana y la grilla de slots. Sin Zustand, todos recibirían los mismos datos desde el componente padre. Con Zustand, cada componente accede directamente al estado que necesita.

### ¿Por qué Zustand y no useState?

En padx. usamos Zustand para **todo** el manejo de estado que no sea puramente local. Esto nos da:

- **Consistencia**: un solo patrón en todo el proyecto.
- **Simplicidad**: no tenés que pensar "¿uso useState o un store?".
- **Escalabilidad**: si después necesitás compartir ese estado, ya está listo.

La única excepción es `useState` para estados muy locales y efímeros (ej: si un dropdown está abierto dentro de un componente que no se comparte).

### Instalación

```bash
pnpm add zustand
```

### Estructura de stores en padx.

```
app/
├── stores/
│   ├── agenda-store.ts      # Estado de la agenda pública
│   ├── reserva-store.ts     # Estado del modal de reserva
│   ├── admin-store.ts       # Estado de la sesión del admin
│   └── filtros-store.ts     # Estado de filtros de reservas
```

### Cómo crear un store básico

```typescript
// app/stores/ejemplo-store.ts
import { create } from 'zustand'

type EjemploState = {
  contador: number
  nombre: string
  incrementar: () => void
  setNombre: (nombre: string) => void
  reset: () => void
}

export const useEjemploStore = create<EjemploState>((set) => ({
  contador: 0,
  nombre: '',
  incrementar: () => set((state) => ({ contador: state.contador + 1 })),
  setNombre: (nombre) => set({ nombre }),
  reset: () => set({ contador: 0, nombre: '' }),
}))
```

### Reglas de Zustand en padx.

1. **Un store por feature**: no hacer un store gigante con todo.
2. **Tipar siempre**: cada store debe tener su type `State` definido explícitamente.
3. **Acciones simples**: las acciones del store solo actualizan estado. La lógica de negocio va en Server Functions.
4. **Nunca guardar datos sensibles**: tokens, contraseñas, etc. no van en el store.
5. **Usar selectors**: al acceder al store, usar la forma de selector para evitar re-renders innecesarios.

---

## Vitest

### ¿Qué es?

Vitest es el framework de testing del proyecto. Permite escribir tests automatizados que verifican que tu código funciona correctamente antes de deployar.

**¿Por qué tests?** Sin tests, cada vez que cambiás algo tenés que probar manualmente todo. Con tests, ejecutás un comando y en segundos sabés si algo se rompió.

### Instalación

```bash
pnpm add -D vitest @testing-library/react @testing-library/jest-dom
```

### Configuración básica

```typescript
// vitest.config.ts
import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./tests/setup.ts'],
  },
})
```

```typescript
// tests/setup.ts
import '@testing-library/jest-dom'
```

### Cómo escribir un test

```typescript
// app/lib/utils.test.ts
import { describe, it, expect } from 'vitest'
import { generarSlug } from './utils'

describe('generarSlug', () => {
  it('convierte nombre a slug', () => {
    expect(generarSlug('Complejo Central')).toBe('complejo-central')
  })

  it('elimina tildes', () => {
    expect(generarSlug('Complejo Náutico')).toBe('complejo-nautico')
  })
})
```

### Comandos

```bash
pnpm test              # Correr todos los tests una vez
pnpm test --watch      # Modo watch: re-ejecuta al guardar
pnpm test --coverage   # Ver cobertura de código
```

### Cuándo escribir tests

- Funciones puras de lógica de negocio (`generarSlots`, `calcularPrecio`, `generarSlug`).
- Validaciones con Zod.
- Server functions (usando mocks para la DB).
- No es necesario testear componentes de UI puramente visuales en el MVP.

---

## t3-env

t3-env valida las variables de entorno usando Zod. Previene que la app arranque con variables faltantes o con formato incorrecto.

### Configuración

```typescript
// app/lib/env.ts
import { createEnv } from '@t3-oss/env-core'
import { z } from 'zod'

export const env = createEnv({
  server: {
    SUPABASE_URL: z.string().url(),
    SUPABASE_SERVICE_ROLE_KEY: z.string().min(1),
    DATABASE_URL: z.string().url(),
    MP_ACCESS_TOKEN: z.string().min(1),
    MP_WEBHOOK_SECRET: z.string().min(1),
    RESEND_API_KEY: z.string().min(1),
    APP_URL: z.string().url(),
  },
  client: {
    VITE_SUPABASE_ANON_KEY: z.string().min(1),
  },
  runtimeEnv: {
    SUPABASE_URL: process.env.SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY: process.env.SUPABASE_SERVICE_ROLE_KEY,
    DATABASE_URL: process.env.DATABASE_URL,
    MP_ACCESS_TOKEN: process.env.MP_ACCESS_TOKEN,
    MP_WEBHOOK_SECRET: process.env.MP_WEBHOOK_SECRET,
    RESEND_API_KEY: process.env.RESEND_API_KEY,
    APP_URL: process.env.APP_URL,
    VITE_SUPABASE_ANON_KEY: import.meta.env.VITE_SUPABASE_ANON_KEY,
  },
})
```

Si falta una variable de entorno, la app no arranca y muestra exactamente qué variable falta.

**Importante:** en el servidor usamos `APP_URL`. No usamos `NEXT_PUBLIC_APP_URL` ni `VITE_APP_URL` para la URL de la app en el servidor. Las variables que llegan al navegador sí llevan el prefijo `VITE_` porque TanStack Start usa Vite.

---

## date-fns

date-fns es una librería para trabajar con fechas en JavaScript. Las fechas son notoriamente difíciles de manejar en JS — date-fns lo simplifica enormemente.

### Funciones más usadas en este proyecto

```typescript
import {
  format,
  startOfDay,
  endOfDay,
  addDays,
  startOfWeek,
  endOfWeek,
  isSameDay,
  isAfter,
  isBefore,
  differenceInMinutes,
  parseISO
} from 'date-fns'
import { es } from 'date-fns/locale'

// Formatear una fecha para mostrar
format(new Date(), "d 'de' MMMM", { locale: es })  // "20 de mayo"
format(new Date(), 'HH:mm')                          // "19:30"

// Obtener el inicio y fin de un día
const inicio = startOfDay(new Date())
const fin = endOfDay(new Date())

// Verificar si un turno ya pasó
const yaPaso = isBefore(turno.inicio, new Date())

// Calcular diferencia en minutos
const minutos = differenceInMinutes(turno.fin, turno.inicio)  // 90
```

---

## MercadoPago SDK

### ¿Qué es?

El SDK oficial de MercadoPago para Node.js. Permite crear preferencias de pago, recibir webhooks de confirmación y procesar reembolsos.

### Instalación

```bash
pnpm add mercadopago@^3
```

Usamos la **versión 3** del SDK porque está escrita en TypeScript nativo, incluye tipados y expone `WebhookSignatureValidator` para validar webhooks de forma segura.

### Flujo de pago en padx.

Usamos **Checkout Pro con redirección**: el jugador paga en una pantalla de MercadoPago y luego vuelve a padx.

```
Jugador elige slot → Llena formulario → Clic en "Confirmar y pagar"
→ padx. crea una preferencia en MP → Redirige a init_point
→ Jugador paga → MP llama al webhook de padx.
→ padx. confirma la reserva → Email de confirmación
```

### Código básico

```typescript
// app/lib/mercadopago.ts
import { MercadoPagoConfig, Preference } from 'mercadopago'
import { env } from '~/lib/env'

const mp = new MercadoPagoConfig({
  accessToken: env.MP_ACCESS_TOKEN,
  options: { timeout: 5000 },
})

export async function crearPreferenciaPago(reserva: {
  id: string
  monto: number
  descripcion: string
  jugadorEmail?: string
}) {
  const preference = new Preference(mp)

  const resultado = await preference.create({
    body: {
      items: [{
        title: reserva.descripcion,
        quantity: 1,
        unit_price: reserva.monto,
        currency_id: 'ARS'
      }],
      payer: reserva.jugadorEmail ? { email: reserva.jugadorEmail } : undefined,
      back_urls: {
        success: `${env.APP_URL}/reserva/${reserva.id}/exito`,
        failure: `${env.APP_URL}/reserva/${reserva.id}/error`,
        pending: `${env.APP_URL}/reserva/${reserva.id}/pendiente`,
      },
      auto_return: 'approved',
      notification_url: `${env.APP_URL}/api/webhooks/mercadopago`,
      external_reference: reserva.id,
    }
  })

  return resultado.init_point
}
```

### Webhook

MercadoPago llama a esta URL cuando se procesa un pago. En v3 validamos la firma con `WebhookSignatureValidator`:

```typescript
// app/routes/api/webhooks/mercadopago.ts
import { WebhookSignatureValidator } from 'mercadopago'
import { env } from '~/lib/env'

const validator = new WebhookSignatureValidator()

// En el handler:
// 1. Obtener el body crudo y el header 'x-signature'.
// 2. validator.validate({ body, signature: xSignature, secret: env.MP_WEBHOOK_SECRET })
// 3. Procesar el evento y actualizar la reserva.
```

---

## Resend

### ¿Qué es?

Resend es el servicio de emails transaccionales del proyecto. Envía el email de confirmación de reserva con el link de cancelación.

### Instalación

```bash
pnpm add resend
```

### Uso básico

```typescript
// app/lib/resend.ts
import { Resend } from 'resend'
import { env } from '~/lib/env'

const resend = new Resend(env.RESEND_API_KEY)

export async function enviarConfirmacionReserva(datos: {
  email: string
  jugadorNombre: string
  club: string
  cancha: string
  fecha: string
  hora: string
  monto: number
  tokenCancelacion: string
}) {
  await resend.emails.send({
    from: 'reservas@padx.com.ar',
    to: datos.email,
    subject: `Reserva confirmada — ${datos.club} · ${datos.fecha} · ${datos.hora}`,
    html: emailConfirmacionHTML(datos)
  })
}
```

---

## node-cron

### ¿Qué es?

node-cron es una librería de Node.js que permite ejecutar tareas programadas dentro del mismo proceso del servidor. En padx. la usamos para jobs automáticos como cancelar reservas sin pago después de N minutos o enviar recordatorios.

### ¿Por qué node-cron y no pg_cron ni Supabase Edge Functions?

Con Railway tenemos un proceso Node que vive 24/7. node-cron corre dentro de ese proceso — no necesitamos infraestructura adicional. pg_cron y las Edge Functions resuelven el problema de "no tengo un proceso persistente", que es exactamente el problema que Railway resuelve.

### Instalación

```bash
pnpm add node-cron
pnpm add -D @types/node-cron
```

### Uso básico

```typescript
// app/lib/crons/index.ts
import { schedule } from 'node-cron'

export function iniciarCrons() {
  // Cada 5 minutos, cancelar reservas pendientes de pago vencidas
  schedule('*/5 * * * *', async () => {
    console.log('[cron] Cancelando reservas sin pago...')
    await cancelarReservasSinPagoVencidas()
  })

  // Cada hora, enviar recordatorios
  schedule('0 * * * *', async () => {
    console.log('[cron] Enviando recordatorios...')
    await enviarRecordatorios()
  })
}
```

### Reglas de los crons en padx.

- Todas las tareas programadas viven en `app/lib/crons/index.ts`.
- Se inicializan una sola vez al arrancar el servidor.
- Cada tarea tiene un nombre descriptivo en el log para poder debuggear.

---

## Biome

### ¿Qué es?

Biome es el linter y formateador del proyecto. Reemplaza a ESLint + Prettier en uno solo. Se encarga de:

- Formatear el código automáticamente.
- Detectar errores de estilo y posibles bugs.
- Asegurar que todo el proyecto siga las mismas reglas.

### ¿Por qué Biome y no ESLint + Prettier?

- Es más rápido (está escrito en Rust).
- Es una sola herramienta en vez de dos.
- Configuración simple: un solo archivo `biome.json`.
- Funciona perfecto con TypeScript y React.

### Instalación

```bash
pnpm add -D @biomejs/biome
```

### Configuración básica

```json
// biome.json
{
  "$schema": "https://biomejs.dev/schemas/1.8.3/schema.json",
  "organizeImports": {
    "enabled": true
  },
  "linter": {
    "enabled": true,
    "rules": {
      "recommended": true
    }
  },
  "formatter": {
    "enabled": true,
    "indentStyle": "space",
    "indentWidth": 2,
    "lineWidth": 100
  }
}
```

### Comandos

```bash
pnpm biome format --write .          # Formatear todo el proyecto
pnpm biome lint .                    # Lintear todo el proyecto
pnpm biome check --apply .           # Formatear + lintear + organizar imports
```

**Regla:** antes de commitear, correr `pnpm biome check --apply .` para dejar el código limpio.

---

## Railway

### ¿Qué es?

Railway es la plataforma de deploy del proyecto. Cada vez que hacés push a la rama `main` en GitHub, Railway hace el deploy automáticamente.

### ¿Por qué Railway y no Vercel/Netlify/Cloudflare?

Railway corre el servidor como un proceso Node.js persistente 24/7. Eso importa porque:

- TanStack Start es Node nativo — no necesita adaptadores de edge runtime.
- Los webhooks de MercadoPago necesitan un servidor que no se duerma ni tenga timeouts de 10s.
- node-cron necesita un proceso que esté siempre corriendo.
- Cloudflare Workers y Netlify Functions son serverless: no tienen acceso completo a las APIs de Node y matan procesos largos.

Supabase sigue siendo el BaaS (Postgres + Auth). Railway solo hostea el servidor Node. Son servicios independientes.

### Setup inicial

1. Crear cuenta en railway.app.
2. Conectar el repositorio de GitHub.
3. Configurar las variables de entorno en el dashboard de Railway.
4. El deploy se hace automáticamente con cada push a `main`.

### Variables de entorno en Railway

Las variables del `.env.local` **nunca van a GitHub**. Hay que cargarlas manualmente en el dashboard de Railway.

---

## Guía de instalación completa del proyecto — paso a paso

Esta sección es para cuando arrancás el proyecto desde cero. Seguir en orden.

### Paso 1: Instalar herramientas base

```bash
# 1. Instalar fnm
brew install fnm  # macOS
# Agregar al ~/.zshrc: eval "$(fnm env --use-on-cd)"
source ~/.zshrc

# 2. Instalar Node LTS
fnm install --lts
fnm use lts-latest

# 3. Instalar pnpm
npm install -g pnpm

# Verificar que todo esté instalado
node --version   # v22.x.x
pnpm --version   # 9.x.x
```

### Paso 2: Crear el proyecto

```bash
pnpm create tanstack-app@latest padx
# Seleccionar: React, TypeScript, TanStack Start, TailwindCSS

cd padx

# Crear el archivo que le dice a fnm qué versión de Node usar
node --version > .node-version

pnpm install
```

### Paso 3: Configurar Biome

```bash
pnpm add -D @biomejs/biome
```

Crear `biome.json` en la raíz.

### Paso 4: Instalar todo el stack

```bash
# UI — componentes visuales
pnpm dlx shadcn@latest init
# Cuando pregunte: Dark mode → No (lo manejamos nosotros con CSS variables)
# CSS variables → Yes

# Agregar los componentes de shadcn que vamos a usar
pnpm dlx shadcn@latest add button dialog form input label select switch table badge card tabs textarea separator

# Base de datos
pnpm add drizzle-orm @supabase/supabase-js postgres
pnpm add -D drizzle-kit

# Validación y formularios
pnpm add zod @tanstack/zod-form-adapter @tanstack/react-form
pnpm add @t3-oss/env-core

# Estado
pnpm add zustand

# Fechas
pnpm add date-fns

# Pagos
pnpm add mercadopago@^3

# Email
pnpm add resend

# Crons
pnpm add node-cron
pnpm add -D @types/node-cron

# Testing
pnpm add -D vitest @testing-library/react @testing-library/jest-dom

# Tipos de Node
pnpm add -D @types/node tsx
```

### Paso 5: Configurar Supabase y variables de entorno

1. Crear cuenta en supabase.com (gratis).
2. Crear nuevo proyecto — guardar la contraseña de la base de datos.
3. Ir a Settings → API → copiar:
   - Project URL
   - anon key (public)
   - service_role key (secret — nunca compartir)
4. Ir a Settings → Database → Connection string → Transaction pooler → copiar.

```bash
# Crear el archivo de variables de entorno
cp .env.example .env.local
```

Crear `.env.example` (va a git, sin valores reales):

```bash
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# Base de datos (para Drizzle)
DATABASE_URL=

# MercadoPago
MP_ACCESS_TOKEN=
MP_WEBHOOK_SECRET=

# Resend
RESEND_API_KEY=

# App
APP_URL=http://localhost:3000
```

Crear `.env.local` con los valores reales de Supabase (NO va a git).

### Paso 6: Configurar t3-env, Drizzle y schema

- Crear `app/lib/env.ts` (ver sección t3-env).
- Crear `drizzle.config.ts` (ver DATABASE.md).
- Crear `app/lib/db/index.ts` (ver DATABASE.md).
- Crear `app/lib/db/schema.ts` con el schema completo (ver DATABASE.md).

### Paso 7: Primer deploy en Railway

1. Crear proyecto en railway.app.
2. Conectar el repositorio de GitHub.
3. Cargar todas las variables de entorno.
4. Deploy.

### Paso 8: Verificar que todo funciona

```bash
pnpm dev
# Abrir http://localhost:3000
# Si se ve algo, el setup está bien
```

---

## Señales de que algo está mal (parar y consultar antes de continuar)

- TypeScript tiene errores que no podés resolver en 15 minutos.
- Una migration cambió algo que no debería haber cambiado.
- El webhook de MercadoPago no recibe llamadas.
- Supabase Realtime no está funcionando.
- El build de Railway falla con errores raros.
- Una tabla de la base de datos tiene datos incorrectos.

Ante cualquiera de estos casos, parar, describir el problema con detalle y pedirle ayuda a Mateo o buscar en la documentación oficial antes de intentar soluciones creativas.
