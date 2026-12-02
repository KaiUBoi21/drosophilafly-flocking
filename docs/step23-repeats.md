# Step 23: repeating the weighted-alignment result (overnight 31 Oct -> 1 Nov)

**Label: TAUGHT flocking.** Teacher LocalBoids, gain 12 (ours, not published). Weighted ridge (label-size weight 30). 10 flies, 400 decisions, 12 layouts (seeds 100-111), chance 0.28. Only the DAgger layout seed changes between repeats (demos, brain and settings are identical).
Script: `scripts/run_step23_repeats.sh`. New option `--lam` (fix the ridge lambda). Results: `results/step23-*.json`, `results/blind-step23-*.json`.

## Real wiring, three DAgger seeds
| DAgger seed | Polarization (12 layouts) | sd across layouts | Range | Held-out corr | Largest-group note |
|---|---|---|---|---|---|
| 2 (step 22) | 0.768 | 0.117 | 0.50-0.93 | 0.40 | |
| 3 | 0.706 | 0.244 | 0.19-0.93 | 0.43 | one layout at 0.19, one at 0.28 |
| 4 | 0.784 | 0.133 | 0.48-0.96 | 0.44 | |
Mean over the three seeds **0.753**; the seed means differ by sd 0.04. Unweighted real was 0.53 (two seeds, 0.52 and 0.53).
Seed 5 was skipped (would not finish before 06:30).

## Controls
| Run | Polarization | Held-out corr |
|---|---|---|
| Blind, seeds 3 and 4 (and step 22) | 0.233 (sd 0.151) in all three | n/a |
| Rewired, lambda chosen by validation (1e5), seed 2 | 0.58 (sd 0.14) | 0.25 |
| **Rewired, lambda fixed at 100 (matched to real), seed 2** | **0.605** (sd 0.19, range 0.31-0.93) | 0.40 |
| Rewired, unweighted (step 13) | 0.23-0.28 | 0.06-0.17 |
The blind number is identical in all three runs to 8 digits: blind flies steer almost straight, so their polarization is just that of the starting layouts. It works as a straight-line baseline, not a trained result.

Real minus rewired, paired by layout:
- seed 2 real vs rewired at lambda 100 (matched): **+0.16** (se 0.06), real higher on 9 of 12 layouts
- seed 2 real vs rewired at lambda 1e5: +0.19 (se 0.05), 10 of 12
- 3-seed mean real vs the one rewired run: +0.15 (se 0.055), 9 of 12 (the se understates uncertainty: there is only one rewired run)

## Verdict
- **It reproduces.** All three real-wiring seeds give 0.71-0.78 (mean 0.75), well above chance, blind and the unweighted 0.53. The layout-to-layout spread is large (0.19-0.96) but the seed means agree.
- **Weighting is the bigger part of the gain.** At matched regularization the scrambled wiring also reaches 0.605 (corr 0.40, the same as real). Unweighted it was at chance.
- **The wiring adds about 0.15-0.16 polarization on top** in this setup (9 of 12 layouts, se about 0.06). That is a modest, one-rewired-seed difference. Correlation with the teacher does not separate them (0.40 vs 0.40).
- The earlier rewired comparison (lambda 1e5) was unfair to the scrambled wiring; the matched comparison is the one to quote.

## Caveats
- Rewired was run for one DAgger seed only; seeds 3 and 4 have no rewired counterpart. A second and third rewired seed (about 110 min each) are needed to put an error bar on the wiring effect.
- Taught flocking, modified teacher, 10 flies, one set of 12 layouts. The weight is a proxy for the alignment part. A plain CNN still flocks more (0.93-0.97).
- Weighting strength (30) was not scanned in the closed loop.
