# The three lifts: how each is done, written down before animating (Dec 22)

Vince's answer: hand-animate first, and study each lift before keying it. These are the key
positions the animation in `app/figure/lifts.js` is built from. Numbers are for him: 1.73 m,
hips 0.84 m off the floor, shoulders 1.40 m.

How the animation works: the hips and the chest are placed by hand at each key position; the
legs and the arms then reach for the floor and the bar on their own (two-bone reach, the way an
animator's rig does it), so his feet never slide and his hands never leave the bar. The bar is
a real piece of the gym, moved along its path.

**Fixed Dec 22 (milestone 1 of `notes/video-plan.md`):** the definitions now live in
`motion/exercises/*.toml` with their sources in `motion/evidence/sources.toml`; where this page
and those files differ, the files win. What changed in the animation:
- **The grip** (`app/figure/grip.js`): the bar sits in the palm (across the top of it, at the
  base of the fingers) and each finger closes until it touches the bar; the thumb goes round the
  other way. The heel of the hand, where coaches put the bench bar, does not work on this
  figure: its thumb muscle is too firm and the bar would go into it.
- **Smooth moves**: he stops only in the holds (two keys the same). Each move follows the minimum
  jerk curve and passes through the keys between without stopping.
- **Squat depth**: the top of the thigh at the hip about 3 cm below the top of the knee, measured
  on the skin (hip joints 0.33 m off the floor, the knee bent about 120 degrees), a 0.4 s pause.
- **Deadlift**: the bar stays over the middle of the foot; his hips rise until the shins only
  touch it (they cannot cross it). At lockout he stands tall, shoulders behind the bar, the bar
  resting on the thighs.
- **Muscles** follow two systematic reviews: bench, chest and triceps main, front delts helping;
  deadlift, lower back, quads and glutes main, hamstrings helping.

Sources read (coaching guides and one review; no single source is the rule, and where they
disagree the more common choice is taken):
- Review of high-bar and low-bar back squat mechanics: https://pubmed.ncbi.nlm.nih.gov/28570490/
- Trunk lean and hip versus knee load in the squat: https://pmc.ncbi.nlm.nih.gov/articles/PMC10987311/
- Bench press bar path: https://www.strongerbyscience.com/bench-press-bar-path/ and https://www.strongerbyscience.com/how-to-bench/
- Bench technique: https://us.humankinetics.com/blogs/excerpt/learn-proper-bench-press-technique
- Deadlift setup: https://barbend.com/deadlift-setup/ , https://stronglifts.com/deadlift/ , https://powerliftingtechnique.com/deadlift-bar-path/

## Squat (high bar back squat, in Papa's rack)

- **Bar:** across the top of the traps, about 1.40 m up standing. It stays over the middle of
  the foot the whole way: straight up and down, seen from the side.
- **Hands and elbows:** grip a little wider than the shoulders, elbows pointing down and back,
  pulling the bar into the back.
- **Feet:** heels about shoulder width (0.38 m between them), toes out about 25 degrees.
  Knees go out over the toes.
- **Brace:** a big breath at the top, held through the rep.
- **Down (about 2 s):** hips back and knees forward at the same time. The chest leans forward,
  more as he goes down.
- **Bottom:** the crease of the hip just below the top of the knee. For a high bar squat that is
  about 115 degrees at the hip, 125 at the knee, the shin about 35 degrees forward, the back
  about 40 degrees from upright and flat, eyes ahead and a little down.
- **Up (about 1.3 s):** chest and hips rise together; the bar goes straight up over the foot.
  Stand tall at the top, knees and hips straight.
- **Working muscles:** quads, glutes, adductors (adductor magnus most), hamstrings holding,
  lower back and abs bracing, calves steadying.

## Bench press (flat bench)

- **On the bench:** eyes under the bar, shoulder blades pulled back and down, a small arch in
  the lower back, hips on the bench, feet flat on the floor a little behind the knees.
- **Grip:** about one and a half shoulder widths (hands about 0.80 m apart), the bar low in the
  palm over the forearm, wrists stacked.
- **Start:** arms straight, the bar over the shoulders.
- **Down (about 2 s):** the bar comes down and a little toward the feet, touching the lower chest
  (about the nipple line). Elbows tucked to about 50 to 60 degrees from the body; at the bottom
  the forearms are upright under the bar, seen from the side and from the front.
- **Up (about 1.2 s):** pressed back up and a little toward the face, ending over the shoulders
  again (the slight J of a good bench). Feet push into the floor the whole time.
- **Working muscles:** chest (middle and lower most), front delts, triceps; lats and upper back
  holding the shoulder blades.

## Deadlift (conventional, on the platform)

- **Feet:** heels about hip width (0.25 m), toes out about 10 degrees, the bar over the middle of
  the foot: about 3 cm from the shins.
- **Grip:** just outside the legs, arms straight down from the shoulders (hands about 0.50 m apart).
- **Set:** shins come forward to touch the bar; hips above the knees and below the shoulders;
  shoulder blades a little ahead of the bar; back flat, chest up, neck in line.
- **Up (about 1.6 s):** the legs push the floor away first, the back angle stays the same until
  the bar passes the knees, then the hips come through. The bar drags up the shins and thighs,
  in a straight line over the middle of the foot. Lockout: standing tall, hips and knees
  straight, shoulders back, no leaning back.
- **Down (about 1.5 s):** hips back first with the knees soft, the bar sliding down the thighs;
  once it is past the knees the knees bend and it goes back to the floor over the same spot.
- **Working muscles:** glutes, hamstrings, lower back, quads off the floor, adductors, traps and
  upper back holding, forearms gripping, lats keeping the bar close.

## How it looks (from the videos Vince named)

The style he points at: the figure alone with the gym kept quiet, the camera turned three
quarters or side on so the bar path is easy to read, a slow and even tempo, and the working
muscles lit in a warm colour while the rest stays plain. Ours adds the real gym, the clay look
and real anatomy.
