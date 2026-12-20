# Round 6: the notebook comes down

Plan written Dec 19, 2026, from Vince's answers. Vince said to start with the card (Dec 19). Every step is built (Dec 20). His picks and the choices made for him are at the end.

## The idea
Tapping Map pulls the notebook down and shows the whole garage, with him standing in it. One real place: the notebook in front, the garage and him behind it.

## What Vince decided
1. Down, the notebook still peeks: its top edge and rings show just above the tabs.
2. The tab moves it, and so does a finger on the rings or the top edge. Smooth, quick and satisfying.
3. He is always there. He never walks in or fades up.
4. From Map to another tab, the notebook rises already open to that page. From the closed cover, it goes down closed. The app still opens on the cover.
5. The gym gets fuller: more equipment, more on the walls. His ideas, to choose from: a full squat rack, bench press, old calf raise machine, vertical leg press, cables, preacher curl, a rack of the silver dumbbells. His three pictures are the guide: low ceiling, warm bulbs, wood walls full of frames, maroon pads, big plates up close.
6. Pose, Turn and List in easy reach at the bottom, Explore / This week on its own. "The Muscle Map" and "Front" come off the screen. **He wants samples to pick from.** No new VoiceOver work; labels already there stay.
7. When a muscle card opens, the rings slide down out of the way, so the whole card shows with most of him behind it. The card gets a cool, quick entrance.
8. A soft slide sound, with a switch in the rough version so he can judge it by ear.
9. In this round: the hard-to-read "Composition" in blue, and the corners that slice the page. Later: the crowded cover and his hairline.

The list stays on paper: the notebook rises to show it, and tapping a muscle brings the notebook down with his card up. (Offered to Vince; he did not object.)

## Step 1: the muscle card follows the finger (done)
Measured before: it leaned the wrong way the whole time a finger dragged slowly from its left side, and sat still for about 80 ms first. Now it moves on the first frame, and the right way.

Small, so it goes first on its own. In `leaning()` (`app/musclecard.js`):
- Lean by how far the finger has moved from where it landed, not by where it is.
- Follow at once while held, with no spring. The spring is only for letting go.
- A tap still flips the card.
- Look at how much is redrawn on each move (about ten shadows follow the lean) and hold some still if it is slow.
- New checks: touching the left side and dragging right never leans left first; the lean is there on the next frame.

## Step 2: a rough version to try on the phone (explore mode)
Throwaway: no pull request, no full checks. Today's room stays in it, so the move can be judged on its own. Small switches at the top choose between:
- **The move:** A, slides straight down. B, tips back a little as it goes, like being set on the bench.
- **The buttons:** A, a row above the rings. B, a column down the right side. C, one small Pose button that opens the rest.
- **The card's entrance:** A, dealt from below with a spin. B, flips up from its back to its front. C, slapped down, with a small bounce.
- **Sound:** on or off.

At the same time, two plain grey layouts of the fuller gym, seen on a phone with him in place:
- **Layout 1, the rack behind him.** A full squat rack with a loaded bar frames him. Silver dumbbells on a rack to one side, crowded frames above, a bench end and plates close at the bottom edges.
- **Layout 2, down the middle of the gym.** He stands in the aisle. Rack and bench on one side; leg press, cables and dumbbells on the other, going back to a wall of frames and the clock.

A phone shows only about six feet of the back wall, with him in front of the middle, so four or five big pieces done well beat all of them squeezed in. Wide screens have room for more.

**Stop: Vince picks.**

## Step 3: the room
- One picture per look for phones and one for wide screens. They replace both of today's: the one behind the notebook and the one on Map.
- Wall pictures stay our own work, with no real faces and no real gym names.
- YORK stays on the plates until the rights check, as today.
- **Stills in both looks before any of it goes in the app.**

## Step 4: the build
- The room and the figure move out from inside the Map page to behind the notebook, and never move when pages turn. Only the notebook moves.
- The app opens first. He loads afterwards in a quiet moment. If Map is tapped before he is ready, a still picture of him stands in the same spot until the live one takes over.
- Nothing is drawn in 3D while the notebook covers him, to save battery.
- The finger: the notebook follows it exactly. A flick finishes the move, a short pull settles back. Dragging on a page still scrolls, and on him still spins.
- Tapping the rings while it is down brings it back to the page you left.
- The rest timer sits just above the tabs today, so it needs a place that does not cover the rings or the buttons.
- Phones that can't draw him keep today's Map page, with the flat drawing on paper.
- With Reduce Motion on, a short fade instead of the slide.
- Checks for all of it, in both looks, on small, normal and wide screens.

## Step 5: the two weak spots
- "Composition" above the rings in the blue look: two or three versions as stills, then Vince's pick.
- The bottom of a long page ends softly above the cut corners instead of being sliced.

## Step 6: finish
Pictures in both looks, all checks, Vince's phone, the merge, and `notes/handoff.md`.

## What done looks like
- Smooth on Vince's iPhone, about 60 frames a second in our own measurements.
- Feels like one garage, right in both looks.
- Everything on the Map tab still works.
- Opens as fast as now: measured before and after, and nothing big loads before the cover shows.
- All checks pass.

## The risks, plainly
- **The room is the biggest job.** The current room works in the app, so if the new one takes longer than it should, the move can ship first.
- **The still picture and the live figure must match exactly,** or he will jump when they swap.
- **Smoothness can only be proven on the iPhone.** Our checks catch slow work, not how it feels.
- **His hairline** will show more, since he gets more of the screen.

## Not in this round
The crowded cover, his hairline, looking around the gym sideways, and everything else on the roadmap. Next after this, if Vince agrees: the welcome for new people and helpful empty pages.

## What was picked and built (Dec 20)
Vince answered "Use your picks" to the rough version:
- **The move:** tips back a little on the way. **The buttons:** a row at the bottom. **The card:** flips up from its back. **The gym:** the rack behind him. **The sound:** on, following the app's own sound setting.

Choices made for him, easy to change:
- "Composition" over the rings is cream on a maroon edge in the blue look. Maroon on white and navy were tried too (`tools/preview/round-6/4-composition-versions.png`, laptop only); cream was the only one that read at that size. The big one on the cover is still maroon and gold.
- With a card up he steps back, so his shins and feet are behind the card.
- The hint under the switch shows for a few seconds, once each time the app is opened.
- He stands behind the closed cover too: his hands and the top of his head peek out around it.

Weak spots, plainly:
- Smoothness is measured on the laptop and in a slowed-down browser only. The iPhone has the last word.
- The slide sound has only been judged by its shape, never by an ear.
- Getting him ready is heavy work for the phone, once each time the app is opened. It waits for a quiet moment, or until the notebook has landed, but a tap right in the middle of it can still answer late. On a laptop slowed four times the freeze went from 1.2 to 1.9 seconds down to 0.2 to 0.7.

Measured (a phone slowed four times): the cover shows in 1.50 seconds against 1.47 before, and nothing 3D loads before it.
