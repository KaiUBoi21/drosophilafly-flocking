# Fly-flocking project debrief

**Last updated 2026-12-02 (after step 26; nothing running).** Newest work: the Step 26 section near the end and `paper/MORNING-REPORT.md`. The section below dates from 2026-11-01. Written for a person or AI picking the project up cold. Rules and layout live in `../CLAUDE.md`; the overview in `README.md`; each experiment has its own write-up in `docs/`.


## Current standing (2026-11-01, merged from the former notes.md)

### Have we flocked?
**Yes, in the taught setting, with caveats.** The frozen real fly connectome, reading only pixels, reaches mean polarization **0.75** over three training (DAgger) seeds, each scored on 12 starting layouts. Chance is 0.28. A plain image network still does better (0.93-0.97).

| Run | Polarization (12 layouts) | Held-out corr |
|---|---|---|
| Real wiring, weighted, DAgger seed 2 / 3 / 4 | 0.77 / 0.71 / 0.78 (mean 0.75) | 0.40 / 0.43 / 0.44 |
| Rewired, same regularization (seed 2) | 0.605 | 0.40 |
| Rewired, validation-chosen regularization (seed 2) | 0.58 | 0.25 |
| Blind (cannot see others), all runs | 0.23 | n/a |
| Real wiring, unweighted (two seeds) | 0.52 / 0.53 | 0.42-0.50 |
| Rewired, unweighted | 0.23-0.28 | 0.04-0.17 |

### What it is
- **Taught** flocking (main goal). Teacher `LocalBoids` (ours, not published): Parker's Boids constants, but neighbours within 20 mm only and alignment gain 12.
- Frozen connectome (165k neurons, weights untouched). Input: 64x32 panorama, pixels only. Readout: ridge on 708 motor + 1,500 interior neurons, last 4 decisions. DAgger, 4 rounds.
- New ingredient: weighted loss, weight 1 + 30 x (|steering command| / sd), so large commands (where alignment shows) count more.
- 10 flies, 400 decisions per run. Layouts 100-111.

### What we can claim
- Taught flocking from pixels with the frozen fly connectome, clearly above chance, reproduced over three DAgger seeds.
- Blind flies fall to chance, so the flocking uses what the flies see.
- Real wiring beats lambda-matched rewired wiring by about 0.15 (se 0.06, higher on 9 of 12 layouts).

### What we cannot claim yet
- Strict flocking (nothing taught): not attempted.
- A solid wiring effect: only one rewired run (seed 2); weighting alone lifts the scrambled wiring to 0.605, so most of the gain is the weighting.
- Matching a plain network (0.93-0.97).
- Anything about other group sizes or other layout sets (not tested).
- Anything about the true alignment weight or the weight strength (30 was not scanned).
- That the modified teacher is acceptable: the group has not been asked.

### Why it was not flocking before (short)
1. Squared-error imitation ignores the small alignment part of the steering command. Fixed in the teacher (gain 12, 20 mm view); a plain CNN then flocks.
2. The frozen brain's match to the teacher caps near 0.58 whatever the input, readout or delay.
3. Training the connectome's own weights (street recipe 0.03-0.05, curriculum 0.16) did not work.
4. Weighting the loss toward large commands made the readout pay attention to alignment: polarization 0.53 -> 0.75.
Correlation with the teacher does not predict flocking (0.40 correlation flocks better than 0.46).

### Open questions / next steps
1. Rewired runs for DAgger seeds 3 and 4 (about 110 min each) to put an error bar on the wiring effect.
2. Weight strength scan (10, 100) and weighting by the true alignment part (offline 0.62 vs 0.60).
3. Ablations: gain 12, DAgger, weighting, one at a time.
4. Score saved readouts on 30+ new layouts and on 5 and 20 flies (minutes, no retraining).
5. Update the talk script with the three-seed numbers.
6. Strict goal (bonus).

### Caveats
Taught, modified teacher, 10 flies, one layout set, proxy weight. The blind result (0.233 in every run, identical to 8 digits) is a straight-line baseline: blind flies steer almost straight, so it equals the starting-layout polarization.

Last runs: step 22 (`results/step22-*.json`), step 23 (`results/step23-*.json`, `blind-step23-*.json`). Nothing is running.

Research design for the next phase: `research-design-DRAFT.md`.

## The short version

Question: can a neural network built from the real fruit-fly connectome (Janelia MaleCNS, 165k neurons) learn to flock from pixels alone, even though real flies do not flock? Main goal (user decision 2026-10-18): flocking may be **taught** (a teacher with true positions shows the steering; the fly brain imitates from its own 64x32 panorama), and the real wiring is later compared with rewired wiring and a plain network.

**Status (2026-11-01): the frozen real connectome now flocks from pixels in the TAUGHT setting: polarization 0.75 mean over 3 DAgger seeds (0.77 / 0.71 / 0.78; chance 0.28; blind 0.23; lambda-matched rewired 0.605; unweighted 0.53). Weighting the loss gives most of the gain, real wiring adds about 0.15 (one rewired seed). See Steps 22-23 at the end and `notes.md`. The older history follows.** Earlier status: learning improves with training, no flocking yet. Pilots 1-5 (about 3.3 h of compute) ended with held-out correlation to the teacher near 0. **Pilot 6 (textbook Boids teacher, learning rate 0.03) reached 0.40 on held-out groups and beat do-nothing error (0.385 vs 0.442), explaining about 13% of the teacher's variation; a plain image network explains 89%.** In the closed loop the taught flies are barely above chance (polarization 0.35 vs 0.28, no grouping). **Pilot 7 (same recipe, 4x longer, 1,200 steps) reached 0.58 held-out correlation and error 0.293 (about 34% explained); closed loop still at chance (polarization 0.30 vs 0.28, largest group 0.35).** **Step 4 (3 DAgger rounds, 12 student-driven groups, about 2 h): held-out correlation 0.63, polarization still at chance (0.27), but flies now clump (largest group 0.75 vs 0.33) with about 7 bumps/fly/min.** **Step 4b/4c (plain image network through the same DAgger loop, about 3 min each): a 1-frame network that copies the teacher at correlation 0.95 also ends clumped (largest group 0.97), polarization at chance; a 4-frame network sometimes aligns (polarization 0.54 at round 4, 0.28-0.39 in other rounds), noisy.** **Step 4d (4-frame plain CNN, 5 seeds x 12 rounds): polarization 0.35-0.40 in late rounds in every seed (chance 0.28): small, real, no climb ([doc](docs/step4d-seeds.md)). Step 5 (frozen connectome as reservoir + ridge readout on 2,208 neurons x last 4 decisions, minutes to fit): held-out correlation 0.72 (backprop got 0.63); closed loop polarization 0.35 over 12 layouts vs 0.30 for rewired wiring, within noise ([doc](docs/step5-reservoir.md)). Closed-loop scores are very noisy (same policy 0.44 vs 0.32 on 3 layouts).** **Step 6: raising the alignment weight (LocalBoids, our modification) makes a plain 4-frame image network flock from pixels (polarization 0.93-0.97, chance 0.28; one seed) ([doc](docs/step6-why-clumping.md)). Step 7: the same teacher with the frozen fly brain reaches only 0.58 correlation and closed-loop polarization 0.35 (measured) / 0.58 (rewired), noisy; the cap comes from the brain's features, not the readout (MLP, delays, gain, neuron count all tested) ([doc](docs/step7-reservoir-ceiling.md)).** **Step 8 (backprop 1,200 steps + 3 DAgger rounds on the LocalBoids teacher, about 3.5 h): held-out correlation 0.10-0.12, polarization at chance (0.27-0.35); backprop could not learn this stronger-alignment teacher ([doc](docs/step8-backprop-local.md)).** **Step 9-10: the frozen-brain readout reads the alignment part of the command (0.63) better than cohesion/separation (0.45); more neurons (8,708) do not help. Reservoir + DAgger on LocalBoids gain 12: polarization 0.52 over 12 layouts (sd 0.22, chance 0.28), best brain result, not reliable flocking, no rewired control yet ([doc](docs/step10-reservoir-g12.md)).** **Step 11: no input variant (gain, motion drive, random signs) beats the 0.58 offline ceiling; learning curve says underfit by information ([doc](docs/step11-input-variants.md)). Step 12-13: gain 24 fails (corr 0.05); REWIRED control at gain 12: polarization 0.28, sd 0.14 over 12 layouts = chance, vs 0.52 for the real wiring; held-out corr 0.04-0.13 vs 0.42-0.50 ([doc](docs/step12-13-controls.md)). Repeat of the real wiring (DAgger seed 2): 0.53, sd 0.26, corr 0.44-0.50, so 0.52 reproduces (same demos and brain, only DAgger layouts differ). Rewired repeat: 0.23, sd 0.12, corr 0.06-0.17. So real 0.52/0.53 vs rewired 0.28/0.23 (chance 0.28): the gain-12 result depends on the real wiring in this setup (same demos/brain; only DAgger layouts vary). No blind or random-reservoir controls yet.** **Steps 14-17 (night of 28-29 Oct): nothing beats the 0.58 ceiling. Information is in interior neurons (motor neurons alone: 0.27); trainable conv front-end through the brain (hybrid) did not learn or got worse; CNN+brain gives the CNN's 0.80 with or without the brain; a second mirrored brain copy: 0.60 vs 0.58, noise ([doc](docs/step14-17-hybrid-and-ceiling.md)). Step 18: alignment gain 16 fails too (corr 0.05-0.07, polarization at chance), so gain 12 is a narrow sweet spot (6: 0.35, 12: 0.52/0.53, 16 and 24 fail).** **Steps 19-21 + blind control (night of 29-30 Oct): street-recipe training of all connectome weights does not learn (corr 0.03-0.05); curriculum from the textbook-teacher brain reaches only 0.16; a linear pixel readout reaches polarization 0.45-0.47 (brain 0.52-0.53, inside noise); the blind control (flies cannot see each other) is 0.23, so the 0.5 comes from seeing others ([doc](docs/step19-21-street-recipe-references.md)).** (Superseded: steps 22-23 below flock at 0.75, taught.)

## What exists and works

- **World** (`flocking/world.py`): 2D wrap-around arena, constant speed, steering only, 50 ms decisions, oval flies, 330-degree 32x64 panorama; flies see pixels only. Metrics (`metrics.py`): polarization (chance 0.52 / 0.28 / 0.16 for 3 / 10 / 30 flies), largest group, milling, nearest neighbour, bumps. `tests/test_world.py`: 11 checks pass.
- **Teachers** (`flocking/agents.py`), all given true positions unless noted:
  - `Boids`: our own loose Reynolds-style rules, hand-picked weights. Flocks (polarization 1.0). **Not a published parameter set.** Used in pilots 1-3.
  - `Couzin`: Couzin et al. 2002 zonal model, equations checked against the paper ([teacher doc](docs/step3-teacher.md)). Chosen setting: zone widths 6 and 4 body lengths, turn limit 100 deg/s. 10 flies: polarization 1.00, 90% in one group, 0 bumps. Used in pilots 4-5.
  - `BastienRomanczuk`: vision-only model, eq. 4 of the 2020 paper, computed from the fly's own pixels. **Does not align in our constant-speed world** (polarization at chance for every setting tried); the paper's speed equation is missing ([doc](docs/step3-teacher-br.md)).
  - `RandomWalker`, `VisualMass` (hand-made pixel rule): controls/references.
- **Brain** (`flocking/brain.py`): `FlockPolicy` (street connectome, centred readout, contrast eye); options `retina=True` (each photoreceptor reads the pixel at its real eye column; `flocking/retina.py`), `uniform_signs`, `trainable_readout`. Photoreceptor placement: 3,971 of 4,114 placed, all on the correct eye half.
- **Training** (`flocking/teach.py`, `scripts/run_step3_pilot.py`): imitation, windows of consecutive decisions, brain state carried. DAgger is **not yet built** for flocking (`collect_demos` can record student-driven groups with teacher labels; the round loop is missing).

## Results so far (all label TAUGHT; imitation only)

| Run | Change | Held-out correlation with teacher | Notes |
|---|---|---:|---|
| Pilot 1 | street settings, Boids | 0.00 | output pinned at full lock after one step ([doc](docs/step3-pilot.md)) |
| Pilot 2 | contrast eye, lr 0.01 | 0.01 | stable; learned only to steer quietly ([doc](docs/step3-pilot2.md)) |
| Learnability | plain networks, Boids | image net 0.84 | 70% explained from 1 frame; dense nets 3% ([doc](docs/step3-learnability.md)) |
| Pilot 3 | + retinotopic eye map | -0.002 | worse error than pilot 2 ([doc](docs/step3-pilot3.md)) |
| Learnability | plain networks, Couzin | image net 4 frames 0.62 | 37% explained; 1 frame only 4%: Couzin needs motion |
| Pilot 4 | Couzin teacher, uniform signs | 0.00 | ([doc](docs/step3-pilot4.md)) |
| Diagnostics | frozen brain, linear/MLP readout | 0.22 linear, 0.07 MLP | pixels do reach motor neurons (as much as raw pixels linearly); MLP probe inconclusive ([doc](docs/step3-diagnose-readout.md), [doc](docs/step3-probe-nonlinear.md)) |
| Pilot 5 | + trainable readout | 0.001 | identical to pilot 4; loss plateau 0.085-0.09 vs do-nothing 0.029 ([doc](docs/step3-pilot5.md)) |
| Overfit test | 4 fixed sequences, lr 0.003/0.01/0.03 | n/a | training path works; loss falls about 7x; **larger lr better**, so pilots' lr 0.01 was probably too low ([doc](docs/step3-overfit-test.md)) |
| Pilot 6 | **ParkerBoids teacher, lr 0.03** (retina, uniform signs, frozen readout) | **0.40** | first learning: held-out error 0.385 < do-nothing 0.442; closed loop polarization 0.35 (chance 0.28), no grouping ([doc](docs/step3-pilot6.md)) |
| Pilot 7 | **same as pilot 6, 1,200 steps** | **0.58** | held-out error 0.293 vs do-nothing 0.442 (34% explained); closed loop polarization 0.30 (chance 0.28), no grouping ([doc](docs/step3-pilot7.md)) |
| Step 4 | **DAgger, 3 rounds** from pilot 7 (beta 0.5/0.25/0) | **0.63** | error 0.276; closed loop polarization 0.27 (chance 0.28), largest group 0.75 (was 0.33), bumps about 7 ([doc](docs/step4-dagger.md)) |
| Step 4b/4c | **plain CNN, same DAgger loop** (1 frame / 4 frames) | 0.96 / 0.96 | 1 frame: polarization 0.24-0.31, largest group 0.97; 4 frames: polarization 0.28-0.54 (noisy), largest group 0.98 ([doc](docs/step4b-plain-dagger.md)) |
| Step 4d | plain CNN 4 frames, 5 seeds, 12 DAgger rounds | 0.96 | polarization late rounds 0.35-0.40 (chance 0.28), one clump ([doc](docs/step4d-seeds.md)) |
| Step 5 | **frozen connectome + ridge readout** (4 delays), 4 DAgger rounds, measured vs rewired | 0.72 / 0.70 | polarization 0.35 vs 0.30 on 12 layouts (noise sd 0.13); clumps; not separable ([doc](docs/step5-reservoir.md)) |

## What we know and don't

- Known: a plain network that imitates at 0.95 also fails to flock through the same DAgger loop (1 frame), so imitation quality alone is not the limit; motion (4 frames) may be what alignment needs. DAgger (step 4) gave little extra imitation and no alignment; the student learned to clump, not flock. Pilot 7 shows more training helps (0.40 -> 0.58, loss still falling slowly) but imitation alone gives no flocking in the closed loop. Pilot 6 showed the connectome can learn part of a position-based flocking teacher from pixels (0.40); the world and controls behave; Boids/Couzin flock; the pixel task is learnable by a plain image network; the connectome can be trained (it fits a few examples); changing the input map, input signs, teacher or readout did not change the failure.
- Not known: why the fly brain does not generalise to new groups. Untested ideas: window 16 as in the street recipe, even longer training, the student's own-state errors (DAgger), the task depends on motion/small blobs (a fly covers about 2.4% of the view), only edge gains train.
- (Updated 2026-11-01) Shown, taught only: the frozen fly wiring + weighted ridge + DAgger flocks (0.75 over 3 seeds) and beats lambda-matched rewired by about 0.15 (one rewired seed). Not shown, must not be claimed: strict flocking; that it matches a plain network (0.93-0.97); a firm wiring effect (needs more rewired seeds).

## Decisions and where the user stands

- 2026-10-18: main goal is taught flocking; bonus goal is strict (no flocking taught). Keep the two labelled.
- 2026-10-22: user wants the teacher to be a **published, previously studied flocking model**, so the fly can be adapted to a known scenario. Couzin 2002 chosen; Bastien-Romanczuk tried (no alignment without speed control); **textbook Reynolds Boids with Conrad Parker's published constants** (cohesion 1/100, separation within 100 units, alignment 1/8) implemented as `ParkerBoids` (`r_sep` 4 mm): flocks at 10 flies (polarization 0.95, 0 bumps; fails at 30) and is by far the easiest to learn from pixels (plain linear 1-frame readout explains 51%, image net 89%) ([doc](docs/step3-teacher-parker.md)). Labels are strong (spread 0.64, a third at full lock).
- The user is frustrated by repeated identical failures; prefer a ladder of simpler teachers and decisive checks over one-variable-at-a-time 40-minute pilots.
- A long run with DAgger (1,200 steps at window 16, about 2-2.5 h, then DAgger rounds, about 15 min of collection each) is planned only once the brain shows it can learn something.

## Next steps (in order)

1. (Done) Teacher comparison: ParkerBoids chosen as the easiest published-constants teacher.
2. (Done, passed) Pilot 6.
3. (Done, half passed) Pilot 7: correlation 0.58 (bar met); closed-loop polarization 0.30 (bar not met).
4. (Done, no flocking) DAgger rounds built (`collect_dagger`, `scripts/run_step4_dagger.py`) and run: imitation +0.05, clumping but no alignment.
4b. (Done) Plain network through the same loop: also clumps, no alignment with 1 frame; the loop alone does not give flocking, and 4 frames show possible alignment.
4c. (Done, step 4d) 4-frame effect is real but weak (0.35-0.40).
4d. (Done, step 5) Fly brain given motion via delayed states with a frozen-reservoir ridge readout; rewired control run; blind and random-walker controls and random-ESN not yet.
4f. (Steps 22-23 done.) **Newest next steps:** rewired runs for DAgger seeds 3 and 4 (about 110 min each, lambda 100); scan weight strength (10/100) and weight by the true alignment part; ablations (gain 12, DAgger, weighting one at a time); score saved readouts on 30+ layouts and other group sizes; then the strict goal. 4e. (Steps 6-8 done, see above.) **Older ranked list:** (0) rewired + random-ESN controls and 2-3 seeds of the gain-12 reservoir run (about 100 min each), more layouts; then (a) intermediate teacher: ParkerBoids with alignment gain 2-3 (learnable by the brain in pilot 7, may flock once DAgger'd); (b) train a readout on the brain then fine-tune; (c) window 16, lr 0.04 as in the street recipe. Also: supervised neuron selection / far more recorded neurons, or backprop on LocalBoids with DAgger (hours); then random-ESN and blind controls. Older list: find why good imitators clump instead of flock (closed-loop error build-up); more layouts per score (noise sd 0.13); random-ESN and blind controls; then Couzin.
5. Bonus (strict) steps 4-6 in `README.md`.

## Working rules to remember

**After every run or finished step, update this debrief** (results table, what we know/don't, next steps, last-updated date) in addition to the step's `docs/` write-up. User instruction, 2026-10-23.

Ask before anything over about a minute or that moves/overwrites files; report estimates as estimates; write a doc per step (`docs/stepN-*.md`, link from README); always run on `--device mps`, one GPU job at a time, `caffeinate -i`; never mix taught results into strict claims; no pandas (use pyarrow). Python: `../fly-self-driving/.venv/bin/python`.


## Step 22: weighted alignment (2026-10-31, nothing running)
Weighted ridge (weight 1 + 30*|label|/sd), gain-12 teacher, DAgger seed 2, 12 layouts: real wiring polarization **0.77** (sd 0.12, corr 0.40), rewired 0.58 (sd 0.14), blind 0.23, unweighted real 0.53. Real beats rewired by 0.19 (se 0.05, 10/12 layouts). Caveats: single seed (needs --seed 3 repeat), lambda differed (100 vs 1e5), proxy weight, taught/modified teacher. See docs/step22-weighted-alignment.md.


## Step 23: repeats (2026-11-01, nothing running)
Weighted-ridge real wiring, DAgger seeds 2/3/4: **0.768 / 0.706 / 0.784** (mean 0.753, 12 layouts), corr 0.40-0.44. Blind 0.233 (all runs). Rewired matched (lambda 100, seed 2): **0.605**, corr 0.40; real - rewired +0.16 (se 0.06, 9/12 layouts). Verdict: reproduces; weighting gives most of the gain, wiring adds ~0.15 (one rewired seed). Seed 5 skipped. See docs/step23-repeats.md.


## Step 24: rewire ensemble (2026-11-24)
Research design changed (see `slides/plan-3slides-2026-11-24.md`): RQ1 main (does wiring beyond degree help flocking; decision rule: real first of 21 in >=90% of bootstraps AND +0.10 over the rewire mean), RQ2 secondary (robustness and recovery under a 50% vision shock, T=40, k=10 decisions). Built and verified 20 degree-preserving rewires (`rewires/`, `docs/step24-rewires.md`): degrees, duplicates and self-loops exact; 0.59% of original edges remain; reciprocity 29.9% -> 0.52%; sensory-to-motor hops 2.96 -> 1.5. No flocking run yet with these graphs. Old rewired figure (0.605) used the earlier non-degree-preserving scramble.


## Step 25: sensory shuffle (2026-11-24, nothing running)
Readout step23-real-s3, layouts 100-111: intact 0.726, each fly shown another group's panorama 0.321 (chance 0.28, blind 0.233); lower on 12 of 12 layouts. One readout, development layouts, intact mean differs from earlier 0.706 (unexplained, likely GPU nondeterminism). Random sparse reservoir: generator built (`flocking/rewire.py`), readout not trained. Next: freeze protocol, generate layouts 200-239, RQ1 runs (real 3 seeds + 20 rewires). `docs/step25-sensory-shuffle.md`.


## Step 26: subgraph tools and first 2D runs (2026-12-02)
All TAUGHT, 2D, paper due 2026-12-31 (log: `paper/paperprogresstrack.md`).

| Run | Layouts | Polarization |
|---|---|---|
| Trunk-only readout, real wiring (pilot, gate 0.43) | 100-111 | 0.432 (corr 0.025) |
| same, confirmation: intact / blind | 200-211 | 0.580 / 0.323 |
| Trunk-only readout, rewire_00 | 100-111 | 0.681 (corr 0.42) |
| same: intact / blind | 200-211 | 0.705 / 0.323 |
| Damage on real wiring (6 conditions, incl. vision/brain silence 75% intact) | 200-211 | 0.19-0.33, all at or below blind; shock 0.554; table in `paper/MORNING-REPORT.md` |

**Know:** tools work end to end; training about 115 min, scoring 19.5 min per condition. Whole-graph rewiring raises Vision input to the read Trunk neurons from 0.15% to 44%, so real-vs-rewired with this readout is confounded. Full rewiring damage drives the readout to full lock. Vision shock too weak/early.
**Don't know:** how the real-wiring Trunk readout flocks with near-zero teacher correlation; whether region-kept rewires differ from real.
**Next:** user decides the rewire definition (prototype `scripts/make_block_rewire.py`), whether to recalibrate signals after damage, and 2D+3D vs 3D only; review protocol amendment 1; then build 3D.
