// The strip that shows a lift's strength level: the level's name, a bar
// filling toward the next one, and how many pounds are left to get there.
// For the calculator; Stats has a shorter one below.

import { h } from './ui.js';
import { LEVELS } from './strength.js';
import { show } from './units.js';

export function levelStrip(lv, w, unit = 'lb') {
  if (!lv) return null;
  return h('div', { class: 'level' },
    h('div', { class: 'level-row' },
      h('span', { class: `level-name level-${lv.index}` }, lv.name),
      h('span', { class: 'level-next' }, lv.next ? `${show(lv.toGo, unit)} ${unit} ${w.toNext} ${lv.next}` : w.top),
    ),
    h('div', { class: 'level-track', 'aria-hidden': 'true' },
      LEVELS.slice(1).map((_, i) => h('span', { class: `level-step${i < lv.index ? ' is-full' : ''}` },
        i === lv.index ? h('span', { class: 'level-fill', style: `width:${Math.round(lv.share * 100)}%` }) : null)),
    ),
  );
}

// The same on one line, for the Stats page: the name, one bar, what is left.
export function levelLine(lv, w, unit = 'lb') {
  return h('span', { class: 'level is-line' },
    h('span', { class: `level-name level-${lv.index}` }, lv.name),
    h('span', { class: 'level-bar', 'aria-hidden': 'true' }, h('span', { style: `width:${Math.max(4, Math.round(lv.share * 100))}%` })),
    h('span', { class: 'level-next' }, lv.next ? `${show(lv.toGo, unit)} ${w.toNext} ${lv.next}` : w.top),
  );
}
