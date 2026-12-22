# Moving things: set spots first (plan, Dec 21)

Vince's answer: set spots in each area first, free placement later (with the floor plan, phase 5).

## Why it needs new pictures

Every thing in the garage is a picture drawn in Blender where it stands, with its light, its
reflections and its shadow on the floor baked in. Sliding the same picture to another spot on
the screen would look pasted on: the light comes from the wrong side, the perspective is off,
and its old shadow stays behind. So each spot a thing can go to is drawn on its own: the thing
at that spot, in each of its metals, in both lights, plus its shadow there.

## How it works

- Each area gets two or three set spots for things that move easily: the kettlebells, the
  dumbbells, the chalk bucket, the plate tree, the spare bench. The big machines stay put
  (bolted down, and too big to move on a phone screen without blocking him).
- A spot is a name and a place in `machines.py`, next to where things stand now, for example
  "by the wall", "by the door", "in the corner".
- In the Move strip, a thing's tag gets a small "Move it" button; tapping it lists the free
  spots in that area by name. Picking one puts it there with a short slide and the lights do
  not dip.
- The choice is kept per thing (`gym.places = { kettle: 'corner' }`), and an old notebook
  without it has every thing where it stands today.

## The cost

About 40 more pictures per look (things times spots times metals), roughly 3 MB more art
and an extra hour of rendering. The art pipeline already draws each thing alone, so this
is adding spots to `spaces()` and a loop to `gym.sh`.

## Vince's answers (Dec 22)

1. Which things move: kettlebells, dumbbells, chalk, plate tree, spare bench (agreed).
2. Three spots per area.
3. Moving lives in the Move strip. If that gets to be too much for the strip, give the gym
   design its own tab in the notebook.

Note: once the gym is fully 3D (see `notes/3d-gym-brief.md`), the "new pictures per spot"
cost above goes away: a thing is moved in the 3D scene and the light and shadow follow it.
