# How we got the fly brain to flock, in plain words

Written 2026-11-01. Everything here is "taught" flocking: a teacher that knows where everyone is shows the correct steering, and the fly brain learns to copy it. Nothing here shows that real flies, or this brain on its own, would flock without being taught.

## The question
The fruit-fly connectome is a map of which brain cell connects to which, for about 165,000 cells and 25.5 million connections. We treat that map as a computer: pictures go into the eye cells, signals run along the connections, and the output cells give a number. Can that number steer a fly so that a group of ten flies moves together like a flock?

## The setup
- **The world:** a flat square arena where the edges wrap around. Ten flies move at a constant speed. The only thing a fly controls is how much it turns, every 50 milliseconds.
- **What a fly sees:** only a picture of its surroundings, 64 columns by 32 rows, covering 330 degrees. It is never told where the others are, how far, or which way they head.
- **How we score flocking:** polarization, the length of the average heading arrow of the group. 1 means everyone heads the same way. Random headings give about 0.28 for ten flies.

## Step 1: the teacher
We need something that shows the correct steering. We used Boids, a well-known set of three rules: move toward the neighbours (cohesion), keep away from ones that are too close (separation), and head the way the neighbours head (alignment). The teacher is allowed to know true positions. The fly brain is not.

We started with the textbook version, with the constants from a widely used pseudocode.

## Step 2: copying the teacher
We recorded the teacher steering groups of flies, along with the picture each fly saw. The fly brain then had to produce the same steering number from that picture. Two ways of doing this:
- **Retrain the brain's connection strengths** so its output matches the teacher. This is how the street-driving project works.
- **Leave the brain exactly as it is and fit a simple formula on top.** We read off the activity of 2,208 of its cells (the 708 output cells plus the 1,500 interior cells that vary most) and fitted a weighted sum of them that matches the teacher's steering as closely as possible. The connections are never changed.

We also added a repeat step. The brain-driven flies run, the teacher says what it would have done in the spots they actually reached, and we refit on that extra data. This matters because the copy makes small mistakes and drifts into situations the teacher's own demonstrations never showed. This is called DAgger.

## What went wrong
For a long time the copy matched the teacher fairly well (correlation 0.4 to 0.7), but the group did not flock. The flies bunched into a clump and pointed in random directions.

We found out why with a test: take the alignment rule out of the teacher. The teacher then behaved exactly like the failed copies. So the copies had learned to move together and avoid each other, but not to head the same way.

The reason is that the alignment part of the steering is small next to the other two. The fitting method minimises squared error, and a small part barely changes the error, so it is ignored.

## Fix 1: change the teacher
We changed the teacher in two ways. These changes are ours and not published:
- It only looks at neighbours within 20 mm, since a fly with a limited view cannot see the whole group.
- Its alignment term is multiplied up. Gain 6 first, then 12.

With this teacher, a plain image network (not the fly brain) flocked: polarization 0.93 to 0.97.

The fly brain, with its connections frozen, did better but not well: polarization about 0.52 at gain 12. Gains 16 and 24 failed.

## Things that did not help
We spent several nights trying to get the brain to match the teacher better than about 0.58 correlation. None worked:
- different input strength, motion input, random signs, or more data
- reading more cells (8,708 instead of 2,208), or a nonlinear readout
- a second, mirrored copy of the brain
- a small trainable picture filter in front of the brain
- retraining all 25.5 million connection strengths the way the street project did (correlation 0.03 to 0.05)
- a gentler retraining from an earlier checkpoint (0.16)

## Fix 2: count the big steering decisions more
This is what made the difference. When fitting, every example counted the same. We made each example count more when the teacher's steering command was large:

weight = 1 + 30 × (size of the command ÷ its typical size)

The idea: large commands are the moments where the flies are reacting to neighbours, which is where alignment shows up. Counting them more forces the fit to copy those moments carefully.

We tried this on saved data first. Match to the teacher rose from 0.58 to about 0.60 (0.62 if we used the true alignment part for the weights, which the live runs cannot do). Then we ran it live.

## The result
Ten flies, 400 decisions, 12 different starting layouts, three training runs that differ only in the starting layouts used during the repeat step:

| Run | Polarization |
|---|---|
| Fly brain, weighted, seeds 2 / 3 / 4 | 0.77 / 0.71 / 0.78 (mean 0.75) |
| Fly brain, unweighted | 0.53 |
| Brain with scrambled connections, weighted | 0.605 |
| Flies that cannot see each other | 0.23 |
| Random headings | 0.28 |

- **Scrambled connections** means keeping every cell and every connection strength but randomly changing which cell each connection comes from. It tests whether the real wiring pattern matters. It scores lower, by about 0.15.
- **Flies that cannot see each other** use the same trained formula but get a picture without other flies. They fall to chance, so the flocking comes from what the flies see.

## What is still unproven
- Most of the improvement comes from the weighting. The scrambled brain also rose from chance to 0.605. The real wiring adds about 0.15 on top.
- The scrambled brain was run for one training seed only, so the wiring effect has no proper error bar.
- The weight strength (30) was never varied in the live runs, and it uses command size as a stand-in for the alignment part.
- A plain image network still flocks better (0.93 to 0.97).
- The teacher is our own modified version, we used ten flies, and one set of 12 layouts.
- Fits to the teacher got worse (correlation 0.40) while flocking got better, so correlation alone does not predict flocking.

## Where to look
`debrief.md` (first section: current standing; then full history), `docs/step22-weighted-alignment.md` and `docs/step23-repeats.md` for the final runs, `docs/best-run-step22.md` for the best run's settings.f  
