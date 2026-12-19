# Figure and garage, round 3 (Dec 18, 2026)

Vince's notes on the round 2 pair (`tools/preview/style-sheet/round-2-pair.png`), which he calls a solid start. Still explore mode: stills only, nothing in the app, no pull request for the pictures. The bar he set: "Pay close attention to detail throughout!"

The pictures and scripts are only on his laptop, in `tools/preview/style-sheet/`: his reference pictures in `references/`, the Blender scripts in `recipe/`.

## What he wants changed
### The figure (first, it matters most)
- It still looks "unrendered". Fine from far away, blurry up close.
- The legs look better than the torso because they show muscle grain and texture. Chest, biceps, triceps and forearms should stand out the same way.
- The triceps look small, at least from the front.
- Main reference: `references/round3-clay-main.webp`.
- Kept from before: the simple, strong comic face (no butt chin, not a real person) and the maroon trunks.

### The garage
- The bench is right: solid, with a nice texture and gloss. Bring the rest up to it.
- Plates float and are not on the bar. The plates at the back overlap through each other.
- Walls and beams should feel more real, like `references/garage-1-warm-light.webp`.
- The lights hang from nothing.
- One jump rope, not two.
- Dumbbells more silver.

### On the walls
- The boxing poster should look more like `references/boxing-1.webp` and `boxing-2.png`: black and white, two fighters in the ring, flashbulbs.
- The sketches are a bit basic. Maybe a flag like `references/conquer-flag.png`, but not so big.
- Kevin Levrone, his favorite bodybuilder, somewhere on the wall: black and white or a poster. Reference: `references/levrone.png`.

## What causes the problems (from a look at the recipe)
- **Blurry torso:** `clay.py` turns the body into 3.5 mm blocks and `head.py` smooths that again, which wipes out fine detail. The torso also starts smoother, since the model's trunk is one soft surface while the legs are separate muscles. Each point's fiber direction is saved (`fib`) but never used; it could carve the grain.
- **Plate tree:** the pegs run one way and the plates face another, so they hang in the air. `tree()` in `scene.py`.
- **Back wall plates:** set closer together than they are wide.
- **Bulbs:** the cords stop at a fixed height where there is no beam. Hang them from a beam, with a hook or a wire along it.

## To settle with Vince
- The app is headed for a public launch. The boxing photos, the Arnold flag and the Levrone photo belong to other people, and so do the likenesses. Suggested: original art in the same spirit for the app (our own two fighters, our own flag), and for Levrone either permission or a pose tribute that doesn't copy the photo or his face. His call.
- What the flag should say.

## Done means
A new pair, lights up and lights down, plus close-ups of the torso, an arm and the plates, each checked up close for floating, overlapping or blurry parts before he sees it.
