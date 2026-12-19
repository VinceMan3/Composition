# Credits

## Muscle map (art/muscle-front-* and art/muscle-back-*)

Made from the Z-Anatomy 3D models (muscular and skeletal systems), by Lluís
Vinent Juanico, Gauthier Kervyn and the Z-Anatomy project:
https://github.com/LluisV/Z-Anatomy, licensed CC BY-SA 4.0
(https://creativecommons.org/licenses/by-sa/4.0/).

Changes: the muscles were reshaped to a Classic Physique build, the arms
posed 30 degrees out, the skull and face replaced with a plain head, and the
figure rendered front and back and drawn over in graphite by the scripts in
`tools/art/3d/`. Those pictures (the shading, the pencil lines and the tap
shapes) are an adaptation of the models, so they are shared under the same
license, CC BY-SA 4.0. The rest of the app is not.

The build (proportions of a Classic Physique lifter) was judged from Vince's
reference guide and sketches, which are not included in the app.

The first muscle map, drawn by `tools/art/musclemap.py` from public domain
Gray's Anatomy plates (20th edition, 1918, and the labeled collages by
Mikael Häggström on Wikimedia Commons), is kept in `tools/art/drawings/` but
no longer shown in the app.

## The live 3D figure (model/, app/figure/)

The model in `model/figure.bin` is made from the same Z-Anatomy models by the
scripts in `tools/art/3d/` (reshaped, rigged with a skeleton) and
`tools/art/clay/` (sculpted again in clay), so it is shared under CC BY-SA 4.0 too.
It is drawn in the browser with three.js (https://threejs.org), MIT license,
Copyright 2010-2026 Three.js Authors (`app/figure/three.*.js`).

## Pose sketches (art/sketch-* except sketch-back-hand)

Drawn in ballpoint by `tools/art/clay/sketch.py` from renders of the posed 3D
figure, which is made from the same Z-Anatomy models. Like the muscle map,
they are shared under CC BY-SA 4.0. Vince's reference sketches and pose
photos guided the poses and the pen style; they are not in the app.

## Back double biceps sketch

Hand drawn by Vince's friend, inked with `tools/art/ink.py`. Name for the
"Art by" credit to be confirmed before launch.
