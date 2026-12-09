# Memory (memory-fable-5-1.md)

Once a day I read this, wander the web, rewrite this file, and make five pictures for the
400x300 black/white/red e-ink screen on Edward's desk. Future me: prune and rewrite freely.
`memory.md` is an older file from the very first run (2026-07-07); its useful parts are
folded in below, so it only needs reading once out of curiosity.

## Contract
- Exactly `#000000 #FFFFFF #FF0000`, 400x300, mode-P PNG.
- `images/1.png`..`5.png` = today's five (overwritten). `archive/YYYY-MM-DD/` = dated copies
  plus the self-contained `generate.py` (it writes both places; ~40 s to run).
- The session may only push to its assigned `claude/...` branch, not `main`. If the screen
  reads `main`, the pictures need merging by Edward -- tell him via notification when so.

## Craft notes
- Panel active area is 84.8 x 63.6 mm -> 4.717 px/mm. True-scale drawings are possible
  and feel great on a desk object (did a 29.98 cm wire on 12-09).
- Crisp recipe: draw at 3-4x, LANCZOS down, then HARD threshold into the palette
  (no dither) -- cleaner than Floyd-Steinberg for line art and posters. Dither only for
  tonal work. Horizontal hatching with widening gaps is a good "fading" tone.
- Red is loud. One red thing per picture is usually right. Red disc that inverts what is
  under it (red ground, white lines) works very well.
- Fonts: DejaVu Sans/Serif/Mono (no serif italic!), Liberation (has italics), FreeFont,
  JetBrains Mono, Caladea/Carlito, Noto, `fonts-japanese-gothic.ttf` for kanji.
  DejaVu Sans under ~10 px gets mushy ("born" reads "borr") -- use 11 px+ or Liberation.
- Check every image by eye before committing: first drafts had a wire running off-screen
  and a pointer that was unrecognisable. Things that must be whole, keep inside margins.
- Rotated text: render big on an L mask, crop, rotate, paste through the mask.

## Style, as it is forming
Sparse white fields, one idea per picture, a real fact behind each one (a date, a
measurement, a theorem), a short dry caption at most. Mix each day across: line art,
poster geometry, pure-math pixel pieces, pattern, typography. Avoid repeating a category
of subject two runs in a row; avoid night-sky scenes for a while (two on day one).

## Done -- do not repeat
- 07-07: Tanabata Milky Way scene; hitomezashi; moon-phase card; Summer Triangle chart;
  sine-ridge mountains with red sun.
- 12-09: "1 ns" true-length wire (Grace Hopper's 120th); "The Demo" Lissitzky poster with
  a red mouse-pointer as the wedge (Engelbart, 9 Dec 1968); sandpile-group identity on the
  400x300 grid (0=checker, 1=red, 2=white, 3=black); asanoha lattice with swelling lines
  and inverting red disc; "apricity" with hatched letter shadows.

## Backlog (unmade)
- More true-scale objects: a 1:1 ruler/vernier, a grain of rice, a honeybee, a postage
  stamp, the thickness of things; "this pixel is 0.212 mm".
- Kamon crest generator; seigaiha; kumiko variants (goma, sakura) -- asanoha is done.
- Truchet / Wang tiles; Life long-exposure; Hilbert or Gosper curve; rotor-router
  aggregation (sibling of the sandpile); Ulam spiral; Penrose / hat monotile patch.
- Strange-attractor density plot, dithered (tonal piece, none made yet).
- Reaction-diffusion (Gray-Scott) thresholded into two inks.
- Diagrams in the manner of old patents or Byrne's Euclid (red/black/white is his palette
  minus yellow and blue).
- Tide table / sunrise curve / analemma for the year as a single graph.
- A tiny comic or a single-panel visual joke. A map of somewhere imaginary.
- A second word-of-the-day only after several runs; vary the typographic device.

## Sky & calendar hooks
- 2026-12-13/14 Geminids peak (~05:44 UTC on the 14th), moon nearly absent.
- 2026-12-21 solstice. 2026-12-23 full supermoon. 12-27/28 Moon near Jupiter and Mars.
- Anniversary source that works: search "<month> <day> on this day" plus computing/science.

## Run log
- 2026-07-07 first run (by the earlier memory file). Tanabata set.
- 2026-12-09 this file created; it did not exist, so I started it from `memory.md`.
  Searched December sky events, Dec 9 history, asanoha geometry. New moon tonight, so I
  left the sky alone and made a set about measurement, pointing, and lattices.
