# Design

<!-- impeccable:design-schema 1 -->

## Direction

Darkroom Print Processing. The interface is a controlled photographic darkroom: matte black surfaces absorb everything except the safe-light amber that illuminates the work. The image under protection is the brightest, most precious object on screen. No gradients, no blur, no glow — depth comes from value steps in the black range.

## Palette

| Token | Value | Role |
|---|---|---|
| `darkroom` | `#0c0c0c` | Page ground, image display surface |
| `darkroom-tray` | `#141414` | Primary content panels |
| `darkroom-edge` | `#1c1c1c` | Borders, dividers |
| `darkroom-shelf` | `#242424` | Secondary surfaces, hover states |
| `amber` | `#d4841c` | Primary accent — safe-light amber |
| `amber-light` | `#e8a33c` | Active/hover accent |
| `amber-dim` | `#a06214` | Subdued accent, borders |
| `cream` | `#f5ead0` | Primary text |
| `cream-dim` | `#bfb49a` | Secondary text, labels |
| `cream-faint` | `#9a9080` | Tertiary text (min 4.5:1 on tray) |
| `fixer` | `#4aba7a` | Success state — fixer green |
| `spill` | `#c44536` | Error state — chemical-spill red |

Amber is reserved for interactive elements and status indicators. It never appears as decoration. Fixer green and spill red appear only where they carry meaning (success/error states, metric grades).

## Typography

| Role | Family | Weight | Tracking |
|---|---|---|---|
| UI text | Geist | 400–700 | Default |
| Brand mark | Geist Mono | 600 | 0.08em, uppercase |
| Data/measurements | Geist Mono | 400–700 | Default, tabular-nums |
| Labels | Geist | 500 | 0.05em, uppercase |

Body text size: 14px (0.875rem). Labels: 11–12px. Display data: 24–30px. No gradient text. No kicker/eyebrow labels above headings.

## Surfaces

Three elevation levels, distinguished by value steps (no shadows, no blur):

1. **Ground** (`darkroom`) — page background, image display
2. **Tray** (`darkroom-tray` + `darkroom-edge` border) — primary content panels
3. **Shelf** (`darkroom-edge` + `darkroom-shelf` border) — secondary panels, nested surfaces

## Controls

- **Primary button** (`btn-amber`): solid amber fill, dark text, 700 weight. Hover lightens. Active scales 0.98. Disabled at 0.35 opacity.
- **Secondary button** (`btn-secondary`): edge-colored fill, dim text, shelf border. Hover elevates one step.
- **Range slider** (`darkroom-slider`): 4px track in shelf color. 18px amber thumb with 3px darkroom border.
- **Toggle buttons**: grid layout, selected state uses `amber/15` background with amber text and amber border. Unselected: edge fill, faint text.
- **Preset buttons**: same toggle pattern at smaller scale.

All controls are standard web components. No custom or themed scrollbars beyond the three-line system (track/thumb/hover). Focus ring: 2px amber, 2px offset.

## Motion

One authored moment: the **develop** animation. When an image first appears (upload preview or protection result), it fades in with a low-contrast-to-full-contrast transition (`contrast(0.3) brightness(0.4)` → `contrast(1) brightness(1)` over 800ms), mimicking a photographic print emerging in a developer tray.

All other transitions: 150ms ease on background/color/border changes. No floating, no shimmer, no pulsing glow. The amber pulse on the status indicator is the only repeating animation.

## Responsive

- Desktop (≥1024px): 12-column grid. Image area: 7 cols. Controls: 5 cols. Results: 8+4 split.
- Mobile (<1024px): single column stack. Image area full width above controls.
- Max content width: 72rem (max-w-6xl).
- Horizontal padding: 20px (px-5).

## States

- **Hover**: buttons elevate one value step. Image border picks up amber at 25% opacity.
- **Disabled**: 0.35 opacity, not-allowed cursor.
- **Loading**: spinner replaces button icon. "Processing…" label.
- **Error**: spill-red background at 12% opacity, spill border at 30%, cream text with spill icon.
- **Empty**: dropzone with dashed border, centered upload icon, format badges.
- **Focus**: 2px amber ring, 2px offset.
- **Selection**: amber at 30% opacity background, cream text.
