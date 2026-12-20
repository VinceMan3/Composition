// Sounds. Nothing is downloaded: each sound is built on the spot from tones
// and hiss, so the app stays small and works offline.
//
//   play('tap')     a light click for buttons
//   play('flip')    a page turning (the cover)
//   play('flick')   a quick turn between inner pages
//   play('pencil')  a check mark being scratched in
//   play('stamp')   the rubber stamp on a filed page
//   play('bell')    the boxing bell when rest is over
//   play('bells')   three bells: the last round is done
//   play('knock')   two knocks on wood: ten seconds left in the round
//   play('deal')    a trading card slid out of the pack
//   play('cardflip') a trading card flipped over on the table

let ctx = null;
let out = null;
let hiss = null;
let soft = null;   // hiss with the sharp edge taken off, for paper
let muted = false;

export function setMuted(value) {
  muted = !!value;
}

export function isMuted() {
  return muted;
}

// Phones only allow sound after a touch, so main.js calls this on every touch.
export function unlock() {
  if (muted) return;
  audio();
}

function audio() {
  if (!ctx) {
    const Ctor = window.AudioContext || window.webkitAudioContext;
    if (!Ctor) return null;
    try {
      ctx = new Ctor();
    } catch {
      return null;
    }
    out = ctx.createGain();
    out.gain.value = 0.9;
    out.connect(ctx.destination);
    hiss = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const samples = hiss.getChannelData(0);
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;
    // The same, smoothed: each moment leans on the one before, which is what
    // makes a sound a hush rather than a rip.
    soft = ctx.createBuffer(1, samples.length, ctx.sampleRate);
    const smooth = soft.getChannelData(0);
    let was = 0;
    for (let i = 0; i < smooth.length; i++) {
      was = was * 0.82 + samples[i] * 0.18;
      smooth[i] = was * 3;
    }
  }
  // 'suspended' before the first touch; iPhones also say 'interrupted' after a
  // call, a lock or a switch to another app.
  if (ctx.state !== 'running') ctx.resume().catch(() => {});
  return ctx;
}

function buzz(pattern) {
  try {
    // Phones refuse to buzz before the first tap on the page.
    const touched = !navigator.userActivation || navigator.userActivation.hasBeenActive;
    if (navigator.vibrate && touched) navigator.vibrate(pattern);
  } catch {
    // Not every phone can vibrate; that's fine.
  }
}

// A stretch of hiss, shaped by a filter and a volume curve.
// curve is a list of [seconds, volume] points.
function hissBurst(at, length, filter, curve) {
  const src = ctx.createBufferSource();
  src.buffer = filter.soft ? soft : hiss;
  const f = ctx.createBiquadFilter();
  f.type = filter.type;
  f.Q.value = filter.q ?? 1;
  f.frequency.setValueAtTime(filter.from, at);
  if (filter.to) f.frequency.exponentialRampToValueAtTime(filter.to, at + length);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, at);
  for (const [t, v] of curve) g.gain.linearRampToValueAtTime(Math.max(v, 0.0001), at + t);
  g.gain.linearRampToValueAtTime(0.0001, at + length);
  src.connect(f).connect(g).connect(out);
  src.start(at, Math.random() * 1.2, length + 0.05);
  return g;
}

// A tone that can slide in pitch and fades away.
function tone(at, length, from, to, volume, type = 'sine') {
  const osc = ctx.createOscillator();
  osc.type = type;
  osc.frequency.setValueAtTime(from, at);
  if (to !== from) osc.frequency.exponentialRampToValueAtTime(to, at + length);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, at);
  g.gain.linearRampToValueAtTime(volume, at + 0.004);
  g.gain.exponentialRampToValueAtTime(0.0001, at + length);
  osc.connect(g).connect(out);
  osc.start(at);
  osc.stop(at + length + 0.02);
}

const SOUNDS = {
  // The notebook going down to the bench: card sliding over wood, a soft stop,
  // then the wire rings settling, very faint. And coming back up.
  slidedown(t) {
    hissBurst(t, 0.34, { type: 'lowpass', from: 1500, to: 420, q: 0.5, soft: true }, [[0.05, 0.15], [0.2, 0.1]]);
    hissBurst(t + 0.27, 0.09, { type: 'lowpass', from: 480, to: 220, q: 0.5, soft: true }, [[0.012, 0.22]]);
    tone(t + 0.27, 0.08, 130, 84, 0.07);
    for (const [d, f, v] of [[0.28, 3150, 0.016], [0.31, 4020, 0.012], [0.35, 3560, 0.01], [0.4, 4480, 0.006]]) tone(t + d, 0.16, f, f * 0.995, v);
  },
  slideup(t) {
    hissBurst(t, 0.28, { type: 'lowpass', from: 600, to: 1500, q: 0.5, soft: true }, [[0.06, 0.12], [0.18, 0.08]]);
    for (const [d, f, v] of [[0.02, 3400, 0.009], [0.06, 4200, 0.007]]) tone(t + d, 0.12, f, f, v);
    hissBurst(t + 0.24, 0.07, { type: 'lowpass', from: 560, to: 300, q: 0.5, soft: true }, [[0.01, 0.12]]);
  },

  tap(t) {
    hissBurst(t, 0.018, { type: 'highpass', from: 2200 }, [[0.002, 0.22]]);
    tone(t, 0.04, 820, 480, 0.1, 'triangle');
  },

  flip(t) {
    // The cover is card: a low hush as it lifts over, then it lands.
    hissBurst(t, 0.3, { type: 'lowpass', from: 2200, to: 700, q: 0.5, soft: true }, [[0.09, 0.13], [0.2, 0.08]]);
    hissBurst(t + 0.25, 0.11, { type: 'lowpass', from: 520, to: 240, q: 0.5, soft: true }, [[0.014, 0.26]]);
    tone(t + 0.25, 0.09, 120, 78, 0.09);
  },

  flick(t) {
    // One sheet of paper: a hush that sinks, as paper does when it is laid
    // down, then the softest pat. A sound that rises is a sheet being torn.
    hissBurst(t, 0.16, { type: 'lowpass', from: 2600, to: 900, q: 0.5, soft: true }, [[0.05, 0.085], [0.1, 0.05]]);
    hissBurst(t + 0.13, 0.07, { type: 'lowpass', from: 620, to: 320, q: 0.5, soft: true }, [[0.012, 0.1]]);
  },

  pencil(t) {
    // Short stroke down, long stroke up: a check mark.
    hissBurst(t, 0.07, { type: 'bandpass', from: 2300, to: 1900, q: 1.6 }, [[0.012, 0.3], [0.05, 0.2]]);
    hissBurst(t + 0.1, 0.17, { type: 'bandpass', from: 2000, to: 3500, q: 1.6 }, [[0.02, 0.34], [0.07, 0.2], [0.11, 0.3]]);
    buzz(8);
  },

  stamp(t) {
    tone(t, 0.2, 150, 44, 0.95);
    hissBurst(t, 0.06, { type: 'lowpass', from: 1100 }, [[0.004, 0.5]]);
    hissBurst(t + 0.075, 0.035, { type: 'bandpass', from: 1700, q: 1 }, [[0.004, 0.1]]);
    buzz(24);
  },

  bell(t) {
    // A struck steel bell: a few ringing tones that don't quite line up.
    const base = 587;
    const partials = [[1, 0.26, 2.1], [2.76, 0.17, 1.4], [5.4, 0.1, 0.8], [8.93, 0.05, 0.4]];
    for (const [ratio, volume, length] of partials) {
      tone(t, length, base * ratio, base * ratio, volume);
      tone(t, length * 0.9, base * ratio * 1.004, base * ratio * 1.004, volume * 0.5);
    }
    hissBurst(t, 0.03, { type: 'highpass', from: 3200 }, [[0.002, 0.3]]);
    buzz([40, 60, 40]);
  },

  bells(t) {
    for (const at of [0, 0.42, 0.84]) SOUNDS.bell(t + at);
  },

  deal(t) {
    // Card stock sliding out, then landing.
    hissBurst(t, 0.13, { type: 'bandpass', from: 2600, to: 1400, q: 0.9 }, [[0.02, 0.2], [0.1, 0.12]]);
    hissBurst(t + 0.13, 0.04, { type: 'lowpass', from: 900 }, [[0.003, 0.28]]);
    tone(t + 0.13, 0.05, 210, 140, 0.12, 'triangle');
    buzz(6);
  },

  cardflip(t) {
    // A quick flick of the edge, the card turning, a light slap down.
    hissBurst(t, 0.02, { type: 'highpass', from: 3000 }, [[0.002, 0.3]]);
    hissBurst(t + 0.02, 0.16, { type: 'bandpass', from: 1500, to: 3200, q: 0.8 }, [[0.05, 0.16], [0.12, 0.08]]);
    hissBurst(t + 0.2, 0.04, { type: 'lowpass', from: 1100 }, [[0.003, 0.32]]);
    buzz(5);
  },

  knock(t) {
    // Two raps of a stick on the ring post.
    for (const at of [0, 0.16]) {
      tone(t + at, 0.09, 920, 610, 0.34, 'triangle');
      tone(t + at, 0.05, 1900, 1500, 0.08);
      hissBurst(t + at, 0.03, { type: 'bandpass', from: 2400, q: 1.4 }, [[0.002, 0.32]]);
    }
    buzz([12, 120, 12]);
  },
};

export function play(name) {
  if (muted || !SOUNDS[name]) return;
  const a = audio();
  if (!a) return;
  // A little ahead of now, so the start is never clipped when the phone is busy.
  const go = () => {
    try {
      SOUNDS[name](a.currentTime + 0.025);
    } catch {
      // A sound failing should never break the app.
    }
  };
  if (a.state === 'running') { go(); return; }
  // Still waking up: wait for it, so the whole sound is heard. If that takes too
  // long the moment has passed, and silence is better than a late sound.
  const asked = performance.now();
  a.resume().then(() => { if (performance.now() - asked < 400) go(); }).catch(() => {});
}
