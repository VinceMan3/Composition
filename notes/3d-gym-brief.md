# The 3D gym and the model: brief (Vince, Dec 22)

This is the next phase. Read `notes/handoff.md` first, then this.

## What Vince asked for, in his words where it matters

- The things in the gym look 3D, but when the camera moves up and down it is clear they are
  flat pictures stretched. Machines stay flat, so they cut through the floor or float above it.
- "Make the entire gym completely 3D and fully designed, with careful attention to detail and
  function." Every thing in it should be a real 3D object you can look at from any angle.
- "The whole gym should be a 3D make that you can move around in and the guy can interact with.
  This is necessary for making videos in the future."
- Videos: look at the YouTube videos by Fitonomy Coaching (3D animated exercise demos, with the
  working muscles highlighted). He wants to make those, but more realistic, with correct
  anatomy, in our own gym.
- The model needs bone, organs and all layers (skin, fat, muscle, bone, organs) so they can be
  peeled or expanded for some educational videos.
- The model should be able to interact with the gym and do exercises, so videos can be made.
- Quality is essential: take the time, research what is needed.
- He gave a whole night (8 hours or more) and wants the work to keep going until it is done.

## Moving things (answers, also in `notes/moving-things.md`)

1. Things that move: kettlebells, dumbbells, chalk, plate tree, spare bench.
2. Three spots per area.
3. In the Move strip; if that gets crowded, give the gym design its own tab in the notebook.
   With a 3D gym, moving is just moving the object in the scene.

## Already on the roadmap

The floor plan map where you can move things, the model performing every exercise, and an
anatomy model are phases in `notes/roadmap.md`. This brief pulls them forward and joins them.

## What exists today

- Blender scenes built by script with bpy (`tools/art/clay/`): `gym.py` builds the connected
  gym (five areas, posts, garage door, clutter), the sculpt and face scripts build the model.
  The app only gets pictures cut from renders (`art/room-*`, PLACES in `app/gymplaces.js`).
- `app/garage.js` fakes depth by folding flat pictures onto planes; that is the limit he hit.

## The plan (approved by Vince, Dec 22)

1. **One master scene in Blender** is the source of truth: the full gym, modeled properly
   (real geometry, real materials, every machine working: pins, pulleys, cables, plates that
   slide on sleeves), and the model, rigged.
2. **Videos** are rendered from Blender (Cycles or Eevee), at full quality.
3. **The app** gets a lighter export (glTF/GLB, compressed) shown live with three.js, loaded as
   one ES module file in `vendor/` (no build step, no framework), so the camera really moves
   around the gym. Must stay smooth on an iPhone; keep the old pictures as the fallback.
4. **The model:** a proper skeleton (armature) with skin weights, then exercise motions keyed
   on it (squat, bench, deadlift first), with the hands and feet locked to the bar, bench and
   floor so he truly uses the gym.
5. **Anatomy layers:** skin, fat, muscles (named, so a working muscle can glow), bones,
   organs, each on its own layer that can be hidden or exploded outward.

## Honest limits to plan around

- One night will not finish all of this at the quality he wants. A realistic night: the gym
  fully 3D in Blender and live in the app, the model rigged, and two or three exercises
  moving. Full anatomy with organs is its own phase.
- Hand-building correct anatomy from scratch is not realistic. Open anatomy sets exist
  (for example Z-Anatomy and BodyParts3D), but they carry share-alike licenses that matter for
  a public app. Vince must choose before any are used.

## Vince's answers (Dec 22), so no need to ask again

1. Where it lives: yes. One master scene in Blender for videos, a lighter copy live in the
   app with three.js loaded as one file (no framework, no build step).
2. Anatomy: yes, use an open anatomy set (Z-Anatomy or BodyParts3D) and give credit. Keep the
   share-alike terms in mind: changed anatomy models are shared under the same license, and
   the credit must show in the app (an About or credits page) and in video descriptions.
3. Motion: hand-animated first. Study how each lift is done properly before keying it: watch
   coaching videos and read technique guides (bar path, joint angles, foot and grip width,
   bracing, depth, tempo), and write the key positions down in a note before animating.
4. First three exercises: squat, bench press, deadlift.

So the order for the night: research the three lifts and Fitonomy's style, rebuild the gym as
real 3D in Blender, get it live in the app, rig the model, animate the three lifts in the gym.
Anatomy layers start once those are merged.

## How to work

- Build mode, all checks and the iPhone check, merge each finished piece (PR per milestone).
- Stills at each milestone. Keep `notes/handoff.md` current. Say plainly what looks weak.
- Keep the computer awake for the long run; render long jobs in the background.
- No em dashes, plain wording, every app word in `content/wording.js`, colors as tokens.
