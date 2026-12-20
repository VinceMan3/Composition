# The smooth slide, and a pass over every screen (night of Dec 20, 2026)

Vince, from his iPhone 12 in Safari: "There's a delay, then the notebook pops up blank, then is filled in. When putting notebook down it goes blank and then blinks away." And going to any tab, the page "briefly turns blank with the cream paper". Reduce Motion and Low Power Mode are both off. He was fine with dropping the lean.

## What was wrong
- The four tabs waiting under the open page were drawn again in every frame of every move, though nobody could see them. That was most of the work.
- The notebook really left the screen, and a phone throws away the painting of what is off the screen. It came back blank.
- A turning page went past edge-on, with the same result, and got its shadow and its own layer at the moment it set off.
- Opening the cover set every line of every page again at a new size.

## What it does now
- Waiting pages are out of sight altogether. When a finger lands on a tab, that one page wakes and is painted before the finger lifts (`near` in `app/router.js`).
- The notebook keeps its place. While it is down, what peeks over the tabs is a light copy of its top edge (`app/lower.js`).
- Everything changes first; the move starts once that is painted. The slide is plain, with no lean, about a third of a second with a small settle.
- A turning page stops just short of edge-on and fades there.
- With Reduce Motion on, one page fades into the next. Before, it faded up from nothing over the wrong page.

## Measured
In Safari's engine on the laptop, one frame of the slide takes about 205 ms instead of 720, so 3.5 times less work. That engine draws without the graphics chip here, so the numbers only compare old with new. They are not what an iPhone shows, and the phone has the last word.

## Every screen, both looks
- The note "10 unchecked will be left off" covered the Tap again button it was about. It sits above the buttons now.
- Lights down: number boxes in the calculator, Meet day and the notes were bright grey and hard to read.
- Sticker book: the gloves and the ribbons covered their names.
- One lift: the best set ("185 x 8") broke over two lines.
- Calculator: "WILKS306.5" ran together.
- Slivers of text at the very bottom of long pages, and a dark hair at the right edge of the pad, are gone.
- The lift library, the filed pages and Meet day had two sets of lines that never matched; the printed ones are gone there.
- Settings: the note about units sits under Units, and Try the sounds lost its empty space.
- Weigh-ins, tape and logged maxes keep Remove on the same line, so twice as many fit.
- "1 lifts" and "1 minutes" read "1 lift" and "1 minute".
- A filed page with a missing count works it out instead of showing NaN.
- The first weigh-in's number no longer sits on the chart's edge.

## Choices made for him
1. The lean is gone.
2. Stats says "Total lifted" when the three numbers above it are estimates, because they don't add up to it: the total only counts what was really lifted.
3. The lift library's search is a button that says "Find a lift", like "Find a page".
4. Earned stickers start a little higher on the cover, so they don't cover "Inside this notebook". Stickers he has moved stay put.

## Still weak
- The cover is crowded once four or more stickers are earned.
- New people see "0 lb", "0 days in" and empty pages with little help. That is the next phase, with his OK.
