// 1453: Golden Horn, the chain, Constantinople's walls, and Galata hill with the greased-log road.
import { mk } from '../../kit.js';
export const HILL = { cx: 45, cy: -6, cz: 34, r: 52, h: 21, rz: 40 };
export const hillY = (x, z) => { const a = ((x - HILL.cx) / HILL.r) ** 2 + ((z - HILL.cz) / HILL.rz) ** 2; return a >= 1 ? 0 : Math.max(0, HILL.cy + HILL.h * Math.sqrt(1 - a)); };
// log road over the hill: from the Bosphorus side (east) down into the Golden Horn (south-west)
export const ROAD = [[96, 0, 26], [78, 0, 30], [56, 0, 32], [36, 0, 26], [20, 0, 12], [8, 0, -2], [2, 0, -12]].map(([x, , z]) => [x, hillY(x, z), z]);
export const roadAt = (u) => { const n = ROAD.length - 1, x = Math.max(0, Math.min(0.9999, u)) * n, i = Math.floor(x), t = x - i, a = ROAD[i], b = ROAD[i + 1];
  const p = [a[0] + (b[0] - a[0]) * t, 0, a[2] + (b[2] - a[2]) * t]; p[1] = hillY(p[0], p[2]); return { p, dir: [b[0] - a[0], b[2] - a[2]] }; };
export async function build(K) {
  const { THREE, M, toon, add, tbox, water, scene } = K; const L = mk(K);
  L.ground({ rep: 80 });
  // water: Golden Horn (strip along x) + Bosphorus (east) + Marmara (south-east)
  water(520, 38, -80, 0.04, -20, { scale: [0.3, 0.1], flow: [0.05, 0] });
  water(400, 900, 320, 0.03, 0, { scale: [0.12, 0.3], flow: [0, 0.1] });
  // Galata hill
  const hm = add(new THREE.SphereGeometry(1, 40, 20), toon({ color: '#86ad5a' }), HILL.cx, HILL.cy, HILL.cz, scene, { cast: false }); hm.scale.set(HILL.r, HILL.h, HILL.rz);
  L.hill(-40, 60, 60, 22, '#7aa64c', -8); L.hill(-120, 50, 70, 26, '#86ad60', -8);
  L.hillsRing({ r0: 260, r1: 420, seed: 4 }); L.mountains({ seed: 8, h: 90, c: '#9aaac0' });
  // greased log road over the hill
  const r = K.P.rng(17);
  for (let s = 0; s <= 1.0001; s += 0.012) { const { p, dir } = roadAt(s); L.log(p[0], p[1] - 0.05, p[2], 4.2, 0.22, -Math.atan2(dir[1], dir[0]) + Math.PI / 2); }
  // Ottoman camp on the hill's flank
  for (let i = 0; i < 14; i++) { const x = 30 + r() * 60, z = 46 + r() * 30; L.tent(x, z, 1.1 + r() * 0.5, i % 3 ? '#f2ead6' : '#c0353a', { y: hillY(x, z), round: i % 2 === 0, stripe: i % 2 ? '#c0353a' : null }); }
  L.forest({ n: 26, x0: -60, x1: 110, z0: 50, z1: 120, kinds: ['cypress', 'pine'], seed: 21, y: hillY, skip: (x, z) => z < 70 && x > 20 });
  // Constantinople: sea walls along the south shore, towers, houses, great domes
  const WZ = -44;
  L.wall(-220, WZ, 80, WZ, 10, 2.6);
  for (let x = -210; x <= 75; x += 24) L.tower(x, WZ, 3.2, 15, { square: (x / 24) % 2 === 0 });
  const rh = K.P.rng(12);
  for (let i = 0; i < 70; i++) { const x = -230 + rh() * 320, z = WZ - 8 - rh() * 110; L.house(x, z, 5 + rh() * 4, 5 + rh() * 4, 5 + rh() * 5, rh() * 0.4, { alt: i % 2, flat: i % 3 === 0, y: Math.max(0, (-(z - WZ)) * 0.08) }); }
  L.domeHall(-40, -110, 1.4, { y: 6 });
  L.domeHall(-140, -95, 0.9, { y: 4 }); L.domeHall(30, -120, 0.8, { y: 6 });
  for (let i = 0; i < 18; i++) L.cypress(-200 + rh() * 280, WZ - 20 - rh() * 90, 7 + rh() * 4, 2 + rh() * 4);
  // the chain across the mouth of the Golden Horn (east end)
  L.chain(70, WZ + 3, 70, -2, 0.1);
  // Byzantine ships behind the chain
  const byzA = L.carrack({ x: 40, y: 0.1, z: -30, rotY: Math.PI * 0.95, s: 0.55, cross: false, sail: L.sailTex({ c: '#e9dcc0' }) });
  const byzB = L.carrack({ x: -10, y: 0.1, z: -34, rotY: Math.PI * 1.05, s: 0.5, cross: false, sail: L.sailTex({ c: '#e9dcc0' }) });
  // Ottoman galleys: three movers on the road + a fleet that appears in the harbor at sunrise
  const otTex = L.flagTex((g, w, h) => { g.fillStyle = '#c0353a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f6efe0'; g.beginPath(); g.arc(w * 0.45, h / 2, 42, 0, 7); g.fill(); g.fillStyle = '#c0353a'; g.beginPath(); g.arc(w * 0.52, h / 2 - 4, 36, 0, 7); g.fill(); });
  const otSail = L.sailTex({ c: '#c0353a', crescent: true });
  const movers = [0, 1, 2].map(() => L.galley({ s: 0.55, sail: otSail, flagTex: otTex }));
  const fleet = []; for (let i = 0; i < 9; i++) { const g = L.galley({ x: -60 + i * 13 + (i % 2) * 4, y: 0.05, z: -12 - (i % 3) * 7, rotY: Math.PI * (0.92 + (i % 3) * 0.05), s: 0.5, sail: otSail, flagTex: otTex }); g.visible = false; fleet.push(g); }
  // flag that rises on the tower at the end
  const endFlag = L.flag(3, 15, WZ, 8, otTex, { w: 3.4, h: 2.2 });
  // torches for the night shot
  const fire = toon({ color: '#ffb43a', emissive: '#ff7a1a', emissiveIntensity: 1.2 });
  const torches = []; for (let s = 0.1; s < 0.95; s += 0.07) { const { p } = roadAt(s); const t = add(new THREE.ConeGeometry(0.35, 1.0, 6), fire, p[0] + 3, p[1] + 2.4, p[2] + 2, scene, { cast: false }); add(new THREE.CylinderGeometry(0.06, 0.06, 2.2, 5), M.wood, p[0] + 3, p[1] + 1.1, p[2] + 2); torches.push(t); }
  return {
    update(W, f) {
      W.ships.forEach((u, i) => { const g = movers[i]; if (u == null) { g.visible = false; return; } g.visible = true; const a = roadAt(u), b = roadAt(u + 0.01);
        g.position.set(a.p[0], a.p[1] + 0.35, a.p[2]); g.rotation.set(0, -Math.atan2(b.p[2] - a.p[2], b.p[0] - a.p[0]), 0);
        g.rotateZ(Math.atan2(b.p[1] - a.p[1], Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2])) * 0.9); g.rotateX(Math.sin(f * 0.3 + i) * 0.03); });
      fleet.forEach((g, i) => { g.visible = W.fleet; L.bobShip(g, f, 0.12, 0.02, i); });
      for (const g of [byzA, byzB]) L.bobShip(g, f, 0.12, 0.02, 1);
      endFlag.visible = W.flagUp > 0; endFlag.position.y = 6 + 10 * W.flagUp; L.waveFlag(endFlag, f);
      for (const g of [...movers, ...fleet]) g.traverse((o) => { if (o.userData.cloth) L.waveFlag(o, f); });
      torches.forEach((t) => (t.visible = !!W.night));
    },
  };
}
