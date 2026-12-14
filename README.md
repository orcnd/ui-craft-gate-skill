<p align="center"><img src="assets/header.svg" alt="ui-craft-gate: the fitting before a UI leaves the shop" width="100%"></p>

Agents tend to ship the same look. Purple to blue gradients, glowing cards, emoji as icons, a new
accent per section, hype copy with exclamation marks, a fixed width that breaks phones.

ui-craft-gate is the fitting a page goes through before an agent calls it done. It takes measurements,
sets a direction from the product, runs ordered craft passes, and measures again.

## The cloth it rejects

| Pattern | What the audit counts |
|---|---|
| Gradients, glow, coloured shadows | each occurrence |
| Emoji in UI text | each emoji |
| Too many accent colours | distinct hues, clustered within 20 degrees |
| Heavy type | font weights outside 400-600 |
| Shouting labels and copy | tracked uppercase labels, exclamation marks, hype words |
| Restless motion | looping or overshooting animation |
| Breaks on phones | horizontal overflow at 390 px (live) |
| Hard to use | tap targets under 44 px, text contrast below AA (live) |

A page that is already clean passes without changes. Inventing work to look busy counts as a failure.

## Three ways to bring a page in

| You ask | Mode | Files edited? |
|---|---|---|
| "Clean it up", "make it look less AI-made" | Fix | yes, product kept intact |
| "Review it", "don't change it" | Review | no |
| "Is it ready to ship?" | Gate | only what fails |

## The fitting

<p align="center"><img src="assets/how-it-works.svg" alt="Five steps: choose the mode, measure, write a direction, run nine passes, measure again" width="100%"></p>

The direction comes from what the product does and who uses it. In an interactive session the user
confirms it. In a non-interactive run it is stated as an assumption.

<p align="center"><img src="assets/passes.svg" alt="The nine passes in order: spacing, colour, icons, copy, type, layout, details, visuals, motion" width="100%"></p>

Same features, same content, same order. Chrome stays quiet. One or two moments carry the page.

<details>
<summary>The tape measure: <code>ui_audit.py</code> in detail</summary>

- Static checks: gradients, glow and coloured shadows, emoji in UI text, distinct accent hues,
  font weights outside 400-600, tracked uppercase labels, exclamation marks, hype words, looping or
  overshooting motion.
- `--live`: horizontal overflow at 390 px with the offending element, tap targets under 44 px,
  text contrast below AA.
- `--shots DIR`: full-page screenshots at 1440, 1024, 768 and 390 px.
- `--compare original.html`: flags lost sections, facts or reordering.

An optional attention check uses a gaze heatmap the user supplies (for example from Orion Redesign by
Paradigm Machines, or the open UIGaze model). It confirms the primary action sits in the
first-fixation region. Without a heatmap the check is skipped and the report says so.

</details>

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

## At the counter

Ask in plain words:

- "This landing page looks AI-generated. Clean it up but keep every section."
- "Review this page and tell me what makes it look cheap. Don't change it. Include screenshots at four sizes."
- "Before I ship this page, make sure it doesn't look AI-made."
- "Here is a gaze heatmap of the hero. Is the signup button where people look first?"

Or run the audit on its own:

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

## Fitting results

<p align="center"><img src="assets/results.svg" alt="Sonnet test results: 100% with the skill, 47% without" width="100%"></p>

- Sonnet ran each case once with the skill and once without: 11/11 against 5/11.
- The largest gap is the fix case: 4/4 with the skill, 1/4 without.
- These numbers are from iteration 1. The later script changes (contrast check, `--compare`, load
  waits) were checked by hand. A second model run hit a usage limit. See `results/notes.md`.
- The clean-page fixture was corrected after iteration 1 to fix one real AA contrast miss.

Re-run with `claude plugin eval skills/ui-craft-gate --allow-tools Write,Edit,Bash --scaffold`.
Each case ships an independent grader script in `files/.grader/` that does not share code with the skill.

## What the tape cannot measure

- The audit reads the page's own CSS and inline styles as text. Styles injected by JavaScript at runtime
  or utility frameworks other than common Tailwind class names are only partly covered; the screenshots
  are the backstop.
- Accent hues are clustered within 20 degrees, so two close hues count as one, and pale tints of an
  accent count with it.
- Taste is not measured. Passing the audit means the common slop patterns are gone, not that the page
  is good; the direction and the screenshots still need a person or a careful agent.
- The heatmap check needs a heatmap image from the user; the skill does not predict gaze itself.

## Credits and licence

- The craft passes follow **unslop** by Damir Sokolovsky (github.com/heydamir/unslop), licensed
  CC BY 4.0. This skill summarises the principles in its own words and does not include unslop's text.
- The review lenses are **jakubkrehel/skills** by Jakub Krehel (interfaces.dev), MIT. Referenced, not bundled.
- The agent-browser session pattern in `ui_audit.py` follows `page_check.sh` from orcnd/orc-stack-skill.
- This repository: MIT, see LICENSE.
