# Data dictionary

All results are **TAUGHT** flocking in 2D unless a file says otherwise. These tables are rebuilt from `results/` by `scripts/progress.py`.

- `conditions.csv`: one row per damage condition and starting layout. `intact` = fraction left undamaged (1 = untouched). `polarization` = 1 if all flies head the same way (mean after the first 20% of the run); `chance` = random headings (0.282 for 10 flies). `largest_cluster` = share of flies in the biggest group. `nn_mean_mm` = distance to nearest neighbour. `contacts_per_fly_minute` = bumps. `phi_var_late` = variance of polarization in the second half (stability). `phi_pre`, `dip`, `recovery_decisions` = shock runs only (empty recovery = did not recover before the run ended).
- `training.csv`: one row per training round and layout. `heldout_corr` = how well the readout copies the teacher on unseen teacher data.

Per-layout time courses are in `results/subgraph/*.json` (`phi_every10`). Full trajectories are in `runs/` on the Mac (`runs/subgraph/` is not on GitHub).
