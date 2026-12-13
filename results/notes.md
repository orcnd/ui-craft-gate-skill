# Test notes

- Iteration 1 (with and without the skill, Sonnet): with skill 11/11, without skill 5/11, executor cost 1.49 USD.
- Iteration 2 (with skill only, after the script improvements listed in summary.json) could not run:
  every `claude -p` call returned `usage_limit_reached`. No outputs or transcripts were produced,
  so there was nothing to grade by hand. The reported numbers are from iteration 1.
- The script changes were checked by hand instead: `--compare` on the iteration 1 fixed page
  reports no lost sections or facts and lists the three reworded headings; the contrast check finds
  the 4.39:1 muted grey on the old clean fixture and the 2.77:1 table headers on the review fixture,
  and passes the corrected clean fixture.
- The clean-page fixture changed after iteration 1 (`--n-500` from #7a756c to #6f6a62, to reach AA).
  In iteration 1 the skill run changed exactly that one value (2 changed lines, graded minimal).
