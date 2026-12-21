/*
  POSES
  Safe to edit. Which pen sketch sits in the corner of a page, by the muscle
  group the page works most. Each body part names a drawing in the art folder.

  They are all drawn from the 3D figure, like the plates in an old muscle magazine
  (tools/art/clay/sketch.py), and he is always in the middle of his picture. Any of them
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
