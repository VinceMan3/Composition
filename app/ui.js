// Small helpers every page shares.

// Build an element: h('p', { class: 'quiet' }, 'Some text')
// Text is always added as text, so wording can never break the page.
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value == null || value === false) continue;
    if (key === 'class') el.className = value;
    else if (key.startsWith('on')) el.addEventListener(key.slice(2).toLowerCase(), value);
    else el.setAttribute(key, value === true ? '' : value);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

// Put pieces on a page, skipping any that are switched off:
//   put(el, heading, showList && list)
export function put(el, ...kids) {
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid);
  }
}

// "1 lift", "3 lifts". The pair comes from the wording file: ['lift', 'lifts']
export function count(n, pair) {
  return `${n} ${n === 1 ? pair[0] : pair[1]}`;
}

// A note written on the page in pen. Shows the note, or a small "+ note"
// when there is none; a tap opens a box to write in, and it saves as you type.
//   noteField({ get, set, placeholder, addLabel, doneLabel, label })
export function noteField({ get, set, placeholder, addLabel, doneLabel, label, open = false }) {
  const shown = h('button', { class: 'note-shown', type: 'button', 'aria-label': label });
  const box = h('textarea', { class: 'note-box', rows: '2', maxlength: '400', placeholder, 'aria-label': label });
  const done = h('button', { class: 'note-done', type: 'button' }, doneLabel);
  const editor = h('div', { class: 'note-editor', hidden: true }, box, done);
  const wrap = h('div', { class: 'note' }, shown, editor);

  function showText() {
    const text = (get() || '').trim();
    shown.textContent = text || addLabel;
    shown.classList.toggle('is-empty', !text);
  }
  function grow() {
    box.style.height = 'auto';
    box.style.height = `${box.scrollHeight}px`;
  }
  function openEditor() {
    shown.hidden = true;
    editor.hidden = false;
    box.value = get() || '';
    grow();
    box.focus();
  }
  function close() {
    set(box.value.trim());
    editor.hidden = true;
    shown.hidden = false;
    showText();
  }
  shown.addEventListener('click', openEditor);
  box.addEventListener('input', () => { set(box.value); grow(); });
  box.addEventListener('blur', e => { if (e.relatedTarget !== done) close(); });
  done.addEventListener('click', close);
  showText();
  if (open) queueMicrotask(openEditor);
  return wrap;
}

// A page title you can write in. It wraps onto a second line instead of
// cutting off, and Enter finishes it.
export function titleBox(attrs) {
  const { value = '', ...rest } = attrs;
  const box = h('textarea', { ...rest, rows: '1', class: `title-input ${attrs.class || ''}`.trim(), spellcheck: 'false' });
  box.value = value;
  const grow = () => {
    box.style.height = 'auto';
    box.style.height = `${box.scrollHeight}px`;
  };
  box.addEventListener('input', () => {
    if (/\n/.test(box.value)) box.value = box.value.replace(/\n/g, ' ');
    grow();
  });
  box.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); box.blur(); } });
  box.grow = grow;
  // Size it once it is on the page and the fonts are in.
  requestAnimationFrame(grow);
  if (document.fonts) document.fonts.ready.then(grow);
  return box;
}

// A small line drawing: icon('M5 13l4 4L19 7')
export function icon(path, viewBox = '0 0 24 24') {
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', viewBox);
  svg.setAttribute('aria-hidden', 'true');
  const p = document.createElementNS(NS, 'path');
  p.setAttribute('d', path);
  svg.append(p);
  return svg;
}

// A drawing from the art folder. Decorative unless given a description.
export function art(file, className, width, height, alt = '') {
  return h('img', {
    class: className,
    src: `art/${file}`,
    width,
    height,
    alt,
    'aria-hidden': alt ? null : 'true',
    decoding: 'sync',
    draggable: 'false',
  });
}

// A sticker: the drawing plus a sheen that follows its outline.
export function sticker(file, className, width, height) {
  const shine = h('span', { class: 'sticker-shine' });
  shine.style.webkitMaskImage = `url(art/${file})`;
  shine.style.maskImage = `url(art/${file})`;
  return h('span', { class: `sticker ${className}` }, art(file, '', width, height), shine);
}

// For anything that can't be undone: the first tap changes the button's
// words and arms it, the second tap within a few seconds does the deed.
export function twoTap(button, confirmText, action, onArm) {
  const usual = button.textContent;
  let timer = 0;
  button.addEventListener('click', () => {
    if (button.dataset.armed === 'yes') {
      clearTimeout(timer);
      button.dataset.armed = '';
      button.textContent = usual;
      action();
      return;
    }
    if (onArm && onArm() === false) return;
    button.dataset.armed = 'yes';
    button.textContent = confirmText;
    timer = setTimeout(() => {
      button.dataset.armed = '';
      button.textContent = usual;
    }, 4000);
  });
  return button;
}

// "Wed · Nov 11"
export function shortDate(date = new Date()) {
  const day = date.toLocaleDateString('en-US', { weekday: 'short' });
  const rest = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  return `${day} · ${rest}`;
}

// The typewriter line, big heading and handwritten note at the top of a page.
export function pageHead(kicker, title, note) {
  return h('div', { class: 'head-block' },
    h('p', { class: 'kicker' }, kicker),
    h('h1', { class: 'heading' }, title),
    note && h('p', { class: 'hand' }, note),
  );
}

// A sketch pinned in a frame in the corner of a page, with its caption, like
// the one on Stats.
export function framedSketch(file, caption) {
  return h('figure', { class: 'head-fig', 'aria-hidden': 'true' },
    h('span', { class: 'b3-frame' }, art(file, '', 550, 720)),
    h('figcaption', null, caption),
  );
}

// The handwritten "coming soon" checklist.
export function comingList(label, items) {
  return h('div', { class: 'coming' },
    h('p', { class: 'label' }, label),
    h('ul', { class: 'todo' }, items.map(text => h('li', null, text))),
  );
}

// Do something that moves things around on a page, and keep `el` exactly where
// it is on the screen. Safari, unlike Chrome, lets the page jump otherwise.
export function holdStill(el, change) {
  const page = el && el.closest('.page');
  const before = page && el.getBoundingClientRect().top;
  change();
  if (!page || !el.isConnected) return;
  const moved = el.getBoundingClientRect().top - before;
  if (Math.abs(moved) > 0.5) page.scrollTop += moved;
}

let toastTimer = 0;
export function toast(message) {
  const el = document.getElementById('toast');
  if (!el) return;
  el.hidden = true;
  el.textContent = message;
  void el.offsetWidth; // lets the pop-in replay
  el.hidden = false;
  // On a page being written it sits above the buttons: it often says what one of them will do.
  const foot = document.querySelector('.stack > .page:not(.is-parked):not(.is-under) .page-foot');
  el.style.bottom = foot ? `${Math.round(innerHeight - foot.getBoundingClientRect().top + 6)}px` : '';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2400);
}
