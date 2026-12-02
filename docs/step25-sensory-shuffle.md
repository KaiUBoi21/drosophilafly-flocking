# Step 25: sensory-shuffle control (2026-11-24)

**What it tests.** Whether the flocking uses the *correct, current* view of the actual neighbours, not merely "some images arriving". Each fly in group A is fed the panorama recorded from the same fly index and time step of a *different* group B (layout seed + 1, cyclic). The images look right (same statistics, same kind of flies) but are not about its own neighbours. Same trained readout, same layouts. TAUGHT setting; nothing here is a strict-goal result.

**Plain language.** Blind removes vision altogether. Shuffle keeps vision but gives it the wrong scene. If flocking survived the shuffle, the brain would only be reacting to "something is out there", not to where its neighbours are.

## Result (measured; `results/shuffle-step23-real-s3.json`, script `scripts/shuffle_control.py`)
Real wiring, saved readout `step23-real-s3` (DAgger seed 3), layouts 100-111, 10 flies, 400 decisions.

| Condition | Mean polarization (12 layouts) |
|---|---|
| Intact | 0.726 (sd 0.146) |
| **Sensory shuffle** | **0.321** (sd 0.120) |
| Blind (earlier run, same readout) | 0.233 |
| Chance, 10 flies | 0.28 |

Shuffled was lower than intact on all 12 layouts (drops 0.07 to 0.58, median about 0.4). Shuffled 0.32 is near chance (0.28) and about 0.09 above blind, within layout noise (sd 0.12).

## Caveats
- **One readout** (seed 3) and the development layouts 100-111, not the fresh test layouts. A check on the plumbing, not a final result. Seeds 2 and 4 were not run (about 40 min each).
- **Intact mean differs from the earlier score of this readout** (0.726 here vs 0.706 in `step23-real-s3.json`). I did not find the cause; probably run-to-run nondeterminism on the Apple GPU. It is a reminder that identical runs are not bit-identical; keep repeats.
- Donor groups were chosen cyclically inside layouts 100-111, so donors are real flocking groups driven by their own steering, not random movies.
- The shuffled fly ends slightly above blind: shuffled flies still steer on structured images, which differs from the near-straight blind flies. That difference is small and not a claim.

## Not done in step 2
- **Random sparse reservoir control**: generator built and checked at full size (step 24), but training a readout on it is a full DAgger run (about 110 min), part of step 4.
- The rewires have not been trained or scored yet (step 4).
