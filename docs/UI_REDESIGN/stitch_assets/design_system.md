---
name: "PhytoVision — Botanical AI Design System"
description: "A modern botanical technology design system pairing deep forest and sage greens with warm paper surfaces, editorial serif headings, and crisp sans-serif UI."
---

## Overview

PhytoVision is an AI-powered plant identification web application powered by a MobileNetV2 deep-learning model trained on 17 plant species. The design system embodies a **Modern Botanical Technology** aesthetic: calm, scientifically credible, and approachable, bridging field-guide editorial clarity with clean Streamlit-compatible web architecture.

The visual language relies on generous warm-white breathing room, soft natural sage-tinted containers, rounded cards with subtle ambient shadows, and high-contrast forest green accents. Every interface element prioritizes clarity, honest AI confidence communication, and effortless navigation across desktop and mobile viewports.

## Colors

The palette anchors on a deep **Forest Green** primary (`#083823` in light mode) for primary actions and brand authority, balanced by **Sage Green** (`#516257`) secondary tones and **Warm Alabaster White** (`#F9FAF6`) backgrounds. Supporting surface tiers (`surface-container-low`, `surface-container`) create gentle visual grouping without heavy borders.

- **Primary:** Deep Forest Green for primary CTAs, active navigation states, and key botanical highlights.
- **Secondary & Containers:** Soft Sage Green and pale celadon tints (`#D1E5D5`) for badges, info callouts, and subtle section backgrounds.
- **Warning & Caution:** Warm amber tones used strictly for AI uncertainty notices and disclaimer banners.
- **Surfaces:** Warm natural off-white (`#F9FAF6`) paired with crisp white (`#FFFFFF`) elevated cards.

```yaml
colors:
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  success: "#1B5E3A"
  on-success: "#FFFFFF"
  success-container: "#D1E5D5"
  on-success-container: "#083823"
  light:
    primary: "#083823"
    on-primary: "#FFFFFF"
    primary-container: "#234F38"
    on-primary-container: "#CBEAD6"
    secondary: "#516257"
    on-secondary: "#FFFFFF"
    secondary-container: "#D1E5D5"
    on-secondary-container: "#24342A"
    tertiary: "#4F2227"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#6A383C"
    on-tertiary-container: "#FFDADB"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F9FAF6"
    on-background: "#1A1C1A"
    surface: "#F9FAF6"
    surface-dim: "#D9DAD7"
    surface-bright: "#F9FAF6"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F3F4F0"
    surface-container: "#EDEEEA"
    surface-container-high: "#E8E8E5"
    surface-container-highest: "#E2E3DF"
    on-surface: "#1A1C1A"
    surface-variant: "#DDE5DC"
    on-surface-variant: "#414943"
    outline: "#717972"
    outline-variant: "#C1C9C1"
    inverse-surface: "#2E312F"
    inverse-on-surface: "#F0F1ED"
    inverse-primary: "#A2D1B3"
  dark:
    primary: "#A2D1B3"
    on-primary: "#083823"
    primary-container: "#234F38"
    on-primary-container: "#CBEAD6"
    secondary: "#B8CBBD"
    on-secondary: "#24342A"
    secondary-container: "#3C4D42"
    on-secondary-container: "#D4E7D8"
    tertiary: "#FBB4B8"
    on-tertiary: "#4F2227"
    tertiary-container: "#6A383C"
    on-tertiary-container: "#FFDADB"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#111412"
    on-background: "#E2E3DF"
    surface: "#111412"
    surface-dim: "#111412"
    surface-bright: "#373A37"
    surface-container-lowest: "#0C0F0D"
    surface-container-low: "#1A1C1A"
    surface-container: "#1E201E"
    surface-container-high: "#282B28"
    surface-container-highest: "#333533"
    on-surface: "#E2E3DF"
    surface-variant: "#414943"
    on-surface-variant: "#C1C9C1"
    outline: "#8B938C"
    outline-variant: "#414943"
    inverse-surface: "#E2E3DF"
    inverse-on-surface: "#2E312F"
    inverse-primary: "#3B674F"
```

## Typography

PhytoVision pairs **Crimson Pro** for editorial botanical headlines with **Lato** for clean, legible interface copy and **Spline Sans Mono** for taxonomic codes, model scores, and technical specifications. Display and headline levels above `32px` include `-mobile` counterparts for responsive viewports.

```yaml
typography:
  display-lg:
    fontFamily: "Crimson Pro"
    fontSize: 48px
    fontWeight: 700
    lineHeight: 54px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Crimson Pro"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Crimson Pro"
    fontSize: 36px
    fontWeight: 600
    lineHeight: 42px
    letterSpacing: -0.25px
  headline-lg-mobile:
    fontFamily: "Crimson Pro"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 34px
    letterSpacing: 0px
  headline-md:
    fontFamily: "Crimson Pro"
    fontSize: 26px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: 0px
  headline-sm:
    fontFamily: "Lato"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Lato"
    fontSize: 18px
    fontWeight: 700
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Lato"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 24px
    letterSpacing: 0.1px
  body-lg:
    fontFamily: "Lato"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 26px
    letterSpacing: 0px
  body-md:
    fontFamily: "Lato"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Lato"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Lato"
    fontSize: 14px
    fontWeight: 700
    lineHeight: 20px
    letterSpacing: 0.2px
  label-md:
    fontFamily: "Lato"
    fontSize: 12px
    fontWeight: 700
    lineHeight: 16px
    letterSpacing: 0.3px
  label-sm:
    fontFamily: "Lato"
    fontSize: 11px
    fontWeight: 700
    lineHeight: 14px
    letterSpacing: 0.4px
  mono-md:
    fontFamily: "Spline Sans Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
```

## Layout & Spacing

The layout uses a **Fixed-Max-Width Grid** (`max-w-7xl`, 1280px) on desktop with a persistent top navigation bar (translating cleanly to Streamlit top tabs or sidebar + responsive mobile drawer/bottom-bar). Spacing adheres to an **8px base unit** with `4px` micro-steps. Cards and sections maintain generous whitespace so botanical photography and identification results remain the focal point.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy is established primarily through **tonal surface layering** (`surface` → `surface-container-low` → `surface-container-lowest` white cards) combined with **subtle ambient shadows** (`shadow-sm` / soft diffused green-tinted shadows) and hairline `outline-variant` borders at low opacity. Cards never stack heavy drop shadows on top of thick borders.

## Shapes

Corners are softly rounded to feel organic yet structured, matching modern web and Streamlit component styling: `12px` (`md`) for buttons and inputs, `16px` (`lg`) for standard cards and image frames, `24px` (`xl`) for hero banners and dropzones, and `full` (`9999px`) for status pills and filter chips.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Motion is calm, responsive, and understated. Interactive elements (buttons, cards, upload dropzone) respond within `150ms` using `ease-out`, while view transitions and result reveals decelerate gently over `250ms`. Nothing loops purely for decoration, and `prefers-reduced-motion` is respected.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 250ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Knowledgeable, clear, and transparent—like a helpful botanical field guide paired with an honest ML lab assistant. Avoids hype ("revolutionary", "magical") and never overstates AI certainty.
- **Capitalisation:** Sentence case for headings, labels, and navigation items; italicized binomial nomenclature (e.g., *Monstera deliciosa*) for scientific names.
- **Terminology:** Consistently use "Identify Plant", "Model Score" (never "Guaranteed Accuracy"), "Botanical Information", and "17 Supported Species".
- **Button and action labels:** Action-oriented verb phrases ("Identify Plant", "Upload Photograph", "Try Another Photo", "Browse All Species").
- **AI Transparency:** Prediction results always include a clear, calm disclaimer noting that MobileNetV2 predictions are probabilistic and may be incorrect.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Alert** → `@components/alert.html` — `alert-info`
- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
