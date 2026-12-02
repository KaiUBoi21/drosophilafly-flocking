# 2D protocol, fixed before layouts 200+ were used (written 2026-12-02 about 00:35)

**Label: TAUGHT flocking.** Teacher LocalBoids (our modification), alignment gain 12. Fly brain sees pixels only. Weights frozen; only a linear readout is fitted.

| Setting | Value |
|---|---|
| Group | 10 flies, 400 decisions (20 s), wrap-around floor |
| Readout | 708 motor neurons + 1,500 most active other Trunk neurons, last 4 decisions |
| Fit | weighted ridge, label weight 30, **lambda fixed at 100 for every graph**, DAgger teacher share 0.5, 0.25, 0, 0 |
| Development layouts (pilot gate) | 100-111 |
| Damage and comparison layouts | 200-211 |
| Pilot gate | real wiring mean polarization >= 0.43 on layouts 100-111 |
| Damage ownership | a connection belongs to the region of its **sending** neuron |
| Level | fraction left intact; sets are nested across levels; damage seed 20261202 |
| Silence | damaged neurons send nothing; silenced photoreceptors get no image; no re-normalising |
| Rewire | degree-preserving swaps among the damaged connections only; weights stay with the sender |
| Retraining after damage | none |
| Retained flocking | R = (damaged - blind) / (intact - blind) |
| Formation success (initial pick) | share of layouts with mean polarization >= 0.5 |
| Shock (initial picks) | 50% of photoreceptors masked, decisions 200-239; recovered = >= 0.9 of earlier polarization for 10 decisions |

Not yet fixed: collapse threshold, the RQ1 endpoint run on layouts 200-239, everything in 3D.

## Amendment 1 (2026-12-02 02:30, written before any result on layouts 200-211 was seen)

**Pilot result:** final polarization 0.432 on layouts 100-111, gate 0.43: a pass by 0.002. But the readout barely copies the teacher (held-out correlation 0.025, error 0.463, worse than the do-nothing 0.447; the old readout reached 0.43 correlation), and rounds swung between 0.20 and 0.46. One layout set cannot carry that.

**Added confirmation:** score the Trunk readout intact and blind on layouts 200-211. It is used for the damage study only if intact >= 0.43 **and** intact - blind >= 0.20. Otherwise use the fallback decided on 2026-11-27: the old readout (`step23-real-s3`: motor neurons plus the 1,500 most active neurons anywhere), with its read neurons spared from damage, and report H2 as weaker.

**If the fallback applies**, also train the old recipe on the first degree-preserving rewire (`rewire_00`, DAgger seed 2, lambda 100) for RQ1, comparable with the real-wiring seeds on layouts 100-111.

This amendment was made by Claude during the unattended run, under the user's go-ahead; the user has not reviewed it yet.
