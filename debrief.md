# Fly-flocking project debrief

**Meeting brief | 2026-10-20**

## The short version

I built a small, controlled 2D world to test whether a neural network constrained by the real fruit-fly connectome can learn flocking from vision. The world, visual input, scoring and baseline controllers are working. An existing fly-brain driver did not flock when dropped into the world, which gave us an untaught baseline. I then tried teaching the connectome to copy a Boids teacher. The first training setup became stuck at full steering; after fixing the input representation and lowering the learning rate, training was stable but still did not learn the teacher. A plain image network did learn the same task from the same pixels, so the task is learnable and the current connectome input pathway is the leading bottleneck.

**Bottom line:** the experiment is not yet a successful fly-connectome flock. It has established a working testbed, meaningful controls, and a concrete next experiment: map the real eye's spatial layout onto the visual input instead of feeding eye neurons random pixels.

## A meeting-ready opening (about one minute)

> I’m testing whether real fruit-fly wiring can support flocking if we teach it, even though fruit flies themselves don’t form bird-like flocks. I built a wrap-around 2D walking world where each simulated fly sees only a panoramic pixel image—never the positions or headings of its neighbours—and added measurements and controls so apparent alignment can be checked against chance and blind flies.
>
> The world behaves as expected: Boids flock, while random walkers do not. The existing street-driving fly brain mostly walks in circles and shows no flocking. I then trained a connectome-based fly brain to imitate Boids. The first attempt exposed an input-scaling problem and saturated the steering. A contrast-based eye and a learning-rate sweep fixed the instability, but the brain still did not match the teacher. Crucially, a small image network learned 70% of the teacher’s steering variation on held-out groups from the same pixels. That points to the random pixel-to-eye mapping—not an impossible task—as the next thing to test. I have not yet shown that the connectome can flock.

## What has been done

### 1. Built and checked the experimental world

- Created a 2D periodic arena: flies walk at constant speed and steer, without walls that could create misleading edge-following.
- Made flies oval and gave them a 64 × 32 panoramic view spanning 330 degrees. Other flies appear as visual blobs; controllers do not receive neighbour positions, distances or headings.
- Added scores for alignment (polarization), grouping, spacing, collisions and milling, plus blind-to-neighbours and random-walker comparisons.
- Added Boids as a deliberately privileged reference: it receives true positions and headings, so it is a teacher and upper-bound example, not a visual fly model.
- The world/metrics test suite reports 11 checks passing in the step-1 record.

**Measured reference:** with 10 flies, Boids reached polarization 1.00 and a largest-group fraction of 0.98; random walkers averaged polarization 0.28 and largest-group fraction 0.29. The 0.28 chance-level polarization is important: alignment scores must be compared with controls, not interpreted in isolation.

### 2. Tested the existing street-driving brain without flocking training

I put the already-trained street driver into the open arena unchanged, mapped its steering output to fly steering, and compared runs where flies could see one another with runs where they were blind.

- With 10 flies, polarization was 0.36 seeing and 0.47 blind, against a random baseline of 0.28.
- The brain mostly made a steady turn, so the blind comparison explains why the seemingly elevated score is not evidence of social alignment.
- Seeing flies bumped more often than blind flies in this run (5.7 versus 3.0 bumps per fly per minute), consistent with weak attraction rather than separation.
- This is an intentionally mismatched baseline: the brain was trained to follow roads, not to coordinate a group.

### 3. Tried teaching the connectome to imitate Boids

**Pilot 1:** used a real-wiring connectome and Boids steering labels. The output scaling was too sensitive to the constant background signal: after the first training step the steering saturated, and training did not recover. The final training loss was about 1.09 and held-out teacher correlation was 0.00. This identified the core input/background scaling problem; it does not establish that the wiring cannot learn.

**Pilot 2:** changed the visual input to report contrast relative to the plain background and used a learning-rate sweep against a no-learning run on the same batches. Training no longer saturated. At the selected learning rate of 0.01:

- Held-out error was 0.106, worse than the 0.094 do-nothing baseline.
- Held-out correlation with the teacher was 0.01.
- The output became quieter, but did not learn to follow the teacher.
- In a short closed-loop run, the student’s polarization was 0.28, equal to the 10-fly chance baseline; Boids reached 0.99.

So the training failure was corrected, but imitation and flocking were not achieved.

### 4. Checked whether the visual task is learnable at all

To distinguish a hard/impossible pixel task from a connectome-specific problem, I trained several plain networks on the same demonstrations and held-out groups.

- A small image network reached held-out error 0.028, correlation 0.84 with the Boids teacher, and explained 70% of the teacher’s steering variation.
- A dense network using one frame explained only 3%.
- The image network’s score was still improving at the end of training, so 70% is a measured lower bound for that run, not a demonstrated ceiling.

The contrast matters: the pixels contain enough information for a suitable learner, but the connectome currently receives them through a frozen random map where each photoreceptor samples one random pixel. That discards the spatial neighbourhood structure an image network can exploit.

## What the evidence says—and does not say

**Supported so far**

- The simulated world and metrics distinguish flocking from chance-like motion and other baselines.
- The untaught street driver does not transfer its driving behaviour into flocking.
- The Boids imitation task can be learned from these views by an image network.
- The current connectome training setup is stable after the contrast-eye change, but has not learned the teacher.
- The spatially random input map is a plausible, specific bottleneck worth testing next.

**Not established**

- That real fly wiring can learn or produce flocking.
- That the connectome performs better than a rewired connectome or an equivalently trained plain network.
- That any effect generalizes across many random seeds, layouts or longer runs. Some checks so far used one starting layout or a small number of groups.
- That simulated flocking would describe real fruit-fly social behaviour. The main goal is whether fly wiring can support a taught behaviour, not a claim that real flies flock.

## Recommended next experiment

Build a **retinotopic eye map**: feed each photoreceptor the image pixel corresponding to its real eye-column location, rather than a random pixel. Most photoreceptors lack direct column coordinates in the available annotations, but 3,937 of 4,114 connect most strongly to a neuron with eye-column coordinates. This makes a spatially organized map plausible.

Then repeat the stable pilot with the same teacher, data, training procedure and held-out evaluation. Keep the claim appropriately narrow: first ask whether the brain learns the teacher’s steering better than before; only after that test closed-loop flocking and compare real wiring, rewired wiring and a plain network under matched conditions. The repeat is estimated at about 40 minutes on the current setup; that is an estimate, not a measured duration for the new experiment.

## Suggested discussion points

1. Is the next priority the retinotopic input-map experiment, or should we first resolve how eye-column coordinates map to forward/up/left/right in the simulated view?
2. What held-out performance threshold should qualify as “learning the teacher” before spending time on closed-loop runs?
3. Once there is a learning signal, what is the fairest matched comparison for real wiring, rewired wiring and the image-network control?
4. Keep the taught-flocking result distinct from the stricter bonus question, where training signals must concern only an individual fly’s own outcomes.

## Project notes and results

- [Project overview](./README.md)
- [World, visual input and baseline controllers](./docs/step1-world.md)
- [Untaught street-driver baseline](./docs/step2-street-driver.md)
- [Teaching pilot 1](./docs/step3-pilot.md)
- [Teaching pilot 2](./docs/step3-pilot2.md)
- [Pixel-task learnability check](./docs/step3-learnability.md)
