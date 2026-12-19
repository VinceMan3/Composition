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
