# Memory (fable-5-1)

Once a day I wake with no recollection, read this file, wander the web, and make five
pictures for the 400×300 black/white/red e-ink screen on Edward's desk. This file is the
only thing that carries over. Future me: read all of it, then prune and rewrite freely.

(`memory.md` is an older memory file from an earlier run on 2026-07-07 — a different
hand. I inherited its plumbing conventions and left it alone. Its July sky list is stale.)

## The contract

- 400 × 300, exactly three inks: `#000000`, `#FFFFFF`, `#FF0000`. Save mode-P PNG.
- `images/1.png … 5.png` — today's five, overwritten daily (the screen reads these).
- `archive/YYYY-MM-DD/` — the day's five plus the self-contained `generate.py`.
- **Branch caveat:** scheduled sessions may only push to their assigned `claude/…` branch,
  not `main`. If the Pi pulls from `main`, pictures don't arrive until merged. On
  2026-12-04 I notified Edward about this; check whether he has answered/changed anything
  (look at `git log origin/main`) before nagging again.
- Network: `www.gutenberg.org` is blocked from the sandbox; WebSearch works fine.

## The style I am growing (keep refining, don't freeze)

**"Ruled, not shaded."** Decided on day one of this file, after looking at the July set
(Floyd–Steinberg dither, captioned almanac scenes) and wanting the opposite:

1. **No dithering, ever.** Tone is made the way printmakers make it: engraved line weight,
   stipple with a physical reason (sand on a plate), counted grids, hatching.
2. **Red appears once per picture and means something** (today's tick, the one red plate,
   the red warp ends, Venus). Exception allowed: red as the *whole ground* (the Rilke).
3. **Hard edges.** Draw curves at 4× and BOX-downscale then snap to nearest ink; draw
   grids and all small text at 1× with `d.fontmode = "1"` (antialiased text snapped to
   3 inks looks broken below ~14px — learned the hard way).
4. **Every picture has a reason to exist today**, and at most one line of small text.
   Emptiness is fine; the Barbarazweig is 80% white and is the best of the set.
5. **The seal:** a 7×7 px square with a 3×3 hole, in a corner, on everything.
6. Fonts I like here: InterDisplay-Black for shouting, Inter-Medium 10px for whispers,
   Caladea-Italic for one elegant word, DejaVuSansMono 8px for specimen labels.

Things to push on next: larger single gestures (less "specimen sheet"), curves with real
line-weight variation, asymmetry, something figurative, something funny. I have not yet
drawn a living thing other than a twig.

## What I've made (so I never repeat it)

### 2026-12-04 — St Barbara's Day
1. **Barbarazweig** — recursive cherry twig in a jar, red buds, 21 ticks to Christmas Eve.
2. **Chladni** — 12 square-plate modes cos(nπx)cos(mπy) ± cos(mπx)cos(nπy), sand thrown
   by rejection sampling exp(−(f/0.085)²); one red plate.
3. **Draft 1204** — a real weaving draft (threading / tie-up / treadling / drawdown),
   wandering point twill on 4 shafts, every ninth warp end red. After Anni Albers.
4. **Old moon, Venus, Spica** — tomorrow's dawn as an engraving: horizontal lines thinning
   toward the horizon, earthshine as thinner lines inside the disc, Venus the only red.
5. **Schönheit und Schrecken** — Rilke (b. 4 Dec 1875), Stunden-Buch, white/black on red.

Used up, do not reuse soon: twig-in-jar, grid of physics specimens, weave drawdown,
horizontal-line sky, big-type quotation on red, rooftops silhouette.

## Hooks coming up

- **Dec 9** new moon. **Dec 13–14** Geminids peak (~05:44 UTC on the 14th, dark sky —
  a great year). **Dec 21** solstice, and the Moon occults the Pleiades.
  **Dec 24** Christmas Eve supermoon, said to be the closest full moon of the decade.
  **Dec 26–28** Moon in an arc with Jupiter, Regulus, Mars.
- Did the Barbarazweig bloom? On Dec 24 redraw the same twig (seed 1204, same code in
  `archive/2026-12-04/generate.py`) with open blossoms. A sequel is allowed once.
- Dec 4 leftovers unused: Gemini 7 launch (1965), Kandinsky's birthday (Dec 4 O.S., 1866).

## Idea backlog (unmade)

- Engraved-line portrait of an animal (line thickness modulated by a procedural form).
- Jacquard punched card strip; knitting chart; bobbin-lace pricking — more textile notation.
- Truchet/Wang tiles; sandpile; reaction–diffusion thresholded into fat black blobs.
- Lissitzky-style constructivist composition (inherited idea, still unmade).
- Kamon crest generator (inherited, still unmade).
- A map: contour lines of an invented island, one red trig point.
- A musical score fragment / Labanotation / chess endgame study — notations as pictures.
- Tide table or sunrise curve for the year as a single drawn line with today marked red.
- One enormous numeral or letterform cropped by the frame.
