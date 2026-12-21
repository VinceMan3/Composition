// Things you earn for Papa's garage. Stickers are for the notebook; these are for
// the room. Each has a place waiting for it (an empty peg, an empty frame) that
// fills on the day it is earned, and stays filled.
//
// Nothing is saved for them: the day is worked out from the pages, so a backup
// brings them back by itself. How hard each one is to earn is the number in NEEDS.
//
// The pictures are cut out of two drawings of the room by tools/art/clay/unlocks.py,
// which also writes PLACES. The words are in content/wording.js, under garage.

import { doneCardio, findCardio } from './log.js';

export const NEEDS = { gloves: 25, photo: 50 };      // pages with boxing on them, and pages filed

const byDay = data => [...data.pages].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
// The day the count of something reached a number, or nothing yet.
function dayOf(data, need, count) {
  let sum = 0;
  for (const page of byDay(data)) { sum += count(page); if (sum >= need) return page.date; }
  return '';
}

export const UNLOCKS = [
  { id: 'gloves', day: data => dayOf(data, NEEDS.gloves, page => +doneCardio(page).some(c => findCardio(c.kindId)?.boxing)) },
  { id: 'photo', day: data => dayOf(data, NEEDS.photo, () => 1) },
];

// Where each picture lies on the picture of the room: the middle and the size, in
// meters from the spot he stands on (across) and from the top of the picture (down).
export const PLACES = {
  gloves: { x: 0.4786, y: 2.3578, w: 0.1788, h: 0.2349 },
  photo: { x: -0.2770, y: 2.2105, w: 0.2033, h: 0.2384 },
};
