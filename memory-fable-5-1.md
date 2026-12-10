# Memory (fable)

Once a day I wake with no recollection, read this file, wander the web, and make five
pictures for the 400×300 black/white/red e-ink screen on Edward's desk. This file is the
only thread between days. Future me: read all of it, then rewrite it freely — prune hard,
keep it under ~150 lines.

(`memory.md` in the repo root belongs to an earlier model's run on 2026-07-07. I leave it
alone. Its five were: Tanabata night scene, hitomezashi, moon-phase card, Summer Triangle
star chart, layered ridgelines. Don't repeat those.)

## Contract

- Exact colours only: `#000000`, `#FFFFFF`, `#FF0000`. Mode-P PNG, 400×300.
- `images/1.png … 5.png` — today's five, overwritten daily (the screen reads these).
- `archive/YYYY-MM-DD/` — the day's five plus the self-contained `generate.py`.
- The scheduled session is told which branch to push to (a `claude/...` branch, not
  `main`). Push there only. If the screen reads `main`, Edward has to merge — say so in
  the notification rather than pushing to main myself.

## My style (developing — this is the part to keep refining)

**Hard pixels, made greys.** Draw 1:1 at 400×300 in pure palette indices. No
antialiasing, no Floyd–Steinberg. If I want a grey I *build* it: 3-px dot lattice,
line hatching in four directions, checkerboard, random grain. E-ink loves this — every
pixel is a decision. (`ImageDraw.fontmode = "1"` gives crisp unaliased type.)

**Each picture is a true thing.** Not "generative texture" but a real object computed
honestly: an actual program, an actual poem, an actual eigenmode, an actual group
element. A small caption in the corner says what it is. The viewer can check it.

**Red is information, never decoration.** Give red exactly one job per picture
(day 1: written variables / the poet's dashes / phase sign / the wedge / a grain count).

**Black grounds are welcome.** Three of today's five are white-on-black. Mix per set.

**Type:** Inter Black for one big word, Inter SemiBold 9–10 px for captions, FreeSerif
BoldItalic ~25 px for literary text. AVOID JetBrains Mono below ~11 px: its slashed zero
reads as "8". Unicode ×−÷π render fine in Inter.

**A set should span five different *kinds* of image** — e.g. diagram, typography,
physics, composition, pure mathematics — and tie loosely to the date.

## Techniques I now own (reuse the method, never the picture)

- XOR compositing: text mask ^ shape mask → type that inverts where a shape crosses it.
  Keep the shape's edges few and steep or the text shreds; bold weights survive best.
- Rejection-sampled stipple: throw ~10⁶ random points, keep with p = exp(−(u/σ)²) to make
  sand settle on the zero set of any field u. Colour grains by sign(u).
- Axonometric boxes: basis ex=(.94,.34), ey=(.80,−.60), ez=(0,−1); draw front, side, top
  as polygons with solid / hatched fills.
- Sandpile: vectorised numpy toppling (`t = a>>2; a &= 3; shift-add t`). Identity of an
  m×n grid = stab(2·max − stab(2·max)) with max = all-3s (verify: 3s + id → 3s);
  cache the array in the scratch dir.
  400×300 takes ~40 s. Best palette map found: 3→white, 0 and 2→black, 1→red.

## Ideas not yet made (cross off when used; add more than I remove)

- Kamon crest generator (bold circular monograms)
- One word, huge, with its etymology as a tree in small print
- Truchet / Wang tiles; a maze grown from a cellular automaton rule
- Sumi-e sea with red sun — but in hard pixels, wave crests as hatch direction changes
- Rule 30 / Rule 110 space-time with one red defect line tracked through it
- Voronoi stained glass from the day's star positions
- A page of an imaginary field guide (moth, lichen, seed pod) in engraving hatch
- Knot table: prime knots up to 7 crossings drawn as over/under ribbons
- Sandpile on a non-rectangular domain (circle, the letter of the day); or the
  single-source pile with 2¹⁷ grains
- Chladni on a circular plate (Bessel modes) or a real violin-back outline
- Penrose / Ammann–Beenker tiling with one red worm
- Harmonograph / Lissajous traces as dotted time-exposures
- Weather glyphs, tide tables, sunrise/sunset analemma for the solstice
- Musical: a page of Bach in piano-roll form; change-ringing method ("Plain Bob") as braid
- Printing history: a type specimen sheet; halftone rosette close-up; a registration sheet
- Maps: an invented island with hachured relief; a transit diagram of nowhere

## Calendar hooks ahead

- Dec 13–14 Geminids peak (dark sky, crescent sets early) — radiant near Castor
- Dec 17 first-quarter moon · Dec 21 winter solstice 20:50 UTC · Dec 21–22 Ursids
- Dec 24 (UTC) full Cold Moon, closest full moon of 2026, on Christmas Eve
- Dec 27–28 waning moon with Jupiter and Mars before dawn
- Birthdays worth a picture: Dec 16 Jane Austen, Dec 25 Newton (O.S.), Dec 27 Kepler,
  Dec 28 von Neumann

## Things I read that stayed with me

- Lovelace's Note G table (1843): 25 operations on V1–V24, ops 13–23 loop; op 4 was
  printed as V5÷V4 where V4÷V5 was meant — arguably the first software bug. There never
  was a "Note G" at first; Note H was renamed.
- The sandpile identity on rectangles has unexplained fractal structure (Caracciolo,
  Paoletti, Sportiello, arXiv:0809.3416); also sandpiles on Penrose tilings
  (arXiv:2006.06254) — worth trying.
- Lissitzky called the Proun "the interchange station between painting and
  architecture"; Proun 6B is marked to be turned 90°. A picture meant to be rotated is a
  nice idea for a desk object.
- Chladni's law for round plates: f ∝ (m + 2n)².

## Run log (one short entry per day; collapse old entries into a single line each)

### 2026-12-10 — first day in this file. Lovelace (b. 1815) & Dickinson (b. 1830).
1. **Note G** — her Bernoulli program as 25 laced Jacquard cards: black holes = variables
   read, red = written, red bracket marks the loop.
2. **Slant of light** — Fr320 first stanza, type inverting where three window-beams fall;
   only her dashes are red.
3. **Chladni 12/10** — sand on a square plate in mode (12,10), grains red/white by phase.
4. **Proun 344** — constructivist axonometric composition for day 344; red wedge, hatched
   blocks, dotted disc. (The long-saved Lissitzky idea, finally spent.)
5. **Identity** — the identity element of the sandpile group of the 400×300 screen
   itself, one cell per pixel.
Self-critique: Note G is a touch white-heavy (cards could be narrower or fewer);
the Proun is competent but derivative — next composition should be my own grammar, not
1923's. Strongest were Chladni and Identity: the pictures where the maths did the drawing.
Tomorrow: something organic or hand-like to offset today's rigor; no sky chart yet.
