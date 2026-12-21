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
| **The platform:** deadlift bar | heaviest deadlift, in bodyweights | 2 times you | 3 times you |
| Press stands | heaviest overhead press | 135 | 225 |
| **The cable corner:** crossover | sets on any cable | 500 | 2,500 |
| Lat pulldown | heaviest pulldown | 180 | 250 |
| Cable row | heaviest seated row | 200 | 280 |
| The handles on the wall | different cable lifts done | | 8 |
| **The leg room:** leg extension | heaviest | 200 | 300 |
| Leg curl | heaviest, lying or seated | 140 | 220 |
| Leg press | heaviest | 600 | 1,000 |
| Calf raise | heaviest standing calf raise | 300 | 500 |
| **Chest and back:** pec dec | heaviest | 200 | 300 |
| T-bar row | heaviest | 180 | 315 |
| Dip bars | most weight hung on for a dip | 90 | 180 |

Forty-four steps on twenty-three things, in five places. The big lifts are the plate milestones
every lifter knows (two, three, four, five, six plates); the machines are Claude's first guess,
and machines differ from gym to gym, so those are the ones to look at hardest; only weights really lifted count, never estimates.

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

## Five places to stand, five kinds of wall (built Dec 21, after "complete the gym")

**Move**, beside Pose on the Map, opens a strip: the places on the left, walls on the right.
The lights dip, he is somewhere else, the lights come up. Any wall goes with any place, and
each place remembers its own. The Gym page is grouped by place, with a Stand here button.

| Place | Comes with | What stands there |
|---|---|---|
| The rack | boards | Papa's garage as it was |
| The platform | painted block | oak and rubber platform, loaded bar, squat stands, chalk, plate tree |
| The cable corner | brick | crossover with a pull-up bar, lat pulldown, cable row, a board of handles |
| The leg room | tin | leg extension, leg curl, slanted leg press, calf raise, squat stands |
| Chest and back | concrete | pec dec, T-bar row, dip bars, old photographs |

The room, the shadows and every thing are separate pictures now (`styles/rooms.css`,
`tools/art/clay/machines.py` and `gym.sh`), which is what makes this possible.

## Next: making it more your own

1. **Moving things.** Hold a thing to pick it up, and the free spots light up. Things stay on
   spots, so sizes always look right. Each thing needs its own shadow first; now there is one
   shadow picture for each place.
2. **A sign with your gym's name** over the rack, and your own words on the chalkboards.
3. **Earned walls?** All five walls are free to pick now. Some could be earned instead.
