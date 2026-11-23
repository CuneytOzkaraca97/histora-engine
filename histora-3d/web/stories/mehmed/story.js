// "These warships are climbing a hill. On purpose." 31.0 s voice, 30 fps.
import { C, blinkAt, LIGHTS, clamp, lerp, ramp, smooth, dist } from '../../cast.js';
import { camFromKeys } from '../../motion.js';
import { hillY, roadAt } from './world.js';
export const FPS = 30, TOTAL = 945;
const s2f = (s) => Math.round(s * 30);
export const SHOTS = [
  { id: 'hook', a: 0, b: 114, light: 'day' },
  { id: 'city', a: 115, b: 175, light: 'day' },
  { id: 'mehmed', a: 176, b: 255, light: 'day' },
  { id: 'chain', a: 256, b: 393, light: 'day' },
  { id: 'skip', a: 394, b: 465, light: 'day' },
  { id: 'drag', a: 466, b: 640, light: 'day' },
  { id: 'night', a: 641, b: 690, light: 'night' },
  { id: 'sunrise', a: 691, b: 862, light: 'golden' },
  { id: 'fall', a: 863, b: 945, light: 'golden' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const lightFor = (S) => ({ ...LIGHTS[S.light] });
export const CAPTION_Y = 1330;
export const OVERLAYS = [
  { type: 'big', t0: 0, t1: 2.5, t: 'WARSHIPS', sub: 'ON A HILL?!', x: 0.5, y: 0.13, size: 170 },
  { type: 'flash', t0: 3.83, d: 0.2, a: 0.5 },
  { type: 'counter', t0: 3.9, t1: 5.85, from: 1400, to: 1453, d: 0.8, x: 0.5, y: 0.13, size: 200 },
  { type: 'big', t0: 6.6, t1: 8.5, t: 'AGE 21', x: 0.5, y: 0.13, size: 180 },
  { type: 'big', t0: 10.2, t1: 13.1, t: 'IRON CHAIN', x: 0.5, y: 0.13, size: 150, c: '#fff' },
  { type: 'counter', t0: 17.6, t1: 21.3, from: 0, to: 70, d: 1.2, pre: '~', suf: ' SHIPS', x: 0.5, y: 0.13, size: 160 },
  { type: 'big', t0: 21.4, t1: 23.0, t: 'ONE NIGHT', x: 0.5, y: 0.13, size: 170 },
  { type: 'flash', t0: 23.03, d: 0.3, a: 0.7 },
  { type: 'big', t0: 28.8, t1: 32, t: '29 MAY 1453', x: 0.5, y: 0.13, size: 150 },
];
// ---------- ship progress along the log road ----------
const shipU = (f) => {
  const S = shotAt(f);
  if (S.id === 'hook') return [lerp(0.34, 0.47, (f - S.a) / (S.b - S.a)), null, null];
  if (S.id === 'drag' || S.id === 'night') { const t = (f - 466) / (690 - 466); return [lerp(0.25, 0.8, t), lerp(0.05, 0.6, t), lerp(-0.2, 0.4, t)].map((u) => (u < 0 ? null : u)); }
  return [null, null, null];
};
const at = (x, z, dy = 0) => [x, hillY(x, z) + dy, z];
const MEH = at(28, 22), WZ = -44;
const CAMS = {
  hook: [{ f: 0, ...ship0(0), fov: 40 }, { f: 114, ...ship0(1), fov: 36 }],
  city: [{ f: 115, pos: at(20, 24, 5), look: [-40, 8, -80], fov: 46 }, { f: 175, pos: at(16, 18, 4.5), look: [-40, 8, -80], fov: 40 }],
  mehmed: [{ f: 176, pos: [MEH[0] + 1.2, MEH[1] + 1.7, MEH[2] + 5.6], look: [MEH[0], MEH[1] + 1.5, MEH[2]], fov: 40 }, { f: 255, pos: [MEH[0] + 0.6, MEH[1] + 1.7, MEH[2] + 3.6], look: [MEH[0], MEH[1] + 1.6, MEH[2]], fov: 36 }],
  chain: [{ f: 256, pos: [92, 2.2, -4], look: [70, 0.6, -24], fov: 42 }, { f: 330, pos: [84, 3.2, -10], look: [66, 3, -30], fov: 40 }, { f: 393, pos: [74, 9, -30], look: [64, 11.5, -43.4], fov: 34 }],
  skip: [{ f: 394, pos: [MEH[0] + 0.4, MEH[1] + 1.6, MEH[2] + 3.2], look: [MEH[0], MEH[1] + 1.6, MEH[2]], fov: 34, roll: 4 }, { f: 465, pos: [MEH[0] + 0.3, MEH[1] + 1.6, MEH[2] + 2.8], look: [MEH[0], MEH[1] + 1.6, MEH[2]], fov: 32, roll: 0 }],
  drag: [{ f: 466, pos: [62, 38, -6], look: [52, 12, 26], fov: 42 }, { f: 640, pos: [44, 36, -8], look: [36, 10, 20], fov: 40 }],
  night: [{ f: 641, pos: [42, 21, -56], look: [34, 8, 16], fov: 38 }, { f: 690, pos: [38, 20, -54], look: [30, 7, 14], fov: 36 }],
  sunrise: [{ f: 691, pos: [-78, 13.4, -36.5], look: [-78, 11.4, -43.4], fov: 40 }, { f: 760, pos: [-78, 13.2, -37.5], look: [-78, 11.4, -43.4], fov: 36 }, { f: 790, pos: [-78, 17, -52], look: [-40, 1, -14], fov: 50 }, { f: 862, pos: [-76, 16.5, -50], look: [-40, 1, -14], fov: 44 }],
  fall: [{ f: 863, pos: at(5, 9, 2.6), look: [4, 9, WZ], fov: 50 }, { f: 945, pos: at(5, 8, 2.4), look: [3, 13, WZ], fov: 42 }],
};
function ship0(k) { const u = lerp(0.34, 0.47, k), { p, dir } = roadAt(u); const l = Math.hypot(dir[0], dir[1]), nx = -dir[1] / l, nz = dir[0] / l;
  return { pos: [p[0] + nx * 24 - dir[0] / l * 10, p[1] + 6, p[2] + nz * 24 - dir[1] / l * 10], look: [p[0] - dir[0] / l * 3, p[1] + 2.5, p[2] - dir[1] / l * 3] }; }
const KICKS = [{ f: 394, a: 0.05 }, { f: 691, a: 0.03 }, { f: 760, a: 0.04 }];
export const camAt = (f) => { const S = shotAt(f); const c = camFromKeys(CAMS[S.id], f, { kicks: KICKS }); return c; };
export const dofAt = (f) => {
  const S = shotAt(f), Cc = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(Cc.pos, Cc.look), cinf: 6 };
    case 'mehmed': case 'skip': return { focus: dist(Cc.pos, [MEH[0], MEH[1] + 1.6, MEH[2]]), cinf: 12 };
    case 'sunrise': return f < 790 ? { focus: dist(Cc.pos, [-78, 11.4, -43.4]), cinf: 10 } : { focus: 40, cinf: 3 };
    case 'chain': return { focus: dist(Cc.pos, Cc.look), cinf: 4 };
  }
  return { focus: 60, cinf: 0 };
};
export const worldAt = (f) => { const S = shotAt(f); return { ships: shipU(f), fleet: f >= 691, night: S.id === 'night', flagUp: S.id === 'fall' ? smooth(ramp(f, 870, 930)) : 0 }; };
// ---------- actors ----------
export const actorsAt = (f) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe2c8' : S.light === 'night' ? '#8fa0d8' : '#ffffff';
  const pullers = (u, n = 4, side = 1) => { if (u == null) return; for (let i = 0; i < n; i++) { const { p, dir } = roadAt(Math.min(0.99, u + 0.05 + i * 0.022)); const l = Math.hypot(dir[0], dir[1]);
    const x = p[0] - dir[1] / l * 3.4 * side, z = p[2] + dir[0] / l * 3.4 * side; out.push(C('ottoman', { expr: i % 2 ? 'pained' : 'nervous', seed: 3 + i, blink: blinkAt(f, i) }, [x, hillY(x, z), z], { tint, roll: -0.12 * side, s: 1 })); } };
  switch (S.id) {
    case 'hook': pullers(shipU(f)[0], 4, 1); break;
    case 'city': out.push(C('mehmed', { expr: 'smile', blink: blinkAt(f, 2) }, MEH, { tint })); break;
    case 'mehmed': out.push(C('mehmed', { expr: f > 205 ? 'grin' : 'smile', blink: blinkAt(f, 2) }, MEH, { tint })); out.push(C('ottoman', { expr: 'neutral', seed: 5 }, [MEH[0] - 2.2, MEH[1], MEH[2] - 1.5], { tint })); break;
    case 'chain': for (let i = 0; i < 3; i++) out.push(C('byz', { expr: f > 340 ? 'smile' : 'neutral', seed: 11 + i, blink: blinkAt(f, 11 + i) }, [62 + i * 2.4, 10.05, -43.2], { tint, s: 1 })); break;
    case 'skip': out.push(C('mehmed', { expr: 'grin', blink: blinkAt(f, 2), look: 0.4 }, MEH, { tint })); break;
    case 'drag': case 'night': shipU(f).forEach((u, i) => pullers(u, 3, i % 2 ? -1 : 1)); break;
    case 'sunrise': for (let i = 0; i < 3; i++) out.push(C('byz', { expr: f > 780 ? 'shock' : 'neutral', seed: 21 + i, blink: f > 780 ? 0 : blinkAt(f, 21 + i) }, [-80.2 + i * 2.2, 10.05, -43.4], { tint, flip: i === 2 })); break;
    case 'fall': out.push(C('mehmed', { expr: 'smile', blink: blinkAt(f, 2) }, at(9, 5.5), { tint })); break;
  }
  return out;
};
export const fxAt = () => [];
