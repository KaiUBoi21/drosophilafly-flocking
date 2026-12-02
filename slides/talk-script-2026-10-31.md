# Talk script (update, 31 Oct 2026): fly connectome flocking

About 8-10 minutes. Previous talk: `talk-script-2026-10-27.md`. Every result is **TAUGHT** flocking (a teacher with true positions); nothing is a strict-goal result. Video to play: `videos/step22-weighted-real-layout100.mp4`. Details: `docs/best-run-step22.md`.

**One-line message / 一句话:** With one change to how we fit the readout, the frozen fly connectome now flocks (polarization 0.77 vs 0.28 chance), beats the scrambled-wiring control, and fails when flies are blind. It is one seed, so it needs a repeat.
中文：只改了读出的拟合方式，冻结的果蝇连接组现在能集群（极化度0.77，随机0.28），优于打乱接线，蒙眼则失败。目前只有一个种子，需要重复。

## Spoken summary (about 1 minute)

Last time the fly brain was above chance but unreliable, 0.52 against 0.28, and I had no controls. This week I ran the controls and tried to raise the ceiling. The controls at that setting showed real wiring at 0.52 and 0.53, rewired wiring at 0.28 and 0.23, and blind flies at 0.23, so the effect was real but weak. I then spent several nights trying to push the brain's match to the teacher above about 0.58, and nothing worked: different inputs, readouts, a second brain copy, a trainable front-end, and training all the connection weights the way the street project did. The last idea was to weight the loss so that decisions with large steering commands, where alignment matters, count more. That gave the best result so far: the real connectome reaches polarization 0.77 over twelve starting layouts, the scrambled wiring 0.58, and blind flies 0.23. It is taught flocking with a teacher I modified, it is one run with one seed, and I want to repeat it before claiming it.

---

## Slide 0 (or when "correlation" first appears): what the two scores mean (1 min)
- **Held-out correlation** is the standard Pearson correlation coefficient (Karl Pearson, 1890s); in the code it is NumPy's `corrcoef`. I did not invent it. I compare the fly brain's steering with the teacher's steering (each from -1 full left to +1 full right) on many decisions from groups the brain never trained on. 1 = copies the teacher exactly, 0 = no relation. It is an imitation score, not a flocking score.
- **Polarization** is the standard collective-motion measure (Vicsek and Couzin line of work): the length of the group's average heading vector. 1 = everyone heads the same way; about 0.28 is what random headings give for 10 flies. This is the flocking score.
- Only the use is mine: correlation applied to our teacher/student setup. It does not predict flocking: the best run has lower correlation (0.40) than the unweighted one (0.44-0.50) but flocks much better (0.77 vs 0.53), because correlation counts all decisions equally while flocking depends on the small alignment part.

Say: "Correlation is the standard Pearson correlation. I compare the fly brain's steering with the teacher's on situations it never trained on. It tells me how well it imitates, not whether it flocks. For flocking I use polarization."

## Slide 1: Where we were (1 min)
Last time: frozen connectome + linear readout + DAgger, gain-12 teacher, polarization 0.52 over 12 layouts, range 0.17 to 0.86, no controls. A plain image network flocked at 0.93-0.97.

## Slide 2: Controls on that result (1 min)
Gain 12, 12 layouts, two DAgger seeds. Real wiring 0.52 and 0.53. Rewired 0.28 and 0.23. Blind 0.23. Chance 0.28.
Say: real wiring beat the controls, so the effect is real, but it is weak and varies by layout.

## Slide 3: What did not raise the ceiling (1.5 min)
The match to the teacher stayed near 0.58 whatever I changed:
- input gain, motion input, random signs: 0.43-0.58
- more data: underfit by information, not by data
- second mirrored brain copy: no real gain
- trainable front-end on top of the brain: worse (0.37-0.46)
- teacher alignment gain 16 and 24: failed (corr 0.05-0.07)
Say: the limit is the information the frozen wiring passes on.

## Slide 4: Training the connectome weights (1 min)
Street-project recipe (all 25.5M gains, window 16, lr 0.04): held-out corr 0.00 to 0.05, stopped at step 600 by a pre-set rule. Gentle fine-tune from our earlier checkpoint: 0.13 to 0.16. A plain pixel ridge (not a fly brain) reached 0.45-0.47 polarization, so 0.52 was not far above a simple baseline.

## Slide 5: The idea: weight the loss (1.5 min)
Squared-error imitation mostly rewards big movements (cohesion and separation); alignment is a small slice, so it is under-fitted. Fix: weight each training decision by 1 + 30 x (command size / spread), so large commands count more. This is a stand-in for "alignment matters here". Offline it lifted the match from 0.58 to 0.60 (true alignment weights: 0.62). Fitting the alignment part separately gave nothing.
Teacher is unchanged: LocalBoids, 20 mm view, alignment gain 12 (ours, not published).

## Slide 6: The result (2 min) — play the video here
| Run | Polarization, 12 layouts |
|---|---|
| Real wiring, weighted | **0.77** (sd 0.12, range 0.50-0.93) |
| Rewired, weighted | 0.58 (sd 0.14) |
| Blind | 0.23 (chance) |
| Real wiring, unweighted | 0.53 |
Real minus rewired, paired by layout: +0.19, standard error 0.05, higher on 10 of 12 layouts. Video is layout 100 (0.93), one of the best, not typical.

## Slide 7: What we can and cannot say (1.5 min)
Can say: taught flocking from pixels with the frozen fly connectome, clearly above chance; blind flies fail, so it uses what it sees; real wiring beat rewired in this run.
Cannot say yet:
- It is one DAgger seed; earlier repeats moved results by 0.1 or more.
- Weighting also lifted rewired (0.25 to 0.58), so much of the gain is the weighting, not the wiring; the wiring's share is about 0.19.
- The rewired run chose a much heavier regularization (100,000 vs 100), not a matched comparison.
- Held-out match to the teacher fell to 0.40 while flocking improved.
- The weight is a proxy, the teacher is modified, 10 flies, one layout set.
- The plain network still flocks more (0.93-0.97).

## Slide 8: Next steps and asks (1 min)
1. Repeat with a second and third DAgger seed.
2. Rewired and blind controls at matched regularization.
3. Weight by the true alignment part, and scan the weight strength.
4. Isolate each ingredient (gain 12, DAgger, weighting) on equal footing.
5. More layouts and flies; then the strict goal.
Ask: is the modified teacher acceptable as the main-goal teacher? Is one seed enough to report, or should I wait for repeats?

---

## Likely questions
- **Where does "correlation" come from? Did you make it?** Standard Pearson correlation (`corrcoef`), not mine; I apply it to teacher vs student steering on held-out groups. It scores imitation, not flocking; polarization scores flocking.
- **Is 0.77 flocking?** Clearly above chance (0.28) and the video looks like flocking, but not as strong as the plain network (0.93-0.97), and it varies by layout (0.50-0.93).
- **Is it the wiring?** Partly. Real beats rewired by 0.19 in this run; weighting helps both. A repeat and matched controls are needed.
- **Why weight by command size?** Alignment is a small part of the command; large commands are where it shows up. It is a stand-in for the true alignment part.
- **Why did correlation with the teacher go down?** The weighted fit prioritises large commands and fits the rest less well; correlation alone does not predict flocking.
- **Is the wiring modified?** No. Real connectome, frozen; only the linear readout is fitted. Rewired = the same connections shuffled, a control.
- **Is this strict flocking?** No. A teacher with true positions shows the steering.
- **Relevance to real flies?** Real flies do not flock; this tests whether the wiring can carry the task.
