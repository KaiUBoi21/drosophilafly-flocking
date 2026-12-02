# Morning report, 2026-12-02

All flocking here is **TAUGHT** (a teacher that sees true positions shows the way; the fly brain sees pixels only). Everything is 2D.
"Polarization" = how aligned the 10 flies are, 0 to 1. Chance is about 0.28.

**All computing stopped at 07:59.** Pilot finished 02:25.

## The short version
1. The 2D machinery for the damage study is built and ran end to end overnight.
2. The new readout (steering read only from nerve-cord neurons) **barely passed the pilot** and then **passed a second check** on new starting layouts: 0.58 with sight, 0.32 blind.
3. **The first rewired brain flocked better than the real one** (0.71 vs 0.58). Do not report this as a finding yet: our rewiring method wires the eyes almost directly to the neurons we read, so the comparison is unfair.
4. **Damage made flocking collapse** in every condition run, even the mild ones. Part of that is the fixed readout being pushed out of range, not necessarily the loss of a "flocking circuit".

## Results

### Real wiring vs one rewired wiring
| | Real | Rewired (1 graph) |
|---|---|---|
| Pilot layouts 100-111 | 0.432 | 0.681 |
| New layouts 200-211, with sight | 0.580 | 0.705 |
| New layouts 200-211, blind | 0.323 | 0.323 |
| What sight adds | +0.26 (higher on 12 of 12) | +0.38 (higher on 11 of 12) |
| How well the readout copies the teacher (0 to 1) | 0.03 | 0.42 |

Rewired minus real on layouts 200-211: +0.126, standard error 0.066, rewired higher on 9 of 12. One rewired graph and one training run each, so this is weak evidence either way.

### Why that comparison is unfair
| Neurons being read | Real | Rewired, whole graph | Rewired, regions kept apart (prototype) |
|---|---|---|---|
| Share of their input coming straight from vision neurons | 0.15% | 44% | 0.18% |

In the real fly, eye signals reach the nerve cord through the central brain. Shuffling all connections at once creates millions of shortcuts. So "rewired is better" may only mean "eyes wired straight to the output is easier to read". This also explains why the readout copies the teacher far better on the rewired graph.

### Damage on the real wiring (layouts 200-211, no retraining)
| Condition (% = left intact) | Layouts | Polarization | R | Change from undamaged (standard error) | Full lock |
|---|---|---|---|---|---|
| blind | 12 | 0.323 | 0.00 | -0.257 (0.048) | 0% |
| brain rewire 0 | 12 | 0.330 | 0.03 | -0.249 (0.050) | 100% |
| brain silence 0 | 12 | 0.214 | -0.42 | -0.365 (0.057) | 4% |
| brain silence 75 | 12 | 0.244 | -0.31 | -0.336 (0.055) | 59% |
| intact | 12 | 0.580 | 1.00 |  | 1% |
| shock | 12 | 0.554 | 0.90 | -0.026 (0.021) | 1% |
| vision rewire 0 | 12 | 0.189 | -0.52 | -0.390 (0.048) | 99% |
| vision silence 50 | 12 | 0.231 | -0.36 | -0.348 (0.045) | 0% |
| vision silence 75 | 12 | 0.280 | -0.17 | -0.300 (0.056) | 7% |

**Vision shock** (half the eye cells blanked for 2 s, undamaged brain, 12 layouts): polarization before 0.487, lowest afterwards 0.453; met the recovery rule in 12 of 12 layouts (median 0 decisions after the shock ended).

**What this does and does not show.** Every damage condition finished so far, including the mild 75%-intact silencing of vision or brain, dropped flocking to the blind level or below. We therefore have no graded curve yet. The shock result is not informative: the flock was still forming when the shock hit (polarization about 0.5 and rising), so it never fell far enough to "recover". Undamaged runs end near 0.70, shocked runs near 0.64. The shock needs to come later, be stronger, or both.

How to read it:
- **R** = share of the sight-given flocking that is kept: 1 = as good as undamaged, 0 = same as blind.
- **R below 0** means worse than blind. Blind flies here just keep their starting headings (their alignment never changes), so any damage that makes flies turn differently from each other ends up below blind.
- **Full lock** = share of time a fly turns as hard as it can. Near 100% means the readout has been pushed out of its working range.

## What I decided without you (please check)
1. **Second check before using the new readout.** The pilot passed by 0.002 (0.432 vs the 0.43 gate), so I required a second pass on new layouts. Written down before seeing those results: `protocol-2D.md`, Amendment 1.
2. **Added a blind run for the rewired graph**, because a rewired result means nothing without its own blind control.
3. **Reordered the damage runs at 07:01** to do the 75%-intact levels earlier, after seeing that the heavy ones all collapsed. The levels themselves are unchanged.
4. **Held three notes back from GitHub** because they name another person: `research-design-DRAFT.md`, `research.md`, `slides/plan-3slides-2026-11-24.md`. The repository is **public**. I could not text-search the slide files in `slides/` (they were pushed), and `results/step4-dagger.json` contains a folder path from this Mac.

## Decisions I need from you
1. **How should "rewired" be defined?** My recommendation: shuffle connections only within the same region-to-region group (vision to brain with vision to brain, and so on). Every neuron keeps its number of inputs and outputs, and the eyes are not short-circuited to the output. The prototype is `scripts/make_block_rewire.py` (builds a graph in under a minute; not trained). This changes the plan agreed on 11-27, so it is your call, and probably your group's.
2. **The new readout flocks without really copying the teacher** (0.03). We do not know how. Until we do, I would not build a strong claim on it.
3. **Damage may be too harsh for a fixed readout.** One option is to re-measure each signal's average and spread after damage while keeping the fitted weights. That changes the protocol and should be decided before running more.
4. **3D:** not started. Confirm whether the paper needs 2D and 3D, or 3D only.

## Suggested next steps
1. Decide item 1, then train the real wiring and a few region-kept rewires side by side (about 2 hours of GPU time per training run).
2. Look at what the nerve-cord readout is actually doing (turning behaviour against what the flies see).
3. Start the 3D world (code work, no GPU needed at first).

## Time and cost measured
- One training run: about 115 minutes. One scoring condition (12 layouts): about 19.5 minutes.
- 20 rewired graphs would be about 38 hours of training alone.

## Where everything is
| What | File |
|---|---|
| Live progress page (open in a browser) | `paper/progress.html` |
| Same, as text | `paper/PROGRESS.md` |
| Running log for the paper | `paper/paperprogresstrack.md` |
| Fixed settings | `paper/protocol-2D.md` |
| Raw numbers | `paper/data/` and `results/` |
| Position and heading of every fly in every scored run | `runs/subgraph/` |
| Graphs | `paper/figures/` |
| What was built | `docs/step26-subgraph-tools.md` |

## What was not done
- **Damage runs not finished** (would have run past 8:05): vision rewire 75, brain rewire 75; vision rewire 50; brain silence 50; brain rewire 50; vision silence 25; vision rewire 25; brain silence 25; brain rewire 25; shock on the rewired graph.
- Only 1 of 20 rewired graphs trained; the random sparse graph not trained; one training seed throughout.
- 3D not built. Paper text not started.
- The final test layouts 200-239 are partly used: 200-211 have now been seen.

All computing stopped at **07:59**. The jobs are resumable: finished conditions are saved and will be skipped.
