# Research notes (2026-10-18)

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
