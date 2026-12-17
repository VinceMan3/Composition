// The tape measure: body measurements by day, kept in inches.
// Shown in inches with pounds and in centimeters with kilograms.

import { MEASURES } from '../content/measures.js';
import { num, tidy } from './log.js';

export { MEASURES };
export const CM_PER_IN = 2.54;

export const lengthUnit = unit => (unit === 'kg' ? 'cm' : 'in');

// Inches into the shown unit, to the tenth (half a centimeter).
export function fromIn(inches, unit) {
  if (unit === 'kg') return Math.round(num(inches) * CM_PER_IN * 2) / 2;
  return Math.round(num(inches) * 10) / 10;
}
export const toInFrom = (value, unit) => (unit === 'kg' ? num(value) / CM_PER_IN : num(value));
export const showLength = (inches, unit) => tidy(fromIn(inches, unit));

// One place's measurements, oldest first: [{ date, in }]
export function measured(data, site) {
  return (data.measures || []).filter(m => m.site === site).sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
}

// The latest for a place, and how much it moved since about a month before it.
export function latestOf(data, site) {
  const list = measured(data, site);
  if (!list.length) return null;
  const last = list[list.length - 1];
  const cut = new Date(Date.parse(last.date) - 30 * 86400000).toISOString().slice(0, 10);
  const before = [...list].reverse().find(m => m.date <= cut) || (list.length > 1 ? list[0] : null);
  return { ...last, change: before && before !== last ? last.in - before.in : null };
}

// Write one down: a second one for the same place on the same day replaces it.
export function addMeasure(d, site, inches, date) {
  d.measures = (d.measures || []).filter(m => !(m.site === site && m.date === date));
  d.measures.push({ site, date, in: Math.round(inches * 100) / 100 });
}
