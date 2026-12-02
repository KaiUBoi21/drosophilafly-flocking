# Step 7: the fly-brain reservoir with the LocalBoids teacher, and why it stops at 0.58 (2026-10-26)

**Status: fly brain does NOT flock. Plain network does (step 6).** Label: **TAUGHT**; teacher is `LocalBoids` (local view, alignment gain 6; our modification, not published).

## Step 6 reservoir runs (finished overnight, previously undocumented)
`scripts/run_step6_reservoir.sh`: frozen connectome + ridge readout, 4 DAgger rounds, 12 final layouts (`results/step6-res-*.json`).
- Held-out correlation with teacher: measured 0.58 / 0.58 / 0.59 / 0.56 / **0.26** (round 4); rewired 0.57 / 0.59 / 0.59 / 0.56 / 0.53. (Plain 4-frame CNN on the same teacher: 0.83-0.86.)
- Closed loop, round 4, 12 layouts: polarization **measured 0.35 (sd 0.07), rewired 0.58 (sd 0.21)**; chance 0.28; plain CNN 0.93-0.97. Largest group 0.48 vs 0.63; bumps 4.5 vs 1.6 per fly per minute.
- The measured-wiring round 4 collapsed (held-out error doubled) and the rewired one did better. With sd 0.21 per layout and one seed this is noise, not a result for rewired wiring, but it is certainly no evidence for measured wiring. Neither flocks reliably.

## Why: the brain features cap at about 0.58 (offline tests on cached features, `cache/`, held-out groups 8-9)
- Nonlinear readout does not help: ridge 0.579; one-hidden-layer MLP (3 settings) 0.584-0.588.
- Linear readout of the raw contrast pixels (4 frames) reaches only 0.48, so the brain does add something beyond pixels.
- More delays do not help: 1 delay 0.56, 2: 0.60, 4: 0.58, 8: 0.58 (on a different split, see script).
- More neurons: 1,008 features 0.35, 1,508 0.55, 2,208 0.58: saturating.
- Larger input gain makes it worse (4 train / 2 test groups, 2 delays): gain 1 0.58, gain 20 0.45, gain 300 0.43.
- Ridge shrinkage is not the cause: rescaling predictions by 1.5x or more raises error.
So the limit is the information the frozen wiring passes on (and our eye mapping), not the readout, delays, or gain.

## Not tried (candidates)
Supervised choice of which neurons to record (we pick by variance); recording far more neurons; backprop on this teacher (hours, previous best 0.58 on Parker); a different eye front end.
Scripts: `cache_features.py`, `readout_offline.py`, `pixels_offline.py`, `scaling_offline.py`, `gain_test.py`.
