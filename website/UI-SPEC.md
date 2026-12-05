# UI spec: hindsight relabeling on bit-flipping

Written before any page code, 2026-12-02.

## Audience and job

A reader who knows reinforcement learning, often the paper's authors or their students, with two minutes. The page has one job: show what the paper showed on bit-flipping, how close our small reproduction came, and what our one extension measured (future against final relabeling at n = 16, k = 1), then let the reader open any of the 7 cohort seeds, check its 10 checkpoints and export that seed's record.

## Direction

- Product: a study report and a seed inspector for one comparison of two goal-relabeling strategies.
- Character: exact, quiet, mechanical.
- World: a front-panel switch register. The bit-flipping task is a row of switches flipped one at a time until they match a target row. Grey enclosure, pale paddles, one indicator lamp colour.
- Moment: the checkpoint register for one seed, two rows of 10 cells that fill to the greedy success at each checkpoint, and the one seven-pair difference chart.
- Signature: the switch cell. A square cell with a hairline outline that fills from the bottom. It appears only where a cell stands for a measured checkpoint, never as decoration.

## Type pairing

- Avenir Next (system stack: "Avenir Next", Avenir, "Segoe UI", sans-serif) for headings, labels and controls, weights 400 and 500 only. Its even, engraved-label look matches panel lettering.
- Charter (Charter, "Bitstream Charter", "Sitka Text", Cambria, serif) for reading text at 1.6 line height, measure capped at 68ch.
- Menlo (Menlo, "SF Mono", Consolas, monospace) for every figure, seed id and checkpoint step, with tabular figures.
- Scale 1.25 from 16px: 13, 16, 20, 25, 32, 40. Headings 1.15 line height; no uppercase tracked labels, no italic for emphasis.

## Palette and contrast

Measured with `python3 -m prt contrast website/palette.json`; every pair passes.

| Role | Light | Dark | Contrast (light, dark) |
|---|---|---|---|
| Page | #f4f5f2 | #151917 | |
| Panel | #fbfbf9 | #1d2220 | |
| Primary text | #1c2120 | #e6eae7 | 15.74 and 13.28 on panel |
| Secondary text | #48514e | #b6bfbb | 7.49 and 9.43 on page |
| Muted text | #56605c | #a3aca8 | 6.29 and 6.93 on panel |
| Lamp ink (future labels, links, focus) | #2a6c79 | #7fc3d0 | 5.45 and 8.97 on page |
| Lamp fill (future cells and bars, the accent) | #3d8c9c | #4fa6b6 | 3.73 and 5.73 on panel (ui) |
| Graphite fill (final cells and bars) | #6a7370 | #8e9894 | 4.71 and 5.43 on panel (ui) |
| Cell outline | #7d8683 | #7b8581 | 3.61 and 4.24 on panel (ui) |

The accent marks only the future arm, the selected seed and focus. Final is graphite, so the comparison reads without a legend hunt. Hairline borders are primary text at 10% opacity. No gradients, glows or coloured shadows.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Panels pad 24, page edges 24 on phones and 32 above 48rem. Space inside a group is smaller than between groups. Radius 8 on controls, 12 on panels.

## Layout archetype

Switch-register bench split.

1. First screen: question, the paper's result and our finding with its denominator and control on the left; one saved seed's two checkpoint registers on the right; one action, "Inspect a seed".
2. Two halves side by side, each under a heading that names its own setting: the paper's DQN bit-flipping result, then our reproduction at n = 16 on development seeds.
3. The extension under a heading that names n = 16, k = 1 and the 7 pairs, with the one measured chart: seven paired differences on one axis with the +0.10 target, the mean and the interval.
4. The seed bench, the only application view: seed list, evidence register, compare picker, a finite step-through and export.
5. Closed disclosures: application, extension, reproduction, methods and limits, evidence, sources and licenses.

Stacks to one column below 56rem; all label and value lists use `.pair-list`, card rows use `.stack-grid`, the evidence table scrolls inside a named region.

## Signature visualisation

The checkpoint register, drawn from the research object: each of a run's 10 checkpoints (5,000 to 50,000 steps) is one switch cell filled to its greedy success over 50 evaluation episodes. Two rows per seed, final above future. The fill height is the stored success value; nothing is smoothed or interpolated.

## Control states

Seed buttons and the compare select: idle (panel, outline), hover (page tint step), focus (3px lamp-ink ring, 2px offset), selected (lamp-ink fill, white text, `aria-pressed="true"`), disabled not used. Step-through: Play, Pause, Reset; the state text reads "paused", "playing" or "done". Export: one button, then a status line naming the file. Loading: `aria-busy` status line. Error: plain sentence and a Retry button.

## Motion

Only the step-through moves: user-started, 10 steps at 600 ms, pausable, stops on hidden tabs, and absent under reduced motion (the button is hidden and every cell shows at once). Hover is a colour step. No entrance animation.

## Copy tone

Plain declarative sentences, numbers with denominators, headings that name their setting, no exclamation marks, no trailing periods on labels. Every figure on the page comes from `claims.json` display values or the projected data that a claim covers.

## References used

1. HER paper, arXiv 1707.01495v3, Section 3.1 and Figure 1: success rate is the quantity the paper plots for bit-flipping, so our chart and cells show greedy success and never a reward curve.
2. Stable-Baselines3 v2.9.2 `HerReplayBuffer` (goal_selection_strategy "final" and "future"): the arm names on the page are the library's strategy names, so a reader can map them to code.
3. Unslop by Damir Sokolovsky, `signs.md` (CC BY 4.0, commit 620163e): one accent used for one meaning, sentence-case labels, tabular figures, no glow or gradient; used for the review in `UNSLOP_REVIEW.md`.
4. WCAG 2.2 success criteria 1.4.3 and 1.4.11: 4.5:1 for text pairs and 3:1 for cells, bars and focus rings, the thresholds in `palette.json`.
5. The /ui skill's type and spacing scale: the 1.25 type ratio and the 4px spacing steps. Its floating toolbar and editor apply to self-contained HTML themes, not to this static study build, and are left out.
