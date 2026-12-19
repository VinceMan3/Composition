# DONE

# Night log, Dec 19, 2026

A running log so any session can pick this up. Newest entry last. Work folder for renders is a scratch folder; finished scripts and stills are copied to `tools/preview/style-sheet/` (laptop only, not in git).

- **1:30 am. Done:** read the notes, checked usage (5 hour window 58%, week 43%). Budget for the night: stop near 70% of the week so there is enough left to finish the app. **Next:** round 4, figure first.
- **1:50 am. Done:** his feet. They were off the floor by up to 6 cm in some poses; `app/figure/plant.js` (new, not merged yet) now sets both feet down in every pose, checked from four sides. Round 4 sculpt for the main pose is done and checked up close: hands, ears, cheekbones, nose, brow, trunks, feet with toes, both thighs textured, less grain on the abs. **Half done:** wall picture figures are being re-sculpted. **Next:** YORK plates, wall pictures, then one full-size set.
- **2:01 am. Done:** wall pictures redone (faces, real boxing shorts, flag words no longer cross his back), plates say YORK, small test renders checked. Recipe copied to `tools/preview/style-sheet/recipe/` (the round 3 scripts are kept in `recipe/round-3/`). Pose sheets: `round-4-every-pose.png` and `round-4-feet-every-pose.png`. **Half done:** the full-size set is rendering. **Next:** the look plan, then build its first steps.
- **2:04 am. Done:** `notes/look-plan.md`. Branch `feet-on-the-floor` started with a new check for the feet. **Half done:** full-size stills still rendering. **Next:** run the checks, merge, then the room behind the notebook.
- **2:07 am. Done:** step 1 of the plan, feet on the floor, merged (PR 28). Checks: 514 app, 510 preview. **Next:** step 2, the room behind the notebook, on branch `the-room`. Scratch folder: `%TEMP%/claude/s/306428016478/scratchpad/w`.
- **2:13 am. Done:** full-size pair rendered; notebook framed by the garage on branch `the-room` (not merged): styles/base.css, content/colors.css, sw.js, app/main.js. **Half done:** close-ups and the final room pictures are rendering; `art/garage-*.webp` are small placeholders until then. **Next:** swap in the final pictures, run the checks with the renders finished, merge.
- **2:27 am. Done:** round 4 stills copied to `tools/preview/style-sheet/round-4-*.png`; the room finished with its final pictures (173 KB for a phone, both looks) and 5 new checks. **Half done:** last run of the checks before merging. **Next:** merge, handoff, stop there.
- **2:30 am. Done:** step 2, the room, checked (519 app, 515 preview) and merged. Stopped here on purpose: step 3 is a page by page round that needs Vince's eye, and step 4 copies whatever he settles on round 4.

## Choices made for Vince
1. **Atlas** is now a low side lunge with both feet down. Before, his left foot was 33 cm in the air.
2. **Raised heels** stay raised; to keep the other foot down, the hips drop up to 6 cm and that knee bends more (side chest, side triceps, the back poses, abs and thighs).
3. **The flag** has its words on three lines, so they no longer cross his back.
4. **How much garage shows on a phone:** 26 px on top, 7 px at the sides; more when the notebook is closed. The page margins gave up a few pixels to pay for it.
5. **The wooden desk** picture is gone; the garage replaces it on wide screens too.
6. **The phone's top bar** takes the garage's dark brown instead of baby blue.
7. The switch under More still says Paper and Dim garage. It could say Lights up and Lights down.

## What looks weak
- The app's own figure is still the pencil one. Next to the garage it looks flat, and purple in the dim look.
- The stills' figure: the neck is busy up close, and the hands are smoother than the forearms, so the wrist shows a join.
- The legs are still grainier than the trunk in the stills.
- Cards, buttons and headings still have the old printed offset shadow, which clashes with the real shadows around the notebook.
- On a wide screen the notebook covers most of the equipment.
- Not tried on a real iPhone. The strip under the clock and the home bar need his eye.

# The second half, Dec 19 (PRs 30 to 34)

All 8 steps of the look plan are built and merged, then a pass over every page at 320 and 390 px in both looks.

- **PR 30:** the clay figure in the garage on the Map tab, model down from 20 MB to 3.3 MB. New room pictures.
- **PR 31:** one set of materials for every page; ten sizes of type instead of 24; Lights up and Lights down.
- **PR 32:** 46 card pictures and 7 corner sketches made from the clay figure.
- **PR 33:** enamel, cloth and card stickers, coffee ring, icon, the light flickering on at the first open, the pose strip.
- **PR 34:** fixes on the smallest phones, and these notes.

## Choices made for Vince
1. **The skin** is smooth, with clean cuts and almost no grain. Biceps slightly smaller.
2. **This week** on clay runs from amber to deep maroon, with the sets still written out.
3. The look switch says **Lights up** and **Lights down**.
4. **Garage extras:** a clock, a kettlebell and a heavy bag.
5. **Card pictures:** each muscle has its own pose and side, on a sunburst that is blue lights up and maroon lights down.
6. **Stickers:** plates, clubs and elites are enamel pins; shields and bag work are patches; road work is a steel sign; tickets and page seals are card. Every design and word is the same.
7. **The first open:** the garage light flickers on over the cover. Once only, silent.
8. **The pose list** is a strip under his feet, and stays open until it is put away.
9. The hand-drawn back double biceps on Stats, the hanging gloves and the ribbons were left alone.

## What looks weak
- His eyes are rough when zoomed all the way in, and his face is plain up close.
- The hip flexors card shows very little red: that muscle sits deep under the trunks. It is also the hardest one to tap (the list is the easy way in).
- The shape of a few back muscles has a slightly ragged border up close (rhomboids, lower traps).
- The hanging gloves and the ribbons are still flat drawings next to the stitched and enamel ones.
- Not tried on a real iPhone: how smoothly he spins, and the strips by the clock and the home bar.
