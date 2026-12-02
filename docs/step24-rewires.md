# Step 24: the degree-preserving rewire ensemble (RQ1 null) — 2026-11-24

**What was built.** 20 rewired copies of the cleaned MaleCNS graph, made by directed double-edge swaps, plus the code and checks. This is the null group for RQ1 ("does the real wiring beat the same neurons wired differently?"). No flocking was run in this step; nothing here is a flocking result.

## Plain-language version
A connection is an arrow from one neuron to another with a strength. A *double-edge swap* picks two arrows, A→B and C→D, and re-points them to A→D and C→B. Every neuron still has the same number of incoming and outgoing arrows, so the graph keeps its hubs and its density, but *who talks to whom* is scrambled. Each strength stays on its arrow (it "travels with the edge"; Kai's choice). Doing this about 10 times per arrow leaves almost no original connections. Proposals that would create a duplicate arrow or a self-loop, or touch one of the 101 existing self-loops, are rejected.

## Settings (all fixed before the run)
- 10 swap attempts per edge (about 256 million per graph); 20 rewires, seeds 1000-1019.
- Rejections: same slot, same source or same target (no-op), existing self-loop in either slot, new self-loop, duplicate edge. About 98.65% of proposals were accepted.

## Results (measured; `rewires/summary.json`, per-graph `rewires/rewire_XX.json`)
| Check | Original | 20 rewires |
|---|---|---|
| In-degree and out-degree of every neuron | - | identical in all 20 |
| Duplicate edges | 0 | 0 in all 20 |
| Self-loops | 101 | 101 in all 20 |
| Original edges still present | 100% | 0.584-0.591% |
| Reciprocal edges (A→B and B→A both present) | 29.9% | 0.515-0.521% |
| Mean hops, sensory → motor neurons | 2.96 | 1.49-1.57 |
| Per-neuron total input strength, correlation with original | 1 | 0.797-0.800 |
| Two rewires with the same target on a given edge | - | 0.002% (they are distinct graphs) |
| Time per graph | - | about 40 s (compiled C, `flocking/rewire_swap.c`) |

Mixing (graph 0): the share of edge slots still unchanged falls 13.9% → 1.9% → 0.27% → 0.04% → 0.007% after 1-5 attempts per edge and is flat by 6, so 10 is well past what is needed.

## What it means, and the caveats
- The null is **valid and reproducible**: it keeps degrees and the strength distribution exactly, and removes almost all specific wiring.
- **It removes more than "wiring pattern".** Reciprocity falls from 30% to 0.5% and sensory-to-motor paths get about half as long. A real-vs-rewired gap therefore cannot say *which* property matters. State this in the paper.
- **Input strength per neuron is not preserved** (correlation 0.80), because weights travel with edges and targets change. That is the consequence of the "travel" choice.
- Storage: only the new target of each edge slot is saved (`rewires/rewire_XX_post.npy`, int32); sources and weights come from the original graph. 1.9 GB total. `flocking/rewire.py` rebuilds a graph dict with `graph_from_edges`.
- Tests: `tests/test_rewire.py` (toy graph: degrees, no duplicates, self-loops kept, reproducible by seed) passes.
- **Not yet done:** training and scoring a readout on each rewire (step 4). The existing "rewired" results (0.605) came from the old non-degree-preserving scramble and are not part of this ensemble.

## Also added: random sparse reservoir generator
`rewire.random_sparse_edges` makes a graph with the same number of neurons and edges, endpoints uniformly random, weights shuffled from the real ones. Checked at full size (25,563,197 distinct edges, no self-loops, 21 s; max in- and out-degree about 215, so no hubs). Not yet trained.
