// The cover screen: what you see for a moment while the app gets itself ready.
// Behind it the pictures are fetched, all five tabs are drawn and he is stood in
// the garage, so nothing is left to fill in once the notebook is yours.
//
// It never holds you up for long: after PATIENCE, the notebook opens with what it
// has, and the rest arrives by itself.

import { WORDS } from '../content/wording.js';

const PATIENCE = 9000;                                  // milliseconds
const wait = ms => new Promise(done => setTimeout(done, ms));
const frame = () => new Promise(done => requestAnimationFrame(done));

// The pictures every screen leans on, as named in content/colors.css, and the handwriting.
const PICTURES = ['--room', '--room-soft', '--shade', '--him', '--poses', '--page-lay', '--pad-front', '--pad-under', '--pad-strip', '--pad-mark', '--pad-name', '--pad-rings', '--pad-rings-open'];
const ALSO = ['art/paper-grain.webp', 'art/ink-stamp.webp'];
const LETTERS = ['26px "Bowlby One"', '600 16px "Archivo Narrow"', '700 16px "Archivo Narrow"', '13px "Special Elite"', '18px "Handlee"'];
const held = [];                                        // kept, so the phone keeps them too

// The colors file says "../art/", which is right from its own folder and one too high from
// the page. So the name is read and put right here, and never set on anything as it stands.
function addresses() {
  const look = getComputedStyle(document.getElementById('garage'));      // it knows which room he is in
  const found = PICTURES.map(name => /url\(["']?(.+?)["']?\)/.exec(look.getPropertyValue(name))?.[1].replace(/^\.\.\//, ''));
  return [...found.filter(Boolean), ...ALSO];
}
function picture(src) {
  const img = new Image();
  held.push(img);
  img.src = src;
  return img.decode().catch(() => {});                  // one missing picture holds nobody up
}

export async function opening(router) {
  const screen = document.getElementById('opening');
  const line = screen.querySelector('.opening-line');
  screen.querySelector('.opening-note').textContent = WORDS.opening.note;
  let far = 0;
  const along = share => { far += share; line.style.setProperty('--far', Math.min(1, far).toFixed(3)); };

  const pictures = addresses();
  const everything = (async () => {
    await Promise.all([
      ...pictures.map(src => picture(src).then(() => along(0.5 / pictures.length))),
      Promise.all(LETTERS.map(l => document.fonts.load(l))).catch(() => {}).then(() => along(0.1)),
    ]);
    await router.fill(() => along(0.05));
    // the pictures written on the pages too, and the things standing in the gym
    await Promise.all([...document.querySelectorAll('.stack img:not([loading=lazy]), .room-thing')].map(img => img.decode().catch(() => {})));
    along(1);
    // and a moment for the phone to have painted it all
    await frame(); await frame(); await wait(160);
  })().catch(error => console.warn('opening', error));
  await Promise.race([everything, wait(PATIENCE)]);

  screen.classList.add('is-done');
  setTimeout(() => screen.remove(), 320);
}
