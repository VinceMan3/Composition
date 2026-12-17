// The spreadsheet download: every set, cardio entry, weigh-in and tape
// measurement as one CSV file that opens in Excel, Numbers or Google Sheets.
// It is for reading and charting elsewhere; it can't be restored (a backup
// is for that).
//
//   spreadsheetText(data, heads)  the CSV text, oldest first
//   download(name, text, type)    hands a file to the phone or computer

import { findLift, findCardio, cardioText, doneCardio } from './log.js';
import { MEASURES } from '../content/measures.js';

// Wraps a value in quotes when it holds a comma, a quote or a new line.
function cell(value) {
  const text = value == null ? '' : String(value);
  return /[",\n\r]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

export function spreadsheetText(data, heads) {
  const rows = [];
  // Every row: date, page, kind, name, set, weight, unit, reps, RPE, detail
  for (const page of data.pages) {
    for (const entry of page.lifts) {
      const name = findLift(data, entry.liftId).name;
      entry.sets.forEach((set, i) => {
        if (!String(set.w || '').trim() && !String(set.r || '').trim()) return;
        rows.push([page.date, page.title, heads.kindLift, name, i + 1, set.w, set.w ? page.unit : '', set.r, set.rpe, '']);
      });
    }
    for (const entry of doneCardio(page)) {
      rows.push([page.date, page.title, heads.kindCardio, findCardio(entry.kindId).name, '', '', '', '', '', cardioText(entry)]);
    }
  }
  for (const weighin of data.weighins || []) {
    rows.push([weighin.date, '', heads.kindWeighin, heads.bodyweight, '', weighin.w, 'lb', '', '', '']);
  }
  for (const m of data.measures || []) {
    const place = MEASURES.find(x => x.id === m.site);
    rows.push([m.date, '', heads.kindTape, place ? place.name : m.site, '', '', '', '', '', `${m.in} in`]);
  }
  // Oldest first; a stable sort keeps each page's sets in order.
  rows.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
  return [heads.columns, ...rows].map(row => row.map(cell).join(',')).join('\r\n') + '\r\n';
}

// Inside a Claude preview page, files go through the page's host instead
// (a plain download link does nothing there). On the real site this is null.
let host = null;
function hostSaver() {
  if (!host && window.claude && window.claude.use) host = window.claude.use('downloads').catch(() => null);
  return host;
}
hostSaver();

export async function download(name, text, type) {
  const saver = await hostSaver();
  if (saver) {
    try { await saver.save({ filename: name, data: text }); } catch { /* the viewer said no */ }
    return;
  }
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}
