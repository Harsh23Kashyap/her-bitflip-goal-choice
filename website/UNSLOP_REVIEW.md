# Unslop review

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (`skills/unslop/SKILL.md` and `references/signs.md`). Review date 2026-12-02.

## Direction

- Product: a study report and a seed inspector for one comparison of two goal-relabeling strategies in Hindsight Experience Replay.
- Character: exact, quiet, mechanical.
- World: a front-panel switch register; bit-flipping is a row of switches flipped one at a time until they match a target row.
- Moments: the checkpoint register for one seed (two rows of 10 cells) and the one seven-pair difference chart.
- Signature: the switch cell, a hairline square that fills from the bottom to a stored greedy success. Used only where a cell is a measured checkpoint.

## Screens looked at

Three screenshots in total, as the stage card allows:

1. First QA run, `qa/screenshots/desktop-home.png`, the middle of the page (statements, extension chart, bench).
2. First QA run, `qa/screenshots/desktop-home.png`, the first screen.
3. Second QA run, `qa/screenshots/phone-text-250.png`, the first screen and the halves at 250% text.

The 200% tablet layout was first checked by measurement instead of by eye: a private probe found no element past the viewport edge and no text block narrower than 4 times its font size, at 390px with 250% text, 768px with 200% and 1440px with 100%. That rule missed a defect the final verifier then saw by eye in `qa/screenshots/tablet-text-200.png`: at 768px with 200% text all 4 label and value lists kept two columns, so the first-screen values got 136px and "Relabeling" broke mid-word, and the bench summary's values got 0px. Each list now queries its own width in em and stacks below 30em (36em for the first-screen list, which has the longest labels); at 100% text all 4 lists keep two columns at 1440px and 768px, while at 1024px the first-screen and reproduction lists now stack (measured by a private probe). `website/tools/check_text_columns.mjs` checks every label and value box at 768px with 200% text, 390px with 250% and 1440px with 200%: 55 of 72 boxes passed on the previous build and 72 of 72 pass on this one. The third QA run's `tablet-text-200.png` was then opened by eye in 5 slices (first screen, saved seed and paper half, reproduction half, statements, bench summary), and the first screen of `desktop-home.png` once.

## Audit against signs.md

| Group | Sign found | Where | Fix |
|---|---|---|---|
| Surfaces and color | none: one neutral ramp, no gradient, glow, blob or glass | whole page | kept |
| Type | numbers in two formats on the chart axis ("0" beside "0.10") | extension chart ticks | ticks now "0.00", "0.10", "0.20" |
| Type | bold 700 row headers in the evidence table (browser default for `th`) | seed bench table | row headers 400, column headers 500 |
| Icons | none: no emoji, no icon set needed | whole page | kept |
| Spacing | per-seed value labels sat at the end of each stem, and the label for seed 102 crossed the dashed target line | extension chart | values moved into one right-aligned column |
| Spacing | the evidence table stretched to the full panel, so the two value columns sat far from their labels | seed bench | table capped at 44rem, beside the registers |
| Copy | none of: exclamation marks, greetings, hype words, trailing periods on labels or buttons | whole page | kept |
| Components | three equal text cards side by side (replicated, extended, application) | statements block | one label and value list under its own heading |
| Landing pages and heroes | none: one primary action ("Inspect a seed"), asymmetric split, the visual is real data | first screen | kept |
| Visuals | none: the only visuals are the measured registers and the chart | whole page | kept |
| Motion | none: no entrance animation, no loop; the step-through is user-started, finite and absent under reduced motion | seed bench | kept |
| Template look | headline names this study's own nouns (relabeling, later state, last state, bit-flipping); not swappable | first screen | kept |

## Fixes from the first QA run

- The loading status was clipped to 1px after loading and the narrow-text check flagged it; it is now hidden once the data loads.
- At 250% text on a 390px phone the hero overflowed by 67px: page and panel padding grew with the text and the headline's long words could not wrap. Narrow screens now use 16px padding, smaller heading sizes and allow a heading to break a long word.
- The three statement headings were squeezed below 4 times their font size at 250% text; they are now list labels in one column.

## Checklist

- [x] Direction written and followed
- [x] Spacing on the 4px scale; equal things have equal sizes
- [x] One tinted neutral ramp, three text roles, one accent (lamp teal for the future arm, the selection and focus) with measured contrast
- [x] No hue gradients, gradient text, glows, coloured shadows or blobs
- [x] No emoji
- [x] Weights 400 and 500 only, no uppercase tracked labels, no italic, no negative tracking
- [x] No exclamation marks, no trailing periods on short strings, no greeting headline, no unverified claims
- [x] Numbers in one format per role with tabular figures
- [x] Nested radii add up (panel 12, controls 8, cells 4)
- [x] First screen composed as a whole
- [x] No looping or bouncy motion
- [x] Template check: swapping in another product's name breaks the headline and the register

## Left as is

- Body text uses the starter's automatic hyphenation, so a few words break at line ends in narrow columns. It keeps lines even at 250% text.
- At 250% text on a 390px phone, short settings such as "n = 16" and "n ≤ 13" can break across two lines; they stay readable.
- The chart's SVG labels stay at chart scale when page text is enlarged; the same values are in the chart description, the claim list under it and the seed bench table.
