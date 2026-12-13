---
name: ui-craft-gate
description: The gate to pass before calling any UI work "done". It keeps AI slop out of interfaces (purple gradients, glows, emoji icons, five accent colours, heavy tracked caps, hype copy, bouncy loops, overflow on phones). Sets a design direction from what the product does and who uses it, then runs ordered craft passes (spacing, colour, icons, copy, type, layout, details, visuals, motion) based on the unslop method. Backs each verdict with a bundled audit script and screenshots at 1440, 1024, 768 and 390 px. Use it when you build, restyle, polish or review a page or component, when a user says a UI "looks AI-made", "generic", "templated" or "sloppy", asks "is this ready to ship", asks for a design review or critique, or gives a gaze or attention heatmap. Also use it when a page may already be fine: then the gate says it passes and changes nothing.
---

# UI craft gate

A UI is not done when it renders. It is done when someone who uses that product every day would not
guess a model made it. Agents tend to produce the same look: purple to blue gradients, glowing cards,
emoji as icons, a different colour for each section, extra-bold headings, tracked uppercase labels,
"Unlock the power of...!" copy, floating or bouncing elements, and fixed widths that break phones.
This skill is the checkpoint against that. It **orchestrates** existing methods and adds the evidence:
measured counts and screenshots.

## Three modes: pick one first

| The user asks... | Mode | You edit files? |
|---|---|---|
| fix, clean up, polish, restyle, "make it look less AI-made" | **Fix** | yes, keeping the product intact |
| review, critique, audit, "what's wrong", "don't change it" | **Review** | no. Leave every file untouched, not even "harmless" formatting |
| "is it ready", "check it before I ship" | **Gate** | only if something fails, and only that thing |

In every mode the page may already be clean. Then the honest result is "it passes", with the
numbers and screenshots that show it, and **no diff**. Inventing changes to look busy is a failure
of this skill, not diligence. Taste-only tweaks on a page that passes go into a short "optional"
list in the message, not into the file.

## Step 1: measure (always, before touching anything)

```bash
python3 <skill>/scripts/ui_audit.py path/to/index.html --live --shots ui-shots/before
```

- Static checks: gradients, glow or coloured shadows, emoji in UI text, distinct accent hues,
  font weights outside 400-600, tracked uppercase labels, exclamation marks, hype words, looping or
  overshooting motion.
- `--live` (needs the `agent-browser` CLI; `npm i -g agent-browser && agent-browser install`):
  horizontal overflow at 390 px with the offending element, tap targets under 44 px, and text
  contrast below WCAG AA (computed colours, so you do not need to hand-compute ratios).
- `--shots DIR`: full-page screenshots `w1440.png w1024.png w768.png w390.png`.
- Works on a file path or a served URL (`http://127.0.0.1:8000/`). `--json` for machine output.
  Exit code 1 means at least one check missed its target.

If agent-browser is missing and cannot be installed, run the static audit, say the live checks
and screenshots were skipped and why. Do not swap in Playwright or Puppeteer.

Look at the 390 and 1440 screenshots yourself (Read the PNG). The script counts; it cannot tell you
that the hierarchy is wrong or the hero is empty.

## Step 2: direction (Fix and Gate modes)

Before the passes, write a short direction: three to five lines, derived from **what the product
does and who uses it**, not from a trend. Example: "Tallybook: invoicing for freelancers who
want to get paid and get back to work. Calm, paper-like, trustworthy. Warm off-white neutrals, one
ink-green accent for actions and amounts due. Product UI (an invoice) as the one rich moment."

- Interactive session: show the direction and ask the user to confirm or adjust before editing.
- Non-interactive run (no one to answer): state the direction as an assumption at the top of
  your message and proceed. Never stall waiting.
- Already clean page: the direction is the one the page already has. Name it; do not replace it.

## Step 3: the passes, in this order

Order matters: spacing and colour decisions change how everything after them looks, so fixing copy
first and spacing last wastes work. Full checklists with fixes: `references/passes.md`.

Two rules hold across all passes:

1. **Keep the product intact.** Same features, sections, content, prices, names, links and order.
   You change how it looks and how it reads, not what it offers. Rewording hype into plain language
   is fine; dropping a feature, tier, testimonial, FAQ item, nav link or call to action is not.
2. **Quiet chrome, one or two rich moments.** Navigation, cards, borders and labels stay calm so
   that one thing (usually the product itself: a real screen, a table, a document) can carry the
   page.

| # | Pass | Target |
|---|---|---|
| 1 | Spacing | 4 px grid (4, 8, 12, 16, 24, 32, 48, 64...), more space between groups than within |
| 2 | Colour | one tinted neutral ramp + one accent; no gradients, glows or coloured shadows; contrast AA |
| 3 | Icons | one line icon set (inline SVG, same stroke), no emoji in UI |
| 4 | Copy | plain words, sentence case, specific facts, no hype, no exclamation marks |
| 5 | Type | weights 400-600, one or two families, no letter-spaced uppercase labels |
| 6 | Layout | fits 390 px with no sideways scroll, grid that collapses, tap targets >= 44 px |
| 7 | Details | radii, borders, focus states, alignment consistent |
| 8 | Visuals | real product or real content over decoration; no blobs or stock "AI" art |
| 9 | Motion | short, purposeful transitions only; no looping, floating, bouncing or overshoot |

## Step 4: verify (the gate itself)

In Fix mode, copy the page before the first edit (`cp index.html /tmp/original.html`). Then:

```bash
python3 <skill>/scripts/ui_audit.py index.html --live --shots ui-shots/after --compare /tmp/original.html
```

`--compare` fails on a lost section id, a changed section order or a lost fact (price, number) and
lists every heading, label or list item whose text changed, so you can confirm each one was a
rewording and not a removal. No need to write your own diff helper. Done means:

- every check at target (or a stated, justified exception: e.g. a second hue used only for error
  states, a spinner that stops when loading ends),
- no horizontal overflow at 390 px,
- every section, feature and item from the original still there in the same order (diff the
  visible text or headings before and after if the page is long),
- screenshots at all four widths looked at.

Report the before and after counts in a small table. If something cannot reach target without
changing the product, leave it, and say what and why.

## Review mode: what to write

No file edits. Save screenshots outside the page's own files if possible (e.g. `review-shots/`),
never modify the HTML or CSS. Write the review **ordered by the nine passes**, each with:
what is wrong, the evidence (count from the audit, selector, screenshot width where it shows), and
the concrete fix. End with a one-line verdict (passes / does not pass the gate) and the top three
fixes by impact. Name the screenshot files.

## Review lenses (optional depth)

Jakub Krehel's skills (interfaces.dev, MIT) are good second opinions on one dimension. If the user
has them (`npx skills add jakubkrehel/skills`), use them; if not, recommend them once. Which lens
when: `references/lenses.md`.

The craft method itself comes from **unslop** by Damir Sokolovsky. For the full method with
examples, recommend installing it:
`npx -y skills add heydamir/unslop --skill unslop --agent claude-code`.

## Optional: attention heatmap

If the user supplies a gaze heatmap (for example from Orion Redesign by Paradigm Machines, which
predicts where eyes go, not clicks, and has no API, so the user uploads its image; or the open
UIGaze model), check that the primary action sits in the first-fixation region (the hottest area
in the top part of the first viewport). If it does not, move or strengthen the primary action
in the Layout pass. If no heatmap is given, skip this and say "attention check skipped: no heatmap
supplied". Do not fake one from guesses.

## Final message shape

1. Mode and verdict (passes / fixed / does not pass).
2. Direction (Fix and Gate).
3. Before / after audit table (or the single table for Review and clean pages).
4. Per-pass notes, in pass order. In Review mode this is the main body.
5. Screenshot paths at 1440, 1024, 768, 390.
6. What was kept unchanged on purpose and any exceptions.
