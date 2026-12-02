# Fly Flocking: can a fly connectome be made to flock?

**Paper work (due 2026-12-31):** [progress and graphs](paper/PROGRESS.md) · [plan and log](paper/paperprogresstrack.md) · [2D protocol](paper/protocol-2D.md)

Status (2026-10-19): **Steps 1-2 done; step 3 (teaching flocking) in pilots.** World, vision and scoring built and tested ([step 1](docs/step1-world.md)). The untaught street driver just walks in circles and shows no flocking ([step 2](docs/step2-street-driver.md)). Pilot 2 of teaching: training is now stable (contrast eye), but the brain learned only to steer quietly, not to copy the teacher ([pilot 2](docs/step3-pilot2.md)). A plain image network learns the task from the same pixels (explains 70% of the teacher's steering), so the task is learnable; the fly brain's random pixel-to-eye wiring is the prime suspect ([learnability check](docs/step3-learnability.md)). Pilot 3 wired each photoreceptor to the pixel at its real eye column; it still learned nothing (held-out correlation -0.002), so the input map alone is not the fix ([pilot 3](docs/step3-pilot3.md)). Pilot 4 switched the teacher to the published Couzin 2002 model ([teacher](docs/step3-teacher.md)) and used uniform input signs; still no imitation (correlation 0.00; [pilot 4](docs/step3-pilot4.md)). A frozen-brain readout diagnostic shows the pixels do reach the motor neurons (linear readout correlation 0.22, same as from raw pixels, retina map giving a 6x stronger signal) but only a weak linear part; learning needs a non-linear, motion-sensitive feature ([diagnostic](docs/step3-diagnose-readout.md)). A non-linear probe was inconclusive (its pixel bar was too low; [probe](docs/step3-probe-nonlinear.md)). Pilot 5 (trainable readout) gave the same result as pilot 4 and its training loss plateaued at three times the do-nothing level ([pilot 5](docs/step3-pilot5.md)). An overfit test shows the training path works but the learning rate used so far (0.01) was too low; 0.03 fits faster ([overfit test](docs/step3-overfit-test.md)). Bastien & Romanczuk's vision-only model, tried as an easier teacher, does not align in our constant-speed world ([teacher check](docs/step3-teacher-br.md)). Textbook Reynolds Boids with Parker's published constants are by far the easiest teacher (a linear readout of one frame explains 51%, an image network 89%; [teacher](docs/step3-teacher-parker.md)). Pilot 6 with that teacher and learning rate 0.03 is the first run that learned: held-out correlation 0.40, error below do-nothing, but the closed loop is not flocking yet ([pilot 6](docs/step3-pilot6.md)). Pilot 7 (4x longer) raised held-out correlation to 0.58 (34% of the teacher explained) but the closed loop is still at chance ([pilot 7](docs/step3-pilot7.md)). Step 4 (three DAgger rounds) lifted correlation only to 0.63, left polarization at chance and made flies clump without aligning ([step 4](docs/step4-dagger.md)). A plain image network through the same loop also clumps without aligning; with 4 frames it sometimes aligns ([step 4b/4c](docs/step4b-plain-dagger.md)). Repeated over 5 seeds the 4-frame effect is real but weak (polarization 0.35-0.40 vs chance 0.28; [step 4d](docs/step4d-seeds.md)). Using the connectome as a frozen reservoir with a ridge readout (method from ENSOphilia) gives the fly brain's best imitation (0.72) and the same weak alignment; measured vs rewired wiring is not separable ([step 5](docs/step5-reservoir.md)). Paused here. For a meeting-ready summary of progress, evidence and next steps, see the [project debrief](./debrief.md).

| Step | Status | Write-up |
|---|---|---|
| 0. Research and plan | done | the literature appendix at the end of this file |
| 1. World, eyes, scoring, stand-ins | done | [docs/step1-world.md](docs/step1-world.md) |
| 2. Trained street driver dropped in (untaught baseline) | done: circles, no flocking | [docs/step2-street-driver.md](docs/step2-street-driver.md) |
| **3. Teach flocking from pixels (main goal)** | pilot 1 failed (output pinned at full turn); pilot 2 stable but no imitation learned (held-out correlation 0.01); plain image network learns it (0.84) | [pilot 1](docs/step3-pilot.md), [pilot 2](docs/step3-pilot2.md), [learnability](docs/step3-learnability.md), [pilot 3 retina: corr -0.002](docs/step3-pilot3.md), [pilot 4 Couzin teacher + uniform signs: corr 0.00](docs/step3-pilot4.md), [pilot 5 trainable readout: corr 0.001](docs/step3-pilot5.md), [pilot 6 Parker Boids teacher, lr 0.03: corr 0.40](docs/step3-pilot6.md), [pilot 7 same, 4x longer: corr 0.58, loop still at chance](docs/step3-pilot7.md), [step 4 DAgger: corr 0.63, clumping, no alignment](docs/step4-dagger.md), [step 4b/4c plain network DAgger](docs/step4b-plain-dagger.md), [step 4d 4-frame, 5 seeds](docs/step4d-seeds.md), [step 5 frozen reservoir + ridge: corr 0.72, polarization 0.35 vs rewired 0.30](docs/step5-reservoir.md) |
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

## What real flies actually do (short version, sources in the literature appendix at the end of this file)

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

See the literature appendix below for sources and detailed notes.

---

## Appendix: literature notes (2026-10-18)

Sources were found through web search, mostly from abstracts and summaries, not full-text reading. Check the primary papers before citing anything in a write-up.

## 1. Do real fruit flies show collective behaviour?

**Yes, but not bird-style flocking.**

- **Ramdya et al. 2015, Nature 519:233-236, "Mechanosensory interactions drive collective behaviour in Drosophila."** Groups avoid an aversive odour better than single flies. The effect comes from cascades of leg-to-leg touch, needs distal leg mechanosensory neurons and the NOMPC channel. Wild-type flies could push odour-blind mutants away from the odour by touch alone. *Takeaway: collective behaviour in flies is real and partly non-visual. Our vision-only agents can't reproduce touch cascades.*
  - https://infoscience.epfl.ch/record/204267
  - https://research.google/pubs/mechanosensory-interactions-drive-collective-behaviour-in-drosophila/
- **Social spacing.** Flies in shallow dishes form clusters with regular spacing (Jiang and colleagues), driven by leg and wing touch. Simon and colleagues: a social space of about two body lengths, not dependent on a known aggregation pheromone. *Takeaway: "separation" is a real fly behaviour.*
  - Review preprint: https://www.preprints.org/manuscript/202502.0245/v1
- **Group size and density.** Flies change interactions with group size but compensate for density by keeping a standard movement rate.
  - https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7293324/

## 2. How do flies avoid each other by sight?

- **Branson et al. 2009:** in planar arenas, walking females stop when another fly moves back-to-front (regressive) across their visual field, keep walking for front-to-back.
- **Zabala et al. 2012:** a fly-sized robot confirmed the regressive-motion rule while excluding looming and pheromones.
- **Chalupka et al. 2015:** geometry: on crossing paths, the fly arriving first sees progressive motion, the later one regressive, so the rule decides who yields.
- **Tanaka & Clark 2022:** walking flies slow to avoid collisions; this needs visual neuron **LPLC1**, whose tuning matches the behaviour.
- Digital-evolution angle: "Flies as Ship Captains?" (arXiv 1603.00802) evolved agents to reproduce the regressive-motion rule.
  - https://arxiv.org/pdf/1603.00802

*Takeaway: separation in flies is visual and has identified neurons (LPLC1). LPLC1 is in our connectome (134 neurons).*

## 3. Following a single target (closest thing to "follow the leader")

- **Ribeiro et al. 2018, Cell:** silencing **LC10** neurons stops males from orienting toward and staying near a female; one-sided activation reproduces the orienting. LC10 responds to small moving objects via a motion-based centre-surround mechanism.
  - https://www.mpg.de/12136139/lc10-the-neuron-that-tracks-fruit-flies
- **Hindmarsh Sten et al. 2021, Nature:** a concise network model in which LC10a signals, boosted by P1 arousal neurons, nearly fully specify a male's tracking of a female.
- LC10d is linked to object avoidance; LC10bc is insensitive to objects.
- *Takeaway: flies have a dedicated "track one moving object" pathway, gated by arousal. In our connectome: LC10a 275, LC10b 95, LC10d 214. P1 is not labelled as a type in this graph (needs checking under another name).*

## 4. Flies' relatives that do swarm

- **Kelley & Ouellette 2013, Scientific Reports, "Emergent dynamics of laboratory insect swarms"** (midge *Chironomus riparius*): no overall polarization, but statistical evidence of local clusters of correlated motion. A follow-up (Puckett & Ouellette) found swarm properties level off for swarms of fewer than ten individuals.
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC3545223
  - https://dspace.mit.edu/handle/1721.1/88206
- *Takeaway: dipteran swarms are cohesive-ish but not aligned. That is the most likely "fly-like" outcome. Also: interesting things already happen below N = 10.*

## 5. Flocking from vision alone, without distance or heading information

- **Bastien & Romanczuk 2020, Science Advances 6:eaay0792, "A model of collective behavior based purely on vision."** Agents respond only to their visual field, with no access to neighbours' distances or velocities, and no explicit collision rules. Organized collective motion still emerges. *Takeaway: the closest theoretical match to our setup. Use it as a rule-based reference model and as proof that vision-only flocking is possible in principle.*
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC7002123
  - https://www.biorxiv.org/content/10.1101/589663.full.pdf

## 6. Flocking that emerged without being asked for

- **Hahn et al. 2019, "Emergent escape-based flocking behavior using multi-agent reinforcement learning"** (arXiv 1905.04077): agents trained only to survive a predator that gets distracted by multiple prey developed Boids-like flocking. Contrast: Morihiro et al. 2008 shaped the reward with inter-agent distances (i.e. programmed it in).
  - https://arxiv.org/pdf/1905.04077
- **arXiv 2209.06338, "Collective adaptation in multi-agent systems: how predator confusion shapes swarm-like behaviors":** flocking emerges from predator threat + foraging + obstacle avoidance in cooperative RL; the information shared changes the collective pattern.
  - https://arxiv.org/pdf/2209.06338
- Older evolutionary result in the same spirit: Olson et al. 2013 (predator confusion is sufficient to evolve swarming). Not re-checked in this search.
- *Takeaway: "individual goals only" can produce flocking, but usually needs a pressure such as a confusable predator. Pure collision avoidance alone is not known to produce alignment.*

## 7. Connectome-constrained models relevant to this experiment

- **Lappalainen et al. 2024, Nature 634:1132-1140:** fly optic-lobe motion pathway (64 cell types) with connectome wiring and parameters fitted by deep learning, shared per cell type. Predicted activity matched measurements across 26 studies. *Takeaway: fit parameters per cell type, not per synapse, to cut 25.7M parameters to thousands. That also makes evolution strategies feasible.*
  - https://ideas.repec.org/a/nat/nature/v634y2024i8036d10.1038_s41586-024-07939-3.html
- **Shiu et al. 2024, Nature, "A Drosophila computational brain model reveals sensorimotor processing":** leaky integrate-and-fire whole-brain model from FlyWire connectivity plus neurotransmitter identity, with no training, predicted feeding/grooming circuits confirmed in experiments. *Takeaway: an untrained, signed connectome can produce meaningful sensorimotor behaviour. Basis for Phase 4.*
  - https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11446845/
  - Open implementation: https://github.com/eonsystemspbc/fly-brain
- **NeuroMechFly v2 (Wang-Chen et al. 2024, Nature Methods), FlyGym:** MuJoCo fly body with vision and olfaction; includes a demo of one simulated fly **following another** using a connectome-constrained visual network that drives turning. *Takeaway: fly-follows-fly with a connectome eye has been done for one pair; a group of three has not been reported in what I found.*
  - https://www.biorxiv.org/content/10.1101/2023.09.18.556649.full.pdf
  - https://actu.epfl.ch/news/simulating-how-fruit-flies-see-smell-and-navigat-7
- **flybody (Vaxenburg et al. 2025, Nature 643:1312-1320):** whole-body MuJoCo fly with wing aerodynamics; RL controllers for walking and **visually guided flight**. *Takeaway: the route to a flight version later, if the 2D walking result is interesting.*
  - https://ideas.repec.org/a/nat/nature/v643y2025i8074d10.1038_s41586-025-09029-4.html
  - https://www.biorxiv.org/content/10.1101/2024.03.11.584515.full.pdf

## 8. Measuring flocking

- Polarization P = |mean of unit heading vectors|; ~0 disordered, ~1 aligned (Vicsek order parameter).
  - https://arxiv.org/pdf/1810.05368
- Milling needs a second order parameter (angular momentum M): flocking = high P, low M; milling = low P, high M. Polarization alone mislabels milling as disorder.
  - https://arxiv.org/pdf/2410.13705
- Small systems blur the order-disorder transition; band formation only appears above a minimum size.
  - https://arxiv.org/pdf/2508.05086
- For N random headings, the root-mean-square P is 1/√N (0.58 for N = 3). Always compare to a shuffled baseline.

## 9. What's in our data (checked locally)

- `graph-traced-v1/nodes.feather`: 165,122 neurons. Superclasses include ol_sensory 4,114 (photoreceptors: R1-R6 1,394, R7/R8 subtypes), visual_projection 9,201, descending_neuron 1,314 (481 types), vnc_motor 708.
- Visual types present: LC10a 275, LC10b 95, LC10d 214, LPLC1 134, LPLC2 185, LC11 143, LC4 126, LC9 219, LC16 182, LC6 124, LC17 353. Steering DNs DNa01, DNa02 present (2 each).
- Photoreceptors are split by side (R 2,374, L 1,733) but have **no** column coordinates. About 23,700 columnar neurons (L1, L2, L5, Mi1, Tm1, C3 ...) do, via `assignedOlHex1/2`, so photoreceptor columns can be inferred from their L1/L2 targets.
- `malecns-v1/body-neurotransmitters-male-cns-v1.0.feather`: predicted transmitter per neuron (acetylcholine, GABA, glutamate, ...) with confidence and a consensus label. Enough to build signed weights.

## 10. Open questions to resolve before Phase 4

- Which neurotransmitter → sign convention (GABA inhibitory; glutamate is usually inhibitory in the fly central brain via GluCl, but not everywhere).
- Whether P1 neurons exist under another label in this graph.
- Whether the left eye has enough column assignments, or whether only one optic lobe is mapped.

## Step 24: degree-preserving rewire ensemble (2026-11-24)
RQ1 null built and verified: 20 directed degree-preserving double-edge-swap rewires (10 attempts per edge, weights travel with edges). See [docs/step24-rewires.md](docs/step24-rewires.md). Plan and slides: `slides/connectome-plan.pptx`, `slides/connectome-study-guide.pdf`.

## Step 25: sensory-shuffle control (2026-11-24)
Real-wiring readout, intact 0.726 vs wrong-group panoramas 0.321 (chance 0.28, blind 0.23), lower on all 12 layouts; one readout, dev layouts only. See [docs/step25-sensory-shuffle.md](docs/step25-sensory-shuffle.md).

## Step 26: subgraph damage tools and first 2D runs (2026-12-02)
Region labels, damage tool, nerve-cord-only readout and job queue. Readout confirmed (0.58 vs blind 0.32); heavy damage collapses flocking; the first rewired-graph comparison is confounded. See [docs/step26-subgraph-tools.md](docs/step26-subgraph-tools.md) and [paper/MORNING-REPORT.md](paper/MORNING-REPORT.md).
