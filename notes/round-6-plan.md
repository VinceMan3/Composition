# Round 6: the notebook comes down (draft, nothing built)

Vince's words and what the code says today. Ask him the open questions before planning, and get the plan approved before building.

## His phone notes on round 5 (Dec 19)
1. The blank flash between tabs is gone, on his iPhone.
2. The page stays put after adding a lift, on his iPhone.
3. The muscle card "feels a bit slow and sometimes moves in a different direction than the way you drag your finger".
4. **The big idea:** tapping Map should pull the notebook down and show the whole garage, with the model and everything in the Map tab. It is odd to open the notebook to see inside the garage when the garage is behind the notebook.

## What the code says (read, not yet tried)
- **The card** (`leaning()` in `app/musclecard.js`) leans toward where the finger is on the card, not the way it moves. Touch the left side and drag right, and it first swings left. That explains the wrong direction. The slowness is likely the spring (150 and 15), which trails the finger, plus the 8 px of dragging before it starts. Likely fix: lean by how far the finger has moved from where it landed, follow closely while held, and keep the spring for letting go.
- **There are two garage pictures.** `--room` (`art/garage-up.webp`, `garage-down.webp`) is behind the notebook; `--map-room` (`art/garage-map-*.webp`) is behind him on Map, seen from a different camera. For the notebook to uncover one real room, they must become one picture or line up exactly.
- **Map is a page in the notebook** today: `ROUTES` in `app/router.js` turns to it like any other, and `.map-view` cuts the room to the pad's shape. It would have to become the room itself, behind the pad.
- **He loads only when Map is first opened** (3.3 MB). If he stands behind the notebook he must be ready sooner, without making the app slower to open.

## Open questions for Vince
1. When the notebook is down, is it gone, or does its top edge with the rings peek above the tabs so it can be pulled back up?
2. Tabs only, or can he also drag the notebook down and up with a finger?
3. Does he stand in the garage behind the notebook all the time, or appear as it comes down?
4. Coming from Map to another tab: does the notebook rise already open to that page?
5. Does the app still open on the closed notebook's cover?
6. Sound: silent, or a soft slide?

## Still weak from round 5
- The small raised "Composition" above the rings is hard to read in the blue look.
- The cut corners slice whatever scrolls past the bottom of a long page.
- With many stickers earned, the cover gets crowded.
- His hairline is ragged at the temple.
