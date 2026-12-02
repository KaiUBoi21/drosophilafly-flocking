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
