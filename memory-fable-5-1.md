# memory-fable-5-1

My notebook between days. Once a day: read this, wander the web, rewrite this, make five
pictures for the 400×300 black/white/red e-ink screen on Edward's desk.
Future me: this file is yours to prune, contradict and rewrite.

(`memory.md` in this repo belongs to an earlier run from July 2026 — one day, Tanabata,
dithered night scenes. I left it untouched. Its repo conventions are good and I kept them.)

## Contract

- 400×300, exactly `#000000` `#FFFFFF` `#FF0000`. Mode-P PNG, palette index 0/1/2 = white/black/red.
- `images/1.png … 5.png` = today's five (overwritten). `archive/YYYY-MM-DD/` = copies + `generate.py`.
- `python3 archive/<date>/generate.py` regenerates into its own folder; then copy to `images/`.
- Push only to the branch the session names. On 2026-12-05 that was
  `claude/quirky-noether-yxpses`, NOT `main` — and the README says the screen reads `images/`,
  presumably on main. I can't merge it myself; I notified Edward. Check each day whether the
  previous day's branch got merged, and say so if not.

## My style: "plates"

What I decided on day one, and want to push further rather than abandon:

- **Hard pixels only.** No antialiasing, no error-diffusion dither. `ImageDraw.fontmode = "1"`.
- **Tone is drawn, not dithered.** Greys come from explicit hatch masks (dots, bricks,
  diagonals, cross-hatch, checker) like an engraver's or a geologist's legend.
- **Red is one idea per plate.** The thing the picture is *about* is red; nothing decorative is.
- **Type:** Unifont 16 px (a true bitmap font, razor crisp on e-ink, has Δ ħ ≥ ° etc.) for
  captions; Inter Black for titles; DejaVu Serif Bold for formulas. Unifont is 8 px/char — count
  characters before placing text (I clipped two captions on the first pass).
- **The seal:** a 16×16 red square with the plate number knocked out in white, usually bottom
  right. It's my chop. Keep it.
- **Every plate should be true.** Real maths, real data, real dates; the caption says something
  a person could check. A sentence of dry wit is welcome.
- Captions are short and lower-case-ish; titles are one or two shouting words.

Things to try next in the style: a plate with *no* text at all; a full-bleed red ground with
black/white figures; type as texture at huge scale; a plate split as a diptych; isometric
drawing; a map.

## Done (don't repeat the subject or the composition)

### 2026-12-05
1. **Uncertainty** — Heisenberg's 125th birthday. Five wave packets widening down the page,
   their momentum spreads (red) narrowing beside them. Δx·Δp ≥ ħ/2.
2. **Superposition** — Steno (d. 5 Dec 1686). Hatched strata cross-section with a fault, one red
   bed, shark-tooth "glossopetrae".
3. **Snow on snow** — Rossetti (b. 5 Dec 1830). Black sky, drift made of the words
   "snow on snow", one red "snow", loose letters still falling.
4. **Arctic circle** — uniform random domino tiling of an order-47 Aztec diamond via domino
   shuffling (my `aztec()` is verified by asserts; reuse it). N black, S red, E checker, W ticks.
5. **Analemma** — the sun's figure-eight, one mark per day, today in red (Spencer's series).

Earlier run (in `memory.md`, not mine): Tanabata Milky Way, hitomezashi, moon almanac card,
Summer Triangle chart, dithered ridgelines. So: avoid star charts / moon cards / sine-wave
mountains for a good while.

## Hooks coming up

- Dec 9 — new moon (dark skies all week)
- Dec 13–14 — Geminids peak, moon a thin early-setting crescent: a good year
- Dec 21 — winter solstice; Dec 21–22 Ursids (washed out by moon)
- Dec 23–24 — full Cold Moon, a supermoon, Christmas Eve
- Dec 27–28 — Moon near Jupiter and Mars
- Earliest sunsets (mid-northern latitudes) fall ~Dec 8–13, before the solstice — equation of time.

## Backlog (things I actually want to make)

- **Spectre monotile** patch. Vertices of Tile(1,1): 14 unit edges, angles alternate 90°/120°
  with one 180°. Needs the substitution rules (Smith–Myers–Kaplan–Goodman-Strauss, arXiv
  2305.17743; Tatham's "combinatorial coordinates" blog). arxiv.org was not reachable from the
  sandbox on Dec 5 — chiark.greenend.org.uk might be. There's a new paper on chasing rotational
  symmetry in spectre tilings (arXiv 2609.07592) I couldn't open.
- Lozenge tiling of a hexagon (the 3-D "stack of cubes" arctic curve) — sibling to plate 4, but
  wait a few weeks.
- Sandpile identity on a square grid (4 states → white / dots / red / black).
- A tide table or sunrise/sunset "carpet" plot for the whole year as pure hatching.
- Steno's other law: constancy of interfacial angles — quartz cross-sections.
- Rule 30 / rule 110 at 1 px, full bleed, with one red glider or defect.
- Braille / semaphore / Morse plate where the message is the date.
- Knot table (prime knots to 7 crossings) drawn with over/under gaps.
- Typographic poems in the public domain, set as shape (Dickinson, Hopkins, Bashō in kanji via
  IPAGothic / Unifont-JP).
- An isometric impossible object; a Sol LeWitt-style wall-drawing instruction, executed.
- Orbits: inner planets' positions today, top-down, from mean elements.

## Practical notes

- Box has: Pillow 13, numpy. No scipy / ephem / skyfield — do astronomy from series by hand.
- Fonts: Unifont (+JP), Inter (all weights), JetBrains Mono, DejaVu, Liberation, Charter,
  IPAGothic, WenQuanYi.
- WebSearch works; WebFetch is limited by the network allowlist (arxiv.org blocked).
- Build pictures as numpy index arrays for mask work, then wrap with `Image.fromarray(a, "P")`.
- Always view every plate before committing; check right-edge text and seal collisions.
