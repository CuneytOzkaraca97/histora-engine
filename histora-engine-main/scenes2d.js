// Histora thumbnail scenes: flat-ink 2D layers + toon characters. Text is added later in Python.
import { Pen, bodyFront } from "./cast2d.js";
import { ERAS } from "./eras.js";
export const INKC = "#241726";
const H = { cx: 300, top: 174, bot: 370, hw: 107 };
const shape = (g, pts, fill, lw = 10) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(); } };
const ell = (g, x, y, rx, ry, fill, lw = 10) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INKC; g.stroke(); } };
const dome = (g, y0, y1, hw, fill, lw = 10) => { g.beginPath(); g.moveTo(H.cx - hw, y1); g.bezierCurveTo(H.cx - hw, y0 - 10, H.cx + hw, y0 - 10, H.cx + hw, y1); g.closePath(); g.fillStyle = fill; g.fill(); g.lineWidth = lw; g.strokeStyle = INKC; g.stroke(); };
const rng = (s) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

// ---------- characters (design space 600x1000, sole at y 975) ----------
const beard = (g, col) => { g.beginPath(); g.moveTo(H.cx - 92, 318); g.bezierCurveTo(H.cx - 95, 430, H.cx - 30, 470, H.cx, 478); g.bezierCurveTo(H.cx + 30, 470, H.cx + 95, 430, H.cx + 92, 318);
  g.bezierCurveTo(H.cx + 60, 352, H.cx + 30, 346, H.cx + 22, 338); g.bezierCurveTo(H.cx + 8, 352, H.cx - 8, 352, H.cx - 22, 338); g.bezierCurveTo(H.cx - 30, 346, H.cx - 60, 352, H.cx - 92, 318);
  g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = 9; g.strokeStyle = INKC; g.stroke(); };
const shirtBow = (g) => { // white collar wings + dark bow tie just under the chin
  shape(g, [[H.cx - 50, 366], [H.cx - 4, 388], [H.cx - 34, 424]], "#f4f1ea", 6);
  shape(g, [[H.cx + 50, 366], [H.cx + 4, 388], [H.cx + 34, 424]], "#f4f1ea", 6);
  shape(g, [[H.cx - 30, 392], [H.cx, 402], [H.cx - 30, 420]], "#1f2433", 5);
  shape(g, [[H.cx + 30, 392], [H.cx, 402], [H.cx + 30, 420]], "#1f2433", 5);
  ell(g, H.cx, 404, 8, 9, "#1f2433", 5); };
const stand = (g, col) => { // closed uniform collar
  shape(g, [[H.cx - 56, 364], [H.cx + 56, 364], [H.cx + 50, 396], [H.cx - 50, 396]], col, 7);
  g.strokeStyle = INKC; g.lineWidth = 5; g.beginPath(); g.moveTo(H.cx, 366); g.lineTo(H.cx, 396); g.stroke(); };
const hairdo = (g, col) => { // light-brown hair, side parting, hairline well above the brows
  const P = new Path2D(); P.moveTo(H.cx - 108, 244); P.bezierCurveTo(H.cx - 122, 150, H.cx - 60, 138, H.cx + 4, 140); P.bezierCurveTo(H.cx + 66, 140, H.cx + 124, 152, H.cx + 108, 244);
  P.bezierCurveTo(H.cx + 100, 222, H.cx + 74, 204, H.cx + 30, 196); P.bezierCurveTo(H.cx - 6, 190, H.cx - 52, 198, H.cx - 74, 214); P.bezierCurveTo(H.cx - 90, 224, H.cx - 100, 234, H.cx - 108, 244); P.closePath();
  g.fillStyle = col; g.fill(P); g.lineWidth = 9; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(P);
  g.strokeStyle = "#8f7549"; g.lineWidth = 5; g.lineCap = "round";
  for (const [x0, y0, x1, y1] of [[-70, 168, -20, 160], [-60, 188, 10, 172], [10, 156, 70, 170], [20, 176, 84, 192]]) { g.beginPath(); g.moveTo(H.cx + x0, y0); g.quadraticCurveTo(H.cx + (x0 + x1) / 2, y0 - 12, H.cx + x1, y1); g.stroke(); } };
const servicecap = (g, col) => { // soft officer's service cap, crown above the brows, short visor
  const C = new Path2D(); C.moveTo(H.cx - 112, 212); C.bezierCurveTo(H.cx - 122, 140, H.cx - 80, 100, H.cx, 98); C.bezierCurveTo(H.cx + 80, 100, H.cx + 122, 140, H.cx + 112, 212); C.closePath();
  g.fillStyle = col; g.fill(C); g.lineWidth = 9; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(C);
  shape(g, [[H.cx - 112, 196], [H.cx + 112, 196], [H.cx + 110, 214], [H.cx - 110, 214]], "#5f5a40", 7);
  ell(g, H.cx, 205, 9, 9, "#c9b46a", 4);
  const V = new Path2D(); V.moveTo(H.cx - 70, 214); V.bezierCurveTo(H.cx - 40, 232, H.cx + 40, 232, H.cx + 70, 214); V.closePath(); g.fillStyle = "#2f2a20"; g.fill(V); g.lineWidth = 6; g.stroke(V); };
const kalpak = (g) => { // astrakhan fur cap: slightly taller than wide, rounded top, sits above the brows
  const P = new Path2D(); P.moveTo(H.cx - 106, 204); P.bezierCurveTo(H.cx - 124, 130, H.cx - 112, 70, H.cx - 62, 54); P.bezierCurveTo(H.cx - 22, 44, H.cx + 22, 44, H.cx + 62, 54);
  P.bezierCurveTo(H.cx + 112, 70, H.cx + 124, 130, H.cx + 106, 204); P.bezierCurveTo(H.cx + 56, 220, H.cx - 56, 220, H.cx - 106, 204); P.closePath();
  g.fillStyle = "#575a62"; g.fill(P);
  g.save(); g.clip(P); g.strokeStyle = "#848890"; g.lineWidth = 6; g.lineCap = "round";
  for (let r = 0; r < 7; r++) for (let c = 0; c < 8; c++) { const x = H.cx - 120 + c * 34 + (r % 2) * 17, y = 56 + r * 24; g.beginPath(); g.arc(x, y, 11, Math.PI * 0.1, Math.PI * 1.3); g.stroke(); }
  g.restore(); g.lineWidth = 10; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(P); };
const panama = (g) => { // light straw hat with dark band, brim above the brows
  const C = new Path2D(); C.moveTo(H.cx - 84, 200); C.bezierCurveTo(H.cx - 90, 120, H.cx - 50, 100, H.cx, 100); C.bezierCurveTo(H.cx + 50, 100, H.cx + 90, 120, H.cx + 84, 200); C.closePath();
  g.fillStyle = "#eadfb4"; g.fill(C); g.lineWidth = 9; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(C);
  shape(g, [[H.cx - 87, 170], [H.cx + 87, 170], [H.cx + 85, 194], [H.cx - 85, 194]], "#2a2f3d", 7);
  ell(g, H.cx, 204, 142, 26, "#e2d5a2", 9); g.save(); g.beginPath(); g.ellipse(H.cx, 204, 142, 26, 0, 0, 7); g.clip(); g.strokeStyle = "#c9b97c"; g.lineWidth = 3; for (let x = -130; x <= 130; x += 16) { g.beginPath(); g.moveTo(H.cx + x, 184); g.lineTo(H.cx + x * 0.9, 228); g.stroke(); } g.restore(); };
const medals = (g) => { for (let i = 0; i < 3; i++) shape(g, [[H.cx + 30 + i * 16, 412], [H.cx + 42 + i * 16, 412], [H.cx + 42 + i * 16, 428], [H.cx + 30 + i * 16, 428]], ["#c9a24a", "#b8322e", "#2f6a9a"][i], 3); };
const scarf = (g) => { shape(g, [[H.cx - 62, 366], [H.cx + 62, 366], [H.cx + 56, 402], [H.cx - 56, 402]], "#e9e4d6", 7); shape(g, [[H.cx + 20, 396], [H.cx + 52, 396], [H.cx + 46, 450], [H.cx + 18, 446]], "#e9e4d6", 6); };
const hairdo2 = (g, col) => { // fuller, swept-back wavy hair
  const P = new Path2D(); P.moveTo(H.cx - 108, 240); P.bezierCurveTo(H.cx - 130, 120, H.cx - 50, 100, H.cx + 10, 104); P.bezierCurveTo(H.cx + 80, 108, H.cx + 130, 140, H.cx + 108, 240);
  P.bezierCurveTo(H.cx + 98, 214, H.cx + 60, 190, H.cx + 10, 184); P.bezierCurveTo(H.cx - 40, 180, H.cx - 84, 206, H.cx - 108, 240); P.closePath();
  g.fillStyle = col; g.fill(P); g.lineWidth = 9; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(P);
  g.strokeStyle = "#a28a58"; g.lineWidth = 5; g.lineCap = "round";
  g.save(); g.clip(P); for (let i = 0; i < 5; i++) { const x0 = H.cx - 80 + i * 38; g.beginPath(); g.moveTo(x0, 190 - (i % 2) * 6); g.bezierCurveTo(x0 + 10, 150, x0 + 40, 130, x0 + 70, 134); g.stroke(); } g.restore(); };
export const CHARS = {
  napoleon: { out: ERAS.napoleon.out, hat: ERAS.napoleon.hat },
  viking: { out: { ...ERAS.viking.out }, hat: ERAS.viking.hat },
  mehmed: { out: { jacket: "#b8322e", pants: "#e9dcc0", boots: "#c9a24a", belt: "#e8c45a", buttons: "#e8c45a", skin: "#f1c9a2" },
    hat(g) { // kavuk turban with folds and red top
      ell(g, H.cx, 150, 150, 112, "#fbf7ee", 11);
      g.save(); g.beginPath(); g.ellipse(H.cx, 150, 150, 112, 0, 0, 7); g.clip(); g.strokeStyle = "#d9d2c2"; g.lineWidth = 7;
      for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(H.cx - 160, 120 + i * 30); g.quadraticCurveTo(H.cx, 175 + i * 30, H.cx + 160, 120 + i * 30); g.stroke(); } g.restore();
      ell(g, H.cx, 150, 150, 112, null, 11);
      shape(g, [[H.cx - 40, 48], [H.cx + 40, 48], [H.cx + 34, 0], [H.cx - 34, 0]], "#b8322e", 9);
      ell(g, H.cx, 250, 70, 14, "#e8c45a", 7); },
    over(g) { beard(g, "#4a3020"); } },
  sailor: { out: { jacket: "#5a4a7a", pants: "#3a3a46", boots: "#3a2a22", belt: "#6b4a2a", buttons: "#e8c45a", skin: "#f0c8a4" },
    hat(g) { ell(g, H.cx, 215, 150, 30, "#26222c", 10); g.beginPath(); g.moveTo(H.cx - 120, 215); g.bezierCurveTo(H.cx - 130, 110, H.cx + 130, 110, H.cx + 120, 215); g.closePath(); g.fillStyle = "#26222c"; g.fill(); g.lineWidth = 10; g.strokeStyle = INKC; g.stroke();
      ell(g, H.cx + 80, 150, 22, 22, "#e8c45a", 6); },
    over(g) { beard(g, "#3a2a1e"); } },
  brit: { out: { jacket: "#3f5a46", pants: "#5a5048", boots: "#2a2220", hat: "tophat", belt: null, buttons: "#c9b46a", skin: "#ffe2c2", moustache: "#6a4a2a" } },
  frsoldier: { out: { jacket: "#2f4d8a", pants: "#efe7d6", boots: "#22222a", hat: "shako", belt: "#f1efe6", buttons: "#e8c45a", skin: "#f5c9a0", rifle: true } },
  ottoman: { out: { jacket: "#2f6a4a", pants: "#e9dcc0", boots: "#7a4b2a", belt: "#e8c45a", skin: "#e9b98e" },
    hat(g) { ell(g, H.cx, 175, 125, 80, "#f3ead6", 10); shape(g, [[H.cx - 30, 110], [H.cx + 30, 110], [H.cx + 22, 70], [H.cx - 22, 70]], "#b8322e", 8); }, over(g) { } },
  byz: { out: { jacket: "#6a3a7a", pants: "#7a6a5a", boots: "#3a2a22", belt: "#c9a24a", skin: "#f1c9a2" },
    hat(g) { dome(g, 140, 245, 118, "#b8bec4"); shape(g, [[H.cx - 122, 236], [H.cx + 122, 236], [H.cx + 122, 252], [H.cx - 122, 252]], "#8a9299", 8); }, over(g) { beard(g, "#5a4030"); } },
  bookseller: { out: { jacket: "#4a4a52", pants: "#3a3a40", boots: "#22222a", hat: "hair", hair: "#3a3a3a", belt: null, buttons: "#c9ccd2", skin: "#f1c9a2" },
    over(g) { for (const s of [-1, 1]) ell(g, H.cx + s * 28, 272, 22, 18, null, 6); g.lineWidth = 6; g.strokeStyle = INKC; g.beginPath(); g.moveTo(H.cx - 6, 272); g.lineTo(H.cx + 6, 272); g.stroke(); } },
  elcano: { out: { jacket: "#7a3a3a", pants: "#3a3a46", boots: "#3a2a22", belt: "#6b4a2a", buttons: "#e8c45a", skin: "#ecc39c", moustache: "#3a2a1e", hat: "cap", cap: "#26222c" } },
  traveler: { out: { jacket: "#d9802e", pants: "#3b5b9a", boots: "#5a3b2a", hat: "cap", cap: "#e2453c", belt: null, skin: "#f1c9a2" } },
  scientist: { out: { jacket: "#f4f1ea", pants: "#3b3f52", boots: "#3a2a22", hat: "hair", hair: "#7a5a3a", belt: null, buttons: "#c9ccd2", skin: "#ffe2c2" },
    over(g) { for (const s of [-1, 1]) ell(g, H.cx + s * 28, 272, 22, 18, null, 6); } },
  norse: { out: { jacket: "#8a5a34", pants: "#5a4a3a", boots: "#3a2a22", belt: "#3a2a1e", skin: "#f5c9a0" }, hat: ERAS.viking.hat },
  onoda: { out: { jacket: "#77744a", pants: "#6b6842", boots: "#3a3226", hat: "cap", cap: "#6f6c44", belt: "#4a3a26", buttons: "#c9b46a", skin: "#f1c9a2", rifle: true },
    hat(g) { // star badge + neck flaps
      g.save(); g.translate(H.cx, 205); g.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 9 : 22, a = -Math.PI / 2 + i * Math.PI / 5; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fillStyle = "#e8c45a"; g.fill(); g.lineWidth = 5; g.strokeStyle = INKC; g.stroke(); g.restore();
      for (const s of [-1, 1]) shape(g, [[H.cx + s * 112, 240], [H.cx + s * 128, 250], [H.cx + s * 122, 370], [H.cx + s * 102, 360]], "#6f6c44", 8); } },
  // ---- Mustafa Kemal Atatürk: respectful, dignified cartoon depiction (never a caricature).
  // Allowed expressions only: neutral, stern, smile, smile_closed. Pick the variant that matches the era of the episode.
  // ataturk        = 1925-38, dark suit, bow tie, light-brown side-parted hair, clean-shaven
  // ataturk_kalpak = 1919-23 War of Independence, field uniform and kalpak, clean-shaven
  // ataturk_1915   = Gallipoli-era Ottoman officer, service cap, thin light moustache
  ataturk: { out: { jacket: "#262c3b", pants: "#2b2f3a", boots: "#1c1a20", belt: null, buttons: "#8f98ab", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" },
    over(g) { shirtBow(g); }, hat(g) { hairdo(g, "#dcc07a"); } },
  ataturk_kalpak: { out: { jacket: "#6f6e58", pants: "#5a5848", boots: "#2a2220", belt: "#3a2a1e", buttons: "#c9b46a", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" },
    over(g) { stand(g, "#6f6e58"); }, hat(g) { kalpak(g); } },
  ataturk_1915: { out: { jacket: "#7d7757", pants: "#625d47", boots: "#2a2220", belt: "#4a3826", buttons: "#c9b46a", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222", moustache: "#b8964f" },
    over(g) { stand(g, "#7d7757"); }, hat(g) { servicecap(g, "#8b8461"); } },
  // ---- alternative looks (design round 2) ----
  ataturk_panama: { out: { jacket: "#cfc8b4", pants: "#b9b29c", boots: "#2a2220", belt: null, buttons: "#8f8a78", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" }, over(g) { shirtBow(g); }, hat(g) { panama(g); } },
  ataturk_gazi: { out: { jacket: "#5f6150", pants: "#4a4a3c", boots: "#1c1a20", belt: "#3a2a1e", sash: "#c9a24a", buttons: "#d4b85a", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" }, over(g) { stand(g, "#5f6150"); medals(g); }, hat(g) { kalpak(g); } },
  ataturk_palto: { out: { jacket: "#3a3d46", pants: "#2b2d35", boots: "#1c1a20", belt: null, buttons: "#7d8090", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" }, over(g) { scarf(g); }, hat(g) { hairdo(g, "#dcc07a"); } },
  ataturk_dalga: { out: { jacket: "#262c3b", pants: "#2b2f3a", boots: "#1c1a20", belt: null, buttons: "#8f98ab", skin: "#f6d6b8", browW: 1.7, browCol: "#5a4222" }, over(g) { shirtBow(g); }, hat(g) { hairdo2(g, "#c9b07a"); } },
};
export const drawChar = (g, key, x, y, s, o = {}) => {
  if (globalThis.SKIP_CHARS && !o.force) return;
  const c = CHARS[key]; g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s); g.translate(-300, -975);
  const p = new Pen(g); g.lineJoin = "round"; g.lineCap = "round";
  bodyFront(p, c.out, { mode: "stand", expr: o.expr || "neutral", seed: o.seed ?? 7, wave: o.wave, blink: 0, look: o.look ?? 0 });
  if (c.over) c.over(g); if (c.hat) c.hat(g); g.restore();
};

// ---------- scenery helpers ----------
const sky = (g, W, Hh, top, bot) => { const gr = g.createLinearGradient(0, 0, 0, Hh); gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, W, Hh); };
const cloud = (g, x, y, s) => { g.fillStyle = "#ffffff"; for (const [dx, dy, r] of [[0, 0, 40], [45, -18, 50], [95, 0, 42], [50, 15, 45]]) { g.beginPath(); g.arc(x + dx * s, y + dy * s, r * s, 0, 7); g.fill(); } };
const hills = (g, W, y, amp, col, seed, ink = 0) => { const R = rng(seed); g.beginPath(); g.moveTo(0, y + 2000); g.lineTo(0, y); const n = 6, ph = R() * 6;
  for (let i = 0; i <= 60; i++) { const x = (i / 60) * W; g.lineTo(x, y - amp * (0.5 + 0.5 * Math.sin(x / W * n + ph)) - amp * 0.3 * Math.sin(x / W * 13 + ph * 2)); }
  g.lineTo(W, y + 2000); g.closePath(); g.fillStyle = col; g.fill(); if (ink) { g.lineWidth = ink; g.strokeStyle = INKC; g.stroke(); } };
const blurLayer = (g, W, Hh, px, fn) => { const c = document.createElement("canvas"); c.width = W; c.height = Hh; const cg = c.getContext("2d"); fn(cg); g.save(); g.filter = `blur(${px}px)`; g.drawImage(c, 0, 0); g.restore(); };
const waves = (g, W, y0, y1, c1, c2, sc) => { g.fillStyle = c1; g.fillRect(0, y0, W, y1 - y0); g.strokeStyle = c2; g.lineWidth = 5 * sc; g.lineCap = "round";
  const R = rng(9); for (let y = y0 + 20 * sc; y < y1; y += 34 * sc) for (let x = -40; x < W; x += 120 * sc) { const xx = x + R() * 60 * sc; g.beginPath(); g.arc(xx, y, 18 * sc, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } };
const ship = (g, x, y, s, o = {}) => { g.save(); g.translate(x, y); g.scale(s, s); if (o.rot) g.rotate(o.rot); g.lineJoin = "round";
  shape(g, [[-260, -40], [260, -40], [210, 70], [-210, 70]], "#7a4b2a", 10);
  g.strokeStyle = "#5a3520"; g.lineWidth = 6; g.beginPath(); g.moveTo(-235, 10); g.lineTo(235, 10); g.stroke();
  shape(g, [[-260, -40], [-300, -90], [-200, -40]], "#7a4b2a", 8); shape(g, [[260, -40], [200, -110], [140, -110], [140, -40]], "#8a5a34", 8);
  for (const [mx, h, w] of o.masts || [[-90, 330, 150], [60, 400, 170]]) {
    g.lineWidth = 14; g.strokeStyle = INKC; g.beginPath(); g.moveTo(mx, -40); g.lineTo(mx, -40 - h); g.stroke(); g.lineWidth = 7; g.strokeStyle = "#6a4a2a"; g.stroke();
    for (const k of [0.15, 0.55]) { const yt = -40 - h * (1 - k) - 10, hh = h * 0.36; g.beginPath(); g.moveTo(mx - w / 2, yt); g.quadraticCurveTo(mx, yt + 20, mx + w / 2, yt); g.lineTo(mx + w / 2 + 10, yt + hh); g.quadraticCurveTo(mx, yt + hh + 40, mx - w / 2 - 10, yt + hh); g.closePath(); g.fillStyle = o.sail || "#f3ead6"; g.fill(); g.lineWidth = 8; g.strokeStyle = INKC; g.stroke();
      if (o.cross) { g.fillStyle = "#c0353a"; g.fillRect(mx - 6, yt + 15, 12, hh - 10); g.fillRect(mx - w * 0.3, yt + hh / 2 - 4, w * 0.6, 12); } } }
  g.restore(); };
const longship = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = "round";
  g.beginPath(); g.moveTo(-300, -120); g.bezierCurveTo(-270, -10, -200, 40, 0, 45); g.bezierCurveTo(200, 40, 270, -10, 300, -120); g.lineTo(270, -110); g.bezierCurveTo(240, -30, 180, -15, 0, -15); g.bezierCurveTo(-180, -15, -240, -30, -270, -110); g.closePath();
  g.fillStyle = "#8a5a34"; g.fill(); g.lineWidth = 10; g.strokeStyle = INKC; g.stroke();
  ell(g, -300, -135, 26, 20, "#8a5a34", 8); ell(g, -312, -140, 5, 5, INKC, 0);
  for (let i = -4; i <= 4; i++) ell(g, i * 52, -8, 22, 22, i % 2 ? "#c0353a" : "#e8c45a", 6);
  g.lineWidth = 14; g.strokeStyle = INKC; g.beginPath(); g.moveTo(0, -15); g.lineTo(0, -380); g.stroke();
  g.save(); g.beginPath(); g.rect(-150, -360, 300, 230); g.clip(); for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? "#f3ead6" : "#c0353a"; g.fillRect(-150 + i * 50, -360, 50, 230); } g.restore();
  g.lineWidth = 9; g.strokeStyle = INKC; g.strokeRect(-150, -360, 300, 230); g.restore(); };
const tent = (g, x, y, s) => { shape(g, [[x - 80 * s, y], [x, y - 110 * s], [x + 80 * s, y]], "#f3ead6", 7 * s); shape(g, [[x - 14 * s, y], [x, y - 60 * s], [x + 14 * s, y]], "#5a4a3a", 0); };
const smoke = (g, x, y, s) => { g.fillStyle = "rgba(240,236,228,0.85)"; for (const [dx, dy, r] of [[0, 0, 40], [40, -30, 50], [90, -10, 38], [30, -70, 36]]) { g.beginPath(); g.arc(x + dx * s, y + dy * s, r * s, 0, 7); g.fill(); } };
const cannon = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); shape(g, [[-40, -60], [170, -110], [180, -80], [-30, -20]], "#3a3a42", 10); ell(g, 0, -10, 55, 55, "#7a4b2a", 10); ell(g, 0, -10, 14, 14, INKC, 0); g.restore(); };
const flag = (g, x, y, s, cols) => { g.lineWidth = 9 * s; g.strokeStyle = INKC; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - 260 * s); g.stroke();
  cols.forEach((c, i) => shape(g, [[x + i * 50 * s, y - 255 * s], [x + (i + 1) * 50 * s, y - 250 * s], [x + (i + 1) * 50 * s, y - 155 * s], [x + i * 50 * s, y - 160 * s]], c, 0)); g.lineWidth = 7 * s; g.strokeStyle = INKC; g.strokeRect(x, y - 255 * s, 150 * s, 97 * s); };
const ruler = (g, x, yb, h, s) => { shape(g, [[x - 30 * s, yb], [x + 30 * s, yb], [x + 30 * s, yb - h], [x - 30 * s, yb - h]], "#f2d26a", 8 * s);
  g.strokeStyle = INKC; g.lineWidth = 5 * s; for (let i = 1; i < 20; i++) { const yy = yb - (h * i) / 20; g.beginPath(); g.moveTo(x - 30 * s, yy); g.lineTo(x - (i % 5 ? 12 : -4) * s, yy); g.stroke(); } };
const city = (g, W, y, s, col) => { g.fillStyle = col; g.fillRect(0, y - 60 * s, W, 70 * s); const R = rng(4);
  for (let x = 20; x < W; x += 140 * s) { g.fillRect(x, y - 110 * s, 50 * s, 60 * s); if (R() > 0.55) { g.beginPath(); g.arc(x + 110 * s, y - 60 * s, 55 * s, Math.PI, 0); g.fill(); g.fillRect(x + 106 * s, y - 145 * s, 8 * s, 40 * s); } } };
const leaf = (g, x, y, l, a, col) => { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * 0.5, -l * 0.22, l, 0); g.quadraticCurveTo(l * 0.5, l * 0.22, 0, 0); g.fillStyle = col; g.fill(); g.lineWidth = 6; g.strokeStyle = INKC; g.stroke();
  g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(l * 0.9, 0); g.stroke(); g.restore(); };
const hut = (g, x, y, s) => { g.beginPath(); g.moveTo(x - 160 * s, y); g.bezierCurveTo(x - 150 * s, y - 130 * s, x + 150 * s, y - 130 * s, x + 160 * s, y); g.closePath(); g.fillStyle = "#6f8f4a"; g.fill(); g.lineWidth = 8 * s; g.strokeStyle = INKC; g.stroke();
  shape(g, [[x - 25 * s, y], [x - 25 * s, y - 60 * s], [x + 25 * s, y - 60 * s], [x + 25 * s, y]], "#3a2a1e", 6 * s); };

// ---------- scenes: (g, W, H, v) where v = vertical ----------
export const SCENES = {
  napoleon(g, W, Hh, v) {
    blurLayer(g, W, Hh, 5, (b) => { sky(b, W, Hh, "#8fc3e6", "#f4e4c4"); cloud(b, W * 0.55, Hh * 0.12, v ? 1.6 : 1.1); cloud(b, W * 0.15, Hh * 0.2, v ? 1.2 : 0.8);
      hills(b, W, Hh * (v ? 0.5 : 0.55), 60, "#b9c48a", 3); hills(b, W, Hh * (v ? 0.58 : 0.66), 40, "#9fb06a", 5);
      for (let i = 0; i < 6; i++) tent(b, W * (0.1 + i * 0.17), Hh * (v ? 0.6 : 0.68), v ? 1.1 : 0.7); smoke(b, W * 0.3, Hh * (v ? 0.5 : 0.52), v ? 1.4 : 1); smoke(b, W * 0.75, Hh * (v ? 0.48 : 0.5), v ? 1.2 : 0.9); });
    hills(g, W, Hh * (v ? 0.7 : 0.8), 18, "#8c9a52", 7, 0);
    const gy = v ? Hh * 0.9 : Hh * 1.16, s = v ? 0.95 : 0.9, cx = v ? W * 0.45 : W * 0.72;
    flag(g, cx + (v ? 330 : 250), gy - 10, v ? 1.4 : 1, ["#2f4d8a", "#f6f3ea", "#c0353a"]);
    cannon(g, v ? W * 0.08 : W * 0.4, gy - 20, v ? 1.3 : 0.9);
    ruler(g, cx + (v ? 210 : 150), gy, 1000 * s * 1.08, v ? 1.4 : 1);
    drawChar(g, "napoleon", cx, gy, s, { expr: "stern" });
  },
  magellan(g, W, Hh, v) {
    blurLayer(g, W, Hh, 4, (b) => { sky(b, W, Hh, "#7fb7e2", "#e9f1f2"); cloud(b, W * 0.6, Hh * 0.1, v ? 1.6 : 1.1); cloud(b, W * 0.08, Hh * 0.18, v ? 1.1 : 0.8);
      waves(b, W, Hh * (v ? 0.42 : 0.5), Hh, "#3b7bb8", "#9fd0f0", v ? 1.4 : 1);
      ship(b, W * (v ? 0.5 : 0.58), Hh * (v ? 0.44 : 0.53), v ? 0.9 : 0.6, { cross: true }); ship(b, W * (v ? 0.12 : 0.08), Hh * (v ? 0.43 : 0.51), v ? 0.35 : 0.25, { cross: true }); });
    const dy = v ? Hh * 0.72 : Hh * 0.8; shape(g, [[0, dy], [W, dy], [W, Hh], [0, Hh]], "#9a6a3e", 0);
    g.strokeStyle = "#7a4b2a"; g.lineWidth = 6; for (let y = dy + 40; y < Hh; y += 50) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    g.lineWidth = 10; g.strokeStyle = INKC; g.beginPath(); g.moveTo(0, dy); g.lineTo(W, dy); g.stroke();
    const gy = v ? Hh * 0.9 : Hh * 1.16, s = v ? 0.95 : 0.9, cx = v ? W * 0.5 : W * 0.75;
    const bx = cx + (v ? -330 : 230), bs = v ? 1.3 : 0.9; shape(g, [[bx - 70 * bs, gy], [bx - 80 * bs, gy - 170 * bs], [bx + 80 * bs, gy - 170 * bs], [bx + 70 * bs, gy]], "#a8743e", 9); for (const k of [0.3, 0.7]) { g.lineWidth = 8; g.strokeStyle = "#5a3a22"; g.beginPath(); g.moveTo(bx - 78 * bs, gy - 170 * bs * k); g.lineTo(bx + 78 * bs, gy - 170 * bs * k); g.stroke(); }
    drawChar(g, "sailor", cx, gy, s, { expr: "nervous" });
  },
  mehmed(g, W, Hh, v, variant) {
    blurLayer(g, W, Hh, 4, (b) => { sky(b, W, Hh, "#f2a65a", "#fbe3b4"); b.fillStyle = "#fff4d6"; b.beginPath(); b.arc(W * 0.8, Hh * (v ? 0.32 : 0.3), v ? 90 : 60, 0, 7); b.fill();
      waves(b, W, Hh * (v ? 0.42 : 0.47), Hh * (v ? 0.5 : 0.58), "#4a7fa8", "#9cc8e6", v ? 1.2 : 0.8);
      city(b, W, Hh * (v ? 0.42 : 0.47), v ? 1.2 : 0.8, "#8a6a7a"); });
    hills(g, W, Hh * (v ? 0.62 : 0.72), v ? 120 : 80, "#8ea45c", 11, 0);
    const gy = v ? Hh * 0.9 : Hh * 1.16;
    const lx = v ? W * 0.76 : W * 0.6, ly = v ? Hh * 0.62 : Hh * 0.74;
    g.save(); g.translate(lx, ly); g.rotate(-0.2); for (let i = -4; i <= 4; i++) { ell(g, i * 70 * (v ? 1.2 : 0.9), 40, 16, 16, "#a8743e", 6); } g.restore();
    if (variant !== "noship") ship(g, lx, ly, v ? 0.75 : 0.5, { rot: -0.2, masts: [[0, 300, 160]], sail: "#f3ead6" });
    const cx = v ? W * 0.36 : W * 0.85, s = v ? 0.95 : 0.85;
    drawChar(g, "mehmed", cx, gy, s, { expr: "smile" });
  },
  onoda(g, W, Hh, v) {
    blurLayer(g, W, Hh, 5, (b) => { sky(b, W, Hh, "#4f7a3a", "#2f5a2a"); b.fillStyle = "rgba(255,240,180,0.25)"; for (let i = 0; i < 4; i++) { b.beginPath(); b.moveTo(W * (0.2 + i * 0.2), 0); b.lineTo(W * (0.28 + i * 0.2), 0); b.lineTo(W * (0.15 + i * 0.22), Hh); b.lineTo(W * (0.05 + i * 0.22), Hh); b.fill(); }
      const R = rng(5); for (let i = 0; i < 40; i++) leaf(b, R() * W, R() * Hh * 0.8, (v ? 260 : 180) * (0.6 + R()), R() * 6.28, R() > 0.5 ? "#3f7a34" : "#5a9a3e"); });
    shape(g, [[0, Hh * (v ? 0.8 : 0.86)], [W, Hh * (v ? 0.78 : 0.84)], [W, Hh], [0, Hh]], "#5a4a2e", 0);
    const gy = v ? Hh * 0.9 : Hh * 1.16, s = v ? 0.95 : 0.9, cx = v ? W * 0.5 : W * 0.74;
    drawChar(g, "onoda", cx, gy, s, { expr: "stern" });
    const R = rng(8); for (let i = 0; i < 9; i++) leaf(g, i % 2 ? W - R() * 80 : R() * 80 + (v ? 0 : W * 0.4), Hh * (0.55 + R() * 0.45), (v ? 320 : 220) * (0.6 + R() * 0.5), i % 2 ? Math.PI + 0.3 - R() : -0.3 + R() * 0.6 - 0.6, "#3f7a34");
  },
  viking(g, W, Hh, v, variant) {
    blurLayer(g, W, Hh, 4, (b) => { sky(b, W, Hh, "#9cb6cc", "#e6ecee"); cloud(b, W * 0.5, Hh * 0.12, v ? 1.6 : 1.1);
      waves(b, W, Hh * (v ? 0.44 : 0.5), Hh, "#4a6f8f", "#b7d2e6", v ? 1.3 : 0.9);
      hills(b, W * 0.5, Hh * (v ? 0.46 : 0.53), 50, "#7a9a6a", 13); });
    shape(g, [[0, Hh * (v ? 0.7 : 0.78)], [W * 0.5, Hh * (v ? 0.66 : 0.74)], [W, Hh * (v ? 0.72 : 0.8)], [W, Hh], [0, Hh]], "#8fae5a", 0);
    if (variant !== "noboat") longship(g, v ? W * 0.62 : W * 0.56, Hh * (v ? 0.62 : 0.72), v ? 0.9 : 0.6);
    hut(g, v ? W * 0.15 : W * 0.95, Hh * (v ? 0.72 : 0.8), v ? 1.2 : 0.9);
    const gy = v ? Hh * 0.9 : Hh * 1.16, s = v ? 0.95 : 0.9, cx = v ? W * 0.42 : W * 0.75;
    drawChar(g, "viking", cx, gy, s, { expr: "grin" });
  },
};

export const H_ = { sky, cloud, hills, blurLayer, waves, ship, longship, tent, smoke, cannon, flag, ruler, city, leaf, hut, shape, ell };
