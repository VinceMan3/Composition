# Muscle map: plan

Status: phases 1 to 3 merged (PRs #3, #4, #5). Nov 14 rework: fixes (PR #6) and 3D-based art with the baseball card (PR #7). Phase 4 This week shading merged on the flat figure (PR #8, Dec 16). Live 3D figure with poses and flexing approved by Vince (Dec 17) and put in the Map tab (PR #21): Pose button with the list, Flex it on each card, This week shading on the 3D figure, flat drawing as fallback and while loading. Arms held off the body in side chest and side triceps (PR #22). Next: the new art direction in `notes/roadmap.md` (phase 2), then card art snapshots from the model.

## Decisions
1. Tabs: Cover leaves the tab bar; tapping the "Composition" wordmark at the top opens the cover. The new Map tab takes its place, so there are still five tabs. Map's icon is a small figure (Vince, Nov 13).
2. Heat map: a full set for a lift's main muscles, half a set for its helpers. 10 sets in a week is fully trained. Four shading steps: 1 to 3, 4 to 6, 7 to 9, 10 or more.
3. Groups: 19, with Adductors and Shins (tibialis anterior) as their own groups; 46 parts in all.
4. Art (Nov 14, plan B, replaces the hand-coded drawing): the Z-Anatomy 3D models (CC BY-SA 4.0), reshaped, posed, rendered front and back, and drawn over in graphite by `tools/art/3d/`. The pictures are shared under CC BY-SA 4.0 (credits in `CREDITS.md` and under More). Not the friend's drawing.
5. Only lifts count toward the map; boxing and other cardio do not.
6. Build: Classic Physique on stage, a tiny bit leaner (Vince, Nov 14), per his reference guide: X-frame, rounded delts, lat width and taper, small controlled waist, quads, hamstrings and calves balancing the upper body.
7. Pose: relaxed, arms about 30 degrees out, palms forward, same in front and back.
8. Look: Vince's style guide (Nov 13): traditional graphite bodybuilding sketch on lightly textured paper, grayscale, muscles told apart by light, shadow and overlap, nothing that reads as a vector diagram or 3D render. Soft graphite (style B, Nov 14), pushed toward his sketch references: strong value contrast, dark core shadows, blended tone, strokes along the form, crisp contours. **Being revisited (Dec 18):** comic with a clay 3D feel, dramatic light, warm tint, grounded in the garage gym; see `notes/roadmap.md`.
9. Highlights: saturated red in both looks that keeps the muscle's light and shadow (his highlight references). Gloss from a fixed light at the upper left, only on highlighted muscles.
10. Head: no features, a plain egg with light construction lines (center, brow, nose). Hands, feet and knees from the anatomical model.
11. Muscles split into parts; the heat map counts by part wherever a lift names a part. A lift naming a whole group gives every part in it the full set (Vince, Nov 13).
12. 3D (Nov 20, replaces the Nov 14 spin-through-renders idea): a live 3D figure on the Map tab. Drag to spin either way, tilt limited to about 30 degrees, pinch to zoom, two fingers to move when zoomed, tap a muscle from any angle. A flick keeps it spinning and it slows to a stop (Vince: keep it). About one screen width of drag is a full turn.
13. Descriptions: short and casual, one to two sentences per part, what it does in plain words and a movement that uses it, plus a fun fact. Accurate. Fun facts mix anatomy facts and gym lore (Vince, Nov 13).
14. Folding lift-list names (Vince, Nov 13): "quads" is rectus femoris and both vastus muscles; "hip flexors" is iliopsoas, sartorius and TFL; "biceps" is the two heads, brachialis separate; "obliques" is the external oblique, serratus separate; "rear delts" also counts infraspinatus and teres minor; "lats" also counts teres major.
15. Custom lifts: a "Muscles it works" chooser, main muscles plus optional helpers. Also on a custom lift's page.
16. Tibialis Raise added to the lift list so the shins can be trained (Vince, Nov 13).
17. Cards (Vince, Nov 13 and 14): slide up from the bottom and never cover the tapped muscle (the figure slides up, and sideways when zoomed); old baseball card style, landscape, with a back (Nov 14; the game card's foil was turned down because it reads as rarity and the heat map already shows training); the fun fact is headed "Did you know?"; bolder writing. Card art: 3D snapshots at each muscle's best angle (Nov 20).
18. Small muscles (Nov 14): both pinch and double-tap zoom, and tabs for the group's parts above the card.
19. Garage look (Nov 14, updated Nov 20): the figure drawn in the purple pen over a bright silvery light layer so it reads clearly on dark paper. **Dec 18:** Vince finds the purple too neon and see-through; try a dark natural red.
20. Live look (Nov 20): as close to the drawn figure as possible. Shading and pencil grain are fixed to the body's surface, so nothing flickers while spinning (screen-fixed hatching looked like an old TV). The light follows the viewer with a soft fill from the right; the darkest shadows are capped and the grain calms down in them, so a side view never goes black. Download size is not a concern (Vince). **Dec 18:** head on, the torso reads almost all white while the legs are dark and detailed; wants more dramatic, even-handed lighting.
21. Poses and flexing (Vince, Nov 20): the figure can hit bodybuilding poses and flex each muscle. "Both": a Pose button opens a short list, and each muscle card gets a "Flex it" button with a small move that works that muscle. When posing, the figure turns to face the judges' angle; you can spin it freely after. Hands loosely curled but natural looking.
22. Flexing must show (Vince, Dec 16): flexed muscles swell more (by their thickness, flat sheets less), are drawn harder (lights up, shadows and separations down, a pumped sheen), deep muscles swell less so they never poke through, and the squeeze pops past full with a shake. A pose holds, fully squeezed, until another is picked.
23. This week shading colors (Dec 16, Claude's pick while Vince was away; easy to change in `content/colors.css`): ballpoint blues on paper, purple pen in the garage, so they never read as the red of a picked muscle.
24. Soft tissue (Vince, Dec 16): the torso reads as a real bodybuilder at very low body fat, not a bare muscle model. The trunk and shoulders are one continuous surface with visible abs; light and shadow separate the muscles there instead of drawn lines. Arms and legs stay separate muscles. Lats are a broad sheet tucking under the arm, the same size on both sides in every pose.

## Poses (Vince, Nov 20; his photo sheet and pose guide are the references)
- Classic: front double biceps, front lat spread, side chest, back double biceps, back lat spread, side triceps, vacuum, abdominals and thighs.
- Golden Era: Arnold three-quarter back double biceps, archer, mantis, victory, atlas (low crouching spread, one leg out to the side, from his photo), abdominal and biceps, kneeling classic (kneeling twist with one arm up behind the head).
- Not doing: crucifix, front lat and biceps, three-quarter front double biceps, favorite classic pose.
- Dec 16 notes from Vince: the front lat spread and three-quarter back double biceps were the best; side triceps is his favorite. Dec 16 pass, side by side with his photos: front double biceps fists in toward the head; side chest hands at the waist and the front knee bent more; side triceps chest turned further to the judges; hands-behind-head arms frame the head with elbows up and forward (vacuum, abs and thighs, abs and biceps); Arnold pose seen more from the side; victory arms in a V with forearms up; atlas hunched over with the arms out and the leg straight out; mantis with one forearm across and the other arm out to the side. Dec 18: arms kept off the body in side chest and side triceps.

How it is built:
1. Skeleton from the model's own bones (56 bones, including the shoulder girdle, a shoulder bone that does not turn on the arm's axis, forearm twist and every finger joint). Bone heat weights on a voxel shell, blurred through space, kept to their own side, the arm's pull fading fast off the upper arm.
2. A squeeze shape per muscle plus a vacuum shape (stomach in).
3. Each pose set by hand as plain joint angles (`poses.js`), checked side by side with his photos.
4. Motion: ease in under a second, a hard squeeze with a shake, hold until the next pose. Spin, zoom and tap still work while posed.

## Groups and parts
- Chest: upper, middle, lower
- Front delts; Side delts; Rear delts
- Biceps: long head, short head, brachialis
- Triceps: long, lateral, medial heads
- Forearms: brachioradialis, wrist flexors, wrist extensors
- Traps: upper, middle, lower
- Upper back: rhomboids, infraspinatus, teres minor, teres major
- Lats
- Lower back (spinal erectors)
- Abs
- Obliques: external oblique, serratus
- Glutes: maximus, medius
- Quads: rectus femoris, vastus lateralis, vastus medialis, sartorius, TFL, hip flexors (iliopsoas)
- Hamstrings: biceps femoris, semitendinosus, semimembranosus
- Adductors: longus, magnus, gracilis, pectineus
- Calves: inner gastrocnemius, outer gastrocnemius, soleus
- Shins: tibialis anterior

Every lift-list name maps to parts, and every part is trained by some library lift and tappable on at least one side (checks fail otherwise).

## How the figure works in the app
- Flat fallback, each view is layers (`app/mapart.js`): light (garage only, `--map-light`), tap shapes (`art/muscle-<view>-map.svg`, `path.mm-muscle[data-group][data-part]`, a picked one filled `--map-red`, This week shades `--heat-1` to `--heat-4`), shading (`--map-shade` at `--map-tone`), pencil lines (`--map-ink`), sheen (`.mm-gloss path[data-part]`). The pictures are black stencils used as CSS masks.
- A card's close-up is the same layers cropped around the part (both sides when they meet in the middle).
- The live 3D figure (`app/figure/`): three.js renders the model into buffers (darkness, part, piece, depth), then a pencil pass draws lines, tone and grain. Taps read the part under the finger from the buffer. This week shading is a per-part color in the shader (`setHeat`).

## Content Vince can edit
`content/muscles.js`: each group and part's name, description, fun fact, which side it shows on (must match the art; a check enforces it), and the lift-list names that fold into it; `PICK` is the custom lift chooser's list. Card wording is in the `map` section of `content/wording.js`.
