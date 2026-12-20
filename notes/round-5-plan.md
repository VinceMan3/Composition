# Round 5: make it quick, then make it solid

Dec 19, 2026. A draft for Vince to push on, from his notes after trying PRs 30 to 34 on his phone. Nothing here is built yet. His answers go at the bottom.

## What Vince said (Dec 19, morning)

**Keep:** the garage framing the notebook; the additions to the gym; the new sketches on Today and Notebook; the enamel and stitched look; how muscles are highlighted; the card angles on the semimembranosus, glutes and calves. "The most progress I've seen in one go." Take time, double check everything, top quality over speed.

**Change:**

1. Muscle fibers: bring a tiny bit back, only where it makes sense, such as muscles that are flexed. The problem was never the fibers, it was the same texture all over. A little goes a long way.
2. His feet should stay planted; otherwise he is floating.
3. Biceps and triceps still a tad oversized. Traps too tall when he just stands (but he likes that they got bigger).
4. Trunks: better; a slightly fuller front.
5. Gym: one kettlebell cuts through the bench, and the squat rack goes through the bench.
6. Switching tabs is not smooth: the new page goes blank, then comes back, and the sound sometimes gets cut off.
7. The page sound is like ripping a sheet out. It should be subtle.
8. After tapping something such as a new lift, the screen jumps to the top and he has to scroll back down.
9. Reorganize inside the tabs. Keep the five tabs, but everything should be "just where it needs to be": log a workout, see muscles and check stats with hardly a thought. He wants to see ideas.
10. Stats: same back pose, redrawn in the style of the new sketches.
11. The notebook is a flat thing in a 3D room. Rings, headings, stickers and the muscle card should all look real and solid.
12. Poses: the strip shows too few. List them all beside him, where there is room.
13. Face: the top of the nose sticks out too much. The line across the neck at the traps looks disconnected.
14. Stickers: fewer, harder to earn, better made. The gloves and ribbons need the upgrade too.

## What I found when I looked

- **Tab switching.** Every switch throws the old page away and builds the new one from nothing, before anything moves. On a simulated slow phone (4 times slower than the laptop) that is a pause of 102 to 246 ms, longest going to the Map, for a turn that only lasts 180 ms. The blank moment is probably the iPhone painting a big page it has only just been handed. That part is a guess until it is seen on an iPhone.
- **The scroll.** It is the same cause: a page built from nothing opens at its top, so coming back to Stats, Notebook or the lift library loses your place. Adding a lift to Today did scroll to the new lift in Chrome, five times out of five, so if it jumps on the iPhone that is a Safari difference to track down.
- **The sound.** The page sound is mostly rising hiss, which is why it reads as tearing. The cut-off is not explained yet; the likely cause is the phone waking its sound up in the same moment it is busy building the page.
- **How long the pages are** (in screens, on a 390 px phone, with the test notebook): Stats 3.7, More 2.9, Notebook 1.7 and growing with each page filed, the lift library 8.1, the sticker book 4.0. On Today each lift with a few sets takes over half a screen, so five lifts is about 3.7 screens.
- **The gym.** In `tools/art/clay/scene.py` the bench stands at (.80, 1.15), the rack post at (1.02, 1.35) and the kettlebells at (.46, .86) and (.62, .62): too close together. The other room picture uses its own spots and needs the same look.
- **Feet.** They are on the floor in all 15 held poses. What is left is the move between poses, where the feet slide, the turn, where he spins like a figure on a plate while the room stays still, and a floor shadow that is faint right under his feet.

## The order, and why

**First: steps 1 and 2.** He uses the tabs every minute he has the app open, and nothing looks professional while the page blinks. Steps 1, 3 and 4 need no more decisions. Steps 5 to 8 wait for Vince to pick from the stills in step 2.

| Step | What changes | Mode |
| --- | --- | --- |
| 1. Quick and steady | Pages stay ready instead of being rebuilt, so a switch starts at once and keeps your place. No blank moment. A soft, short page sound that always plays to the end. No jumps after a tap, anywhere | build |
| 2. Stills to pick from | Two or three layouts for Today, Notebook, Stats, More and the pose list; two or three versions of the solid notebook (rings, cover, headings) and the muscle card | explore |
| 3. The figure | Fibers that rise only in a squeezed muscle; smaller biceps and triceps; lower traps at rest; nose; neck; trunks; feet that stay put. Then the card pictures and sketches again, with the new back pose for Stats | build, stills first |
| 4. The gym | Bench, rack and kettlebells moved apart, everything checked from above for overlaps, both room pictures, lights up and lights down | build |
| 5. Inside the tabs | The layout Vince picks | build |
| 6. The solid notebook | The rings, cover, headings, paper edge and tab bar Vince picks | build |
| 7. The muscle card | A real, thick card under the bulb, front and back, with the pictures he likes kept | build |
| 8. Stickers | The shorter, harder list, all redrawn as real objects, gloves and ribbons included | build |

Each step is its own pull request, with all the checks on the app and the preview.

## Ideas for inside the tabs

The rule: each tab opens on the one thing you came for, with no scrolling. Everything else is one tap away, never further down.

- **A. Dividers.** Like the colored dividers in a real notebook: a row of small paper tabs at the top of each page. Stats would have Lifts, Body, Calendar and Records. One short page each, and it remembers the one you were on.
- **B. Front page.** Each tab opens on a one-screen summary made of a few cards; tap a card to open its full page. Calmer, but one more tap to everything.
- **C. One lift at a time (Today only).** While you train, the lift you are on is open and the others fold to a single line with a check. The next lift opens when you finish one.

**My pick: A everywhere, plus C on Today.** In detail:

| Tab | Opens on | Then |
| --- | --- | --- |
| Map | Him, full height | Poses in a list beside him |
| Today | No page yet: one tap to repeat your last matching workout, or start fresh. Training: the lift you are on | Other lifts folded; Add a lift and File the page always in reach at the bottom |
| Notebook | This week and the latest pages | Dividers: Pages, Lift library |
| Stats | The Big Three and the total | Dividers: Lifts, Body, Calendar, Records. The calculator and Meet day under Lifts |
| More | Settings | Dividers: Settings, Stickers, Backup |

## The sticker list I suggest

13 to earn instead of 20:

- **Stay:** bench 225, squat 315, deadlift 405; the 1000, 1250 and 1500 clubs; Elite squat, bench and deadlift; Million Pound Mover.
- **Get harder:** Fifty Pages becomes 100 pages; Bag Work goes from 5 sessions to 50; Road Work from 10 miles to 100.
- **Go:** First Page, Three Days In, Ten Pages, Record Breaker, and the three bodyweight ones (the Elite ones cover that ground).
- The four that come with the notebook (gloves, pose, barbell, ribbons) stay and are redrawn.
- Nobody loses anything without Vince's say: what happens to stickers already earned is question 5.

## What has to be true at the end

- A tab switch starts moving within 50 ms on the simulated slow phone, with no blank frame, and Vince says it feels smooth on his iPhone. The second part is the real test.
- Leave any page half way down, come back, and you are where you were. Tapping something never moves the page unless it is to show you the thing you just made.
- Log a set in two taps from opening the app, when a page is already going.
- Nothing in the gym overlaps anything else.
- He looks right standing, from all sides, before any pose is judged.
- No slower to open than today (first paint 328 ms on the simulated slow phone).

## Vince's answers (Dec 19)

1. **Layouts:** agrees with the pick: paper dividers inside each tab, and one lift at a time on Today. Stills first, then the build.
2. **When he floats:** only when he is spun up and down.
3. **Jumping to the top:** after adding a lift, he thinks. The progress was saved, but the page jumped back up as if it had reset.
4. **Stickers:** likes the shorter list. The powerlifting ones are his favorites: keep those, and maybe add even harder ones.
5. **Stickers already earned:** start fresh, under the new list (step 8). Pages, maxes and weigh-ins are not touched.
6. **New or worn:** a little worn. What matters most is that it looks real, like you could touch it, and 3D.
7. **His friend's back double biceps on Stats:** scrap it, along with its "Art by" credit, once the new sketch is in.
8. **WebKit, the engine behind Safari, for testing:** yes.

**Papa Al's real notebook.** Vince sent two photos. They stay on his laptop, in `tools/preview/style-sheet/papas-notebook/`, because this repository is public. What they show:

- A pocket pad bound along the top by a thin dark wire, 15 loops, each through a round hole whose rim has worn to bare cream card.
- The two corners away from the wire are cut off at a slant, not rounded.
- Cover: smooth, slightly glossy sky blue card, with the cream core showing along every edge and a few soft scuffs.
- Two pictures cut out of magazines by hand and glued on, yellowed, with a red pen line drawn around each figure and his name in red pen.
- Inside: cream paper browned at the edges, pale blue-green rules, the writing of the page behind faintly showing through, and the stack of pages and the blue cover visible past the edge.
- Purple-blue and black pen, all capitals, slanted, with a hand-ruled line between entries: "B.P. 225 LBS, OLY. SET".

## Step 1, quick and steady: built Dec 19

- **The tabs are kept, not rebuilt.** All five lie drawn under the open page (`app/router.js`), so a turn starts at once and each tab is where you left it. When something is written, the others are brought up to date in a quiet moment.
- **No jumps.** Adding a set, moving to another set or adding a lift redraws only that lift, and what you tapped stays put. A lift you add is scrolled into full view, with a second look after the turn in case an iPhone put the page back to its top.
- **The page sound** is a low, soft hush that sinks instead of rising. It starts a hair late on purpose, so its beginning is never clipped, and a phone that put its sound to sleep wakes it first and then plays all of it.
- **Speed,** on the laptop slowed down four times: measured the same way before and after, the first turn to a tab went from as long as 114 ms down to 54 ms or less, and later turns from 26 to 69 ms to 23 to 43 ms. The bigger change is that no page is built during a turn any more. (The 102 to 246 ms above was measured another way, so it can't be set beside these.)
- **Not proven yet:** the blank moment and the jump have only been tested in WebKit on the laptop. Only Vince's iPhone can say whether they are gone.

## The two unsteady checks: found and fixed

- "stickers: no console errors": a reload cut off a picture that was still loading, which the checks counted as an error. Anything dropped outside a reload still counts.
- "backup: it can be saved as a dated file": the "saved" message was gone before a busy laptop looked. It is now read right after the tap.
- Speed is now measured by itself at the end of a full run, since 14 browsers at once make any phone look slow.
A clean full run is 577 on the app and 568 on the preview.

## Step 4, the garage: built Dec 19
Every piece has its own floor. The kettlebell and the rack were not the only ones: the bar on the floor also ran through the plate tree and the bench. `CHECK=1` in `tools/art/clay/scene.py` names any two things that touch; it now finds none. While checking the stills, one bug from step 1 turned up and was fixed: coming back to the cover could set the stickers lower, over the Open button.

## Step 2, the stills: made Dec 19, waiting on his picks
In `tools/preview/style-sheet/round-5/`. What Claude would pick: Today A, Notebook A, Stats A, More A, poses C, solid notebook A, muscle card C.

## Step 3, the figure: built Dec 19 on `round-5-figure`, waiting on his OK
- **Feet:** he steps from pose to pose, one foot at a time. A foot on the floor used to slide 17 cm in a typical change; now about half a centimeter. The garage follows his feet when he is tilted, and the dark line runs along the whole sole. A new check plays every change.
- **Fibers:** none at rest; fine strands along the muscle only where it is flexed.
- **Sculpt:** no line across the neck, lower traps at rest, the top of the nose set back, biceps and triceps 7 percent slimmer, fuller front on the trunks.

## His picks from the stills (Dec 19)
- **The figure:** yes, with smoother, narrower trunks. **The dim garage:** no purple light; the same warm light, darker.
- **Notebook, closed and open:** the shape of Papa Al's pad (A) with the steel rings and raised letters (B). Rings a little darker, really going through the whole pad. No shadow over the tabs.
- **Muscle card:** C, with a little glare, and a new back: a retro design with a picture.
- **Pose list:** C. **Today, Notebook, Stats and More:** A.

## Steps 5 to 8: built Dec 19
- **5. Inside the tabs** (PR 40), **6 and 7. The notebook and the muscle card** (PR 41), **8. Stickers** (PR 42).
- **The bar, measured:** on the laptop slowed four times, tab turns start in under 25 ms; the app opens as fast as before; a set is logged two taps after opening. The first opening of the cover takes about a quarter of a second to start, the same as before.

## Choices made while he was out (Dec 19)
1. Tabs you are not on lie drawn under the open one: a little more memory, no blank moment.
2. The 3D figure still loads only when Map is first opened.
3. Tapping the tab you are on scrolls it to the top.
4. A new page, a filed page and Fix this page open at their top.
5. The backup text boxes on More are cleared when you leave the tab.
6. The cover's turning sound was softened along with the others.
7. The photos of Papa Al's notebook stay off GitHub, since it is public and a real name is on them.
8. Earned stickers are not wiped until step 8 is built.
9. You can look down on him by 20 degrees, but up by only 3: any lower and you would be under the floor.
10. The garage no longer sways as he turns; it stays with his feet.
11. He steps between poses; the kneeling poses keep the old move.
12. More of the garage was moved than he asked for, because more of it was touching.
13. Today suggests what you did on this weekday in the last three weeks, or else the workout that has waited longest.
14. A finished lift folds itself and opens the next. RPE moved off the rows into the tools of the set you are on.
15. Men or Women for the standards is asked once on Stats, then lives in Settings. Progress photos stay shut until opened.
16. Three harder stickers were added: bench 315, squat 495, deadlift 585.
17. Fresh start: lifting stickers count only lifts from the day the update arrives. Pages, miles, boxing sessions and the million pounds count everything already in the notebook.
18. The medal sticker shows our own figure, not a real person.
19. Pages lost about 12 px of height to the gap between the pad and the tabs.

## Still weak
- The garage is a flat picture, so a steep tilt can never match perfectly.
- His hairline is still a little ragged at the temple.
- The fibers are faint at full size; they show when you move in.
- The small raised "Composition" above the rings is harder to read in the blue look than in the garage look.
- The bottom corners of a long page are cut off as it scrolls by, so a card's corner can show sliced until you scroll on.
- With many stickers earned, the cover gets crowded and they cover each other until he moves them.
- The missing blank moment is proven in the laptop's version of Safari only; it needs his iPhone.
