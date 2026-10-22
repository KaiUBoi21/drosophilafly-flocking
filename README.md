# Fly Flocking: can a fly connectome be made to flock?

Status (2026-10-19): **Steps 1-2 done; step 3 (teaching flocking) in pilots.** World, vision and scoring built and tested ([step 1](docs/step1-world.md)). The untaught street driver just walks in circles and shows no flocking ([step 2](docs/step2-street-driver.md)). Pilot 2 of teaching: training is now stable (contrast eye), but the brain learned only to steer quietly, not to copy the teacher ([pilot 2](docs/step3-pilot2.md)). A plain image network learns the task from the same pixels (explains 70% of the teacher's steering), so the task is learnable; the fly brain's random pixel-to-eye wiring is the prime suspect ([learnability check](docs/step3-learnability.md)). Next: wire each photoreceptor to the pixel at its real eye column. For a meeting-ready summary of progress, evidence and next steps, see the [project debrief](./debrief.md).

| Step | Status | Write-up |
|---|---|---|
| 0. Research and plan | done | `research-notes.md` |
| 1. World, eyes, scoring, stand-ins | done | [docs/step1-world.md](docs/step1-world.md) |
| 2. Trained street driver dropped in (untaught baseline) | done: circles, no flocking | [docs/step2-street-driver.md](docs/step2-street-driver.md) |
| **3. Teach flocking from pixels (main goal)** | pilot 1 failed (output pinned at full turn); pilot 2 stable but no imitation learned (held-out correlation 0.01); plain image network learns it (0.84) | [pilot 1](docs/step3-pilot.md), [pilot 2](docs/step3-pilot2.md), [learnability](docs/step3-learnability.md) |
| 4. Bonus: brain trained alone, then grouped (strict, no flocking teaching) | planned | |
| 5. Bonus: untrained biological brain | planned | |
| 6. Scale up | planned | |

## The question

**Main goal (decided 2026-10-18):**

> Can we reproduce the flocking pattern (separation, cohesion, alignment) with fruit-fly brains built from the real MaleCNS wiring, seeing only pixels, even though real fruit flies don't flock?

Flocking may be **taught**: a teacher that knows everyone's true positions (Boids) shows the right steering, and the fly brain must learn to produce it from its 330-degree pixel view alone, exactly as the driving brain learned from an expert driver. The scientific check is whether the **real fly wiring** learns to flock better or faster than the **same neurons rewired at random** and a **plain neural network** trained the same way.

**Bonus goal (the original, stricter question):**

> Do fly brains produce any of these behaviours **without** being taught flocking, when trained only on their own outcomes (e.g. don't crash)?

That result, if it happened, would be stronger, but the research below says alignment is unlikely to appear by itself.

Birds flock. Fruit flies don't: no one has reported polarized, bird-like flocks in *Drosophila*. So the main goal asks whether the fly's wiring can *support* a behaviour the fly never uses.

## What real flies actually do (short version, sources in `research-notes.md`)

- **Flies keep personal space.** Walking flies in groups settle about two body lengths apart and stop or slow down when another fly approaches on a collision course. That is **separation**, and it is real.
- **Flies influence each other, mostly by touch.** Groups escape a bad odour better than single flies, through leg-to-leg touch cascades (Ramdya et al., 2015). That is collective behaviour, but not alignment.
- **Collision avoidance is visual.** Walking flies stop for regressive (back-to-front) motion of another fly and slow down using the visual neuron LPLC1 (Branson 2009; Zabala 2012; Tanaka & Clark 2022).
- **Males follow one target.** Courtship pursuit is driven by LC10 visual neurons that track a single small moving object. That is following, not group alignment.
- **Their relatives swarm, but don't align.** Midge swarms (also Diptera) stay together but show **no overall heading**, only local pockets of correlated motion (Kelley & Ouellette, 2013).

So the honest prior is: **separation likely, cohesion possible, alignment unlikely.** A result of "fly brains space themselves out but never align" would match the biology and is a perfectly good outcome.

## What "flocking" means here (measured, not eyeballed)

Each run is scored on numbers, computed every decision:

| Behaviour | Metric | Flocking looks like |
|---|---|---|
| Separation | collision rate; minimum and nearest-neighbour distance | few collisions, stable spacing |
| Cohesion | mean distance to group centre; fraction of time all agents within a radius | group stays together |
| Alignment | **polarization** P = length of the average heading vector (0 = random, 1 = all same way) | P well above the random baseline |
| Milling (ruled out or in) | angular momentum about the group centre, M | flocking: high P, low M; milling: low P, high M |
| Coupling | heading cross-correlation with time lag; does one agent lead? | agents respond to each other, not just to walls |

**With only 3 agents, random headings already give P ≈ 0.52 on average** (0.28 for 10, 0.16 for 30). So every number is compared against the same flies run blind to each other, over several seeds. (A time-shuffled baseline was tried and dropped; see `docs/step1-world.md`.) We start at N = 3 as asked, then repeat at N = 10-30, where the statistics mean something.

## Controls (what makes a result believable)

1. **Blind to each other:** agents can see walls but other agents are invisible. Any "flocking" left is caused by the arena, not by interaction.
2. **Rewired brain:** same neurons and connection counts, connections shuffled (as in the street task, where real wiring scored 20/20 vs. 16/20 rewired).
3. **Non-fly brain:** a small MLP trained the same way.
4. **Rule-based reference:** Boids (Reynolds 1987) and the purely visual model of Bastien & Romanczuk (2020), as known flocking yardsticks.
5. **Random walkers:** constant speed, random turning. The floor for every metric.

## Simulation design (first version)

- **Separate from the driving project.** No road, no cars: flies move in open space. We only borrow the connectome core and the Apple-GPU kernel; the trained street driver is an optional Phase 2 test, not the basis of the project.
- **Group size is a dial, not fixed at 3.** Start at 3 (the original question), then as many as the Mac can run (see "How many flies" below).
- **2D walking, not flight (decided 2026-10-18).** Group interactions in flies are documented for walking flies, and the existing brain already outputs steering. Flight adds a 3D body and is a later stage, if ever.
- **Constant speed, steering only,** like the street task and the classic Vicsek and Bastien & Romanczuk models. This keeps the brain/interface identical to the trained driver.
- **Arena: periodic (wrap-around) floor**, so there are no walls to follow. Walls make agents circle along the edge, which looks like alignment and isn't.
- **Each agent sees a panoramic view**, not a forward windscreen. Real flies see about 330° around them. Other flies appear as dark blobs whose size shrinks with distance. Agents get **no positions, distances or headings** of others, only pixels. This is the same "vision only" principle as Bastien & Romanczuk.
- **Three separate brains.** Each agent runs its own copy of the connectome with its own state. They share nothing except what they see.
- Decisions every 50 ms, 4 neural ticks per decision, reusing `fly-self-driving`'s `StreetPolicy` and the Apple-GPU kernel.

## Teaching flocking (main goal, step 3)

Same recipe as the driving brain (imitation, then DAgger):

1. **Teacher:** Boids, given everyone's true positions and headings. It flocks perfectly.
2. **Student:** the fly connectome, given **only its own pixels**. It learns to copy the teacher's steering command for each fly.
3. **DAgger:** the fly brains steer the group themselves; the teacher labels what each fly should have done in the situations they actually reach; repeat.
4. **Success:** taught fly brains score close to Boids (polarization near 1, nearly all in one group, few bumps) and far above the same brains run blind.
5. **Is the fly wiring special?** Train the rewired graph and a small plain network the same way and compare scores and learning speed.

The fly never receives positions or headings, so it has to infer "where are my neighbours and which way are they going" from blobs moving across its eye.

## The strict version (bonus, step 4): avoiding "programming flocking"

If any training signal mentions neighbours' headings or the group centre, flocking has been programmed in. In the strict version, allowed training signals only ever concern **one agent's own outcome**:

- **Don't collide** (with walls or anything). This does teach **separation** directly. We say so openly: separation is trained, alignment and cohesion are what we test for.
- **Keep moving / explore.**
- **Optional later:** survive a predator, or reach food. Both are individual goals. Hahn et al. (2019) found flocking emerged in RL agents trained only to survive a distractible predator. Whether the same happens with a fly brain is a fair, open question.

## Phases

| Phase | What | Training? | Rough cost on the M5 Pro |
|---|---|---|---|
| 0 | Literature and feasibility (this document) | none | done |
| 1 | Build the multi-agent arena, panoramic renderer, metrics, controls; test with Boids and random walkers | none | 1-2 days of code; runs take seconds |
| 2 | **Untaught baseline:** drop copies of the trained street driver (`upstream-dagger`) into the arena | none | about 15 min quick look |
| **3** | **Teach flocking from pixels (main goal):** imitate Boids + DAgger; same for rewired graph and a plain network | yes, flocking taught | estimate: a few hours per brain |
| 4 | Bonus, strict: train one fly brain alone to wander and avoid collisions, then group it | yes, individual only | about 2-4.5 h per brain, plus controls |
| 5 | Bonus: untrained biological brain (signed connections, real eye map, steering from descending neurons) | none | days of code; may be unstable |
| 6 | Scale to N = 30-100; write up | depends | hours to days |

## Assets already on this machine

- Trained connectome driver: `../fly-self-driving/tasks/street/runs/upstream-dagger/` (20/20 on held-out streets).
- Connectome: `../flyhard/data/graph-traced-v1/` (165,122 neurons). Node metadata includes cell types for the relevant visual neurons: LC10a (275), LC10d (214), LPLC1 (134), LPLC2 (185), LC11 (143), plus 481 descending-neuron types.
- Predicted neurotransmitters for every neuron: `../flyhard/data/malecns-v1/body-neurotransmitters-male-cns-v1.0.feather` (needed for Phase 4's signed connections).
- Optic-lobe column coordinates (`assignedOlHex1/2`) for about 23,700 columnar neurons (L1, L2, Mi1, Tm1 ...). Photoreceptors have none, but their column can be inferred through their L1/L2 partners. That would replace the current random pixel-to-neuron map with a real eye map.
- Measured speed on this Mac: 2.43 s per training step (window 8), 5.1 s (window 16); driving 20 agents costs about 0.5 s per decision including rendering.

## How many flies (M5 Pro, 24 GB): measured 2026-10-18

All flies share the same wiring and weights but each has its own brain state, so adding a fly adds a column to a batched sparse operation rather than a whole new network. Measured with `bench_brains.py` (brain only, forward, Apple GPU, 4 ticks per 50 ms decision, no world or rendering; results in `results/bench-brains.json`):

| Flies | Time per decision | ms per fly | Minutes of compute per simulated minute | GPU memory |
|---:|---:|---:|---:|---:|
| 1 | 0.044 s | 44 | 0.9 (faster than real time) | 1.0 GB |
| 3 | 0.093 s | 31 | 1.9 | 1.0 GB |
| 10 | 0.24 s | 24 | 4.9 | 2.1 GB |
| 30 | 0.69 s | 23 | 14 | 2.1 GB |
| 100 | 2.2 s | 22 | 44 | 5.3 GB |
| 300 | 6.7 s | 22 | 133 | 13.8 GB |

- **Cost is linear at about 22 ms per fly per decision** from 10 flies up; batching only helps below 10.
- **Memory is about 45 MB per fly** (mostly the GPU kernel's scratch space), so the practical ceiling is about **350-400 flies** in 24 GB.
- **Sweet spots:** 3 flies live, about half real-time; **10-30 flies** for the main experiments (5-14 min per simulated minute); 100 flies for overnight runs.
- **If every fly gets its own separately trained brain**, weights cost about 100 MB per fly and the batching trick no longer works. Then about 100 flies max, and much slower.

## Caveats to state up front

- The neurons are simple rate units, not spiking. The street brain uses unsigned connections; Phase 4 is the first version with excitation and inhibition.
- Three agents is a tiny group. N = 3 answers "do they interact?"; it cannot show a flocking phase transition.
- A trained connectome is "a network constrained by fly wiring", not "a fly". Whatever emerges says something about what this wiring can support, not about what real flies do.
- Any result must beat the "blind to each other" and "rewired" controls before it counts.

See `research-notes.md` for sources and detailed notes.
