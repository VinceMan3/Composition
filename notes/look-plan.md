# The look plan: Papa's garage through the whole app

Dec 19, 2026. Written overnight for Vince to push on. The stills it aims at are `tools/preview/style-sheet/round-4-*.png` (on the laptop). The rules that came before it are in `figure-round-4.md`.

## What we are building

You open the app and you are standing in the garage. The notebook is in front of you, the bulbs are on, the plates lean on the wall behind it. Turn to the Map and the notebook steps aside: he is there on the floor, in clay, under the same light. Tap a muscle and it lights up, you move in close, and its card slides up, as today.

**Lights up is the normal look. Lights down is the dim garage look.** One switch changes the whole room, the notebook and him together.

## The rules that keep it one world

1. **One light.** The key light is a warm bare bulb, up and to the left. Every highlight sits on the upper left edge, every shadow falls down and to the right. In the dim look the same light is low and the room turns violet.
2. **One set of materials.** Worn wood, black iron, steel, maroon vinyl, clay, cover board, paper, brass. Anything new on a page has to be made of one of these.
3. **One kind of shadow.** Things that touch have a tight dark line under them; things that float have a soft wide one. No hard offset "printed" shadows next to real ones.
4. **The notebook stays the notebook.** Same baby blue, cream paper, pen and maroon. It gets better paper, board and wire, not a new design.
5. **Reading comes first.** No picture behind words. The garage shows around the paper, never through it.
6. **Light on the phone.** Opening the app should not feel slower than it does now. Budgets are below.

## How the live figure gets there

The stills come from a 2.3 million point figure that takes about three minutes to sculpt and can't move. The app's figure has to turn smoothly on a phone. So:

- **He gets one new skin.** Sculpt him once standing, with round 4's hands, head, feet and trunks. Thin that down to roughly 120,000 points. Bake the fine grain and the cuts between muscles into a picture that wraps around him, so the detail costs almost nothing to draw.
- **He keeps his skeleton.** The new skin borrows the bones, the flex and the 46 muscle numbers from today's model. That is why a tap still knows which muscle it hit, and why the 15 poses, Flex it and This week carry over.
- **The pencil drawing becomes clay.** The app already draws him in two steps: first hidden notes about every spot (which muscle, how lit, which way the fibers run), then the pencil. Only the second step changes: warm clay, one bulb, a red rim, dark maroon lines.
- **The garage behind him is a picture.** It slides a little as he turns, so it has depth. His shadow on the floor is live, so his feet stay put when he spins.
- **The old drawing stays as the fallback** for phones that can't draw him.

**The risk, said plainly:** one skin stretches where today's separate muscles slide, mostly at the armpit and behind the knee with the arms up. That is the hardest part of the whole plan, so step 4 is a test, not a promise. If it fails, the fallback is to keep today's model and give it the clay look and the new head, hands and trunks.

## The steps

Each is its own pull request, checked on the app and the preview, and can be undone on its own.

| Step | What changes | Size | State |
| --- | --- | --- | --- |
| 1. Feet on the floor | Both feet meet the floor in all 15 poses | small | **done, Dec 19** |
| 2. The room | Garage behind the notebook on every page, lights up and lights down; rounded cover, steel rings, real shadows | small | **done, Dec 19** |
| 3. The notebook's materials | Paper, cover board, tabs, cards, buttons, switches and inputs all lit the same way. One type scale and one spacing scale, page by page at 390 px, with before and after pictures | medium, two rounds | **done, Dec 19** |
| 4. Test: his new skin | A scratch page with the new skin in five hard poses: front double biceps, side chest, side triceps, Atlas, vacuum. Side by side with the stills. **Vince picks: new skin, or today's model in clay** | medium | **done, Dec 19** |
| 5. He goes live in clay | The winner from step 4 in the Map tab, standing in the garage, with his live shadow. Taps, zoom, cards, poses, Flex it and This week all working | large | **done, Dec 19** |
| 6. The cards | Muscle card pictures taken from the new figure, front and back, same light | small | **done, Dec 19** |
| 7. The sketches | The corner sketches on Today and Notebook redrawn from the new figure, still in ballpoint, because they are drawings in a notebook | small | **done, Dec 19** |
| 8. Small things | Stickers and badges as real enamel and cloth, the stamp, the coffee ring; the cover's first open; the home screen icon | medium | **done, Dec 19** |

Step 3 comes before the figure on purpose. Every page uses those pieces every day, and it is most of what still reads as "not professional yet". It can also run while you think about step 4.

## Tap, zoom, card

Nothing about how it works changes, only how it looks:

1. Tap a muscle. Its edge glows, the clay turns a deep warm red, the rest of him dims a little.
2. The camera moves in, the garage behind goes soft, like a lens.
3. The card slides up from the bottom. He moves up so the muscle stays in sight.
4. Close it and he steps back.

**This week** keeps its four steps, tinted on the clay. They are blue now; on warm clay they need a new set of colors that still read in both looks. That is your call, with stills, in step 5.

## Budgets

| Thing | Now | Goal |
| --- | --- | --- |
| The model | 3.3 MB (was 20.8) | under 6 MB |
| Garage pictures | 158 KB lights up, 154 KB lights down | under 250 KB for each look |
| Spinning him | fine | 50 frames a second or better on your iPhone |
| Opening the app | | no slower than today |

The room picture is saved on the phone with the rest of the art, so it works with no signal.

## What has to keep passing

- All the checks on the app and the preview, plus new ones for each step: feet within 2 mm of the floor, all 46 muscles tappable at every angle, words readable on both papers, nothing running off a 320 px phone.
- Every page looked at in both looks at 390 px.
- Reduced motion: the room stays still.

## Vince's answers (Dec 19)

1. The stills: almost. Less grain, so he does not look like wood, and slightly smaller biceps. Done.
2. How much garage: my call, for a phone. Opening the notebook now slides the room up so the bulbs hang above the cover.
3. Hard offset shadows: kept on headings, gone from buttons and cards. They also stay on the front of the trading cards, as printing.

## Before the real launch

Rights check, or redraw further from the references: YORK on the plates, the boxing picture, the Levrone tribute, the BURN YOUR BOATS flag (it echoes a poster), and the friend's back double biceps sketch.
