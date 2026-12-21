# Gym unlocks: a plan (Dec 21)

Vince's idea: the garage fills up as you train. A chrome barbell, gold dumbbells,
boxing gloves on a hook, a new poster. Round 1 (gloves and a photograph) is built on
the branch `gym-unlocks` and waits for his answers to the three questions at the end;
nothing of it is in the app yet. My pick comes first wherever there is a choice.

## The idea in one line

Stickers are for the notebook. Unlocks are for the room: things you earn show up in
Papa's garage, stay there, and you can tap them to read how you got them.

## What could be earned

Every one is as hard as the stickers, and counts lifts from the same day they do.

| What | Where in the room | How it is earned |
|---|---|---|
| Hanging gloves | on a peg in the rack, by his left hand | 25 boxing sessions |
| Your own photograph | an empty frame on the wall is filled | 50 pages |
| Chrome barbell | in the squat rack, in place of the black one | 1,000 pound club |
| Contest poster | by the cables | your first meet, or a tested max on all three lifts |
| Gold dumbbells | the top row of the rack | 1,000 dumbbell sets |
| Gold plates | on the barbell | 1,500 pound club |
| A lit sign over the rack | above the rack | a year of training: 150 pages in 12 months |

## How it would be built

The room is one still picture, so an unlock is a see-through picture laid on it.

1. `scene.py` draws the room twice, without the thing and with it. The difference is
   cut out and saved, with its own shadow, for both looks: about 10 to 40 KB each.
2. `app/garage.js` lays each earned one on the wall or the floor. They fold with the
   room, so they tip with it when he is dragged up or down.
3. The rules and numbers are in `app/unlocks.js`. The day is worked out from the pages,
   so nothing extra is saved and a backup brings everything back.
4. Tapping one opens a small brass tag: what it is, and the day it was earned.
5. A new one is already there the next time the notebook goes down. Nothing announces it
   yet: a glint passing over it once would be the next step. No sound unless he wants one.

Things in front of others in the picture (the barbell, the plates) are the hard
ones. Gloves, photograph, poster and sign hang on the wall with nothing in front of
them, so they come first.

## Rounds

1. The machinery and two wall pieces: gloves and photograph. Proved on the iPhone.
2. Poster and sign, and a list of what can be earned in the sticker book.
3. Barbell, plates and dumbbells.

## What it costs

- Every piece must be drawn again whenever the room is.
- All of them in both looks come to about 300 KB, saved for offline with the rest.

## Questions for Vince

1. Are the things in the table right, and hard enough?
2. Should a locked thing leave a clue (an empty nail, an empty frame), or be a surprise?
   My pick: an empty nail and an empty frame, nothing else.
3. Earned things: always out, or can they be put away? My pick: always out.
