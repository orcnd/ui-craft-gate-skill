# ui-craft-gate

![demo](docs/demo.gif)

A Claude skill that an agent passes before it calls a UI done. Agents tend to ship the same look:
purple to blue gradients, glowing cards, emoji as icons, a new accent colour per section, extra-bold
headings with tracked uppercase labels, "Unlock the power of...!" copy, floating cards, and a fixed
width that breaks phones. This skill sets a design direction from what the product does and who uses
it, runs ordered craft passes based on the unslop method, and backs the verdict with numbers from a
bundled audit script and screenshots at 1440, 1024, 768 and 390 px. It also knows when to stop: a page
that is already clean passes without changes.

## Install

1. As a Claude Code plugin:
   ```
   /plugin marketplace add orcnd/ui-craft-gate-skill
   /plugin install ui-craft-gate@ui-craft-gate-skill
   ```
2. With the skills CLI: `npx skills add orcnd/ui-craft-gate-skill`
3. Manually: copy `skills/ui-craft-gate` to `~/.claude/skills/`.

The live checks and screenshots use the [agent-browser](https://github.com/vercel-labs/agent-browser) CLI:
`npm i -g agent-browser && agent-browser install`. Without it the static checks still run.

Recommended companions:
- unslop by Damir Sokolovsky, the full craft method: `npx -y skills add heydamir/unslop --skill unslop --agent claude-code`
- Jakub Krehel's review lenses: `npx skills add jakubkrehel/skills`

## Usage

- "This landing page looks AI-generated. Clean it up but keep every section."
- "Review this page and tell me what makes it look cheap. Don't change it. Include screenshots at four sizes."
- "Before I ship this page, make sure it doesn't look AI-made."
- "Here is a gaze heatmap of the hero. Is the signup button where people look first?"

Run the audit on its own:

```
python3 skills/ui-craft-gate/scripts/ui_audit.py index.html --live --shots shots/
```

```
  FAIL gradients                         4  (target <= 0)
  FAIL accent_hues                       6  (target <= 2)
  FAIL font_weights_outside_400_600     10  (target <= 0)
  FAIL overflow_390                    830  (target <= 0)  px of horizontal scroll at 390 wide
         - div.logos right=1220px
  ...
RESULT: FAIL (...)
```

## How it works

1. Pick the mode: fix, review (no file edits) or gate (fix only what fails).
2. Measure first: `ui_audit.py` counts gradients, glow and coloured shadows, emoji in UI text,
   distinct accent hues, font weights outside 400-600, tracked uppercase labels, exclamation marks,
   hype words and looping or overshooting motion; with `--live` it checks horizontal overflow, tap
   targets under 44 px and text contrast below AA at 390 px; with `--shots` it saves full-page
   screenshots at four widths; with `--compare original.html` it flags lost sections, facts or order.
3. Write a direction from the product and its users, and confirm it with the user (or state it as an
   assumption in non-interactive runs).
4. Run the nine passes in order: spacing, colour, icons, copy, type, layout, details, visuals, motion.
   The product stays intact: same features, content and order. Chrome stays quiet; one or two moments
   carry the page.
5. Re-run the audit and look at the screenshots. Report before and after numbers.

An optional attention check uses a gaze heatmap the user supplies (for example from Orion Redesign by
Paradigm Machines, or the open UIGaze model) to confirm the primary action sits in the first-fixation
region. Without a heatmap the check is skipped and the report says so.

## Tests

Model: claude-sonnet (via `claude -p --model sonnet`), one run per case and configuration.

| Case | What it checks | With skill | Without skill |
|---|---|---|---|
| fix-sloppy-landing | Clean up an AI-looking landing page without dropping any section or feature | 4/4 | 1/4 |
| review-only-no-edits | Review a page in pass order with screenshots at four widths, changing nothing | 4/4 | 2/4 |
| clean-page-passes | Gate a page that is already clean: measure it and do not invent changes | 3/3 | 2/3 |

Overall: 100% with the skill, 47% without. The improvements made after this run (contrast check,
`--compare`, load waits) were checked by hand; a second model run hit a usage limit, see `results/notes.md`.

Re-run with `claude plugin eval skills/ui-craft-gate --allow-tools Write,Edit,Bash --scaffold`.
Each case ships an independent grader script in `files/.grader/` that does not share code with the skill.

## Credits and licence

- The craft passes follow **unslop** by Damir Sokolovsky (github.com/heydamir/unslop), licensed
  CC BY 4.0. This skill summarises the principles in its own words and does not include unslop's text.
- The review lenses are **jakubkrehel/skills** by Jakub Krehel (interfaces.dev), MIT. Referenced, not bundled.
- The agent-browser session pattern in `ui_audit.py` follows `page_check.sh` from orcnd/orc-stack-skill.
- This repository: MIT, see LICENSE.

## Limitations

- The audit reads the page's own CSS and inline styles as text. Styles injected by JavaScript at runtime
  or utility frameworks other than common Tailwind class names are only partly covered; the screenshots
  are the backstop.
- Accent hues are clustered within 20 degrees, so two close hues count as one, and pale tints of an
  accent count with it.
- Taste is not measured. Passing the audit means the common slop patterns are gone, not that the page
  is good; the direction and the screenshots still need a person or a careful agent.
- The heatmap check needs a heatmap image from the user; the skill does not predict gaze itself.
