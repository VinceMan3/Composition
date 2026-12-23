# The clay figure and the garage

These scripts make the figure on the Map tab (`model/figure.bin`), the garage
pictures (`art/garage-*.webp`) and the stills. They run in a scratch folder:
copy everything here into one, run from inside it.

Needs: Python with `numpy scipy pillow numba fast-simplification playwright`.

## The figure
1. The starting point is the first 3D model of him, made from Z-Anatomy
   (CC BY-SA 4.0). It is in git: `git show bef60b7:model/figure.bin` and the
   same for `figure.json`. Put both in a folder and set `SRC=that/folder/`.
2. `python clay.py rest rest.npz .0025`, with the `poses.json` that is here (`pose.py` makes a
   new one, but it reads the first model's `figure.json`, so only run it on that one): he stands with arms and legs a little apart, and turns into a lump of clay.
3. `bash build.sh sculpt` (2 minutes): `sculpt.py` shapes every muscle (arms in
   `arms.py`, trunk, legs and neck in `body.py`, head in `face.py`, posing trunks in
   `trunks.py`, the muscle in the fold of his hips in `hips.py`; he is bald,
   so hair can be a choice one day), then `live.py` thins him to
   about 150,000 points, labels the muscles, draws the cuts, works out the
   squeeze and stands him up, and `pack.py` zips him into `m/figure.bin`.
   `bash build.sh` alone does only the second half (40 seconds).
   `T=290000` sets how many triangles; that is what the app uses.
4. Copy `m/figure.bin` to `model/` and change `CACHE` in `sw.js`.
   `python shot.py m/figure.bin out.png 300x480 stand:0` draws him with the
   app's own code, in any pose, for a look before it ships.

   For a quick look while shaping: `python facelook.py out.png [yaw]` for the
   face, `quick.py` for the body, and `ONLY=trunk bash build.sh sculpt` when only
   the trunk changed.

## The garage
One room, seen by one camera, and it is behind the notebook and around him on
the Map tab at once. In the scratch folder:

1. The wall pictures first: `fig1.sh` (it runs `art.py` and `first.py`), then
   `python photos.py`, the old studio photographs of him.
2. `bash go.sh day mapwide 1 112` renders the bright gym of the light look, and
   `bash go.sh bulb mapwide 1 112` the dark one (about 7 minutes each). The day
   colors are `DAY` and `WOODS` at the top of `scene.py`.
   `python dim.py bulb-mapwide.png dim-mapwide.png` turns the bulbs down.
3. `python rooms.py day-mapwide.png dim-mapwide.png path/to/art` saves the
   eight pictures the app uses. The phone's is the middle of the wide one, and
   the soft ones are a quarter the size, blurred by 3.8.

After moving anything, put `CHECK=1` in front of
`python scene.py bulb x x .5 24 mapwide`: it names any two things that touch,
and how close the rest are. `CHECK=top` draws the room from above, with a block
where he stands.

The camera stands 6.6 m back at 0.95 m high, like the app's. The picture shows
4.40 m top to bottom (2.594 m across on a phone, 6.046 m on a wide screen) and
the floor line under his feet is 3.05 m down. `app/garage.js` (ROOM) holds the
same numbers.

## The still picture of him
Until the live figure is ready, a still picture stands on the very same spot.
`python tools/art/clay/still.py`, from the repository, takes it with the app's
own code (`art/him-up.webp` and `him-down.webp`) and writes his measurements
into `app/garage.js` (HIM). Run it after any change to the model, how he
stands, or his colors, or he will jump when the live one takes over.

## Pictures made from the finished figure

Both use the app's own figure code and `model/figure.bin`, so run them again
whenever the model changes, and copy the results into `art/`.

- `poses.py out.webp [trunk color]`: the strip of little poses, one sheet for each look.
- `cards.py outdir [part ...]`: the 46 trading card pictures, and a `-blue` one of
  each that shows his trunks (`app/bluecards.js` lists those). `cards.json` has
  the pose, side and closeness for the parts that needed choosing by eye; the
  rest pick their own best side.
- `sketch.py outdir [name ...]`: the drawings in the corners of the pages, like the
  plates in an old muscle magazine. `ballpoint.py` does the pen work. He is always cut
  to the middle of his picture.

## The gym and everything in it

Every thing in the gym is its own picture, so it can turn to chrome or gold, be put
away, and stand up straight when the camera tips.

1. Once: `SAVE=gloves.blend` in front of `stickers3d.py` for the boxing sticker keeps the
   modeled gloves. Put the file next to `scene.py`.
2. Draw them all: `bash gym.sh some-folder` (or `bash gym.sh some-folder day` for one look),
   in a working copy of this folder that also has the wall pictures (`pic-*.png`). It is one
   connected gym (`gym.py`: the floor plan, the walls, the roof, the bulbs and the clutter), seen
   from each of the five areas. For each area it draws the room behind it in all five kinds of
   wall (`GYM=1 BACK=1`), with the other areas' machines standing where they stand, and then that
   area's shadows and each thing alone in each metal. What is done is kept, so a stopped run
   carries on; delete a `.done` file to have that part drawn again. About two hours for both looks.
3. `python cut.py some-folder path/to/art` cuts them out, dims the dark ones, makes the small
   pictures for the Move strip, and prints `PLACES` for `app/gymplaces.js`. It also saves
   `day-rack.png` and so on, each place put back together, to look at.
4. Copy the pictures into `art/`, put `PLACES` into `app/gymplaces.js`, run
   `bash tools/art/clay/putin.sh` from the top folder to list every picture in `sw.js`, and raise
   `CACHE` there.

The machines are modeled in `machines.py`, part by part and in real sizes; `spaces()` at the
end says what stands where. For a quick look at one place:
`SPACE=legs ROOM=tin QUICK=1 python scene.py day x out .34 32 mapwide` (add `GYM=1` for the
connected gym; `CHECK=top` looks down on the whole floor plan).

What each thing stands for is in `app/gym.js`; the plan is in `notes/gym-unlocks.md`.

## The gym in real 3D (for the app, and the master scene for videos)

The same `gym.py`, built once with every area's things (earned or not), every kind of wall and a
flat bench for the bench press, then turned into a light copy the app draws live with him
(`app/figure/gym3d.js`). The light from the bulbs is baked into pictures, so the phone does no
lighting of its own. In a working copy of this folder (as for `gym.sh`):

1. `GYM=1 EXPORT=out/day SPACE=rack SIZE=4096 WSIZE=2048 SAMPLES=256 python scene.py day x x 1 16 mapwide`
   builds it, joins it into pieces (`export.py`: one per thing, one per wall kind of each area),
   thins anything packed tighter than a phone needs, lays out the pictures and bakes the light.
   The plates each get a whole round place of their own light, baked in plain grey: the app adds the
   metal, the grain of the casting and the black letters. Everything else is laid in tidy rows
   (`pack_rows`; Blender's own packer left the equipment 3% of the picture).
   The bar gets a second light, baked without the rack and what hangs on it (`AWAY`), because he
   carries it off in the lifts and a post's shadow must not go along. `BAKE=carried` does only that.
   `BAKE='main hall'` bakes only those pictures, for a quick look.
   It saves `out/day/gym.blend`, the master scene. Then the dark look on the very same shapes:
   the same line with `dim`, `EXPORT=out/dim` and `SHAPES=out/day/gym.blend` (made on its own, a
   kettlebell or two comes out turned differently, and its light would not line up).
   About 20 minutes a look on the laptop. `SIZE=2048 WSIZE=2048 SAMPLES=48` is a quick try of
   about six minutes. Keep `WSIZE` at 2048: smaller, a tile gets only a dot or two and takes on its
   neighbors' colors. The light and the metals follow `notes/visual-style.md` (`calmer` and `MATTE` in
   `lib.py`), and nothing shiny is baked: the shine is drawn live.
2. `python glb.py out/day` (and `out/dim`) writes the shapes: `gym-main.glb`, one file per kind
   of wall, and `pieces.json`.
3. `python gymship.py out/day out/dim path/to/model/gym` squeezes the shapes and turns the baked
   light into `day-*.webp` and `dim-*.webp`, filling the empty space between pieces so no black
   creeps in from far off, and lifts the dim look (`DIM_LIFT`, `DIM_CAP`). It stops if the two looks' shapes differ. Then raise `CACHE` in `sw.js`:
   the app keeps `model/` files forever under the same name.
**The quick way to a video:** `python apprec.py squat out` films a lift in the app's own live 3D gym, every
frame as the app draws it, and makes the mp4 with `film.py` (any folder of numbered pictures). `STILL=2.6`
takes one picture; `YAW`, `PITCH`, `ZOOM`, `PANX` and `PANY` move the camera. The steps below are for the
showpieces, with traced light.

4. The master scene for videos: `python liftrec.py out/lifts` records the lifts from the app, every
   point of his skin in every frame (about half a gigabyte a lift), then
   `python master.py out/day/gym.blend out/lifts squat out/videos` builds him into the gym,
   plays the squat and renders `master-squat.mp4` (add `quick` for a small fast one, or
   `STILL=60` in front for one frame). It saves `master-squat.blend` to open in Blender.

The lifts (`app/figure/lifts.js`) use pieces by name (`rack/bar`, `platform/deadlift bar`,
`lift/flat bench`); a check makes sure every name is still there after a new export.
