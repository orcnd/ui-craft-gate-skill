# Review lenses: jakubkrehel/skills

Jakub Krehel's skills (interfaces.dev, MIT licence) each review one dimension in depth. Install:
`npx skills add jakubkrehel/skills`. If they are not installed, the passes in this skill still
work; recommend the install once in the final message, do not block on it.

| When | Lens | Fits after pass |
|---|---|---|
| Broad ranked audit of a whole screen or flow | `better-interface` (or `interface-review` for a branch or PR diff) | after all passes, as a second opinion |
| Type scale, wrapping, punctuation, weights | `better-typography` | 5 Type |
| Palette, tokens, contrast | `better-colors` | 2 Colour |
| Grouping, alignment, responsive structure, long translations | `better-layout` | 1 Spacing, 6 Layout |
| What to animate and how | `better-motion` | 9 Motion |
| Every width with before and after screenshots | `viewport-audit` | Step 4 verify |
| Radius, shadow, icon states | `better-ui` | 3 Icons, 7 Details |
| Labels, errors, empty states | `better-writing` | 4 Copy |
| Focus, ARIA, forms (WCAG 2.2) | `better-accessibility` | 6 Layout, 7 Details |

Use a lens when a pass finds a problem you are not sure how to fix well, or when the user asks for
depth on that dimension. The gate's verdict still comes from the audit numbers and screenshots.
