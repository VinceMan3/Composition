# The gym you build (Dec 21)

Vince's idea: real things in the garage, earned by training, that anyone would recognize.
"If you see a friend's phone and they have gold plates, it's like dude, you're strong!"
They take the place of the stickers, which are retired (what people had is kept safe in
their notebook, just not shown).

## The one rule

**The metal tells the level.** Everything starts as plain iron, then turns chrome, then
gold. So a glance at someone's gym says how strong and how steady they are, and it means
the same thing on every phone.

| Thing | What it stands for | Chrome | Gold |
|---|---|---|---|
| Plates and bar in the rack | squat, bench and deadlift added up | 1,000 lb | black and gold at 1,250, all gold at 1,500 |
| The rack | heaviest squat | 315 | 495 |
| The bench | heaviest bench press | 225 | 315 |
| Plates on the floor | heaviest deadlift | 405 | 585 |
| Cup on its block | Elite for your bodyweight | silver: one of the three | gold: all three |
| Kettlebell | weeks in a row with 3 days or more | 12 weeks | 52 weeks |
| Photograph in the frame | pages filed | 50 (it is hung) | 200 (gold frame) |
| Dumbbells on their rack | pounds moved, all told | | 1,000,000 |
| Boxing gloves on the peg | days with boxing | red: 25 | 100 |
| Jump rope | miles run | | 250 |

Nineteen steps on ten things. The lifts are the plate milestones every lifter knows (two,
three, four, five, six plates); only weights really lifted count, never estimates.

To change a number, change its `need` in `app/gym.js`; the words are in
`content/wording.js` under `gym`.

## How it works

- Every thing is its own picture, standing by itself at its own distance
  (`app/garage.js`). That also cured the stretching when the camera tips.
- The pictures and where they stand come from Blender: `layers.py` draws each thing alone
  in each metal, `cut.py` cuts them out and writes `app/gymplaces.js`.
- More, Gym lists them all: what each stands for, how far along, what is next, and a
  button to put an earned one away (it goes back to plain iron) or put it out again.
- Tapping a thing in the garage shows a brass tag with the same.
- What is earned is saved with its day (`gym.earned`), so it stays earned, and a backup
  carries it. It counts everything in the notebook from the first page.

## Still to decide (Vince)

1. Are the numbers right? The pound marks are the same for everybody, so they are a much
   longer road for a lighter lifter or most women. The cup is the fair one, since it goes
   by bodyweight. My pick: keep the plates as they are, because that is what makes them
   mean something, and give the fair ones (cup, kettlebell, photograph) pride of place.
2. A short show when something turns to chrome or gold: a glint passing over it the next
   time the notebook goes down. No sound unless he wants one.

## Next: making the gym your own

Now that every thing stands by itself, moving them is possible. In the order I would build it:

1. **Spots.** Mark 8 to 10 places a thing can stand (back wall, beside the rack, front
   left, front right). Hold a thing to pick it up, and the free spots light up. Things stay
   on spots, never floating or overlapping, so shadows and sizes always look right.
2. **Where he stands.** Three places for him: the middle, by the rack, by the dumbbells.
   The camera moves, he keeps his feet on the floor.
3. **The room itself.** Wall and floor choices (white boards, brick, black rubber), a flag,
   a sign over the rack with your gym's name.

Shadows on the floor are painted in the room picture now, for each thing in its usual spot.
Before step 1, each thing needs its own shadow picture (`layers.py` can draw those).
