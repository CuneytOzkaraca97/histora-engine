// World-building library for Histora 3D shorts. Every helper takes K (from engine) and returns a THREE.Group/Mesh.
// Units: metres. Characters are 2.25 m cards (design 600x1000), so a person is ~2 m tall.
export const mk = (K) => {
  const { THREE, P, scene, M, toon, add, tbox } = K;
  const G = (x = 0, y = 0, z = 0, parent = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
  const col = (c) => toon({ color: c });
  const canvasTex = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const R = (s) => P.rng(s);
  const L = {};

  // ---------- terrain ----------
  L.ground = (o = {}) => { const m = o.mat || M.grass.clone(); if (!o.mat) { m.map = M.grass.map.clone(); m.map.repeat.set(o.rep || 60, o.rep || 60); m.map.needsUpdate = true; }
    const g = add(new THREE.PlaneGeometry(o.size || 2400, o.size || 2400), m, o.x || 0, o.y || 0, o.z || 0, scene, { cast: false }); g.rotation.x = -Math.PI / 2; return g; };
  L.sandMat = (rep = 40) => { const m = toon({ color: '#e3cf98' }); return m; };
  L.hill = (x, z, r, h, c = '#7aa64c', y = 0, parent = scene) => { const m = add(new THREE.SphereGeometry(1, 28, 14), col(c), x, y, z, parent, { cast: false }); m.scale.set(r, h, r * (0.8 + 0.4 * ((x * 13 + z) % 1 + 1) % 1)); return m; };
  L.hillsRing = (o = {}) => { const r = R(o.seed || 3); for (let i = 0; i < (o.n || 16); i++) { const a = r() * Math.PI * 2, d = (o.r0 || 160) + r() * ((o.r1 || 320) - (o.r0 || 160)); L.hill(Math.cos(a) * d, Math.sin(a) * d, 40 + r() * 40, 18 + r() * 26, i % 2 ? (o.c1 || '#7aa64c') : (o.c2 || '#86ad60'), -8); } };
  L.mountains = (o = {}) => { const r = R(o.seed || 7); for (let i = 0; i < (o.n || 12); i++) { const a = (o.a0 ?? 0) + r() * (o.arc ?? Math.PI * 2), d = (o.r0 || 520) + r() * 220, hh = (o.h || 120) + r() * (o.h || 120), rr = 110 + r() * 70; const g = G(Math.cos(a) * d, -5, Math.sin(a) * d); add(new THREE.ConeGeometry(rr, hh, 7), col(o.c || '#8fa7b8'), 0, hh / 2, 0, g, { cast: false }); if (o.snow !== false) add(new THREE.ConeGeometry(rr * 0.3, hh * 0.3, 7), M.snow, 0, hh * 0.86, 0, g, { cast: false }); } };
  L.rock = (x, y, z, s = 1, c = '#8a8478', parent = scene) => { const m = add(new THREE.DodecahedronGeometry(s, 0), col(c), x, y, z, parent); m.rotation.set(x, z, y); m.scale.y = 0.7; return m; };
  L.cliff = (x, z, w, h, d, c = '#7d7468', parent = scene) => { const g = G(x, 0, z, parent); const r = R(Math.abs(x * 7 + z) | 0); for (let i = 0; i < 6; i++) { const m = add(new THREE.DodecahedronGeometry(1, 0), col(i % 2 ? c : '#6e665c'), (r() - 0.5) * w, h * (0.3 + r() * 0.4), (r() - 0.5) * d, g); m.scale.set(w * (0.3 + r() * 0.3), h * (0.5 + r() * 0.5), d * (0.3 + r() * 0.3)); m.rotation.set(r(), r() * 3, r()); } return g; };

  // ---------- vegetation ----------
  L.cypress = (x, z, h = 7, y = 0, parent = scene) => { const g = G(x, y, z, parent); add(new THREE.CylinderGeometry(0.15, 0.2, 1, 6), M.trunk, 0, 0.5, 0, g); const c = add(new THREE.SphereGeometry(1, 10, 10), M.cypress, 0, 0.9 + h / 2, 0, g); c.scale.set(0.95, h / 2, 0.95); return g; };
  L.pine = (x, z, h = 6, y = 0, parent = scene) => { const g = G(x, y, z, parent); add(new THREE.CylinderGeometry(0.2, 0.3, h, 6), M.trunk, 0, h / 2, 0, g); const c = add(new THREE.SphereGeometry(1, 12, 8), M.pine, 0.3, h + 0.3, 0, g); c.scale.set(3.2, 1.1, 3.2); return g; };
  L.roundTree = (x, z, h = 5, y = 0, parent = scene, c = '#6c9a42') => { const g = G(x, y, z, parent); add(new THREE.CylinderGeometry(0.22, 0.3, h * 0.6, 6), M.trunk, 0, h * 0.3, 0, g); const k = add(new THREE.SphereGeometry(h * 0.42, 12, 10), col(c), 0, h * 0.75, 0, g); return g; };
  L.palm = (x, z, h = 7, y = 0, parent = scene, lean = 0.15) => { const g = G(x, y, z, parent); const segs = 6; let px = 0, py = 0;
    for (let i = 0; i < segs; i++) { const s = add(new THREE.CylinderGeometry(0.2, 0.24, h / segs + 0.05, 7), col(i % 2 ? '#8a6a44' : '#7a5c3a'), px, py + h / segs / 2, 0, g); s.rotation.z = -lean * i / segs; px += Math.sin(lean * i / segs) * h / segs; py += h / segs; }
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; const f = add(new THREE.ConeGeometry(0.5, 3.6, 4), col(i % 2 ? '#4e8f3a' : '#5ea444'), px + Math.cos(a) * 1.4, py - 0.3, Math.sin(a) * 1.4, g); f.rotation.z = Math.cos(a) * 1.25 - lean; f.rotation.x = -Math.sin(a) * 1.25; f.scale.z = 0.25; }
    return g; };
  L.bush = (x, z, s = 1, y = 0, parent = scene) => { const m = add(new THREE.SphereGeometry(s, 10, 8), M.bush, x, y + s * 0.3, z, parent); m.scale.y = 0.7; return m; };
  L.forest = (o) => { const r = R(o.seed || 5); for (let i = 0; i < o.n; i++) { const x = o.x0 + r() * (o.x1 - o.x0), z = o.z0 + r() * (o.z1 - o.z0); if (o.skip && o.skip(x, z)) continue; const y = o.y ? o.y(x, z) : 0; const f = o.kinds[i % o.kinds.length]; L[f](x, z, (o.h || 5) + r() * (o.hv || 3), y); } };

  // ---------- buildings ----------
  L.house = (x, z, w, d, h, rot = 0, o = {}) => { const g = G(x, o.y || 0, z, o.parent); g.rotation.y = rot;
    add(tbox(w, h, d, 2), o.wall || (o.alt ? M.plaster2 : M.plaster), 0, h / 2, 0, g);
    if (o.flat) add(tbox(w + 0.3, 0.3, d + 0.3, 2), o.roofMat || col('#c9b48a'), 0, h + 0.15, 0, g);
    else { const rf = add(new THREE.ConeGeometry(Math.hypot(w, d) / 2 + 0.5, o.roofH || 1.8, 4), o.roofMat || M.roof, 0, h + (o.roofH || 1.8) / 2, 0, g); rf.rotation.y = Math.PI / 4; rf.scale.set(w / Math.hypot(w, d) * 1.414, 1, d / Math.hypot(w, d) * 1.414); }
    add(new THREE.BoxGeometry(0.9, 1.8, 0.1), M.door, 0, 0.9, d / 2 + 0.03, g, { cast: false });
    for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.6, 0.7, 0.1), M.window, s * w * 0.3, h * 0.62, d / 2 + 0.03, g, { cast: false });
    return g; };
  L.wall = (x0, z0, x1, z1, h = 9, th = 2.2, o = {}) => { const len = Math.hypot(x1 - x0, z1 - z0), g = G((x0 + x1) / 2, o.y || 0, (z0 + z1) / 2, o.parent); g.rotation.y = -Math.atan2(z1 - z0, x1 - x0);
    add(tbox(len, h, th, 2.4), o.mat || M.stone, 0, h / 2, 0, g);
    for (let i = -len / 2 + 0.8; i < len / 2; i += 1.6) add(tbox(0.9, 1.0, th, 2.4), o.mat || M.stone, i, h + 0.5, 0, g);
    return g; };
  L.tower = (x, z, r = 3, h = 14, o = {}) => { const g = G(x, o.y || 0, z, o.parent); const sq = o.square;
    add(sq ? tbox(r * 2, h, r * 2, 2.4) : new THREE.CylinderGeometry(r, r * 1.08, h, 14), o.mat || M.stone, 0, h / 2, 0, g);
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; add(tbox(0.9, 1.1, 0.9, 2), o.mat || M.stone, Math.cos(a) * r * 0.92, h + 0.55, Math.sin(a) * r * 0.92, g); }
    if (o.cap) add(new THREE.ConeGeometry(r * 1.15, r * 1.6, sq ? 4 : 14), o.capMat || M.roof, 0, h + r * 0.8, 0, g).rotation.y = sq ? Math.PI / 4 : 0;
    return g; };
  L.domeHall = (x, z, s = 1, o = {}) => { const g = G(x, o.y || 0, z, o.parent); g.scale.setScalar(s);
    add(tbox(18, 10, 18, 3), o.wall || col('#d9b98e'), 0, 5, 0, g);
    add(new THREE.CylinderGeometry(7.5, 7.5, 3, 24), o.wall || col('#d9b98e'), 0, 11.5, 0, g);
    add(new THREE.SphereGeometry(7.5, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), o.dome || col('#9aa7ae'), 0, 13, 0, g);
    for (const [dx, dz] of [[-9, -9], [9, -9], [-9, 9], [9, 9]]) { add(new THREE.SphereGeometry(3, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), o.dome || col('#9aa7ae'), dx * 0.62, 10, dz * 0.62, g); }
    if (o.minarets) for (const [dx, dz] of [[-12, -12], [12, -12], [-12, 12], [12, 12]]) { add(new THREE.CylinderGeometry(0.7, 0.8, 26, 10), col('#efe6d2'), dx, 13, dz, g); add(new THREE.ConeGeometry(0.95, 4, 10), col('#7f8c94'), dx, 28, dz, g); }
    return g; };
  L.tent = (x, z, s = 1, c = '#f2ead6', o = {}) => { const g = G(x, o.y || 0, z, o.parent); const m = add(new THREE.ConeGeometry(2.4 * s, 3.2 * s, o.round ? 12 : 4), col(c), 0, 1.6 * s, 0, g); if (!o.round) m.rotation.y = Math.PI / 4; if (o.stripe) add(new THREE.ConeGeometry(2.45 * s, 1.0 * s, o.round ? 12 : 4), col(o.stripe), 0, 2.7 * s, 0, g); add(new THREE.CylinderGeometry(0.05, 0.05, 1, 6), M.wood, 0, 3.6 * s, 0, g); return g; };

  // ---------- props ----------
  L.barrel = (x, y, z, s = 1, parent = scene) => { const g = G(x, y, z, parent); add(new THREE.CylinderGeometry(0.42 * s, 0.42 * s, 1.0 * s, 14), M.wood, 0, 0.5 * s, 0, g); for (const k of [0.18, 0.82]) add(new THREE.TorusGeometry(0.43 * s, 0.035 * s, 6, 18), M.iron, 0, k * s, 0, g).rotation.x = Math.PI / 2; return g; };
  L.crate = (x, y, z, s = 1, parent = scene) => add(tbox(s, s, s, 1), M.beam, x, y + s / 2, z, parent);
  L.log = (x, y, z, len = 4, r = 0.25, rotY = 0, parent = scene) => { const m = add(new THREE.CylinderGeometry(r, r, len, 10), col('#8a6239'), x, y + r, z, parent); m.rotation.z = Math.PI / 2; m.rotation.y = rotY; return m; };
  L.cannon = (x, y, z, rotY = 0, parent = scene) => { const g = G(x, y, z, parent); g.rotation.y = rotY; const b = add(new THREE.CylinderGeometry(0.22, 0.32, 2.4, 14), M.iron, 0, 0.75, 0, g); b.rotation.z = Math.PI / 2 - 0.15; for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.5, 0.5, 0.12, 14), M.wood, -0.2, 0.5, s * 0.45, g).rotation.x = Math.PI / 2; return g; };
  L.chain = (x0, z0, x1, z1, y = 0.25, o = {}) => { const g = G(0, 0, 0, o.parent); const n = Math.floor(Math.hypot(x1 - x0, z1 - z0) / 0.9); const iron = M.iron; const rot = Math.atan2(z1 - z0, x1 - x0);
    for (let i = 0; i <= n; i++) { const t = i / n; const m = add(new THREE.TorusGeometry(0.4, 0.11, 6, 14), iron, x0 + (x1 - x0) * t, y + Math.sin(t * Math.PI) * -0.15, z0 + (z1 - z0) * t, g); m.rotation.y = -rot; if (i % 2) m.rotation.x = Math.PI / 2; m.scale.x = 1.4; }
    for (let i = 0; i <= n; i += 6) { const t = i / n; L.log(x0 + (x1 - x0) * t, y - 0.5, z0 + (z1 - z0) * t, 2.2, 0.35, -rot + Math.PI / 2, g); }
    return g; };
  L.flagTex = (fn) => canvasTex(256, 160, fn);
  L.flag = (x, y, z, h, tex, o = {}) => { const g = G(x, y, z, o.parent); add(new THREE.CylinderGeometry(0.06, 0.07, h, 8), M.wood, 0, h / 2, 0, g);
    const mat = new THREE.MeshToonMaterial({ gradientMap: M.grass.gradientMap, map: tex, side: THREE.DoubleSide });
    const cloth = add(new THREE.PlaneGeometry(o.w || 2.2, o.h || 1.4, 10, 4), mat, (o.w || 2.2) / 2, h - (o.h || 1.4) / 2 - 0.1, 0, g); cloth.userData.base = cloth.geometry.attributes.position.array.slice();
    g.userData.cloth = cloth; return g; };
  L.waveFlag = (fg, f) => { const c = fg.userData.cloth; if (!c) return; const pa = c.geometry.attributes.position, b = c.userData.base; for (let i = 0; i < pa.count; i++) { const x = b[i * 3]; pa.setZ(i, Math.sin(f * 0.22 + x * 2.4) * 0.12 * (x + 1.1)); } pa.needsUpdate = true; };

  // ---------- ships ----------
  // sail texture: cream canvas, optional red cross / stripes / tears
  L.sailTex = (o = {}) => canvasTex(256, 256, (g, w, h) => { g.fillStyle = o.c || '#f1e6cc'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(120,100,70,0.25)'; g.lineWidth = 3; for (let x = 32; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    if (o.cross) { g.fillStyle = '#b8282b'; g.fillRect(w * 0.42, h * 0.12, w * 0.16, h * 0.76); g.fillRect(w * 0.16, h * 0.4, w * 0.68, h * 0.16); }
    if (o.stripes) { g.fillStyle = o.stripes; for (let x = 0; x < w; x += 64) g.fillRect(x, 0, 32, h); }
    if (o.crescent) { g.fillStyle = '#f6efe0'; g.beginPath(); g.arc(w / 2, h / 2, 46, 0, 7); g.fill(); g.fillStyle = o.c; g.beginPath(); g.arc(w / 2 + 18, h / 2 - 6, 40, 0, 7); g.fill(); }
    if (o.torn) { g.globalCompositeOperation = 'destination-out'; const r = R(9); for (let i = 0; i < 5; i++) { g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.lineTo(x + 30 + r() * 30, y + 10); g.lineTo(x + 10, y + 50 + r() * 30); g.fill(); } }
  });
  const sailMesh = (w, h, tex, belly = 0.5, parent) => { const geo = new THREE.PlaneGeometry(w, h, 8, 8); const pa = geo.attributes.position;
    for (let i = 0; i < pa.count; i++) { const x = pa.getX(i) / (w / 2), y = pa.getY(i) / (h / 2); pa.setZ(i, belly * (1 - x * x) * (1 - 0.4 * y * y)); } geo.computeVertexNormals();
    const mat = new THREE.MeshToonMaterial({ gradientMap: M.grass.gradientMap, map: tex, side: THREE.DoubleSide, alphaTest: 0.5, transparent: false });
    const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
  // carrack: length ~20 m along x, bow at +x
  L.carrack = (o = {}) => { const g = G(o.x || 0, o.y || 0, o.z || 0, o.parent); g.rotation.y = o.rotY || 0; const s = o.s || 1; g.scale.setScalar(s);
    const hull = new THREE.Shape(); hull.moveTo(-10, 4.2); hull.lineTo(-9.4, 0.4); hull.quadraticCurveTo(0, -1.6, 9.2, 0.6); hull.lineTo(11.5, 3.4); hull.lineTo(8.6, 3.0); hull.lineTo(-6.5, 3.0); hull.lineTo(-7, 5.2); hull.lineTo(-10, 5.4); hull.closePath();
    const hg = new THREE.ExtrudeGeometry(hull, { depth: 5, bevelEnabled: true, bevelThickness: 0.6, bevelSize: 0.5, bevelSegments: 2 }); hg.translate(0, 0, -2.5);
    const hm = add(hg, o.hullMat || col('#7a4b2a'), 0, 0, 0, g); hm.scale.z = 0.95;
    add(tbox(15, 0.2, 5.4, 1), M.plank, 0.5, 2.95, 0, g);
    add(tbox(4, 0.6, 6.2, 1), col('#5a3520'), -8, 5.3, 0, g); // stern castle rail
    add(tbox(21, 0.35, 6.6, 1), col('#5a3520'), 0, 0.9, 0, g); // wale
    const st = o.sail || L.sailTex({ cross: o.cross !== false, torn: o.torn });
    const masts = o.masts || [[-1.5, 15, 7.5], [5, 12.5, 6]];
    g.userData.sails = [];
    for (const [mx, mh, sw] of masts) { add(new THREE.CylinderGeometry(0.22, 0.3, mh, 8), M.wood, mx, 3 + mh / 2, 0, g);
      for (const [k, hh] of [[0.32, 0.42], [0.72, 0.3]]) { const yy = 3 + mh * k + mh * hh / 2; add(new THREE.CylinderGeometry(0.09, 0.09, sw * (1 - k * 0.3) + 0.6, 6), M.wood, mx + 0.15, yy + mh * hh / 2, 0, g).rotation.x = Math.PI / 2;
        const sm = sailMesh(sw * (1 - k * 0.3), mh * hh, st, o.belly ?? 0.9, g); sm.position.set(mx + 0.25, yy, 0); sm.rotation.y = Math.PI / 2; g.userData.sails.push(sm); } }
    // bowsprit + flag
    add(new THREE.CylinderGeometry(0.12, 0.15, 6, 6), M.wood, 12, 4.2, 0, g).rotation.z = -1.1;
    if (o.flagTex) L.flag(-1.5, 3 + masts[0][1] - 0.2, 0, 2.6, o.flagTex, { parent: g, w: 2.4, h: 1.2 });
    return g; };
  // galley: long, low, oars and one lateen sail
  L.galley = (o = {}) => { const g = G(o.x || 0, o.y || 0, o.z || 0, o.parent); g.rotation.y = o.rotY || 0; g.scale.setScalar(o.s || 1);
    const hull = new THREE.Shape(); hull.moveTo(-11, 2.4); hull.lineTo(-10, 0.4); hull.quadraticCurveTo(0, -0.9, 10, 0.4); hull.lineTo(12.5, 1.2); hull.lineTo(10.5, 2.2); hull.lineTo(-9, 2.2); hull.lineTo(-11.5, 3.4); hull.closePath();
    const hg = new THREE.ExtrudeGeometry(hull, { depth: 3.6, bevelEnabled: true, bevelThickness: 0.4, bevelSize: 0.35, bevelSegments: 2 }); hg.translate(0, 0, -1.8);
    add(hg, o.hullMat || col('#6b3f24'), 0, 0, 0, g);
    add(tbox(19, 0.18, 3.8, 1), M.plank, 0, 2.2, 0, g);
    add(tbox(22, 0.3, 4.6, 1), col(o.trim || '#b8282b'), 0, 1.5, 0, g);
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { const oar = add(new THREE.BoxGeometry(0.12, 0.12, 4.2), M.wood, -7 + i * 1.7, 1.5, s * 3.6, g); oar.rotation.x = s * 0.5; oar.userData.oar = { s, i }; }
    add(new THREE.CylinderGeometry(0.18, 0.24, 9, 8), M.wood, 1, 6.5, 0, g);
    const yard = add(new THREE.CylinderGeometry(0.1, 0.1, 13, 6), M.wood, 1.2, 9.5, 0, g); yard.rotation.z = 1.15;
    const tri = new THREE.Shape(); tri.moveTo(-5.5, -2.6); tri.lineTo(5.5, 2.6); tri.lineTo(-1.2, -4.2); tri.closePath();
    const sm = add(new THREE.ShapeGeometry(tri), new THREE.MeshToonMaterial({ gradientMap: M.grass.gradientMap, map: o.sail || L.sailTex({ c: '#f1e6cc' }), side: THREE.DoubleSide }), 1.3, 8.8, 0.15, g);
    if (o.flagTex) L.flag(-10.5, 3.4, 0, 3, o.flagTex, { parent: g, w: 1.8, h: 1.1 });
    return g; };
  L.longship = (o = {}) => { const g = G(o.x || 0, o.y || 0, o.z || 0, o.parent); g.rotation.y = o.rotY || 0; g.scale.setScalar(o.s || 1);
    const hull = new THREE.Shape(); hull.moveTo(-9, 3.2); hull.quadraticCurveTo(-8, 0, 0, -0.4); hull.quadraticCurveTo(8, 0, 9, 3.2); hull.lineTo(8, 3.0); hull.quadraticCurveTo(6, 1.4, 0, 1.4); hull.quadraticCurveTo(-6, 1.4, -8, 3.0); hull.closePath();
    const hg = new THREE.ExtrudeGeometry(hull, { depth: 3, bevelEnabled: true, bevelThickness: 0.3, bevelSize: 0.3, bevelSegments: 2 }); hg.translate(0, 0, -1.5); add(hg, col('#8a5a34'), 0, 0, 0, g);
    for (let i = -3; i <= 3; i++) for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.45, 0.45, 0.1, 14), col(i % 2 ? '#c0353a' : '#e8c45a'), i * 1.9, 1.6, s * 1.85, g).rotation.x = Math.PI / 2;
    add(new THREE.CylinderGeometry(0.15, 0.2, 9, 8), M.wood, 0, 5.5, 0, g);
    const sm = sailMesh(6, 5, L.sailTex({ c: '#f1e6cc', stripes: '#c0353a' }), 0.6, g); sm.position.set(0.3, 6.5, 0); sm.rotation.y = Math.PI / 2;
    return g; };
  L.bobShip = (g, f, amp = 0.15, roll = 0.025, ph = 0) => { g.userData.y0 ??= g.position.y; g.position.y = g.userData.y0 + Math.sin(f * 0.07 + ph) * amp; g.rotation.x = Math.sin(f * 0.05 + ph) * roll; };
  return L;
};
// Card drawer for 2D cast characters (from the pilot): (p) => draws CHARS[key] with given expression.
