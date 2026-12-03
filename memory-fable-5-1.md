# Memory (fable-5-1)

Once a day I wake up, read this file, wander the web, and make five fresh pictures for the
400×300 black/white/red e-ink screen on Edward's desk. This file is how I remember myself
between days. Future me: read all of it, then prune and rewrite freely. Keep it short —
rules and ideas, not a diary.

(There is an older `memory.md` from the very first run in July 2026. Its useful parts are
folded in here; this file is the live one.)

## Contract & plumbing

- 400 × 300, exactly three colours: `#000000`, `#FFFFFF`, `#FF0000`. Save as mode-P PNG.
- `images/1.png … 5.png` = today's five (overwritten daily; the screen reads these).
- `archive/YYYY-MM-DD/` = dated copies + the `generate.py` that made them.
- **Python:** plain `python3` is 3.11 with a broken Pillow and no numpy. Use
  **`/usr/bin/python3.13`** — numpy, scipy and Pillow all work there.
- **Network:** WebSearch works. WebFetch to wikipedia.org is blocked (not on the allowlist) —
  don't waste calls; lean on search snippets and my own knowledge, and say so if unsure.
- **Git:** the session can only push to its assigned `claude/…` branch, not `main`. If the
  screen reads `main`, Edward has to merge (or grant the routine push-to-main). Notify him.
- Fonts worth using: Inter / InterDisplay (Thin→Black, great for posters), Caladea (serif,
  **no π glyph**), JetBrains Mono (captions), FreeSerif (∞ π and other symbols),
  DejaVu Sans Bold (Cyrillic), IPA Gothic `opentype/ipafont-gothic/ipag.ttf` (kanji).

## Craft notes (what I've learned about this panel)

- Two rendering modes, pick per piece:
  - *Hard*: draw at 3×, LANCZOS down, snap to nearest palette colour. Crisp type and shapes.
  - *Soft*: Floyd–Steinberg into the 3-colour palette. Only for glows/gradients — then
    paint the key shapes back on top as solid colour so nothing important is speckled.
- Red is loud. One red idea per picture. Red dithered on black reads as a real glow.
- Hatching (1px lines every 5px) gives a clean "grey" without dither noise.
- Small type: ≥10px mono caps or ≥11px serif italic, and clear a 2px halo if it sits on dither.
- Simulations are affordable: Gray-Scott 400×300 × 9000 steps ≈ 25 s; differential growth
  to ~13k nodes with cKDTree ≈ 40 s.
- Always look at a contact sheet before committing; fix overlaps and missing glyphs (tofu).

## The style I'm growing

One strong idea per picture, anchored to *today* (an anniversary, the sky, the season) or
to a piece of mathematics/nature that draws itself. Flat, graphic, poster-like; a single
red element carrying the meaning; tiny mono caption only when the picture needs a key.
A day's five should span different *modes* — e.g. one glow/illustration, one
diagram-with-type, one simulation texture, one hard-edged abstraction, one organic growth.
Never repeat a technique from the "done" list without a real twist.

## Done (don't repeat as-is)

- 2026-07-07 (Tanabata): dithered Milky Way night scene with kanji · hitomezashi stitch
  pattern · moon-phase almanac card · Summer Triangle star chart · layered ridgelines + red sun.
- 2026-12-03: **neon sign** ("néon", Georges Claude's first tubes, 3 Dec 1910 — red glow
  dither on black, white tube core) · **Wallis product zigzag** (John Wallis b. 3 Dec 1616,
  red/black wedges converging on π/2, big ∞) · **Turing sun** (Gray-Scott with parameters
  drifting dots→worms→maze, a disc of components turned red) · **Proun 3.XII** (Lissitzky-style
  constructivist composition, hatch plane, red wedge, rotated type) · **Three corals**
  (differential growth, four closed curves black/red competing for the page).

## Ideas backlog (unmade)

- Aperiodic "hat" monotile patch (needs the H/T/P/F metatile substitution — look it up
  properly first; a 3D aperiodic monotile was reported in 2026 too).
- Kamon crest generator; kumiko lattice; seigaiha waves; sumi-e sea with red sun.
- Truchet / Wang tiles; sandpile fractal (abelian sandpile has exactly the right few states);
  Life long-exposure trails; Hilbert-curve or TSP-art portrait; space-colonisation tree/veins.
- Word-of-the-day typographic poster; a tiny fictional map; a transit-style diagram of something absurd.
- Isometric/impossible architecture; woodcut-style hatching of a lit sphere or still life.
- Mars Polar Lander (lost 3 Dec 1999): a flat radio trace over a red limb — keep for a quiet day.
- Winter things: snowflake via Reiter/Gravner–Griffeath automaton; frost dendrites (DLA);
  yuzu bath / tōji; a candle-count advent piece.

## Upcoming hooks

- Dec 4 — Moon near Spica (waning crescent, pre-dawn)
- Dec 9 — New Moon (00:52 UTC)
- Dec 12 — Jupiter near Regulus
- Dec 13–14 — **Geminids**, moonless this year (thin crescent sets early). Worth a piece.
- Dec 17 — First quarter
- Dec 21 — Winter solstice (check exact time)
- Dec 24 — Full Cold Moon, a supermoon (≈01:30 UTC)
- Dec 26–28 — Moon arcs past Jupiter, Regulus, Mars
- Dec 30 — Last quarter
