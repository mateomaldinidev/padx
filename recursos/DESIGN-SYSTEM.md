# DESIGN-SYSTEM.md — padx. · Sistema de diseño

> Leé este archivo antes de construir cualquier pantalla o componente.
> Toda decisión visual del proyecto está acá. Si algo no está en este archivo, preguntale a Mateo antes de inventar.

---

## La identidad visual en una línea

padx. es oscuro, minimalista y técnico. El verde #4ade80 es el único color de acción. Cuando algo funciona bien en padx., es verde. El resto es casi todo negro y blanco.

---

## Paleta de colores

### Variables CSS — pegar en `app/styles/globals.css`

```css
@theme {
  /* Fondos */
  --color-bg: #0a0a0a;
  --color-surface: #111111;
  --color-surface-2: #181818;
  --color-surface-3: #1f1f1f;

  /* Bordes */
  --color-border: rgba(255, 255, 255, 0.06);
  --color-border-2: rgba(255, 255, 255, 0.11);

  /* Verde — el único color de acción */
  --color-green: #4ade80;
  --color-green-deep: #16a34a;
  --color-green-glow: rgba(74, 222, 128, 0.09);
  --color-green-glow-2: rgba(74, 222, 128, 0.05);

  /* Texto */
  --color-text-1: rgba(255, 255, 255, 0.93);   /* texto principal */
  --color-text-2: rgba(255, 255, 255, 0.52);   /* texto secundario */
  --color-text-3: rgba(255, 255, 255, 0.27);   /* texto terciario / placeholders */
  --color-text-4: rgba(255, 255, 255, 0.08);   /* texto casi invisible */

  /* Estados */
  --color-red: #f87171;
  --color-red-bg: rgba(248, 113, 113, 0.08);
  --color-amber: #fbbf24;
  --color-amber-bg: rgba(251, 191, 36, 0.08);

  /* Blanco puro (para el logo y casos especiales) */
  --color-white: #ffffff;
}
```

### Cómo usar los colores con Tailwind

Tailwind v4 permite usar las variables CSS directamente con la sintaxis `[var(--nombre)]`:

```tsx
// Fondo principal
<div className="bg-[var(--color-bg)]">

// Superficie elevada
<div className="bg-[var(--color-surface-2)]">

// Texto principal
<p className="text-[var(--color-text-1)]">

// Texto secundario
<p className="text-[var(--color-text-2)]">

// Verde de acción
<button className="bg-[var(--color-green)] text-[#0a0a0a]">

// Borde sutil
<div className="border border-[var(--color-border-2)]">
```

### Regla de los colores
- **Negro / grises**: fondos, superficies, bordes, texto
- **Verde (#4ade80)**: SOLO para acciones confirmadas, botones primarios, estados positivos, elementos activos
- **Rojo**: errores, cancelaciones, acciones destructivas
- **Ámbar**: advertencias, estados pendientes, turnos fijos
- **Nunca** usar azul, violeta, rosa u otros colores sin aprobación de Mateo

---

## Tipografía

### Fuentes

```html
<!-- Agregar en el <head> del HTML raíz -->
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;500;600;700;800&display=swap" rel="stylesheet">
```

| Fuente | Variable | Uso |
|---|---|---|
| **Syne** | `font-display` | Títulos, nombres, logos, headings |
| **Space Mono** | `font-mono` | Cuerpo, datos, precios, código, UI en general |

```css
/* En globals.css */
@theme {
  --font-display: 'Syne', sans-serif;
  --font-mono: 'Space Mono', monospace;
}
```

```tsx
// Uso en componentes
<h1 className="font-[var(--font-display)] font-bold text-4xl">padx.</h1>
<p className="font-[var(--font-mono)] text-sm">$4.500 / turno</p>
```

### Escala tipográfica

| Tamaño | Clase Tailwind | Uso |
|---|---|---|
| 10px | `text-[10px]` | Labels de tabla, badges, eyebrows |
| 11px | `text-[11px]` | Texto de apoyo, notas, hints |
| 12px | `text-xs` | Cuerpo pequeño, descripciones |
| 13px | `text-[13px]` | Cuerpo principal |
| 15px | `text-[15px]` | Cuerpo grande |
| 18px | `text-lg` | Subtítulos |
| 20–28px | `text-xl` a `text-3xl` | Títulos de sección |
| 36–72px | `text-4xl` a `text-7xl` | Display / hero |

### Pesos de fuente

| Peso | Clase | Uso |
|---|---|---|
| 400 | `font-normal` | Cuerpo de texto |
| 500 | `font-medium` | Énfasis suave |
| 600 | `font-semibold` | Subtítulos |
| 700 | `font-bold` | Títulos |
| 800 | `font-extrabold` | Display, logo |

---

## Espaciado

padx. usa el sistema de espaciado de Tailwind directamente. La unidad base es 4px.

| Clase | Valor | Uso común |
|---|---|---|
| `p-1` | 4px | Padding mínimo |
| `p-2` | 8px | Padding pequeño |
| `p-3` | 12px | Padding cards chicas |
| `p-4` | 16px | Padding estándar |
| `p-5` | 20px | Padding cómodo |
| `p-6` | 24px | Padding generoso |
| `p-8` | 32px | Secciones |
| `p-10` | 40px | Secciones grandes |
| `p-12` | 48px | Hero, headers |
| `p-20` | 80px | Secciones full |

---

## Bordes y radios

```tsx
// Bordes sutiles (la mayoría de los casos)
<div className="border border-[var(--color-border)]">       // muy sutil
<div className="border border-[var(--color-border-2)]">    // estándar

// Bordes con color de estado
<div className="border border-[rgba(74,222,128,0.25)]">    // verde sutil
<div className="border border-[rgba(248,113,113,0.25)]">   // rojo sutil

// Border radius
rounded-none    // 0px — líneas rectas (poco usado)
rounded         // 4px — radio mínimo
rounded-md      // 6px — radio estándar para botones
rounded-lg      // 8px — cards pequeñas
rounded-xl      // 12px — cards normales
rounded-2xl     // 16px — cards grandes, modales
rounded-full    // 50% — avatares, badges pill
```

---

## Sombras y glows

En padx. no se usan sombras tradicionales (box-shadow). En su lugar se usan glows verdes para elementos activos:

```css
/* Glow verde para elementos activos */
.glow-green {
  box-shadow: 0 0 0 1px rgba(74, 222, 128, 0.3),
              0 0 20px rgba(74, 222, 128, 0.1);
}
```

---

## Componentes del design system

### Button

```tsx
// app/components/ui/button.tsx (modificar el generado por shadcn)

// Variantes disponibles:
// primary → verde, texto negro (acción principal)
// secondary → transparente con borde (acción secundaria)
// ghost → fondo sutil (acción terciaria)
// danger → rojo (cancelar, eliminar)
// sm, md (default), lg

// Ejemplos de uso:
<Button variant="primary">Confirmar y pagar</Button>
<Button variant="secondary">Volver</Button>
<Button variant="ghost" size="sm">Ver detalle</Button>
<Button variant="danger">Cancelar reserva</Button>

// Estado de carga (siempre usar esto, nunca deshabilitar y ya):
<Button variant="primary" disabled>
  <Loader2 className="h-3 w-3 animate-spin" />
  Procesando...
</Button>
```

**Estilos base del botón:**
```tsx
// variant: primary
"bg-[var(--color-green)] text-[#0a0a0a] font-bold hover:opacity-85 active:scale-[0.98]"

// variant: secondary
"bg-transparent border border-[var(--color-border-2)] text-[var(--color-text-2)] hover:bg-[var(--color-text-4)]"

// variant: ghost
"bg-[var(--color-text-4)] text-[var(--color-text-2)] hover:bg-[var(--color-border)]"

// variant: danger
"bg-[var(--color-red-bg)] border border-[rgba(248,113,113,0.3)] text-[var(--color-red)]"
```

### Badge

```tsx
// Estados de reservas
<Badge variant="success">Confirmada</Badge>   // verde
<Badge variant="warning">Pendiente</Badge>    // ámbar
<Badge variant="error">Cancelada</Badge>      // rojo
<Badge variant="gray">Completada</Badge>      // gris

// Estilos:
// success: bg-[rgba(74,222,128,0.12)] text-[var(--color-green)] border border-[rgba(74,222,128,0.25)]
// warning: bg-[rgba(251,191,36,0.10)] text-[var(--color-amber)] border border-[rgba(251,191,36,0.25)]
// error:   bg-[rgba(248,113,113,0.10)] text-[var(--color-red)] border border-[rgba(248,113,113,0.25)]
// gray:    bg-[var(--color-text-4)] text-[var(--color-text-3)] border border-[var(--color-border)]
```

### Card

```tsx
// Card normal
<div className="bg-[var(--color-surface-2)] border border-[var(--color-border-2)] rounded-xl p-5">

// Card pequeña
<div className="bg-[var(--color-surface-2)] border border-[var(--color-border)] rounded-lg p-4">

// Card con hover
<div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-5 
                hover:bg-[var(--color-surface-2)] transition-colors cursor-pointer">
```

### Input / Form fields

```tsx
// Label
<label className="block text-[10px] text-[var(--color-text-3)] uppercase tracking-[0.1em] mb-1.5">
  Nombre completo *
</label>

// Input
<input
  className="w-full bg-[var(--color-surface-3)] border border-[var(--color-border-2)] 
             rounded-md px-3 py-2 font-[var(--font-mono)] text-xs text-[var(--color-text-1)]
             outline-none focus:border-[rgba(74,222,128,0.4)] transition-colors
             placeholder:text-[var(--color-text-3)]"
  placeholder="Lucas Fernández"
/>

// Error state
<input className="... border-[rgba(248,113,113,0.5)] focus:border-[rgba(248,113,113,0.7)]" />
<p className="text-[10px] text-[var(--color-red)] mt-1">Este campo es requerido</p>
```

### Toggle

```tsx
// El toggle se usa para activar/desactivar cobro anticipado, etc.
// Estado ON: verde   Estado OFF: surface3

// Implementar como checkbox estilizado o usar el Switch de shadcn/ui
import { Switch } from '~/components/ui/switch'

<div className="flex items-center justify-between py-3 border-b border-[var(--color-border)]">
  <div>
    <p className="text-xs text-[var(--color-text-1)]">Cobro anticipado activo</p>
    <span className="text-[11px] text-[var(--color-text-3)]">Los jugadores pagan al confirmar</span>
  </div>
  <Switch checked={activo} onCheckedChange={setActivo} />
</div>
```

### Skeleton (estados de carga)

**Regla importante:** en padx. NUNCA se usa un spinner centrado en la pantalla. Siempre se usan skeletons que imitan la estructura de lo que está cargando.

```tsx
// Componente base de skeleton
function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "animate-pulse rounded bg-gradient-to-r from-[var(--color-surface-2)] via-[var(--color-surface-3)] to-[var(--color-surface-2)] bg-[length:200%_100%]",
        className
      )}
    />
  )
}

// Skeleton de una fila de la agenda
function SlotSkeleton() {
  return (
    <div className="grid grid-cols-[56px_repeat(7,1fr)] gap-0.5">
      <Skeleton className="h-8" />
      {Array.from({ length: 7 }).map((_, i) => (
        <Skeleton key={i} className="h-8" />
      ))}
    </div>
  )
}
```

### Slot de la agenda

Los slots son el elemento central de la agenda. Tienen 3 estados:

```tsx
// Disponible — verde sutil, clickeable
<div className="h-9 rounded-sm flex items-center justify-center text-[10px] cursor-pointer
                bg-[rgba(74,222,128,0.15)] text-[var(--color-green)]
                border border-[rgba(74,222,128,0.25)] hover:opacity-80 transition-opacity">
  $4.500
</div>

// Ocupado — gris, no clickeable
<div className="h-9 rounded-sm flex items-center justify-center text-[10px]
                bg-[var(--color-surface-3)] text-[var(--color-text-3)]">
  Ocupado
</div>

// Turno fijo — ámbar, no clickeable
<div className="h-9 rounded-sm flex items-center justify-center text-[10px]
                bg-[rgba(251,191,36,0.1)] text-[var(--color-amber)]
                border border-[rgba(251,191,36,0.2)]">
  Fijo
</div>
```

---

## Layout del panel admin

El panel admin tiene una estructura consistente en todas sus páginas:

```
┌─────────────────────────────────────────────────────┐
│ TOPBAR (52px) — Logo + Nombre del club + Avatar     │
├──────────────┬──────────────────────────────────────┤
│ SIDEBAR      │ CONTENT AREA                         │
│ (200px)      │ (flex-1, overflow auto)               │
│              │                                       │
│ • Hoy        │ <h1>Título de la página</h1>          │
│ • Agenda     │                                       │
│ • Reservas   │ [contenido de la página]              │
│ • Config     │                                       │
│              │                                       │
└──────────────┴──────────────────────────────────────┘
```

```tsx
// app/components/admin/AdminLayout.tsx
export function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex flex-col min-h-screen bg-[var(--color-bg)]">
      {/* Topbar */}
      <div className="h-[52px] bg-[var(--color-surface)] border-b border-[var(--color-border-2)]
                      flex items-center px-6 gap-4 flex-shrink-0">
        <span className="font-[var(--font-display)] text-[15px] font-bold text-white">
          padx<span className="text-[var(--color-green)]">.</span>
        </span>
        <span className="text-xs text-[var(--color-text-3)] border-l border-[var(--color-border-2)] pl-4">
          {nombreClub}
        </span>
        <AdminAvatar className="ml-auto" />
      </div>

      <div className="flex flex-1">
        {/* Sidebar */}
        <div className="w-[200px] bg-[var(--color-surface)] border-r border-[var(--color-border)]
                        flex-shrink-0 pt-4">
          <AdminNav />
        </div>

        {/* Content */}
        <div className="flex-1 p-7 overflow-auto">
          {children}
        </div>
      </div>
    </div>
  )
}
```

### Navegación del sidebar

```tsx
// app/components/admin/AdminNav.tsx
const navItems = [
  { icon: '◉', label: 'Hoy', href: '/admin/hoy' },
  { icon: '▦', label: 'Agenda', href: '/admin/agenda' },
  { icon: '≡', label: 'Reservas', href: '/admin/reservas' },
  { icon: '⚙', label: 'Configuración', href: '/admin/configuracion' },
]

// Item activo: bg-[var(--color-green-glow)] text-[var(--color-green)]
// Item normal: text-[var(--color-text-2)] hover:bg-[var(--color-text-4)]
```

---

## Layout de la página pública

La página pública es mobile-first. El jugador la usa desde el celular.

```
┌─────────────────────────┐
│ Header del club          │
│ [Logo] Nombre            │
│        Dirección         │
├─────────────────────────┤
│ Tabs de canchas          │
│ [C1] [C2] [Techada]      │
├─────────────────────────┤
│ Navegación de semana     │
│ ‹ 19–25 mayo 2026 › Hoy  │
├─────────────────────────┤
│ Grilla de slots          │
│        L  M  X  J  V  S  D │
│ 08:00  ▓  ▓  ░  ░  ▓  ░  ░ │
│ 09:30  ▒  ░  ▓  ░  ░  ▓  ░ │
│ ...                      │
├─────────────────────────┤
│ Leyenda                  │
│ ■ Disponible ■ Ocupado   │
└─────────────────────────┘
```

---

## El logo

El logo de padx. tiene dos partes:
1. **El símbolo**: un rectángulo blanco (el panel) + un triángulo verde (el movimiento)
2. **El wordmark**: "padx." en Syne 800

```tsx
// Símbolo SVG
<svg width="18" height="22" viewBox="0 0 80 96" fill="none">
  <rect x="20" y="0" width="60" height="48" fill="white"/>
  <polygon points="20,48 80,48 20,96" fill="#4ade80"/>
</svg>

// Wordmark completo
<div className="flex items-center gap-2.5">
  <svg width="18" height="22" viewBox="0 0 80 96" fill="none">
    <rect x="20" y="0" width="60" height="48" fill="white"/>
    <polygon points="20,48 80,48 20,96" fill="#4ade80"/>
  </svg>
  <span className="font-[var(--font-display)] text-[18px] font-[800] text-white tracking-[-0.5px]">
    padx<span className="text-[var(--color-green)]">.</span>
  </span>
</div>
```

### Variante sobre fondo claro
```tsx
// En emails o páginas claras, el rectángulo es negro y el triángulo verde oscuro
<svg width="18" height="22" viewBox="0 0 80 96" fill="none">
  <rect x="20" y="0" width="60" height="48" fill="#0a0a0a"/>
  <polygon points="20,48 80,48 20,96" fill="#16a34a"/>
</svg>
```

---

## Reglas de responsive

### Breakpoints

| Breakpoint | Tailwind | Descripción |
|---|---|---|
| < 640px | (default) | Mobile — la página pública |
| 640px+ | `sm:` | Tablet |
| 900px+ | `md:` | Desktop pequeño |
| 1280px+ | `lg:` | Desktop |

### Reglas específicas

**Página pública (jugador):** siempre mobile-first. La grilla de slots en mobile se puede hacer scroll horizontal.

**Panel admin:** solo desktop. En mobile mostrar un mensaje "El panel de administración está optimizado para desktop."

**Modales:** en mobile ocupan toda la pantalla. En desktop son modales centrados de max 480px.

---

## Microinteracciones y animaciones

```css
/* Transición estándar para hover */
transition-colors duration-150

/* Transición para modales */
animate-in fade-in-0 zoom-in-95 duration-200

/* Skeleton pulse */
animate-pulse

/* Spinner en botones */
animate-spin
```

---

## Estados vacíos (empty states)

Cuando no hay datos para mostrar, nunca dejar la pantalla en blanco. Siempre mostrar un empty state:

```tsx
// Estructura base
<div className="flex flex-col items-center justify-center py-12 text-center">
  <div className="text-4xl mb-3">📅</div>
  <h3 className="font-[var(--font-display)] text-[15px] font-semibold 
                 text-[var(--color-text-2)] mb-1.5">
    No hay turnos para hoy.
  </h3>
  <p className="text-xs text-[var(--color-text-3)] max-w-[240px] leading-relaxed">
    La agenda está libre.
  </p>
  {/* Acción opcional */}
  <Button variant="secondary" size="sm" className="mt-4">
    Ver la agenda →
  </Button>
</div>
```

---

## Páginas de error

```tsx
// 404
<div className="min-h-screen flex flex-col items-center justify-center text-center p-6">
  <div className="font-[var(--font-display)] text-[80px] font-[800]
                  text-[var(--color-text-4)] leading-none mb-4">
    404
  </div>
  <h1 className="font-[var(--font-display)] text-lg font-semibold text-white mb-2">
    Esta página no existe.
  </h1>
  <p className="text-xs text-[var(--color-text-3)] max-w-[280px] leading-relaxed">
    ¿Buscabas la agenda de un club? Pedile el link a tu cancha.
  </p>
</div>
```

---

## Checklist de diseño — antes de dar por terminada una pantalla

- [ ] Los colores corresponden estrictamente a la paleta definida
- [ ] La tipografía usa Syne para títulos y Space Mono para el resto
- [ ] El verde #4ade80 solo se usa para acciones, estados positivos y elementos activos
- [ ] Los estados de carga tienen skeleton (no spinner)
- [ ] Los errores muestran un mensaje claro en rojo
- [ ] Los estados vacíos tienen un empty state
- [ ] La pantalla se ve bien en 375px (mobile) y 1280px (desktop)
- [ ] Los bordes son sutiles (var(--color-border) o var(--color-border-2))
- [ ] Los modales tienen fondo oscuro semitransparente
- [ ] Los botones tienen estado hover y active
