---
name: Malaysia Live Flood Map
description: "Dark single-file flood monitoring instruments for Malaysia — JPS gauges, nearest rain, rising-risk flags."
colors:
  monsoon-sky: "#38bdf8"
  ink: "#06121c"
  background: "#070b10"
  card: "#0e151d"
  panel: "#14202b"
  line: "#1c2a38"
  line-strong: "#2a3d4f"
  text: "#e6eef6"
  text-dim: "#8598aa"
  text-dim-2: "#6d8093"
  status-normal: "#22c55e"
  status-alert: "#fbbf24"
  status-warning: "#fb923c"
  status-danger: "#f87171"
  rising-violet: "#a78bfa"
typography:
  display:
    fontFamily: "'Cascadia Mono', ui-monospace, 'SF Mono', Consolas, monospace"
    fontSize: "1.3rem"
    fontWeight: 800
    lineHeight: 1
  title:
    fontFamily: "'Segoe UI', system-ui, sans-serif"
    fontSize: "0.9rem"
    fontWeight: 700
    lineHeight: 1.2
  headline:
    fontFamily: "'Segoe UI', system-ui, sans-serif"
    fontSize: "0.85rem"
    fontWeight: 800
    lineHeight: 1.3
  body:
    fontFamily: "'Segoe UI', system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "'Cascadia Mono', ui-monospace, 'SF Mono', Consolas, monospace"
    fontSize: "0.62rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0.3px"
rounded:
  sm: "6px"
  md: "8px"
  lg: "12px"
  sheet: "18px"
  pill: "99px"
spacing:
  xs: "4px"
  sm: "6px"
  md: "8px"
  lg: "10px"
  xl: "12px"
  gutter: "14px"
components:
  button:
    backgroundColor: "{colors.card}"
    textColor: "{colors.text-dim}"
    rounded: "{rounded.pill}"
    padding: "5px 11px"
    typography: "{typography.label}"
  button-hover:
    backgroundColor: "{colors.card}"
    textColor: "{colors.text}"
    rounded: "{rounded.pill}"
    padding: "5px 11px"
    typography: "{typography.label}"
  button-primary:
    backgroundColor: "{colors.monsoon-sky}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "5px 11px"
    typography: "{typography.label}"
  chip:
    backgroundColor: "{colors.card}"
    textColor: "{colors.text-dim}"
    rounded: "{rounded.pill}"
    padding: "4px 9px"
    typography: "{typography.label}"
  card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.text}"
    rounded: "{rounded.lg}"
    padding: "12px"
  gauge-card:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "8px"
  input-search:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "9px 12px"
---

# Design System: Malaysia Live Flood Map

## Overview

**Creative North Star: "The Night-Duty Watchroom"**

This is a dark instruments panel for watching Malaysian rivers through the night: quiet deep-water surfaces, hairline borders, and colour that appears only when the data earns it. The map is the room's main window — OpenTopoMap terrain by default — and the sidebar is the duty officer's ranked list of what deserves attention right now.

The voice is calm instruments with honest urgency. A resident opening this page at 2 a.m. during heavy rain should feel steadiness, not alarm theatre: readings, thresholds, distances to the measuring station, and update times are shown plainly so the visitor can judge for themselves. Status colour is the emergency channel — green, amber, orange, red, and the violet rising-risk flag — and it is spent only on status, never on decoration.

Two confirmed visual rejections guard this world: no bright cheerful weather-widget styling, and no alarm-red overload. If everything on screen shouts, nothing does; danger red belongs to Danger gauges, map markers, and counts — not to chrome, headings, or buttons.

**Key Characteristics:**

- Near-black blue-green surfaces (`#070b10` background, `#0e151d` card, `#14202b` panel) separated by hairline borders, not shadows.
- Monospace is the data voice: every reading, clock, chip, and micro-label is set in mono; prose sans is reserved for names and explanations.
- Status colour is semantic and exact: Normal green, Alert amber, Warning orange, Danger red, rising-risk violet, Monsoon Sky for live/interactive signal.
- Compact density on desktop (380px sidebar, 6–12px rhythms); generous 44px touch targets and a bottom-sheet settings pattern at narrow widths.
- Terrain map first: the interface frames the map, it does not compete with it.

## Colors

A deep-water night palette: near-black blue-greens for surfaces, cold pale text, one sky signal colour, and a five-colour flood-signal set that carries all urgency.

### Primary

- **Monsoon Sky** (`#38bdf8`): the live/interactive signal — primary button fill, links, focus outline, MYT clock, "near me" heading, wind arrows, spinner, countdown, and the map-coloured accents. Text on Monsoon Sky is Ink (`#06121c`).

### Secondary

- **Flood Signal set** (status only, never decoration): **Status Normal** (`#22c55e`), **Status Alert** (`#fbbf24`), **Status Warning** (`#fb923c`), **Status Danger** (`#f87171`), and **Rising Violet** (`#a78bfa`) for heavy rain while the level is still normal. The same five hues drive legend dots, stat numerals, gauge-card left stripes, sidebar section heads, and danger counts.

### Neutral

- **Deep Water background** (`#070b10`): page ground and sidebar ground; the topbar is the same hue at 92% opacity with a 10px backdrop blur on wide screens.
- **Night Card** (`#0e151d`) and **Panel** (`#14202b`): two-step tonal lift for cards and inset panels (gauge rows, stats, search field, warning and wind tiles).
- **Hairline** (`#1c2a38`) and **Hairline Strong** (`#2a3d4f`): 1px borders; Strong is for controls, toasts, and the mobile sheet edge.
- **Gauge Text** (`#e6eef6`) with **Dim** (`#8598aa`) and **Dim2** (`#6d8093`) for meta text, labels, and unstated-status stripes.

### Named Rules

**The Colour-Is-Status Rule.** Colour on this surface means data status and nothing else: the five flood-signal hues appear only where they encode Normal/Alert/Warning/Danger/rising-risk, and Monsoon Sky only where something is live, clickable, or focused. Audit test: if a coloured element carries no status or signal meaning, it is wrong.

**The One Sky Rule.** Monsoon Sky (`#38bdf8`) is the single accent for action and liveness — primary buttons, focus rings (`:focus-visible`), the clock, and links. No second accent hue is introduced for chrome; the brand mark's sky-to-violet gradient is the one deliberate exception.

## Typography

**Display / Body / Label-Mono Fonts:** 'Segoe UI', system-ui, sans-serif for names and prose; 'Cascadia Mono', ui-monospace, 'SF Mono', Consolas, monospace for everything measured. Mono-set data at small sizes with slight tracking is the product's instrument voice — readings should look read off a gauge, not set in an article.

### Hierarchy

- **Display** (mono, 800, 1.3rem, line-height 1): stat numerals only (Normal/Alert/Warning/Danger counts), coloured by status. There are no hero headlines.
- **Title** (sans, 700, 0.9rem, tight): the brand name in the topbar; the subtitle under it is mono 600 at 0.6rem in Dim with 0.4px tracking.
- **Headline** (sans, 800, 0.85rem; 0.9rem at ≤900px): sidebar card headings, always with a small icon glyph before the text.
- **Body** (sans, 400, 14px base): gauge names (700, 0.8rem), meta lines (0.68rem Dim), warning and note text (0.66–0.78rem), and popup prose.
- **Label** (mono, 600, 0.62rem, 0.3px tracking): chips, buttons, selects, legend, status lines; uppercase 0.58rem variants for stat captions and section heads (0.66rem, 700, 0.4px tracking, sky or violet).

At ≤900px, body sizes step up roughly one notch and inputs/selects/buttons become 16px/0.8rem with 44px minimum height so phones do not zoom on focus.

## Layout

Desktop is a full-height instrument frame: sticky topbar, legend/settings bar beneath it, then a two-column grid — flexible Leaflet map (`1fr`) beside a fixed 380px sidebar (`0` gap, 1px left border). The sidebar scrolls independently (`overflow-y:auto`, `overscroll-behavior:contain`) with 10px padding and 10px gaps between 12px-padded cards; inner lists cap their height (gauge list 260px, near list 340px, warnings 220px) and scroll within the card.

Spacing rhythm is tight and even: 4–8px inside components, 6px grid gaps for stat/wind tiles, 10px sidebar padding/gaps, 14px topbar gutter, safe-area insets on top and bottom edges. The map fills the remaining height exactly (`100dvh` frame, no page scroll) except short landscape phones.

Breakpoints are observed, not assumed: **≤900px** stacks map over sidebar (rows `minmax(180px, 42dvh)` then `1fr`), hides non-status topbar chips and the clock, enlarges touch targets to 44px (including Leaflet zoom/close controls at 44px), and converts settings into a modal bottom sheet (82dvh max, 18px top radius, dimmed backdrop, focus contained); **≤640px** drops the brand subtitle and stacks wind tiles to one column; **≤480px** hides the data-date badge; **≤420px** hides the brand text. **≤900px and ≤520px tall, landscape** un-pins the frame so the page scrolls naturally.

## Elevation & Depth

Flat tonal layering with hairline borders. Depth comes from the background → card → panel tonal steps and 1px borders (`#1c2a38`, strong `#2a3d4f` on controls), plus translucent tints for status badges (status hue at 8–10% fill with a 35–40% alpha border). Shadows are reserved for things that float.

**Shadow Vocabulary:**

- Brand glow: `0 0 14px rgba(56,189,248,.35)` — the sky-to-violet brand mark only.
- Sheet lift (≤900px settings sheet): `0 -12px 36px rgba(0,0,0,.55)`.
- Pulse dot: animated `box-shadow` ring expanding `0 0 0 0` → `0 0 0 6px rgba(34,197,94,0)` over 2s on the live status dot; static (no shadow) when stale/historical.
- Defined but unused: the `:root` token `--shadow: 0 10px 30px rgba(0,0,0,.35)` exists in `flood.html` but no rule currently consumes it — recorded here so future work does not mistake it for applied depth.

### Named Rules

**The Floating-Only Shadow Rule.** Cards, gauge rows, stats, and panels never cast shadows; only floating elements (mobile settings sheet), the brand mark glow, and the live pulse dot do. Audit test: a shadow under an in-flow card is a defect.

## Shapes

Soft instrument shapes: pills for controls, gentle 8px corners for data panels, 12px for cards. Buttons, selects, chips, the status pill, badges, and the toast are full pills (99px radius); the search input, gauge rows, stat/wind/warning/note tiles, and chart wells are 8px; sidebar cards are 12px; the mobile sheet is 18px on its top corners only; the brand mark is a 9px rounded square; day tiles in the ARUS strip are 6px.

Borders do the structural work: 1px hairlines everywhere, with status communicated by a 3px left stripe on gauge cards (Dim2 when unstated, status colour or rising gradient otherwise) rather than by filling the card. Legend dots are 10px circles with a faint white-alpha edge.

## Components

### Buttons — pill controls, sky for the one primary action

Pill-shaped (99px), mono label type (600, 0.66rem, 0.3px tracking), Night Card fill with Hairline Strong border and Dim text; 30px minimum height and `5px 11px` padding on desktop, 44px and `9px 14px` at ≤900px. The primary variant (Refresh, sheet Done) fills Monsoon Sky with Ink text at 700 weight. Hover (hover-capable devices only) lifts text to Gauge Text and border to Monsoon Sky; active gauge rows brighten; disabled buttons drop to 60% opacity with a wait cursor. Every button takes the global `:focus-visible` 2px Monsoon Sky outline (offset 2px, 8px radius).

### Chips & Status Pill — the freshness headline

Small mono pills (4px 9px, 0.62rem) in the topbar carry counts and clock: neutral chips are Night Card with Dim text and bright values; the clock is sky text on a 8%-alpha sky tint. The status pill is the one coloured chip that matters: Live is Normal green text/border/dot on a 10% green tint, Stale/Historical is Status Alert amber on 8% with the pulse dot stilled. Badges (data date, ARUS freshness) reuse the same pill anatomy at 0.56–0.62rem.

### Topbar & Legend Navigation — map frame header

Sticky topbar (92% Deep Water, 10px blur on wide screens, dropped blur at ≤900px) holds the gradient brand mark (32px, sky→violet, Ink bold mono "F"), brand title/subtitle, stat chips, clock, and Refresh/Copy-link/Settings buttons. Below it, the legend bar (60% Deep Water) carries the four status dots, the rising-violet "Heavy rain, level normal" item, the one-line screening disclaimer in amber mono, and the settings panel pinned right on desktop (auto-refresh select, countdown, basemap select, layer checkboxes) — a bottom sheet on phones. At ≤900px only the status pill and icon buttons survive in the topbar; labels hide, buttons become 44px squares.

### Cards — quiet tonal containers for ranked data

Night Card fill (`linear-gradient(160deg, card, card)` in source), 1px Hairline border, 12px radius, 12px padding; headings are sans 800 0.85rem with an icon glyph. Inside, tiles invert to Panel: stat tiles centre a large mono numeral (status-coloured) over a 0.58rem uppercase caption; warning tiles lead with an amber 700 title; wind tiles pair a large sky arrow (rotating via transform transition) with Dim rows whose values are Gauge Text. None of these cards shadow; separation is tonal plus border.

### Gauge Card (signature) — status stripe, mono level, ranked rows

The signature component: a full-width Panel row (8px radius, 8px padding, 0.75rem/1.35) whose 3px left stripe is the status — Normal green, Alert amber, Warning orange, Danger red, or Rising Violet over a violet-tinted gradient fill for heavy-rain/normal-level gauges. The station name is sans 700 0.8rem; the status word floats right in mono 800 (`.lvl`), coloured inline by status — Rising Violet for rising-risk rows, the flood-signal colour otherwise; meta lines (river, district, rain totals, nearest station + distance) sit below in Dim 0.68rem. Clickable rows (search/near/rising lists) are real buttons: pointer cursor, hover brightens border and filters brightness(1.12) on hover-capable devices, active presses to 1.18, and focus takes the sky outline. Lists sort non-normal and rising-risk gauges first — the card order is part of the component's job.

### Inputs — inset panel fields with mono values

Search and proxy fields are Panel-filled, 1px Hairline, 8px radius (proxy URL is a 99px pill, 230px wide), mono text (0.66–0.8rem) on Gauge Text; selects share the pill anatomy. At ≤900px every field becomes 16px/44px minimum height so mobile keyboards do not zoom. Checkboxes are native 17px with labelled rows; layer toggles live in the settings panel/sheet, never as floating map-card controls.

### Toast & Feedback — one pill, bottom centre

A single fixed pill at bottom centre (safe-area offset, Hairline Strong border, Night Card fill, mono 600 0.7rem) fades via opacity transition (0.3s) for copy-link/refresh feedback; a 12px sky-ringed spinner (1s linear spin) covers in-flight loads inline in the status line. Popups are Leaflet's, restrained by the same tokens: 44px close button and scrollable content at ≤900px.

## Do's and Don'ts

### Do

- **Do** keep the flood-signal mapping exact — Normal `#22c55e`, Alert `#fbbf24`, Warning `#fb923c`, Danger `#f87171`, rising-risk `#a78bfa` — across legend dots, stat numerals, gauge stripes, and map markers.
- **Do** reserve Monsoon Sky `#38bdf8` for live/interactive signal (primary action, focus, links, clock) and set text on it in Ink `#06121c`.
- **Do** set every measured value — levels, rain totals, distances, times, counts — in the mono stack, and keep prose to names and explanations in sans.
- **Do** build depth from the `#070b10` → `#0e151d` → `#14202b` tonal steps with 1px hairline borders; shadow only the floating sheet, brand glow, and live pulse.
- **Do** keep pills at 99px for controls/chips, 8px for data tiles, 12px for cards, and the 18px top-radius sheet at ≤900px.
- **Do** preserve the 44px touch regime at ≤900px (buttons, fields, Leaflet zoom and popup close) and the single-column map-over-sidebar stack.
- **Do** show freshness honestly wherever status colour appears: Live/Stale/Historical/Cached pill, MYT-labelled times, and the screening disclaimer line in the legend bar.

### Don't

- **Don't** introduce bright cheerful weather-widget styling — light surfaces, smiling sun iconography, or playful rounding against this night-instrument frame.
- **Don't** spend Danger red (`#f87171`) outside Danger status; alarm-red chrome for headings, borders, or backgrounds breaks the Colour-Is-Status rule.
- **Don't** add a second accent hue for buttons, links, or focus anywhere; Monsoon Sky is the only interactive signal (brand gradient aside).
- **Don't** cast shadows under in-flow cards, gauge rows, or stat tiles.
- **Don't** set readings in large prose sans or invent display headlines; the largest type on this surface is a 1.3rem mono stat numeral.
- **Don't** present model/forecast rain in the same colours or type treatment as observed station rain without its label — the current product keeps them distinct, and collating them silently would mislead.
- **Don't** hide the settings panel's layer toggles or the status pill behind phone chrome; at ≤900px they move (sheet, compact topbar), they do not disappear.
