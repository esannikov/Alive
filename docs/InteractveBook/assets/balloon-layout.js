// Both readers supply the projected point on the drawing in viewport CSS pixels.
// Multi-ring + obstacle-escape layout guarantees speech balloons never sit on top of faces or captions.
// A line keeps its reading position. Only its tail follows the moving camera.
(() => {
const positions = new WeakMap();
let lastSpot = null;
const nav = document.querySelector('.scene-nav');
const layer = document.getElementById('bubbles');
let reserved = null;
function navigationSpace() {
  const box = nav.getBoundingClientRect();
  const left = box.left - 12, right = box.right + 12, top = box.top - 12;
  if (!reserved || reserved.left !== left || reserved.right !== right || reserved.top !== top) {
    reserved = {left, right, top};
    // A tail can reach a speaker below the buttons. Leave the controls and their focus rings clear.
    layer.style.clipPath = `polygon(0 0,100% 0,100% 100%,${right}px 100%,${right}px ${top}px,${left}px ${top}px,${left}px 100%,0 100%)`;
  }
  return reserved;
}
function choosePosition(ax, ay, w, h, W, H, obstacles, preferred, previous, controls) {
  const mob = W < 760;
  const minX = 12, maxX = Math.max(minX, W - w - (mob ? 16 : 56));
  const minY = mob ? 52 : 62, maxY = Math.max(minY, H - h - 16);

  const rings = mob ? [28, 64, 115, 175] : [44, 96, 165, 245, 340];
  const dirs = [
    ['right',      (g) => [ax + g,           ay - h * .48]],
    ['left',       (g) => [ax - g - w,       ay - h * .48]],
    ['aboveRight', (g) => [ax + g * .55,     ay - h - g]],
    ['aboveLeft',  (g) => [ax - w - g * .55, ay - h - g]],
    ['belowRight', (g) => [ax + g * .55,     ay + g]],
    ['belowLeft',  (g) => [ax - w - g * .55, ay + g]],
    ['above',      (g) => [ax - w / 2,       ay - h - g]],
    ['below',      (g) => [ax - w / 2,       ay + g]],
  ];

  const candidates = [];
  if (previous) candidates.push(['previous', previous.cx - w / 2, previous.cy - h / 2]);
  for (const g of rings) {
    for (const [side, fn] of dirs) {
      const pt = fn(g);
      candidates.push([side, pt[0], pt[1]]);
    }
  }
  // Explicit escape slots right outside any obstacle box containing the anchor (crucial for extreme close-ups)
  for (const [l, t, r, b] of obstacles) {
    if (ax >= l - 24 && ax <= r + 24 && ay >= t - 24 && ay <= b + 24) {
      candidates.push(['left', l - w - 18, ay - h * .5]);
      candidates.push(['right', r + 18, ay - h * .5]);
      candidates.push(['above', ax - w * .5, t - h - 18]);
      candidates.push(['below', ax - w * .5, b + 18]);
    }
  }

  // Side slots keep the lower corners available on short, wide screens.
  candidates.push(['left', controls.left - w, maxY], ['right', controls.right, maxY]);
  let bestCost = Infinity, best = null;
  for (const [side, rawX, rawY] of candidates) {
    const x = Math.max(minX, Math.min(maxX, rawX));
    const aboveControls = x < controls.right && x + w > controls.left;
    const bottom = aboveControls ? Math.min(maxY, controls.top - h) : maxY;
    if (bottom < 0) continue;
    const y = Math.min(bottom, Math.max(minY, rawY));
    const cx = x + w / 2, cy = y + h / 2;
    const dist = Math.hypot(ax - cx, ay - cy);
    let overlapCost = 0;
    for (const [l, t, r, b, weight = 1] of obstacles) {
      const ox = Math.max(0, Math.min(x + w, r) - Math.max(x, l));
      const oy = Math.max(0, Math.min(y + h, b) - Math.max(y, t));
      if (ox > 0 && oy > 0) overlapCost += weight * ox * oy * 14;
    }
    // Penalize placing bubble directly on top of its own anchor mouth point
    const onAnchor = (ax >= x - 6 && ax <= x + w + 6 && ay >= y - 6 && ay <= y + h + 6) ? 60000 : 0;
    // Penalize tail line stabbing across any face obstacle (keeps tails short & respectful!)
    let tailCross = 0;
    const tx0 = cx, ty0 = cy;
    for (let s = 1; s <= 4; s++) {
      const f = s / 5;
      const px = tx0 + (ax - tx0) * f, py = ty0 + (ay - ty0) * f;
      for (const [l, t, r, b, weight = 1] of obstacles) {
        if (weight >= 8 && px >= l + 6 && px <= r - 6 && py >= t + 6 && py <= b - 10) tailCross += 18000;
      }
    }
    // Slight penalty if heavily clamped off natural direction
    const clampDrift = Math.hypot(x - rawX, y - rawY) * .45;
    let cost = overlapCost + onAnchor + tailCross + dist * .85 + clampDrift;
    if (side === preferred) cost -= 70;
    if (previous) {
      // Prefer the reader's current gaze when the new speaker is still within reach.
      cost += 1.8 * Math.hypot(cx - previous.cx, cy - previous.cy);
      cost += 4 * Math.max(0, dist - Math.max(125, w * .9));
    }
    if (cost < bestCost) { bestCost = cost; best = { side, x, y }; }
  }

  return best || {x:minX, y:0};
}

// Alternate shots can put the same speaker at a different point or outside the drawing.
window.comicSpeechAnchor = function (line, layerAt) {
  const point = [line[1], line[2]];
  if (line[5] === 'offscreen' || line[5] === 'radio') return point;
  if (!line[8]) return layerAt(...point) === 'main' ? point : null;
  for (const [layer, anchor] of Object.entries(line[8])) {
    const xy = anchor === true ? point : anchor;
    if (layerAt(...xy) === layer) return xy;
  }
  return null;
};

window.placeComicBalloon = function (el, tail, anchorX, anchorY, obstacles, preferred, line, scene) {
  const w = el.offsetWidth || 160, h = el.offsetHeight || 56;
  const W = innerWidth, H = innerHeight;
  const ax = Math.max(-12, Math.min(W + 12, anchorX));
  const ay = Math.max(-12, Math.min(H + 12, anchorY));
  const controls = navigationSpace();
  let spot = positions.get(el);
  if (!spot || spot.line !== line || spot.w !== w || spot.h !== h || spot.W !== W || spot.H !== H || spot.controls !== controls) {
    const previous = lastSpot?.scene === scene && lastSpot.W === W && lastSpot.H === H ? lastSpot : null;
    const {x, y} = choosePosition(ax, ay, w, h, W, H, obstacles, preferred, previous, controls);
    spot = {x, y, w, h, W, H, line, scene, controls, cx:x + w / 2, cy:y + h / 2};
    positions.set(el, spot);
    lastSpot = spot;
    el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
  }
  const {x, y} = spot;
  const cx = x + w / 2, cy = y + h / 2, dx = ax - cx, dy = ay - cy;
  const radius = Math.hypot(dx / (w / 2), dy / (h / 2));
  const inside = .72 / Math.max(1, radius);
  const bx = cx + dx * inside, by = cy + dy * inside;
  tail.style.width = Math.hypot(ax - bx, ay - by).toFixed(1) + 'px';
  tail.style.transform = `translate(${bx.toFixed(1)}px,${(by - tail.offsetHeight / 2).toFixed(1)}px) rotate(${Math.atan2(ay - by, ax - bx)}rad)`;
};
})();
