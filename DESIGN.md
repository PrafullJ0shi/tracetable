# DESIGN

tracetable is a practice tool. The design serves one task: reading a short program and writing down what it does, line by line. Everything else is removed.

## Principles
1. The code and the table are the interface. Nothing decorative competes with them.
2. Paper, not screen: a warm off-white page, ink-coloured text, ruled lines like a worksheet.
3. One accent colour, used only for the thing that needs attention (current line, focus ring, wrong cell, primary button).
4. Meaning is never carried by colour alone. Wrong cells also get a text marker and an aria-label.
5. No gradients, glows, shadows, emoji, illustrations, or card grids. Structure comes from rules (1px lines) and whitespace.

## Colour
| Token | Light | Dark | Use |
|---|---|---|---|
| --paper | #F6F3EC | #16140F | page background |
| --ink | #1B1A17 | #ECE8DD | text |
| --rule | #CFC8B8 | #3A362C | lines, borders |
| --accent | #B3301A | #FF8062 | the single accent |

Contrast: ink on paper and accent on paper both pass WCAG AA (4.5:1) in both themes. Theme follows `prefers-color-scheme`.

## Type
Two families, both self-hosted (works offline), SIL OFL licensed:
- Fraunces 600 — titles and section headings only.
- JetBrains Mono 400/700 — code, table, labels, body. Monospace body keeps columns aligned and reads as "worksheet".

Fixed scale (rem, base 18px): 0.875 / 1 / 1.25 / 1.75 / 2.5. Line-height 1.5 body, 1.2 headings. No other sizes.

## Spacing
Fixed 4px-based scale: 4 / 8 / 16 / 24 / 48. No other values. Max content width 72ch.

## Components
- Code block: numbered lines, current line marked with an accent left rule and a `>` glyph.
- Trace table: real `<table>` with `<th scope>`; one row per executed step; every cell is a labelled `<input>`.
- Feedback: a plain paragraph beginning with the step number. Wrong cells: accent 2px outline plus the word "wrong" in the cell label and in the feedback text.
- Buttons: 1px ink border, no radius beyond 0, accent fill only for the primary action.

## Interaction and accessibility
- Fully keyboard-operable; Tab moves cell to cell, Enter checks, visible 3px accent focus ring.
- Live region announces results. Skip link to the table.
- Touch targets at least 44px. Respects `prefers-reduced-motion` (there is no animation anyway).
- No login, no tracking, no network after first load (service worker).

## Voice
Plain and specific. "Step 4 is wrong: t was 3 and i is 2, so t + i is 5." No slogans.
