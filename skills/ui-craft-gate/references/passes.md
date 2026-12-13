# The nine passes in detail

Based on the unslop method by Damir Sokolovsky (github.com/heydamir/unslop, CC BY 4.0). This is a
summary in our own words, not a copy; install unslop for the original with examples.

Each pass: what to look for, why it reads as machine-made, what to do. Work top to bottom.

## 1. Spacing
- Look for: odd values (13px, 19px, 22px), equal gaps everywhere, cramped cards next to huge hero padding.
- Why: random spacing is the fastest tell that nobody designed the page; equal gaps flatten grouping.
- Do: define a 4 px scale as custom properties (4, 8, 12, 16, 24, 32, 48, 64, 96) and use only those.
  Space inside a group smaller than space between groups. Section padding consistent.

## 2. Colour
- Look for: gradients (backgrounds, buttons, gradient text), glows (`0 0 40px` shadows), coloured
  shadows, a different accent per section, near-black purple backgrounds, low-contrast tinted text.
- Why: gradients and glows are the default "AI look"; many accents mean no hierarchy.
- Do: one neutral ramp, slightly tinted toward the accent or toward warm or cool (5-7 steps: page,
  surface, border, muted text, body text, heading). One accent, used for primary actions and the
  one thing the user must notice. Shadows, if any, neutral and small (`0 1px 2px rgba(0,0,0,.06)`)
  or replace them with a 1px border. A second hue is acceptable only for a semantic state (error red,
  success green) and only where that state appears. Check text contrast reaches WCAG AA (4.5:1).
- Dark page by default? Keep dark only if the product calls for it (a video editor, a terminal tool).

## 3. Icons
- Look for: emoji as icons or bullets, mixed icon sets, filled and outline icons together, checkmark emoji in lists.
- Do: one line set (Lucide, Heroicons outline, Phosphor regular, or simple inline SVG) at one size and
  stroke width, colour from the neutral ramp. Lists can be plain lists. No emoji in headings, buttons, labels.

## 4. Copy
- Look for: "Unlock the power of", "revolutionary", "seamless", "supercharge", "effortless",
  "next-gen", "magic", "empower", "reimagined", exclamation marks, Title Case Everywhere, vague claims.
- Do: say what the product does, for whom, with a concrete fact from the page (numbers, steps,
  limits). Sentence case for headings and buttons. Buttons say the action ("Start free trial",
  "See pricing"). Keep the meaning and every factual claim; remove only inflation.
- Testimonials are quotes from people: remove the exclamation mark if you must, but do not rewrite
  what they said beyond punctuation.

## 5. Type
- Look for: weights 700-900, many sizes, tracked uppercase eyebrow labels, gradient text,
  negative letter-spacing on everything.
- Do: weights 400 (body), 500 (labels, buttons), 600 (headings). A clear size scale
  (e.g. 14, 16, 18, 24, 32, 48). Replace tracked-caps eyebrows with sentence-case labels in muted
  colour, or remove the eyebrow if the heading already says it. Line length 55-75 characters.

## 6. Layout
- Look for: fixed widths over the viewport (`width: 1200px`), grids that do not collapse,
  centred text blocks everywhere, nav links under 44 px tall, everything in identical cards.
- Do: `max-width` + `width: 100%` instead of fixed widths; `repeat(auto-fit, minmax(240px, 1fr))`
  grids; wrap or stack rows at small widths; tap targets at least 44 x 44 (padding or min-height);
  left-align long text. Keep section order exactly as it was.

## 7. Details
- Look for: radii that differ per component (999px pill next to 20px card next to 4px input),
  missing focus styles, uneven borders, misaligned baselines.
- Do: one or two radii (e.g. 8 and 12), visible `:focus-visible` outline in the accent, consistent
  1px borders from the neutral ramp, aligned edges.

## 8. Visuals
- Look for: glowing blobs, abstract gradient art, stock "AI" illustrations, a hero with nothing
  but text and a glow.
- Do: show the product: a real screen, table, invoice, schedule. That is usually the page's one
  rich moment. Do not add generated imagery without asking (it may cost money and needs a licence).

## 9. Motion
- Look for: `animation: ... infinite` on content (floating cards, bouncing arrows, pulsing badges),
  overshoot easings (`cubic-bezier` with values above 1), long durations, motion on scroll everywhere.
- Do: remove loops on content. Keep short state transitions (120-200 ms, ease-out) on hover,
  focus, open and close. Respect `prefers-reduced-motion`. A spinner that stops when loading ends is fine.

## Already clean?
If a page already meets the targets, the passes are a read-through, not a to-do list. Note what
works (it helps the user keep it) and change nothing. Small taste notes go in an "optional" list.
