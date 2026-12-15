---
name: UkeZaraa
description: Kaique Pires's GitHub profile as a well-made developer tool, one command-launcher window per idea.
colors:
  ink: "#0b0518"
  panel: "#120a24"
  panel-raised: "#180e30"
  hairline: "#2a1d4a"
  hairline-strong: "#3b2a66"
  text: "#f1ecff"
  text-soft: "#b4a8d6"
  text-muted: "#9284bd"
  signal-cyan: "#00f0ff"
  signal-magenta: "#ff2bd6"
  signal-violet: "#8b5cf6"
  violet-text: "#a78bfa"
  signal-green: "#39ff88"
  signal-red: "#ff4d6d"
typography:
  display:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(56px, 11vw, 96px)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(40px, 7vw, 64px)"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(28px, 4vw, 36px)"
    fontWeight: 650
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  subtitle:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 650
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "12.5px"
    fontWeight: 500
    lineHeight: 1
    letterSpacing: "0.12em"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  keycap: "7px"
  cell: "9px"
  row: "11px"
  tile: "12px"
  card: "14px"
  window: "16px"
  feature: "20px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "28px"
  section: "88px"
components:
  window:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.window}"
  keycap:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.text-soft}"
    rounded: "{rounded.keycap}"
    height: "28px"
    padding: "0 8px"
  chip:
    textColor: "{colors.text-soft}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "28px"
    padding: "0 12px"
  status-pill:
    textColor: "{colors.signal-green}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "30px"
    padding: "0 13px"
  icon-tile:
    rounded: "{rounded.tile}"
    size: "44px"
  list-row-selected:
    textColor: "{colors.text}"
    rounded: "{rounded.row}"
    padding: "9px 12px"
  button-contact:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.text}"
    rounded: "{rounded.card}"
    padding: "12px 20px"
  button-primary:
    backgroundColor: "{colors.signal-green}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "12px 20px"
---

# Design System: UkeZaraa

## Overview
**Creative North Star: "The Command Launcher"**

The profile reads as a well-made developer tool, not a neon poster. Every idea gets its own launcher window: a terminal block says who Kaique is, a command list carries the services, a working app window shows the UkeZaraa Hub, and a short row of contact buttons closes each section one click from WhatsApp or the code. The craft bar is Raycast and Warp: raised panels on deep ink, 1px hairlines, traffic-light chrome, keycaps with a physical bottom edge, list rows with leading icon tiles and right-aligned shortcut hints.

Neon is kept, but only as signal. The binding palette (magenta, cyan, violet, green on ink) appears as focus and selection, a primary accent, a live status, and category color on tiles and chips. It never glows, never fills a background, and never decorates for its own sake. This world replaces the earlier undocumented neon-cyberpunk banner-and-badges look and explicitly refuses it.

The system ships on two surfaces from one token set: the GitHub README (Markdown plus generated SVGs from `tools/gerar.py`, fonts subset and embedded) and a standalone HTML preview (`preview/modelo.html`, built to `preview/index.html`). All copy is Brazilian Portuguese, direct and informal.

**Key Characteristics:**
- Deep ink ground with raised window panels and 1px violet-tinted hairlines.
- One launcher window per idea; the window is the unit of composition.
- Neon reserved for signal: cyan selection, magenta primary, green status, violet secondary.
- Geist for all UI and display; JetBrains Mono only for terminal and code.
- Keycaps, chips and icon tiles as the recurring small-part vocabulary.
- Soft, deep ambient shadows; no glow.

## Colors
A near-black violet ink with two raised panel tones, a three-step violet-grey text ramp, and four saturated signals used sparingly.

### Primary
- **Signal Magenta** (#ff2bd6): The primary accent. The second line of the closing headline ("Bora tirar do papel."), the Hub's icon tile, the Instagram/e-mail/site contact borders, and the closing aura (16% radial).

### Secondary
- **Signal Cyan** (#00f0ff): Focus and selection. The selected launcher row (8% fill, 38% border), text caret, `:focus-visible` outline, `::selection` (28%), today's calendar cell, the terminal output marker `›`, and the MCP chip.
- **Signal Violet** (#8b5cf6): Secondary accent. The banner aura (22% radial) and the e-mail contact button and Sistemas tile.
- **Violet Text** (#a78bfa): The legible violet for text on panels (at least 4.5:1); used for the terminal prompt. Signal Violet is never set as small text.

### Tertiary
- **Signal Green** (#39ff88): Live status. The ONLINE pill, the active terminal block (`echo $STATUS`), Hub feature checkmarks, the publishing-status dot, and the one filled primary button (Chamar no WhatsApp).
- **Signal Red** (#ff4d6d): Data color only, for YouTube in the Hub calendar legend and post dots and the YouTube capability card.

### Neutral
- **Ink** (#0b0518): Page ground and section-title band background; text on filled buttons.
- **Panel** (#120a24): Every window, stack tile, contact button and the closing card.
- **Panel Raised** (#180e30): Keycap faces and the calendar inset inside the Hub window.
- **Hairline** (#2a1d4a): 1px window borders, row dividers, keycap bottom edge.
- **Hairline Strong** (#3b2a66): Keycap borders, traffic-light dots, the rule after section titles, scrollbar thumb.
- **Text** (#f1ecff): Headings, commands, list labels, primary content.
- **Text Soft** (#b4a8d6): Descriptions, body paragraphs, keycap labels, chip default color.
- **Text Muted** (#9284bd): Window titles, footers, sign-off lines, weekday labels, keyboard-hint words.

### Named Rules
**The Signal-Only Rule.** Neon colors mark state or category, never surface. Tinted fills stay at 6 to 12% and tinted borders at 30 to 40%; the single solid neon fill on the page is the primary WhatsApp button.

**The Tint Recipe Rule.** Any colored small part (tile, chip, capability card, status pill, selected row) is built the same way: the signal color at low alpha for the fill, the same color at roughly 35% for the 1px border, and the full color for icon or text.

## Typography
**Display / UI Font:** Geist (variable, 100 to 900), fallback `ui-sans-serif, system-ui, sans-serif`. A precise tool-grade grotesk that carries both the wordmark and the smallest label.
**Mono Font:** JetBrains Mono, fallback `ui-monospace, monospace`. Used only inside the terminal window and the launcher search field.

### Hierarchy
- **Display** (700, clamp 56 to 96px, line-height 1, -0.035em): The UkeZaraa wordmark above the launcher, once per page.
- **Headline** (700, clamp 40 to 64px, line-height 1.08, -0.03em): The closing "Tem uma ideia? / Bora tirar do papel." card; the Hub name uses the same weight and tracking at up to 42px.
- **Title** (650, clamp 28 to 36px, -0.02em): Section titles, followed by a hairline rule to the right edge.
- **Subtitle** (650, 22px, -0.01em): Service names in the command list and other in-window headings.
- **Body** (400, 17px, line-height 1.6, max 52 to 68ch): Paragraphs and descriptions, usually in Text Soft with bold runs in Text.
- **Label** (500 to 600, 12.5 to 15px, uppercase, 0.06 to 0.18em tracking): Chips, the status pill, the role line under the wordmark, window footers and sign-off lines. Separators are written as ` // `.
- **Mono** (400 to 600, 16px, line-height 1.5): Terminal prompts, commands and output.

### Named Rules
**The Mono-Is-Code Rule.** JetBrains Mono appears only where a machine would print it: terminal lines and the search field. Headings, labels and buttons are always Geist.

## Layout
A single centered column, `max-width: 1040px` with 24px side padding (16px under 760px). The first viewport is a centered stack: wordmark, role line, the launcher window at `max-width: 720px`, then a 2-column contact grid of the same width. Sections are separated by 88px of top padding and open with a title row. Inside windows the rhythm is 12px between siblings, 24 to 28px of panel padding, 8 to 12px between chips and keycaps. The Hub window splits into a 1.15fr / 1fr grid (copy left, calendar right) and collapses to one column under 760px; the stack is an auto-fill grid of 128px-minimum tiles plus a 280px-minimum capability grid. Under 760px, shortcut keycaps and keyboard hints are hidden because there is no keyboard to point at. In the README the same structure is carried by full-width 1200px-wide SVGs and 400px (or 270px) button images.

## Elevation & Depth
Depth comes from raised panels on ink plus one soft ambient shadow; there is no glow and no hard offset shadow.

**Shadow Vocabulary**
- `window` (`0 12px 28px rgb(0 0 0 / .5), 0 2px 4px rgb(0 0 0 / .35)`, plus `inset 0 0 0 1px rgb(255 255 255 / .03)`): Every launcher, terminal, services and Hub window. The SVGs reproduce it with two `feDropShadow` layers and a 4% white inner stroke.
- `button` (`0 6px 12px rgb(0 0 0 / .4)`): Contact and CTA buttons.
- `keycap` (`inset 0 -3px 0 #2a1d4a`): The physical bottom edge of a key; part of the keycap, not a decorative side stripe.

Two radial auras add atmosphere behind exactly two moments: violet at 22% under the first-viewport launcher, magenta at 16% rising from the bottom of the closing card.

### Named Rules
**The Lift-Not-Glow Rule.** Separation from the ground is shown by panel tone and a dark ambient shadow. Neon never casts light.

## Shapes
Every surface is a softly rounded rectangle whose radius scales with its size: keycaps 7px, calendar cells 9px, list rows 11px, icon tiles 12px (about 26% of tile size in SVG), cards and buttons 14px, windows 16px, the closing card 20px, chips and the status pill fully round. Borders are always 1px. Windows clip their contents. Traffic-light chrome is three 11px Hairline Strong dots, not red/amber/green.

## Components

### Window
The unit of composition. Panel fill, 1px Hairline border, 16px radius, window shadow. With a title bar: 48px tall, three traffic-light dots at left, the title centered in Text Muted 14px/500, a Hairline divider below. The launcher omits the title bar (a launcher has none) and uses a search field as its header instead.

### Launcher (signature)
Search header 68px tall with a search icon, a mono field (placeholder in Text, Cyan caret) and the ONLINE status pill at right. Below, a list of rows: 38px icon tile, label in Geist 600 with 0.04em tracking, and a right-aligned numeric keycap. The selected row carries a Cyan 8% fill and 38% border at 11px radius; selection transitions over 0.25s on the standard ease, and in the banner SVG it steps through the four rows on a 10s loop. A footer bar shows location at left and keyboard hints (keycaps for ↑ ↓ Enter with "navegar" and "abrir") at right.

### Terminal (signature)
A titled window ("kaique@ukezaraa: ~"). Each block is a mono prompt in Violet Text, a command in Text 600, and an output line prefixed with a Cyan `›`. Blocks are separated by Hairline rules; the status block is highlighted with Green 6% fill and 30% border, its output in Green. A blinking Cyan block cursor (1.1s, steps) ends the window.

### Keycap
Panel Raised face, 1px Hairline Strong border, 3px Hairline bottom edge, 7px radius, 28px tall, Geist 500 13px in Text Soft, centered.

### Chip
Fully round, 28px tall, 12px horizontal padding, Label type with 0.06em tracking. Default color Text Soft; a chip may take a signal color (MCP is Cyan) using the Tint Recipe.

### Icon Tile
Square, 12px radius (44px default, 38px in lists, 52 to 56px for hero items), signal color at 12% fill and 35% border, a Lucide stroke icon (2px) in the full color. Each service owns one color: IA Cyan, Sites Magenta, Sistemas Violet, Conteúdo Green.

### Status Pill
Fully round, 30px tall, Green 10% fill, 40% border, Green 600 label "ONLINE" at 0.12em with an 8px Green dot.

### Buttons
- **Contact / secondary:** Panel fill, 1px border in the button's signal color at 40%, 14px radius, min-height 64px, 12px 20px padding, button shadow. Leading brand icon in the signal color, a two-line label (small in Text Soft, strong value in Text 650) or a single strong label, and a trailing arrow-up-right in the signal color. Hover: lift 2px, border to full color, fill mixes 6% of the color into Panel (0.3s, standard ease). Focus: 2px Cyan outline, 3px offset.
- **Primary:** The same anatomy filled solid with the signal color and Ink text and icons; hover mixes 12% white into the fill. Used once per page, for "Chamar no WhatsApp".

### Section Title
Title type followed by a 1px Hairline Strong rule that runs to the right edge. In the README it is a 1200x104 SVG band with its own Ink background and 18px radius so it stays legible on GitHub's light theme.

### Calendar (Hub)
Panel Raised inset, 14px radius. Month in tracked caps, a TT/IG/YT legend with colored dots (Cyan, Magenta, Red), a 7-column grid of 9px-radius Panel cells with tabular numerals and small 3px-radius post squares; today is Cyan 10% fill with 60% border. A footer line with a Green status dot.

## Do's and Don'ts

### Do:
- **Do** put each idea in its own window: Panel (#120a24), 1px Hairline (#2a1d4a), 16px radius, the window shadow.
- **Do** build every colored small part with the Tint Recipe: 6 to 12% fill, 30 to 40% border, full-color icon or text.
- **Do** keep Cyan (#00f0ff) for focus, caret and selection, Green (#39ff88) for live status, Magenta (#ff2bd6) for the primary accent.
- **Do** set terminal and code in JetBrains Mono and everything else in Geist.
- **Do** use Violet Text (#a78bfa), not Signal Violet, whenever violet carries text.
- **Do** give README section titles their own Ink band so they read on GitHub's light theme.
- **Do** generate every README visual from `tools/gerar.py` tokens, and rebuild the preview with `tools/gerar_preview.py`, so the two surfaces never drift.
- **Do** respect `prefers-reduced-motion`: every SVG and the preview stop animation under it.
- **Do** write copy in Brazilian Portuguese, direct and informal.

### Don't:
- **Don't** make neon glow: no colored shadows, text-shadow halos or bloom filters.
- **Don't** fill a section or background with a signal color; the only solid neon fill is the primary WhatsApp button.
- **Don't** return to the banner-and-badges cyberpunk profile: no badge rows and no glowing neon banner.
- **Don't** use hard offset shadows; elevation is the soft window and button shadows only.
- **Don't** set headings or buttons in JetBrains Mono.
- **Don't** use Signal Red (#ff4d6d) outside YouTube data.
- **Don't** show keycaps or keyboard hints on touch-width layouts (under 760px).
