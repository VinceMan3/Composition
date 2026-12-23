# Composition: where things stand (Dec 22, 2026)

Read this first in any new session about Composition, whether in Claude Code on Vince's computer or in a claude.ai chat. `CLAUDE.md` holds the working rules; `README.md` and `tools/README.md` explain how the code fits together; this doc is the status. The other notes live next to it: `notes/roadmap.md` (the plan to finish the app), `notes/muscle-map-plan.md`, `notes/feel-plan.md`, `notes/programs-plan.md` (dropped for now), and `notes/video-style.md` (how the videos should feel: a first draft from Dec 23, waiting for Vince's changes; read it before the next cut of the squat short. The figure can already swell and color a muscle; his face has no moving parts yet).

Since Dec 18 these notes live in the repository, so Claude Code can read them. The claude.ai Project's `claude/handoff.md` only points here. Keep this file current at the end of every round.

## Start here (night of Dec 22): the look round, branch `legs-and-trunks`
Built on Vince's list at the top of `notes/video-plan.md` and his style guide, `notes/visual-style.md`:
- **Him:** squat legs the right way round to 3 cm below parallel; trunks that stay a slim V, cover the
  sides of the pouch too and have no holes; a closed hip in the deadlift; a square jaw and stronger face.
- **Metal:** old nickel 3 and old brass 2, plain things dark cast iron, all with a soft live
  reflection of the room and smooth edges (`MIRROR` and `rounded()` in `gym3d.js`). Plates say BARBELL, STANDARD,
  pounds and kilos in black, on both faces, so the writing always looks outward.
- **Gym:** a two tone tiled wall (color below, cream above), calmer light (Day B, Dim 2), and
  equipment lit about three times sharper from the same size picture (`pack_rows` in `export.py`).
- **Lifts:** nothing in the gym stands in front of him, from any side (`CLEAR` in `gym3d.js`).
- **The bar presses into him:** 12 mm into the upper traps in the squat, which rise on both sides of
  it like a divot (never up round the bar), and 3 mm into the sternum at the bottom of the bench. The numbers are `press` in `lifts.js`;
  the dent is `pushed()` in `figure3d.js`, with the same sums in `touch.js` for the checks.
- **Later (Vince's idea):** a body that gives way to whatever it touches; see "Later" in milestone 5
  of `notes/video-plan.md`.
- **The videos** (Vince's OK, Dec 22): `liftrec.py` now records every point of his skin from the app's own
  drawing, and `master.py` replays it in Blender, so trunks, folds and the dent are always the app's.
  The skin no longer hangs on Blender bones; the bones are keyed beside it for later. Same metals and
  calmer light as the app. `NAME`, `SIDE`, `AIM`, `LENS` and `HIDE` make another view.
- **The plain patch on the side of his hip** is right: the bony point (greater trochanter), where glute
  turns to tendon. It has no muscle to light. Vince asked; change it only if he wants it lit.
- **Weak spots:** his forearms are a little lumpy folded behind his head (Vacuum); seen from behind,
  a small flat patch still shows in the fold of the hip at the start of the deadlift. Zoomed far
  in, tiny dark specks show along some shadow edges, and the bar has flat sides. On the bench, one upper
  arm shows a few tiny marks up close (folded sliver triangles; `tidy()` in `master.py` cures them in the videos).

**Dec 23, after Vince saw the squat videos:**
- His upper arms spun half a turn on the way down and up ("the biceps pop out at the top"). The biceps now
  always faces the forearm, and in the squat the arms are locked to his back. A check measures both; the old
  code fails it by 180 degrees.
- He likes the warm skin best: his skin keeps its color in the lifts. Only the Map's This week view goes to bare clay.
- A quick way to a video: `python tools/art/clay/apprec.py squat out` films the lift in the app's own 3D gym,
  about 5 minutes against 25 or more for the traced light. He found the traced one "only slightly better for
  the time it took".
- Small things (a kettlebell, a dumbbell) that would block him now go whole; before, the view sliced them.
- His knees ease in and out of the squat and the deadlift (`EASE` in `lifts.js`); before, they snapped loose and
  snapped straight. How far he leans to clear the bar in the deadlift is now one smooth line of numbers (`clear`),
  not a search at every moment, which made his hips wobble. `leastLean` works the numbers out again.
- The helper muscles are a deeper orange, to stand out on the warm skin.
- The flat gym pictures are all redrawn with the new metal, plates and tiles.
- **Form, after real lifters (his yes, Dec 23):** the deadlift starts with the hips clearly above the knees, the
  bench feet are tucked back and wide, and he looks ahead at the bottom of the squat.
- **The first short:** a draft script is in `motion/scripts/squat-depth.toml` (Kubo et al. 2019, read as an abstract
  so far), rewritten to sound like him. Kokoro is installed (his yes, Dec 23) and `tools/video/speak.py` reads a
  script aloud and times every word. **Waiting for his answer:** the script, a half squat for the video only, and
  which voice (he has samples of Michael, Fenrir, Puck and Echo). Claude suggested making this one short before milestones 2 to 4 of the video plan.
- **Weak:** the floor in front of the rack is too bright with a hard edge, and things that are put away
  leave their shadow on it. Both are baked into the gym's light.

## Before that (evening of Dec 22): milestone 1 of the shorts, the three lift bugs fixed
**Vince approved the plan** (`notes/video-plan.md`, his nine answers at the top) and milestone 1
is built: the bench bar in the palm with every finger and thumb closed round it
(`app/figure/grip.js`), the squat one smooth move each way to his depth with a short pause, the
deadlift bar over mid foot touching but never crossing the shins and a real lockout, the lost
plates back on the deadlift bar (the build scripts mark objects instead of trusting names; the
gym exported again), and the muscle colors for bench and deadlift following the two reviews
(also in `content/lifts.js`). The definitions are in `motion/` (read `motion/README.md`).
**Next (changed later that evening):** Vince tried the lifts and milestone 1 is reopened. The list
is at the top of `notes/video-plan.md`: the squat's legs roll backward past parallel and its depth
is not met, the trunks crop through, and the metal, tiles and dim walls need a new look (he approved
matte iron). Done from that list so far: the squat's adductors are helpers (orange), not main.
No recording session: milestone 2 solves the motion from the definitions, and online
videos are only for looking at (plan section 3).

- **How the lifts work now** (`app/figure/lifts.js`): keys as before, but two keys the same is a
  hold and everything between holds is one minimum jerk move through the keys between
  (`phases()` and `at()`, exported for the checks). The deadlift raises his hips until the shins
  clear the bar (a lean search against `FRONT`, the measured front of the thigh and shin). The
  grip is `grip.js`: a point in the palm on the bar, the palm turned to face it, the forearm
  twisting 40/60 as in `poser.js`, each finger closed joint by joint until it touches, the thumb
  pointed round the far side.
- **Measuring on the skin:** `app/figure/touch.js` poses the model's points on the computer, the
  same sums as the drawing, so checks measure the real skin: `lifter.touch()`, `lifter.depth()`,
  `lifter.hold(t)` to stop a lift at one moment for pictures.
- **The checks** (all pass): palm touching the bar, fingers round it, nothing through him, shins
  touched not crossed, squat depth 2.5 to 4.5 cm, no stop except in holds (catches both old squat
  stops), no unfiled geometry inside a bar (catches the old lost plates).
- **Installed:** OpenSim 4.6 and Pose2Sim 0.10 in the conda environment `opensim`
  (`%USERPROFILE%\anaconda3\envs\opensim\python.exe`). License notes in the plan.
- **The gym export ran here** in a working copy in the scratchpad, using the wall pictures and
  `gloves.blend` an earlier session left in its own scratchpad
  (`%LOCALAPPDATA%\Temp\claude\s\173005795352\scratchpad\w`). Those temp folders can be cleared;
  if they are, `pic-ph-*.png` come from `tools/art/clay/photos.py`, `gloves.blend` from
  `stickers3d.py` with `SAVE=gloves.blend` (clay README, step 1 of the stickers), and the other
  `pic-*.png` are the pose pictures the clay recipe makes.
- **Weak spots, honestly:** the bar sits across the top of the palm, not on the heel of the hand
  where coaches put it for the bench (the figure's thumb muscle is too firm there); the deadlift's
  knees-then-hips order is written down but not checked yet; the body range has no ANSUR numbers
  yet (milestone 3); the master videos in `videos/` were made before these fixes and need making
  again.

## Earlier on Dec 22: the exercise shorts plan
**Plan only, nothing built.** Vince asked for 30 to 60 second vertical exercise shorts made from
written exercise definitions, with OpenSim as the source of truth, checks over a range of bodies,
a free voice and captions. The plan is `notes/video-plan.md`: the causes of the three lift bugs
(bench bar through the hand, squat stops halfway, deadlift bar through the shins and two plates
filed under the building), the tools and their licenses, the milestones and his questions.
**Next:** his answers and his approval, then milestone 1 (the three bugs fixed, the definitions
written, OpenSim and Pose2Sim installed, the recording session).

Found on the way: OpenCap's terms forbid for-profit use, so the plan uses Pose2Sim on the laptop
instead; MuscleWiki, Precision Nutrition and ACE allow no downloads or reuse; the app's
deadlift and bench highlights disagree with two systematic reviews (section 7 of the plan).

## Start here (night of Dec 22)
**The gym is real 3D now, and he lifts in it.** This is the plan in `notes/3d-gym-brief.md`, built overnight. **Next:** Vince's verdict on the stills and on his phone; then the master scene's videos at full quality, moving things (`notes/moving-things.md`), and the anatomy layers.

- **The gym in the app** is the whole of `gym.py` as real shapes, drawn live with him by `app/figure/gym3d.js` (three.js, one file, no build). The light of the bulbs is baked into pictures, so the phone does no lighting; both looks have their own (`model/gym/day-*.webp`, `dim-*.webp`) on the very same shapes: the dark look is made from the light look's `gym.blend` (`SHAPES=`), or a kettlebell or two came out turned differently and its light did not line up. `gymship.py` stops if the shapes differ. Each wall kind is its own piece, so the wall picked for each area shows. Earned metals, put away things and the try-on previews work as before (`refresh3d` and `tryOn` in `app/garage.js`). The old room pictures stay for phones that can't draw 3D, while it loads, and in the one-file preview.
- **Spinning him leaves the room still on screen,** as the pictures did; during a lift the camera goes round him instead.
- **The lifts:** Pose has a Lifts row (Squat, Bench press, Deadlift). He walks to the rack or the platform and does it on a loop, the main muscles red and the helpers orange, until you pick a pose. The moves are worked out in `app/figure/lifts.js` from the key positions in `notes/lifts.md`: feet are held flat on their spots and hands round the bar by two-bone reaching, both checked to within 2 cm (they land within 1 mm). The flat bench comes out only for the bench press; the incline bench and the towel step aside.
- **Making it:** `tools/art/clay/README.md`, "The gym in real 3D": `export.py` (about 20 minutes a look), then `glb.py` and `gymship.py`. Raise `CACHE` in `sw.js` with every new export (`composition-v25` now). The photos on the walls keep their own picture layout (`UVMap`) next to the light's (`light`); both on one layout made them bake as smudges, and two active layouts crashed Blender's bake.
- **The master scene for videos:** `tools/art/clay/liftrec.py` records each lift from the app, frame by frame; `master.py` opens the exported gym, rebuilds him in Blender from `model/figure.*` (same skin, bones and weights), keys the lift onto his bones, moves the bar with him and renders a phone-shaped video with Cycles: 720 by 1280 at 64 samples by default (`FULL=1` for 1080 by 1920), about 25 seconds a frame on the laptop, so an hour a lift. Anything between the camera and him steps out of the shot. The videos go in `videos/` in the project, which git leaves out (too big); the commands make them again.
- **Weak spots:** the bench press camera looks down steeply so the near plate stays out of the way; the deadlift starts on the low side (hips 8 cm above the knees with the shoulders over the bar; many lifters start 10 to 20 cm higher), so it reads a little like a squat at the bottom; plates do not slide on sleeves and machines do not move yet; the gym is about 6 MB to fetch the first time (then kept); and not timed on a real iPhone yet, only the iPhone check (which now waits for the 3D gym and squats). The master videos are clay-skinned: no skin detail, plain studio camera, no music or titles; the YouTube style is the next step there.

**The iPhone check** passed in full on this round (run 51022157724, the 3D gym and a squat included). A later run found one timing item (the first Move checked its pictures while the 3D gym was still coming in); it now waits up to 10 seconds. After that GitHub had no Mac free three times; once merged, the iPhone check on `main` (run 51055687658) passed in full.

**Videos so far** (in `videos/`): squat and deadlift from the front three quarters, bench from three quarters by his head, each one rep looped about 5 seconds, clay skin, no sound.

**Choices made for him:** high-bar squat, conventional deadlift, a medium bench grip; the lift loops with no sound; the camera angles; the room staying still when he spins outside a lift; the garage door half up in both looks (one shape serves both); the flat bench's size and place under the rack.

## Start here (evening of Dec 21)
**Three of Vince's four pieces are merged:** the neck and chin (PR 55), the previews (PR 56) and one connected gym (PR 57). Moving things is planned, not built: `notes/moving-things.md` has the plan and three questions for him. **Next:** his verdict on the connected gym and the previews, his answers on moving things, then phase 5 of `notes/roadmap.md`.

- **Neck and chin:** the throat is cut back below the jaw (`sculpt.py`, after `body=-sd[sl]`, and the nape is carved the same way or it fills the throat again), with two neck cords, and the back of the jaw is a touch fuller (`face.py`). Cards, page drawings, poses and the still are drawn again.
- **One connected gym:** `tools/art/clay/gym.py` builds the whole floor (five areas, walls, roof, bulbs, posts, a garage door, a fan, buckets, a broom); `notes/connected-gym.md` has the floor plan and how it is drawn. Each area is seen from where he stands, with the other areas in view where they really are. In the app, going to another area slides the room the way you turn and dims for a moment (`changeRoom` and `sideOf`); the Move strip has a small floor plan on top (`app/plan.js`), tap a dot to walk there. Room pictures are now `art/room-<area>-<wall>-up/down(-wide)(-soft).webp`; the old `garage-*.webp` are gone.
- **Previews:** each Gym card has "See it in chrome", "See it in gold" (and black and gold, red, hung). The card shows it with a PREVIEW tag for 4 seconds; the one in the garage changes too and breathes (`tryOn` in `app/garage.js`).
- **Making the gym's pictures** now takes about two and a half hours (`gym.sh`, then `cut.py` for each look, then `bash tools/art/clay/putin.sh` to list the art in `sw.js`). `lib.py` builds its boxes from data now; with `bpy.ops` the whole gym took over ten minutes just to build.
- **Offline cache:** `composition-v22`.
- **Weak spots:** an area seen from another one always shows its own kind of wall, not the one picked for it; the earned metals of other areas are left out of the view (they would need every combination drawn), so a gold machine looks plain from across the room; the art grew by about 6 MB; the photographs on the walls still show the older sculpt; turning is a slide of a flat picture, not a real walk.

**Choices made for him:** the floor plan (rack and platform side by side, the cable corner and chest and back across from them, legs in the lean-to; garage door on the cable side), where the two steel posts stand, dropping a few extras that stood where another area now is (the calf raise beside the rack, a plate tree and a spare bench), rubber mats or oak strips under each area, the clutter, the half-second turn with no sound, 4 seconds for a preview, "Area" in the Move strip, and the slimmer throat and jaw numbers.

## Start here (midday of Dec 21)
**The gym you build by training is in the app,** with everything from Vince's notes that morning ("complete the gym", more things to earn, make it customizable). `notes/gym-unlocks.md` has the table, how it works, and what he still has to decide. **Next:** his verdict on the look and on the numbers, then moving things around.

- **Stickers are retired.** What people had is kept in their saved notebook, not shown. In their place: 23 things in five places, 44 steps, chrome then gold (`app/gym.js`). The Gym page is under More; an earned thing can be put away.
- **Five places to stand and five kinds of wall:** Move, beside Pose on the Map. The lights dip and he is there (`changeRoom` in `app/garage.js`). Which room and shadows: `styles/rooms.css`.
- **Every thing is its own picture,** standing at its own distance, so nothing stretches when the camera tips. A check drags both ways and measures.
- **The figure:** a chin, softer cheeks, true ears, bigger arms and forearms, deeper cuts in the back. Hip and glute muscles show through the trunks when picked. All 46 cards, the poses, the stills and the figures on the pages (now pen drawings, always centered) are drawn again from him.
- **The dim look keeps its gold** on dividers, the frame and labels.
- **Making the gym's pictures:** `tools/art/clay/gym.sh` then `cut.py` (its README has the steps). Never start it twice: check with `ps -ef | grep gym.sh` first.
- **Weak spots:** the adductor magnus card shows only a sliver (it sits deep); the photographs on the walls show the older sculpt; some machines are partly cut off by the edge of a phone until Move is open and he steps back.

**Choices made for him:** the numbers for the machines, the deadlift bar going by bodyweight, all walls free to pick, the words on the chalkboards, which wall comes with which place, and that a place change dims the lights (no sound).

## Before that (the night before Dec 21)
**Vince's ten changes and the welcome for new people were built overnight.** It is merged (PR 50) and live.

- **The figure** is sculpted again: bald, simpler face, real arm shapes, more in the legs, back, abs and ribs, veins, trunks with folds. Fibers and veins come up when a muscle is squeezed. The chest is split in three by height in `live.py`.
- **His feet stay on one spot.** Sideways turns him and the room keeps still; up and down only tips the camera, 12 degrees at most, and the room tips with it (`placeCamera` in `app/figure/figure3d.js`). The check reads his real foot joints and allows 3 px.
- **The light look** is the opposite of the dark one, with its own gym (`scene.py`, style `day`), notebook pictures, blue trunks and blue card pictures. The dark look is calmer and keeps its purple.
- **The room:** a rack of silver dumbbells stands on the left wall. No Turn button, except on phones that show the flat drawing.
- **Cards** always show the name, the group, the number and "Tap to flip", with a gold line and corners.
- **The cover** has a gold plate (`plateFor` in `app/pages/cover.js`): what was really lifted and the way to the next club, or pages filed.
- **Pages** have a lit and shaded sheet (`tools/art/notebook/lay.py`) and the edge of the next one under them.
- **A bug fixed on the way:** the browser could push the whole notebook up to 47 px sideways when it brought a box into view. `body` is `overflow: clip` now, and a check holds it there.
- **The iPhone check** (runs 50757642185 and 50760748878, the second on the merged version) passed: every tab opens on one tap, the notebook goes down and comes up by tap and by finger, no page errors. It found one real flaw first: right after opening, the pages behind showed through the cover until its picture was painted. The cover has solid card under it now (`--pad-card`), and the iPhone check looks for it.
- **The opening is not slower.** One iPhone run opened in 33 seconds against 22 the night before, so old and new were timed in turns on the laptop in Safari's engine: 4.8 and 4.7 seconds. The slow one was a busy Mac. A real phone has not been timed.
- **A bug only the live site had** (from Dec 20): the opening screen asked for its twelve pictures one folder too high, so none were ready when the cover opened. Every check served the app from the top of its address, where the mistake works. Now the checks and the iPhone run serve it from `/Composition/`, and this is fixed.

**Choices made for him that night:** the 12 degree tilt; where the rack and the plate tree stand; warm lamps on the cards in both looks; deep blue buttons, gold, and burnt orange for boxing and the margin line by day; done is blue by day and green in the dark; the plate counts real lifts and not estimates, and its bar runs from zero to the next club; a new sticker is slapped on the back cover; the words of the welcome and the empty pages.

## Start here (Dec 20, afternoon)
**The second try at the feel of round 6.** After the overnight round Vince could not change tabs on his iPhone 12, the drag lagged, cream still flashed, and the Map had too little room for him. `notes/smooth-slide.md` has the cause as far as it is known, what changed and what was and was not proved. **Next:** his verdict, from https://vinceman3.github.io/Composition/ (it works away from home). Then, with his OK, the welcome for new people and helpful empty pages.

- **Nothing is ever hidden and shown again, only covered.** The waiting pages lie painted under the open one. While the notebook is down, the real one waits as a dot behind the tabs and a light copy of its top edge (`.peek`) shows. Keep it this way: an iPhone throws away a tap whose touch makes something appear.
- **The notebook and its pages always have a transform,** even at home. On an iPhone, going from `none` to some, or changing `z-index`, paints all of it again. The numbers are in `notes/smooth-slide.md`.
- **No `background-blend-mode`.** An iPhone leaves it out.
- **The opening screen** (`app/opening.js`) loads the pictures, letters, pages and the figure before the notebook shows. It gives up waiting after nine seconds.
- **A new version goes into the offline copy whole or not at all** (`renew` in `sw.js`), and shows at the next launch.
- **Real iPhone Safari:** push a branch whose name starts with `ios` and GitHub runs `tools/ios/drive.py` on a Mac with an iPhone 12 simulator (see `tools/README.md`).
- **One garage** (`app/garage.js`) stays still behind everything; only the notebook moves (`app/lower.js`, speed and bounce named at the top; no lean any more). Map is not a page any more: the notebook stays open to its page, marked `is-under`, while it is down. Phones that can't draw him keep the Map as a page on paper.
- **The room's picture** comes from `tools/art/clay/scene.py`, camera `mapwide`, through `rooms.py`. **The still picture of him** comes from `still.py`; run it again after any change to the model, his stance or his colors.
- **The notebook** is a thick pad (`styles/notebook.css`) put together from pictures made in Blender by `tools/art/notebook/` (`make.py` renders all of them). Everything is measured in `--u`: the pad is 362 of them wide on any screen. Pages are cut to its shape with `--cut-shape`; the tabs are a card of their own.
- **Dividers** in Notebook, Stats and More: `app/dividers.js` and `styles/tabs.css`. The old `#library` and `#stickers` addresses still open the right one.
- **Today** keeps one lift open and folds the rest; `log.nextUp()` picks what it suggests.
- **The muscle card** goes the way the finger goes, at once, and springs only when let go (`leaning()` in `app/musclecard.js`). In `styles/map.css` the lean may only be used in `transform`, so nothing is drawn again as it moves; a check enforces it.
- **Stickers:** 16 to earn plus four that come with the notebook, in `app/awards.js`. The four are real things made by `tools/art/stickers3d.py`. A notebook with stickers from the old list starts fresh once (`stickersSince` in `app/store.js`).
- **Choices made for him and the weak spots** are at the end of the round 5 plan.

- **The figure** is one clay skin, 3.3 MB, standing in the garage. Made by `tools/art/clay/` (its README has the order). Poses are a strip beside him.
- **After any change to the model:** copy `figure.bin` and `figure.json` into `model/`, run `cards.py`, `sketch.py`, `poses.py` and `still.py` from `tools/art/clay/` again, and raise `CACHE` in `sw.js` (now `composition-v18`).
- **Materials** are at the top of `styles/base.css`: edges, keys, sunk boxes, shadows, ten sizes of type. Use those names; a check refuses printed shadows and stray sizes.
- **Stickers** are drawn flat by `tools/art/badges.py` and made enamel, cloth, card or steel by `materials.py`.
- **Pictures of any page:** `tools/shots.py` (see `tools/README.md`).

## Before that (Dec 18)
1. Vince's Dec 18 bugs are fixed in PR #22 (merged): side chest and side triceps arms held off the body (sketches redrawn; same fix pushed to `muscle-map-live-3d`), switches no longer flash black when the highlight lands (`app/feel.js` turns transitions off for one frame), and back day has its own three-quarter back double biceps sketch so Today no longer repeats Stats. Checks: 503 on the app, 500 on the preview. Phone preview updated.
2. Vince's Dec 18 notes on the figure: it does not fully match the art style; he wants a comic look with the 3D feel of clay, dramatic lighting, touchable and reacting; uneven lighting today (white torso head on, dark detailed legs); it floats and should stand in Papa's garage gym; a bit of warm skin tint; in the garage look, dark natural red lines instead of the neon purple. And "the whole app still needs to feel much more professional".
3. The plan to finish the app is `notes/roadmap.md`, with his five answers. **Next:** explore mode, a throwaway style sheet of 3 or 4 stills of the figure in the garage gym for him to pick from, then the build. Waiting on his reference images and what goes in the garage scene (asked whether Papa's '36 Ford should be in the background).
4. Working rules added Dec 18 in `CLAUDE.md` under "Getting the most out of each round": explore and build modes, ask for reference images, checkpoints with stills, a fresh session per phase.

5. **Night of Dec 18, on the Windows laptop:** checks and the phone server set up (PR #24). Explore mode: a style sheet of four stills, waiting on Vince's pick: 1 Bulb light, 2 Comic book, 3 Dim garage, 4 On the stand. They are only on his laptop, in `tools/preview/style-sheet/` (not in git), with the throwaway scripts in `recipe/`. How they were made: the app's own posed model, its gaps closed into one clay skin, a sculpted head and trunks added, rendered in Blender, then an ink pass. His reference pictures: warm bulb-lit garage gyms with maroon benches, and clay bodybuilder sculptures he feels he can touch.

6. **Vince picked still 1, Bulb light,** as the figure's look (Dec 18). Still 3, Dim garage, is liked as the same room with the lights down, maybe for the dim garage look. Comic book was too much on the eyes and hid the anatomy; the stand was extra. His notes: keep the face strong and masculine but simpler, a comic character and not a real person, no butt chin; the maroon trunks stay; add a boxing poster, jump ropes and iron dumbbells. Round 2 stills with all of that are in `tools/preview/style-sheet/round-2-*.png`. The poster is our own drawing, because a real Rocky poster needs rights for a public launch. Round 3 followed his notes in `notes/figure-round-3.md` (see 7). Then a written build plan.

7. **Round 3 of the stills is made (Dec 19),** and Vince calls it a significant improvement. **Next:** round 4, then the plan, then the first step or two of the build. His notes, answers and the rules for that night are in `notes/figure-round-4.md`. The stills: `tools/preview/style-sheet/round-3-*.png` (lights up, lights down, the pair, and close-ups of the torso, an arm and the plates, plus the wall pictures on their own). Still explore mode, nothing in the app.
   - **Figure:** fuller triceps, biceps, shoulders and forearms, a clean armpit, cuts between the muscles, and grain carved along the model's own fibers. The face was redone crisper: level eyes, strong brow, nobody in particular. Trunks kept.
   - **Garage:** plates have real holes and sit on pegs and bars, nothing overlaps, bulbs hang from lampholders screwed to the beams with a clipped cable, worn plank walls, sawn beams, one jump rope, silver dumbbells. The bench is untouched. The plates read "PAPA AL'S"; Vince wants them to read YORK instead.
   - **Walls:** Vince's answers (Dec 19): original art is fine but should stay very close to the originals and look old school, and the flag says BURN YOUR BOATS. All three pictures are our own renders of our own figure, with no real faces and no brand names: two boxers with flashbulbs, the flag, and a Kevin Levrone tribute (his pose only, no name on it). **Check rights before launch:** they echo other people's photos, so get a rights check or move them further from the references before anything public.
   - **Recipe** (in `recipe/`, run in this order, copies in a scratch folder): `pose.py poses.json`; `clay.py pose pose.npz .0025`; `sculpt.py pose` (replaces `head.py`; uses `arms.py` and `face.py`); `art.py boxing`, `levrone` or `flag` (needs the poses boxer-a, boxer-b, tribute and spread); `go.sh bulb wide 1.5 128` (runs `scene.py` and `post.py`; the cameras are wide, torso, arm, plates, walls, face, beams). One figure takes about 3 minutes, a full-size still about 3.

8. **Night of Dec 19: round 4, the plan and its first two steps are done.** Details, choices made and weak spots: `notes/night-log.md`. The plan: `notes/look-plan.md`.
   - **Stills:** `tools/preview/style-sheet/round-4-*.png` (laptop only). Start with `round-4-pair.png`, then torso, hands, feet, plates, walls, wall-art, and the two pose sheets.
   - **Step 1, feet on the floor (PR 28):** `app/figure/plant.js` settles the legs of every pose. A leg in `poses.js` can say `air: true` or `kneel: true`.
   - **Step 2, the room:** `art/garage-*.webp` behind the notebook, set by `--room` and `--room-wide` in `content/colors.css`; how much shows is `--room-top`, `--room-side` and `--room-bottom` at the top of `styles/base.css`. Offline cache is now `composition-v5`.
   - **Next:** Vince's verdict on round 4 and the three questions at the end of the plan, then step 3 (the notebook's materials, page by page) and step 4 (a test of the new clay skin).
   - **Recipe changes:** run `pose.py poses.json`, then `make.sh pose c` (clay and sculpt), `look.py pose out.png views` for a quick check from any side, then `full.sh` for the whole set (about 17 minutes). Never start two Blenders at the same second. Round 3's scripts are in `recipe/round-3/`.

## Dec 17 evening
1. PRs #19 (header sketches), #20 (feel pass) and #21 (3D figure in the Map tab) are merged into `main` (Dec 18).
2. Vince tried them Dec 17 evening: the feel is nice; keep the new moves silent (no new sounds, no buzz). Two bugs fixed: two bodies on the Map tab after turning, and the back double biceps sketch huge and stretched on Today (a stray brace in motion.css). Checks catch both, plus unbalanced braces in any stylesheet.
3. Still to do from earlier: card art snapshots from the 3D model (the card close-ups still come from the flat drawing); jagged quad edges when flexed hard; a dark hollow at the neck on the atlas from the side.

## Earlier rounds, in short
- **3D figure fixes (Dec 16, PR #21):** the trunk is one soft-tissue surface (`tools/art/3d/trunk.py`) with sculpted abs; lats and chest hang from a `shoulder` bone so lats stay broad and equal; smoother shake. Vince's favorite pose is side triceps.
- **Feel pass (PR #20):** see `notes/feel-plan.md`.
- **Header pictures (PR #19):** Today shows a framed front double biceps, Notebook a framed side triceps; every muscle group has its own corner pose (`content/poses.js`), drawn by `tools/art/clay/sketch.py` from renders of the posed 3D figure, not traced from Vince's reference PDFs (other artists' work).
- **Meet countdown (PR #18):** date and optional name on Meet day, days left on the Stats button. The More page footer is gone.

## Links
- Repository: https://github.com/VinceMan3/Composition (default branch `main`)
- Live app (GitHub Pages, serves `main`; it is on): https://vinceman3.github.io/Composition/
- Phone preview (claude.ai only, update the same link each round): https://claude.ai/artifact/Acwn2fpfJW7BZpKdkmNTDV (slug `4de7097a-2679-4a0a-b72f-d87bf6929364`). It declares the `downloads` capability so the backup and spreadsheet buttons work there.
- 3D figure test page (claude.ai): https://claude.ai/artifact/9PaRhauUXoC8JZeRTUNmXS (slug `43f01256-c4ea-41eb-a68d-f0679a6c89cd`). The model is split into two base64 text files there (`figure-0.txt`, `figure-1.txt`) because that host serves no .bin files.

## Working in Claude Code on Vince's computer
1. Clone once: `git clone https://github.com/VinceMan3/Composition.git`, then `cd Composition` and run `claude`. It reads `CLAUDE.md` on its own.
2. Branch from `main`, open a pull request with `gh pr create`, merge it yourself with `gh pr merge --merge` (Vince's standing rule, Dec 18).
3. Checks: `pip install playwright pillow` and `npx playwright install chromium` the first time; `cd tools && npm install && cd ..`. Then `python3 tools/build-preview.py`, `sh tools/serve.sh`, `python3 tools/test/run.py`, and `python3 tools/test/run.py http://127.0.0.1:8771/_local.html /tmp/p`. Expect 666 and 648 passes. **On Vince's Windows laptop this is set up already (Dec 18):** see "On Windows" in `tools/README.md`; `tools/check-all.py` runs everything in under three minutes. On a Mac with a real graphics card the 3D checks run much faster than in the cloud.
4. **Phone preview from the laptop:** the claude.ai preview page can't be updated from Claude Code. Instead, serve the app on the Wi-Fi with `tools/phone.py`; it prints the address to open on the iPhone (same Wi-Fi). Only the app's own files are shared. Windows blocks it until Vince allows it through the firewall once. Offline caching won't run there (it needs https), everything else does. For friends, use GitHub Pages.
5. Reference images: Vince can drag pictures into the terminal or put them in a folder and name the path.
6. 3D pipeline: `pip install bpy` (Blender as a Python module, run scripts with `python3 -I`) and the two Z-Anatomy FBX files (sparse clone, see `tools/art/3d/README.md`). Copy `tools/art/3d/*.py` to a scripts folder and `tools/art/3d/live/*` plus three.js and a paper picture to a live folder; `OUT=/path/ SAVE_PRE=1 python3 -I export.py` makes figure.bin and figure.json. After a rebuild, count the pixels `fig.pick` finds for each of the 46 parts at every angle: a part can vanish under the trunk surface. Skin flex lives in `skin.py`, the squeeze and caps in `live/poser.js` (`UNDER`), poses in `live/poses.js` (keep it in step with `app/figure/poses.js`). This is the old pencil figure's pipeline; the clay one is `tools/art/clay/`, which starts from its model.

## Working in a claude.ai chat (the cloud)
1. Attach `VinceMan3/Composition` with push access; it clones to `/home/claude/composition`. Branch from `main`.
2. PRs: `gh api repos/VinceMan3/Composition/pulls --input pr.json` (REST; GraphQL `gh pr` does not work there). Merge with `gh api -X PUT repos/VinceMan3/Composition/pulls/N/merge -f merge_method=merge`, as its own command.
3. Checks as above; the cloud has no graphics card, so the 3D checks run in SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`) and take a few minutes. WebKit can't be downloaded there; iPhone-only bugs need Vince's phone.
4. Phone preview: publish `tools/preview/composition-preview.html` as `index.html` plus any new or changed `art/` files (patch mode keeps the rest); publish `model/figure-0.txt`, `figure-1.txt` and `figure.json` only when the model changes.

## What is built (all in `main`)
- Notebook frame: cover with daily verse and stickers; tabs Map, Today, Notebook, Stats, More. Logging, looking back, stats, lb and kg, the dim garage look, offline (cache `composition-v17`), home-screen icon. 97 lifts plus custom lifts.
- Notebook: filed pages under a heading per month; a find box with more than five pages.
- Map tab: the live 3D figure (`app/figure/`, model in `model/`) with spin, zoom, taps from any angle, 15 poses, Flex it per muscle group, This week shading; the flat graphite figure as fallback. Baseball card per muscle, part tabs, list.
- Stats: Big Three, levels, Wilks and DOTS, charts, weigh-ins, Tape measure, Progress photos (on the phone only), calendar, records, score calculator, Meet day with countdown.
- Today: plates per side, warm-ups for barbell lifts, a corner sketch per muscle group.
- More: backup copy and paste, backup file and restore, Spreadsheet (CSV).
- Stickers: 16 to earn, hard, plus four that come with the notebook.
- When the model is rebuilt, copy figure.bin and figure.json into `model/` and change `CACHE` in sw.js.

## Open with Vince
- Before launch: rights check on YORK on the plates, the boxing picture, the flag and the Levrone tribute. All of them now show in the app behind the notebook.

## Later
See `notes/roadmap.md`. Older ideas: food log, lessons, programs (dropped for now); accounts and sync; rest-break games, trainer mode, news page.
