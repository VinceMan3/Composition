// Can this phone draw it? (WebGL2, which nearly every phone from the last few years has.)
let can;
export function canDraw() {
  if (can === undefined) try { can = !!document.createElement('canvas').getContext('webgl2'); } catch { can = false; }
  return can;
}
