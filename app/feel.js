// How things feel under the thumb. Everything here is a small physical move:
// a switch's highlight slides to what you tapped, a big button leans toward
// your thumb while held, a button that saves something fills with pencil and
// draws a check, stickers lean the way you fling them. The springs (one small
// overshoot, then settle) are set in styles/motion.css as --spring.
//
// Anyone who asks their phone for less motion gets none of this.

const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// The spring as a timing curve for script animations; the same one as --spring.
export const SPRING = 'linear(0, 0.015, 0.054, 0.112, 0.181, 0.258, 0.339, 0.42, 0.499, 0.574, 0.644, 0.708, 0.766, 0.818, 0.862, 0.901, 0.933, 0.96, 0.982, 1, 1.013, 1.023, 1.03, 1.035, 1.038, 1.038, 1.038, 1.037, 1.034, 1.032, 1.029, 1.026, 1.023, 1.02, 1.017, 1.014, 1.012, 1.009, 1.007, 1.006, 1)';
const springEase = () => (CSS.supports('transition-timing-function', 'linear(0, 1)') ? SPRING : 'cubic-bezier(.3, 1.3, .5, 1)');

export function startFeel(root = document) {
  // Safari only shows a button pressed (:active) once the page listens for touches.
  root.addEventListener('touchstart', () => {}, { passive: true });
  watchSwitches(root);
  leanBigButtons(root);
}

// ---------- switches: the highlight slides from the old choice to the new ----------
// Any row of buttons where exactly one is pressed (sound on and off, lb and kg,
// Explore and This week, the chips). The highlight squashes as it travels.
function watchSwitches(root) {
  const seen = new MutationObserver(records => {
    const groups = new Map();
    for (const r of records) {
      const b = r.target;
      if (!(b instanceof HTMLElement) || !b.parentElement || b.closest('[data-no-glide]')) continue;
      const g = groups.get(b.parentElement) || {};
      const now = b.getAttribute('aria-pressed') === 'true';
      if (r.oldValue === 'true' && !now) g.from = b;
      if (r.oldValue !== 'true' && now) g.to = b;
      groups.set(b.parentElement, g);
    }
    for (const [group, { from, to }] of groups) if (from && to && from.isConnected) glide(group, from, to);
  });
  seen.observe(root.body || root, { subtree: true, attributes: true, attributeFilter: ['aria-pressed'], attributeOldValue: true });
}

function glide(group, from, to) {
  if (still() || from.offsetParent === null || to.offsetParent === null) return;
  // read the chosen button's finished colors, not a fade halfway through
  group.classList.add('is-gliding-measure');
  void to.offsetWidth;
  const pressed = getComputedStyle(to);
  const look = { bg: pressed.backgroundColor, radius: pressed.borderRadius, edge: `${pressed.borderTopWidth} solid ${pressed.borderTopColor}` };
  group.classList.remove('is-gliding-measure');
  const bg = look.bg;
  if (!bg || bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') return;   // nothing to slide
  const box = group.getBoundingClientRect();
  const a = from.getBoundingClientRect();
  const b = to.getBoundingClientRect();
  if (Math.abs(a.top - b.top) > 4) return;                                 // on different lines: let it change in place
  if (getComputedStyle(group).position === 'static') group.style.position = 'relative';
  const pill = document.createElement('span');
  pill.className = 'glide-pill';
  pill.setAttribute('aria-hidden', 'true');
  Object.assign(pill.style, {
    background: bg,
    borderRadius: look.radius,
    border: look.edge,
    top: `${b.top - box.top + group.scrollTop - group.clientTop}px`,
    height: `${b.height}px`,
  });
  group.prepend(pill);
  group.classList.add('is-gliding');
  from.classList.add('is-left');
  const x0 = a.left - box.left + group.scrollLeft - group.clientLeft;
  const x1 = b.left - box.left + group.scrollLeft - group.clientLeft;
  const stretch = Math.min(a.width, b.width) * 0.18;
  const moves = pill.animate([
    { left: `${x0}px`, width: `${a.width}px`, transform: 'scaleY(1)' },
    { left: `${Math.min(x0, x1) + (x1 < x0 ? 0 : stretch)}px`, width: `${(a.width + b.width) / 2 + Math.abs(x1 - x0) * 0.35}px`, transform: 'scaleY(.86)', offset: 0.35 },
    { left: `${x1}px`, width: `${b.width}px`, transform: 'scaleY(1)' },
  ], { duration: 420, easing: springEase(), fill: 'forwards' });
  // When it lands, the buttons take their own colors back at once: letting them fade
  // in from clear flashes dark on iPhones, which fade through black.
  const done = () => {
    group.classList.add('is-gliding-measure');
    pill.remove();
    group.classList.remove('is-gliding');
    from.classList.remove('is-left');
    void group.offsetWidth;
    requestAnimationFrame(() => group.classList.remove('is-gliding-measure'));
  };
  moves.onfinish = done;
  moves.oncancel = done;
}

// ---------- big buttons lean toward the thumb while held, then spring back ----------
function leanBigButtons(root) {
  let held = null;
  root.addEventListener('pointerdown', e => {
    const b = e.target.closest && e.target.closest('.btn:not(.btn-small), button.big');
    if (!b || still()) return;
    held = { b, r: b.getBoundingClientRect() };
  }, { passive: true });
  root.addEventListener('pointermove', e => {
    if (!held) return;
    const { b, r } = held;
    const dx = (e.clientX - (r.left + r.width / 2)) / (r.width / 2);
    const dy = (e.clientY - (r.top + r.height / 2)) / (r.height / 2);
    b.style.setProperty('--lean-x', `${Math.max(-1, Math.min(1, dx)) * 3}px`);
    b.style.setProperty('--lean-y', `${Math.max(-1, Math.min(1, dy)) * 2}px`);
  }, { passive: true });
  const letGo = () => {
    if (!held) return;
    held.b.style.removeProperty('--lean-x');
    held.b.style.removeProperty('--lean-y');
    held = null;
  };
  root.addEventListener('pointerup', letGo);
  root.addEventListener('pointercancel', letGo);
}

// ---------- a button that does something: fills with pencil, then draws a check ----------
// Call it after the work is done. The button says `doneText` for a moment and
// then goes back to itself. Tapping it again in the meantime still works.
export function doneButton(button, doneText) {
  const label = button.dataset.label || button.textContent;
  button.dataset.label = label;
  clearTimeout(button._done);
  button.classList.remove('is-done', 'is-filling');
  void button.offsetWidth;
  if (still()) {
    button.classList.add('is-done');
    button.textContent = `✓ ${doneText}`;
  } else {
    button.classList.add('is-filling');
    button._done = setTimeout(() => {
      button.classList.add('is-done');
      button.textContent = `✓ ${doneText}`;
    }, 260);
  }
  const wait = still() ? 1400 : 1700;
  button._done2 && clearTimeout(button._done2);
  button._done2 = setTimeout(() => {
    button.classList.remove('is-done', 'is-filling');
    button.textContent = label;
  }, wait);
}

// ---------- stickers lean the way they are flung, and catch the light ----------
// Call `move(dx, dy, time)` as it is dragged, `drop()` when let go.
export function tilter(node) {
  let last = null;
  let lean = 0;
  let frame = 0;
  const show = () => {
    frame = 0;
    node.style.setProperty('--lean', `${lean.toFixed(2)}deg`);
    node.style.setProperty('--shine', `${(50 + lean * 6).toFixed(1)}%`);
  };
  return {
    move(x, y, t) {
      if (still()) return;
      if (last) {
        const dt = Math.max(8, t - last.t);
        const vx = (x - last.x) / dt;                        // pixels per millisecond
        lean = lean * 0.6 + Math.max(-14, Math.min(14, vx * 9)) * 0.4;
        if (!frame) frame = requestAnimationFrame(show);
      }
      last = { x, y, t };
    },
    drop() {
      last = null;
      lean = 0;
      cancelAnimationFrame(frame);
      frame = 0;
      node.style.setProperty('--lean', '0deg');
      node.style.setProperty('--shine', '50%');
    },
  };
}

// ---------- something that opens grows out of what you tapped ----------
// `from` is what was tapped, `panel` what opens. Returns a function that
// shrinks it back into the same spot (call it before removing the panel).
export function growFrom(from, panel, backdrop = panel) {
  if (still() || !from || !from.isConnected) return () => Promise.resolve();
  const a = from.getBoundingClientRect();
  const b = panel.getBoundingClientRect();
  if (!b.width || !b.height) return () => Promise.resolve();
  const at = `translate(${a.left + a.width / 2 - (b.left + b.width / 2)}px, ${a.top + a.height / 2 - (b.top + b.height / 2)}px) scale(${a.width / b.width}, ${a.height / b.height})`;
  panel.animate([{ transform: at, opacity: 0.4 }, { transform: 'none', opacity: 1 }], { duration: 440, easing: springEase() });
  if (backdrop !== panel) backdrop.animate([{ backgroundColor: 'rgba(12, 12, 14, 0)' }, { backgroundColor: getComputedStyle(backdrop).backgroundColor }], { duration: 260, easing: 'ease-out' });
  return () => {
    if (!from.isConnected || still()) return Promise.resolve();
    const a2 = from.getBoundingClientRect();
    const b2 = panel.getBoundingClientRect();
    const back = `translate(${a2.left + a2.width / 2 - (b2.left + b2.width / 2)}px, ${a2.top + a2.height / 2 - (b2.top + b2.height / 2)}px) scale(${a2.width / b2.width}, ${a2.height / b2.height})`;
    if (backdrop !== panel) backdrop.animate([{}, { backgroundColor: 'rgba(12, 12, 14, 0)' }], { duration: 200, easing: 'ease-in', fill: 'forwards' });
    return panel.animate([{ transform: 'none', opacity: 1 }, { transform: back, opacity: 0.3 }], { duration: 220, easing: 'cubic-bezier(.4, 0, .8, .4)', fill: 'forwards' }).finished.catch(() => {});
  };
}

// ---------- a picture that takes a moment: pencil outline, then it inks in ----------
export function inkIn(img, holder) {
  holder = holder || img;
  if (img.complete && img.naturalWidth) return img;
  holder.classList.add('is-loading');
  const done = () => { holder.classList.remove('is-loading'); img.classList.add('loaded-in'); };
  img.addEventListener('load', done, { once: true });
  img.addEventListener('error', () => holder.classList.remove('is-loading'), { once: true });
  return img;
}

// ---------- the tabs' highlighter ----------
export function tabMarker(nav) {
  const mark = document.createElement('span');
  mark.className = 'tab-mark is-off';
  mark.setAttribute('aria-hidden', 'true');
  nav.prepend(mark);
  return {
    show(tabName) {
      const tabs = [...nav.querySelectorAll('.tab')];
      const i = tabs.findIndex(t => t.dataset.tab === tabName);
      if (i < 0) { mark.classList.add('is-off'); return; }
      const first = mark.classList.contains('is-off');
      if (first) mark.style.transition = 'none';
      mark.style.setProperty('--tab', String(i));
      mark.classList.remove('is-off');
      if (first) { void mark.offsetWidth; mark.style.transition = ''; }
    },
  };
}
