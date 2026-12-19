# The clay figure and the garage

These scripts make the figure on the Map tab (`model/figure.bin`), the garage
pictures (`art/garage-*.webp`) and the stills. They run in a scratch folder:
copy everything here into one, run from inside it.

Needs: Python with `numpy scipy pillow numba fast-simplification playwright`.

## The figure
1. The starting point is the first 3D model of him, made from Z-Anatomy
   (CC BY-SA 4.0). It is in git: `git show bef60b7:model/figure.bin` and the
   same for `figure.json`. Put both in a folder and set `SRC=that/folder/`.
2. `python pose.py poses.json`, then `python clay.py rest rest.npz .0025`:
   he stands with arms and legs a little apart, and turns into a lump of clay.
3. `bash build.sh sculpt` (2 minutes): `sculpt.py` shapes every muscle (arms in
   `arms.py`, head in `head.py` and `face.py`), then `live.py` thins him to
   about 150,000 points, labels the muscles, draws the cuts, works out the
   squeeze and stands him up, and `pack.py` zips him into `m/figure.bin`.
   `bash build.sh` alone does only the second half (40 seconds).
   `T=290000` sets how many triangles; that is what the app uses.
4. Copy `m/figure.bin` to `model/` and change `CACHE` in `sw.js`.
   `python shot.py m/figure.bin out.png 300x480 stand:0` draws him with the
   app's own code, in any pose, for a look before it ships.

## The garage
`bash go.sh bulb map 1 128` renders one picture: the look (`bulb` or `dim`),
the camera (`map` behind the figure on the Map tab, `room` behind the notebook
on a phone, `hall` on a wide screen), the size and how long to polish it.
The wall pictures (`art.py`, `first.py`) must be made first with `fig1.sh`.

Where things stand on the floor is one list, `SPOT`, in `scene.py`. After moving
anything, put `CHECK=1` in front of `python scene.py bulb x x .5 24 map` (and
again with `room`): it names any two things that touch, and how close the rest
are. `CHECK=top` also draws the room from above, with a block where he stands.
The soft map pictures are the sharp ones at a quarter size, blurred by 3.8.

The `map` camera stands 6.6 m back at 0.95 m high, like the app's. Its picture
shows 3.40 m top to bottom and the floor line under his feet is 3.05 m down.
`app/figure/map3d.js` (ROOM) holds the same numbers.

## Pictures made from the finished figure

Both use the app's own figure code and `model/figure.bin`, so run them again
whenever the model changes, and copy the results into `art/`.

- `cards.py outdir [part ...]`: the 46 trading card pictures. `cards.json` has
  the pose, side and closeness for the parts that needed choosing by eye; the
  rest pick their own best side.
- `sketch.py outdir [name ...]`: the ballpoint sketches on the pages, inked by
  `ballpoint.py`. The back double biceps on Stats is hand drawn; leave it be.
