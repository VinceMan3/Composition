# One connected gym (plan, Dec 21 evening)

Vince's direction: one gym with five areas, not five rooms. A natural garage gym: roughly a
rectangle with a few parts jutting out, practical, a little lived in, not lined up. Moving
between areas should feel like turning and walking inside that one room. A top-down floor
plan with things you can move comes later (roadmap phase 5).

He said to build this without approving the plan first, as long as the plan is written down
and the safer choice is taken on small decisions. This is that plan.

## The floor plan

Meters, seen from above: x to the east, y to the north. Each area has the spot he stands on
and the wall he faces. The numbers live in one place, `AREAS` at the top of
`tools/art/clay/gym.py`, and `app/gym.js` has the same five in `SPOTS`.

```
              north
   +--------------------+
   |     PLATFORM       |-----------------------+
   |   (painted block)  |   THE RACK (boards)   |
   |   faces north      |   Papa's corner       |
   |                    |   faces north         |------+
   |                    |                       |      |
 +-+                    |                       |CABLES|
 | |                                                   | (brick)
 |L|   LEG ROOM, faces west                            | faces east
 |E|   (a tin lean-to built on)                        |
 |G|                                                   |
 |S|                     CHEST AND BACK                |
 +-+                     (concrete) faces south  [garage door]
   +---------------------------------------------------+
              south
```

- **The rack** is Papa's original corner, in the middle of the north wall.
- **The platform** is beside it to the left, its back wall half a meter further back: the first jog.
- **The cable corner** is on the east wall, around the corner to the right; the wall steps out there.
- **Chest and back** is on the south wall, behind you when you stand at the rack, next to the garage door.
- **The leg room** is a tin lean-to built onto the west side: the part that juts out.

About 12 by 10 meters with the lean-to. Bigger than a two-car garage, which is what five areas need.

## How it is drawn

- **One scene in Blender.** The shell is built once: one concrete slab, the outer walls with
  their jogs, one roof of trusses across the whole building, a steel post or two holding it up,
  the garage door. Every area's things are placed into it by turning and moving that area as a
  whole, so nothing in `machines.py` has to change.
- **Each area is still seen by the same camera as now** (6.6 m back, 0.95 m high), so he stands
  the same and the app's sums for the floor and the wall still hold. Anything between that camera
  and him is left out of the picture.
- **What you see past the sides is the real gym:** on a wide screen, or when you step back, the
  platform shows at the left of the rack, the corner of the cable wall at the right, and so on.
- **Walls stay free:** each area's own walls (its back wall and the side walls that belong to it)
  come in the kind picked for it, and its floor mat goes with them. So each area has five pictures
  of the room behind it, 25 in all for each look.
- **Things you earn** are still their own pictures in their own area. In the picture behind another
  area they are left out, so a neighbor never shows a plain bench you have already turned gold.
  The things that are always there (plate trees, chalk, clocks, boards on the wall) do show.
- **A little lived in:** rubber mats laid a bit crooked, a fan, a bucket, a towel, a broom, chalk on
  the floor by the platform, a cord across a beam, a step down into the lean-to.

## In the app

- **Walking over.** Move, then a place: the room turns toward it and you walk there, instead of the
  lights dipping. The turn goes the way the floor plan says (the platform is to the left of the
  rack, chest and back is behind you), and takes about half a second. With reduced motion it is a
  quick fade, as now.
- **A floor plan in the Move strip:** the gym from above, small and drawn by hand, a dot where he
  stands. Tapping an area there walks to it. It is the start of the floor plan in phase 5.
- **Words:** "areas" of one gym, not rooms or places.

## Safer choices taken (Vince can change any of them)

1. The layout above, and which way each area faces.
2. The neighbors' walls in a picture always show their own first kind (boards, painted block,
   brick, concrete, tin), even if he picked another wall for that area. Picking every wall in
   every picture would need 3,125 pictures.
3. A neighbor's earned things are left out of the picture behind another area.
4. The turn takes about half a second and makes no sound.
5. The far-off extras that only wide screens had are kept where there is room and taken out
   where a neighbor now stands.

## Steps

1. Done: this plan.
2. `tools/art/clay/gym.py`: the floor plan, the shell, placing each area, and choosing what each
   camera leaves out. A look from above (`CHECK=top`) and nothing touching.
3. Draw it: 25 rooms and 5 sets of things for each look, about two hours.
4. The app: the pictures per area and wall, the walk, the floor plan in the Move strip.
5. Checks: every area and wall has its picture, the walk ends in the right area, the plan's dot
   is right, plus the iPhone check.
