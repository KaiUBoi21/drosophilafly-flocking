# Step 1: the world, the eyes and the scoring (2026-10-18)

**Status: done.** No fly brains were used in this step.

> **Update (same day): flies are now fly-shaped ovals,** 2.5 mm long × 1 mm wide (collisions use three circles: head, thorax, abdomen). A neighbour now looks 2.5 mm wide side-on and 1 mm head- or tail-on, so its blob width carries a cue about which way it faces, as for real flies. The original version used 2 mm discs. Both result tables are below: [ovals (current)](#results-oval-flies-current) and [discs (original)](#results-6-seeds--2-simulated-minutes-each--is-the-spread-between-seeds). Tests: 11, all pass (2 new: side-on looks wider; side-by-side collision). The point was to build the world they will live in, the scoring that will judge them, and to show that the scoring tells flocking apart from swarming and from noise before anything expensive runs.

## What was built

| File | What it does |
|---|---|
| `flocking/world.py` | The floor, the flies' movement, collisions, and what each fly sees |
| `flocking/metrics.py` | Scores for separation, cohesion, alignment and milling |
| `flocking/agents.py` | Three cheap stand-in "brains" used to test everything |
| `flocking/sim.py` | Runs a group with one controller and records every position and heading |
| `scripts/run_step1.py` | The full comparison: every stand-in × group size × seeing/blind × 6 seeds |
| `scripts/render_topdown.py` | Top-down video with one fly's view along the bottom |
| `tests/test_world.py` | 9 checks of the geometry and the scores (all pass) |
| `results/step1.json` | Every number from the comparison |
| `videos/step1-*.mp4`, `docs/img/step1-*.png` | 30-second videos and last frames, 10 flies |

Run it all again:

```bash
cd ~/Desktop/Repos/drosophila/fly-flocking
../fly-self-driving/.venv/bin/python tests/test_world.py          # about 1 s
../fly-self-driving/.venv/bin/python scripts/run_step1.py         # about 20 s, 108 runs
../fly-self-driving/.venv/bin/python scripts/render_topdown.py --agent boids --n 10 --seconds 30 --out videos/boids.mp4
```

## The world, in plain words

- **A floor that wraps around.** Walk off the right edge and you come back on the left, like the old Asteroids game. There are no walls, because walls make animals run in circles along the edge, which looks like flocking and isn't.
- **Size scales with the group:** 20 mm × 20 mm of floor per fly (35 mm square for 3 flies, 110 mm for 30).
- **Every fly walks at a constant 10 mm/s** (about 4-5 body lengths per second, a normal walking pace) and can only steer: a command from -1 (hard right) to +1 (hard left), up to one full turn per second.
- **Flies are solid ovals 2.5 mm × 1 mm** (originally 2 mm discs). If two bump, they are pushed apart and the bump is counted.
- **A decision every 50 ms,** the same rhythm as the driving brain.

### What each fly sees

Each fly gets a 64 × 32 pixel grayscale picture, the same size the fly brain already accepts:

- It wraps **330 degrees** around the fly, leaving a 30-degree blind spot behind it. Each column covers about 5.2 degrees, close to the real spacing between a fly's eye facets (about 5 degrees). So these flies are roughly as near-sighted as real ones.
- Light sky on top, darker floor below, and **other flies show up as dark blobs on the horizon.** Close flies look big, far flies shrink to a faint smudge less than a pixel wide. A fly crossing in front looks wider than one walking straight toward or away from you.
- That is **all** they get. No positions, no distances, no headings. Whatever a fly brain does with other flies, it has to work out from these pixels.

The view is drawn at the bottom of each video frame for the orange fly.

## The scoring

| Score | Question it answers | Reads as |
|---|---|---|
| **Polarization** | Are they heading the same way? (alignment) | 1 = all the same way. Random headings are **not** 0: 3 random flies average 0.52, 10 average 0.28, 30 average 0.16 |
| **Milling** | Are they circling around a shared centre? | high when circling, low otherwise |
| **Largest group** | Are they together? (cohesion) | share of flies in the biggest cluster (flies closer than 10 mm count as linked) |
| **Distance to centre** | How spread out are they? (cohesion) | mm from the group's centre |
| **Nearest neighbour** | How close is the closest other fly? (separation) | mm |
| **Bumps per fly per minute** | Do they crash into each other? (separation) | lower is better |

Every score is compared with **the same flies run blind to each other.** If a score only changes when flies can see each other, it is caused by them reacting to each other. If it doesn't change, it was caused by something else (the arena, chance, their individual habits).

I first also tried a "time-shuffled" comparison, but dropped it: for flies that hold a steady heading (aligned boids), shuffling in time doesn't scramble their headings, so it wrongly said they were barely more aligned than chance.

## The three stand-in brains

- **Random walker:** wanders with smooth random turns. Ignores everything. This is the floor for every score.
- **Boids:** the classic flocking rules from computer graphics (1987): keep your distance, match your neighbours' heading, move toward their centre. **It cheats**: it is handed the true positions and headings of its neighbours. It is here as the "this is what real flocking scores look like" reference, never as a fly model.
- **Vision-only rule:** sees only the same pixels as a fly brain. Two ingredients, after Bastien & Romanczuk (2020): turn away from how much of your view is filled by other flies (strong when they are close, because close flies look big) and turn toward the edges of other flies (which, once a fly is more than a pixel wide, doesn't grow as it gets closer). Far away the pull wins; close up the push wins. **It has no "match your neighbours' heading" ingredient at all.**

## Results: oval flies (current)

Same suite (6 seeds × 2 simulated minutes, 108 runs, 22 s), `results/step1.json`:

| Brain | Flies | Sees others? | Polarization (random) | Largest group | Distance to centre (mm) | Nearest neighbour (mm) | Bumps / fly / min |
|---|---:|---|---|---:|---:|---:|---:|
| random | 3 | yes | 0.52 ± 0.02 (0.52) | 0.59 | 7.7 | 10.3 | 5.8 |
| random | 10 | yes | 0.28 ± 0.01 (0.28) | 0.29 | 19.4 | 10.2 | 6.3 |
| random | 30 | yes | 0.16 ± 0.01 (0.16) | 0.13 | 37.3 | 10.0 | 7.0 |
| **boids** | 3 | yes | **1.00** ± 0.00 (0.52) | **1.00** | 2.9 | 4.4 | **0.0** |
| boids | 3 | blind | 0.49 ± 0.11 (0.52) | 0.59 | 7.7 | 10.3 | 4.5 |
| **boids** | 10 | yes | **1.00** ± 0.00 (0.28) | **0.98** | 6.0 | 4.0 | **0.0** |
| boids | 10 | blind | 0.27 ± 0.12 (0.28) | 0.29 | 19.0 | 10.0 | 6.2 |
| **boids** | 30 | yes | **0.99** ± 0.00 (0.16) | **0.98** | 9.1 | 3.6 | **1.6** |
| boids | 30 | blind | 0.13 ± 0.03 (0.16) | 0.14 | 36.8 | 9.9 | 6.8 |
| **vision-only** | 3 | yes | 0.70 ± 0.21 (0.52) | **0.87** | 5.1 | 6.9 | 8.9 |
| vision-only | 3 | blind | 0.49 ± 0.11 (0.52) | 0.59 | 7.7 | 10.3 | 4.5 |
| **vision-only** | 10 | yes | 0.29 ± 0.02 (0.28) | **0.88** | 9.3 | 4.8 | 26.1 |
| vision-only | 10 | blind | 0.27 ± 0.12 (0.28) | 0.29 | 19.0 | 10.0 | 6.2 |
| **vision-only** | 30 | yes | 0.16 ± 0.01 (0.16) | **0.68** | 26.1 | 4.6 | 23.7 |
| vision-only | 30 | blind | 0.13 ± 0.03 (0.16) | 0.14 | 36.8 | 9.9 | 6.8 |

What changed with ovals:

- **Boids** is still a near-perfect flock (polarization 0.99-1.00, 98-100% together). At 30 flies it now bumps occasionally (1.6 per fly per minute): its "keep your distance" rule measures centre to centre, and long bodies can touch nose to tail. Good enough as the teacher.
- **The vision-only rule now holds together more tightly (88% at 10 flies, up from 74%) but bumps far more** (26 per fly per minute at 10 flies, up from 14). A fly seen head-on is now only 1 mm wide, so it looks small until very close, and the rule's push away comes too late. It is only a reference and is not used for teaching, so it was left unchanged.
- At 3 flies the vision-only rule shows polarization 0.70 ± 0.21 vs. 0.49 blind. The spread between seeds is large; with 6 seeds this is a hint, not a result.

## Results: discs (original, `results/step1-discs.json`; 6 seeds × 2 simulated minutes; ± is the spread between seeds)

| Brain | Flies | Sees others? | Polarization (random) | Largest group | Distance to centre (mm) | Nearest neighbour (mm) | Bumps / fly / min |
|---|---:|---|---|---:|---:|---:|---:|
| random | 3 | yes | 0.52 ± 0.02 (0.52) | 0.59 | 7.7 | 10.3 | 6.2 |
| random | 10 | yes | 0.29 ± 0.01 (0.28) | 0.28 | 19.5 | 10.3 | 6.8 |
| random | 30 | yes | 0.16 ± 0.01 (0.16) | 0.14 | 36.6 | 10.1 | 7.3 |
| **boids** | 3 | yes | **1.00** ± 0.00 (0.52) | **1.00** | 2.9 | 4.4 | **0.0** |
| boids | 3 | blind | 0.49 ± 0.11 (0.52) | 0.59 | 7.7 | 10.4 | 5.0 |
| **boids** | 10 | yes | **1.00** ± 0.00 (0.28) | **1.00** | 5.8 | 4.0 | **0.0** |
| boids | 10 | blind | 0.25 ± 0.11 (0.28) | 0.28 | 19.3 | 10.1 | 6.9 |
| **boids** | 30 | yes | **0.99** ± 0.01 (0.16) | **0.94** | 9.5 | 3.6 | **0.4** |
| boids | 30 | blind | 0.12 ± 0.04 (0.16) | 0.13 | 36.9 | 10.0 | 7.6 |
| **vision-only** | 3 | yes | 0.52 ± 0.04 (0.52) | **0.89** | 4.7 | 6.4 | 13.7 |
| vision-only | 3 | blind | 0.49 ± 0.11 (0.52) | 0.59 | 7.7 | 10.4 | 5.0 |
| **vision-only** | 10 | yes | 0.28 ± 0.01 (0.28) | **0.74** | 12.4 | 5.4 | 13.6 |
| vision-only | 10 | blind | 0.25 ± 0.11 (0.28) | 0.28 | 19.3 | 10.1 | 6.9 |
| **vision-only** | 30 | yes | 0.16 ± 0.01 (0.16) | **0.63** | 27.0 | 4.9 | 13.2 |
| vision-only | 30 | blind | 0.12 ± 0.04 (0.16) | 0.13 | 36.9 | 10.0 | 7.6 |

(Random walkers ignore vision, so their "blind" rows are identical and left out. Blind boids and blind vision-only flies both just walk straight with a little noise, so their rows match.)

## What this shows

1. **The scoring can tell a flock from a swarm from noise.** Three clearly different signatures:
   - **Flock (boids):** aligned (polarization about 1.0 vs. 0.16-0.52 by chance), together (94-100% in one group), no crashes.
   - **Swarm (vision-only):** together (63-89% in one group vs. 13-59% blind) but **not aligned at all** (polarization exactly at chance). This is what midge swarms look like in the lab.
   - **Noise (random):** neither.
2. **The blind control works.** Every effect disappears when the flies can't see each other. So the effects come from flies reacting to each other, not from the arena.
3. **Pixels alone are enough for flies to find each other and stay together.** The vision-only rule never gets told where anyone is, yet groups form at every size. It does **not** produce alignment, because nothing in it asks for alignment. That's the crux of the whole project: will a fly brain add the alignment that this simple rule lacks?
4. **The vision-only rule is bad at not crashing**: about twice as many bumps as blind flies. Its "push away" only kicks in when another fly looks big, and with fixed speed and limited turning that is sometimes too late. It's only a reference, so this is fine, but it shows that the bump score catches poor separation.
5. **Chance alignment is large for small groups.** 3 random flies already score 0.52. Any claim of alignment at N = 3 has to beat that by a clear margin, over several seeds.

## Speed

- 108 runs (216 simulated minutes) took 18 seconds on 8 CPU cores. The stand-ins are effectively free.
- Drawing the panoramas: 0.06 ms per step for 3 flies, 1.6 ms for 30, 16 ms for 100, 135 ms for 300. Next to the fly brain (22 ms per fly per step) this is negligible: at 300 flies it adds about 2%.

## Known limitations

- ~~Flies are discs~~ Fixed: flies are now ovals, so blob width hints at a neighbour's heading. It still can't tell head from tail by shape; that has to come from how the blob moves.
- Constant speed: no stopping. Real flies stop and start a lot, and stopping is one of their main ways to avoid collisions.
- No touch. Real fly groups rely partly on leg contact (Ramdya et al. 2015); here a bump is only counted, not felt.
- Parameters of the stand-ins were set by hand, not fitted. They only need to be good enough to test the scoring.

## Next: step 2

Put copies of the trained street driver (`fly-self-driving/tasks/street/runs/upstream-dagger`) into this world, unchanged, and score them exactly like the stand-ins: 3, 10 and 30 flies, seeing vs. blind, several seeds.
