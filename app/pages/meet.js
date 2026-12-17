// Meet day: three attempts for each of the Big Three, worked out from your
// best (or any max you put in), with the plates for each and warm-ups up to
// the opener, and a countdown to the meet. Only the meet's date and name are
// saved; the attempts are worked out fresh each time.

import { h, put, count, twoTap } from '../ui.js';
import { niceDate, daysUntil, num, tidy, plates, warmups } from '../log.js';
import { BIG_THREE, bests, bodyweight, scores } from '../strength.js';
import { unitOf, fromLb, toLbFrom } from '../units.js';

// How each plan picks attempts, as shares of the max: opener, second, third.
export const PLANS = {
  safe: [0.88, 0.94, 0.99],
  standard: [0.9, 0.96, 1.01],
  bold: [0.92, 0.98, 1.03],
};

// One attempt: a share of the max, rounded down to what the bar can be loaded
// to (5 lb, or 2.5 kg as meets do).
export function attempt(max, share, unit) {
  const step = unit === 'kg' ? 2.5 : 5;
  return Math.floor((num(max) * share) / step + 1e-9) * step;
}

export function render(el, ctx) {
  const { words, store, sound } = ctx;
  const w = words.meet;
  const sw = words.stats;
  const data = store.get();
  const unit = unitOf(data);
  const sex = data.settings.sex;
  const bw = bodyweight(data);

  const start = () => Object.fromEntries(BIG_THREE.map(id => {
    const b = bests(data, id);
    return [id, b.max ? String(tidy(fromLb(Math.round(b.max), unit))) : ''];
  }));
  let maxes = start();
  let plan = ctx.state.meetPlan || 'standard';

  const planButtons = Object.keys(PLANS).map(id => h('button', {
    class: 'chip',
    type: 'button',
    'data-plan': id,
    'aria-pressed': String(id === plan),
    onClick() {
      plan = id;
      ctx.state.meetPlan = id;
      for (const b of planButtons) b.setAttribute('aria-pressed', String(b.dataset.plan === id));
      show();
    },
  }, w.plans[id]));

  const fields = BIG_THREE.map(id => {
    const input = h('input', {
      class: 'calc-in',
      type: 'text',
      inputmode: 'decimal',
      autocomplete: 'off',
      value: maxes[id],
      'aria-label': `${sw.names[id]} ${w.maxLabel}`,
      onInput() {
        const clean = input.value.replace(',', '.').replace(/[^0-9.]/g, '');
        if (clean !== input.value) input.value = clean;
        maxes[id] = clean;
        show();
      },
    });
    return { id, input, row: h('label', { class: 'calc-row' }, h('span', { class: 'setting-name' }, sw.names[id]), input, h('span', { class: 'label' }, unit)) };
  });

  // ---------- the countdown ----------
  const countdown = h('div', { class: 'meet-count', 'aria-live': 'polite' });
  const dateBox = h('input', {
    class: 'calc-in meet-date',
    type: 'date',
    value: data.meet ? data.meet.date : '',
    onChange() {
      store.update(d => { d.meet = dateBox.value ? { date: dateBox.value, name: nameBox.value.trim() } : null; });
      sound.play('pencil');
      showCountdown();
    },
  });
  const nameBox = h('input', {
    class: 'calc-in meet-name',
    type: 'text',
    maxlength: '60',
    autocomplete: 'off',
    placeholder: w.namePlaceholder,
    value: data.meet ? data.meet.name : '',
    onInput() {
      if (!store.get().meet) return;
      store.updateSoon(d => { d.meet.name = nameBox.value.trim(); });
      showCountdown();
    },
  });
  const clearDate = twoTap(h('button', { class: 'lift-remove', type: 'button' }, w.dateClear), w.dateClearConfirm, () => {
    store.update(d => { d.meet = null; });
    dateBox.value = '';
    nameBox.value = '';
    showCountdown();
  });
  function showCountdown() {
    const meet = store.get().meet;
    clearDate.hidden = !meet;
    if (!meet) { countdown.replaceChildren(h('p', { class: 'hand' }, w.dateNone)); return; }
    const days = daysUntil(meet.date);
    if (days < 0) { countdown.replaceChildren(h('p', { class: 'hand' }, w.past)); return; }
    const weeks = Math.floor(days / 7);
    const when = [meet.name, niceDate(meet.date), weeks > 0 && count(weeks, w.weeksOut)].filter(Boolean).join(' · ');
    countdown.replaceChildren(
      h('p', { class: 'big-n' }, days ? String(days) : w.isToday, days > 0 && h('span', { class: 'total-unit' }, ` ${days === 1 ? w.toGo[0] : w.toGo[1]}`)),
      h('p', { class: 'hand' }, days ? when : [meet.name, w.todayNote].filter(Boolean).join(' · ')),
    );
  }
  showCountdown();

  const plateChips = load => (load && load.list.length
    ? load.list.map(p => h('span', { class: 'plate' }, tidy(p)))
    : [h('span', { class: 'warm-bar' }, words.today.barOnly)]);

  const out = h('div', { class: 'meet-out' });
  function show() {
    const shares = PLANS[plan];
    let openers = 0, thirds = 0, all = true;
    const cards = BIG_THREE.map(id => {
      const max = num(maxes[id]);
      if (!(max > 0)) {
        all = false;
        return h('section', { class: 'panel meet-lift', 'data-lift': id },
          h('h2', { class: 'part-title' }, sw.names[id]), h('p', { class: 'hand' }, w.needMax));
      }
      const tries = shares.map(s => attempt(max, s, unit));
      openers += tries[0];
      thirds += tries[2];
      return h('section', { class: 'panel meet-lift', 'data-lift': id },
        h('h2', { class: 'part-title' }, sw.names[id]),
        h('ol', { class: 'meet-attempts' }, tries.map((t, i) => h('li', { class: 'meet-attempt' },
          h('span', { class: 'label meet-which' }, w.attempts[i]),
          h('span', { class: 'meet-n' }, tidy(t), h('span', { class: 'total-unit' }, ` ${unit}`)),
          h('span', { class: 'plates meet-plates' }, plateChips(plates(t, unit)))))),
        h('details', { class: 'meet-warm' },
          h('summary', { class: 'label' }, w.warmTo.replace('{w}', `${tidy(tries[0])} ${unit}`)),
          h('ol', { class: 'warm-steps' }, warmups(tries[0], unit).map(x => h('li', { class: 'warm-step' },
            h('span', { class: 'warm-n' }, `${tidy(x.w)} × ${x.r}`),
            h('span', { class: 'plates warm-plates' }, plateChips(x.plates)))))),
      );
    });
    const sc = all ? scores(toLbFrom(thirds, unit), bw, sex) : null;
    out.replaceChildren(
      ...cards,
      h('div', { class: 'panel meet-totals' },
        h('div', { class: 'row' },
          h('div', null, h('p', { class: 'label' }, w.openersTotal), h('p', { class: 'big-n' }, all ? tidy(openers) : '–', h('span', { class: 'total-unit' }, ` ${unit}`))),
          h('div', null, h('p', { class: 'label' }, w.thirdsTotal), h('p', { class: 'big-n' }, all ? tidy(thirds) : '–', h('span', { class: 'total-unit' }, ` ${unit}`))),
        ),
        h('p', { class: 'quiet' }, sc ? `${sw.wilks} ${sc.wilks} · ${sw.dots} ${sc.dots} ${w.ifThirds}` : all ? (bw > 0 ? sw.scoresNeedStandards : sw.scoresNeed) : w.needAll),
      ),
    );
  }

  const reset = h('button', {
    class: 'btn btn-line btn-small',
    type: 'button',
    onClick() {
      maxes = start();
      for (const f of fields) f.input.value = maxes[f.id];
      show();
    },
  }, w.reset);

  put(el,
    h('div', { class: 'head-block', style: 'padding-right:0;min-height:0;gap:8px' },
      h('p', { class: 'kicker' }, w.kicker),
      h('h1', { class: 'heading' }, w.title),
      h('p', { class: 'hand' }, w.note),
      h('a', { class: 'btn btn-line btn-small', href: '#stats', style: 'align-self:flex-start' }, `← ${w.back}`),
    ),
    h('div', { class: 'panel meet-when' },
      h('p', { class: 'label' }, w.dateLabel),
      countdown,
      h('label', { class: 'calc-row' }, h('span', { class: 'setting-name' }, w.dateField), dateBox),
      h('label', { class: 'calc-row' }, h('span', { class: 'setting-name' }, w.nameField), nameBox),
      clearDate,
    ),
    h('div', { class: 'panel' },
      h('p', { class: 'label' }, w.maxesLabel),
      fields.map(f => f.row),
      h('p', { class: 'label', style: 'margin-top:6px' }, w.planLabel),
      h('div', { class: 'chips' }, planButtons),
      h('p', { class: 'quiet' }, w.planNote),
      reset,
    ),
    out,
  );
  show();
}
