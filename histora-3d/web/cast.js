// 2D cast cards (pilot characters) for the 3D engine: C(key, opts, [x,y,z], extra) -> actor
import { Pen, bodyFront } from './cast2d.js';
import { CHARS } from './scenes2d.js';
export const C = (key, o = {}, pos = [0, 0, 0], extra = {}) => ({
  key: key + JSON.stringify(o),
  draw: (p) => { const g = p.g; g.lineJoin = 'round'; g.lineCap = 'round'; const d = CHARS[key]; const pen = new Pen(g);
    bodyFront(pen, d.out, { mode: 'stand', expr: o.expr || 'neutral', seed: o.seed ?? 7, wave: o.wave, blink: o.blink || 0, look: o.look || 0 });
    if (d.over) d.over(g); if (d.hat) d.hat(g); },
  x: pos[0], y: pos[1], z: pos[2], ground: pos[1], ...extra,
});
export const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
export const LIGHTS = {
  day: { az: 140, el: 46, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.15, sun: '#fff1dc', sunI: 2.5, fog: '#cadcf0', fogNear: 90, fogFar: 1100,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, waterDeep: '#2c6c8c', waterShal: '#5aaec4', glint: '#effaff', vig: 0.2, shadowExt: 30 },
  golden: { az: 20, el: 10, sky: '#9a90c8', ground: '#6a4c40', hemi: 1.0, sun: '#ffb46c', sunI: 2.9, fog: '#f0b88c', fogNear: 80, fogFar: 900,
    skyTop: '#6f6eb0', skyHor: '#ffc27e', sunDisc: '#fff0c8', sunSize: 0.004, sat: 1.12, gain: '#fff2e2', waterDeep: '#3d5a86', waterShal: '#d99a6e', glint: '#ffe2a8', vig: 0.26, shadowExt: 30 },
  night: { az: 220, el: 35, sky: '#4a5a9a', ground: '#1e2236', hemi: 0.75, sun: '#b8c8ff', sunI: 1.1, fog: '#1c2448', fogNear: 60, fogFar: 700,
    skyTop: '#0e1430', skyHor: '#2c3a72', sunDisc: '#f4f2e0', sunSize: 0.0016, sat: 0.95, gain: '#c8d2ff', waterDeep: '#0f1c3a', waterShal: '#26406e', glint: '#cfe0ff', vig: 0.34, shadowExt: 30 },
  storm: { az: 120, el: 30, sky: '#7a8494', ground: '#4a4a50', hemi: 1.0, sun: '#d8dce4', sunI: 1.4, fog: '#8a93a0', fogNear: 50, fogFar: 600,
    skyTop: '#4a5262', skyHor: '#9aa3b0', sat: 0.85, waterDeep: '#1f3a4a', waterShal: '#4a6a7a', glint: '#dfe8ee', vig: 0.3, shadowExt: 30 },
};
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
