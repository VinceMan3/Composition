/*
  POSES
  Safe to edit. Which pen sketch sits in the corner of a page, by the muscle
  group the page works most. Each body part names a drawing in the art folder.

  The back double biceps was drawn by hand; the rest are drawn in the same
  ballpoint style from the 3D figure (tools/art/clay/sketch.py). Any of them
  can go on any line. A new drawing goes in art/ (and in sw.js), then here.
*/
export const POSES = {
  Chest: 'sketch-side-chest.webp',
  Back: 'sketch-three-quarter-back.webp', // the straight-on back double biceps stays on Stats
  Shoulders: 'sketch-front-lat-spread.webp',
  Arms: 'sketch-side-triceps.webp',
  Legs: 'sketch-abs-and-thighs.webp',
  Core: 'sketch-vacuum.webp',
  Power: 'sketch-front-double-biceps.webp',
};

// The sketch for a page with no lifts on it yet.
export const DEFAULT_POSE = 'sketch-front-double-biceps.webp';
