// Screen-space overlays on top of the WebGL frame: word-highlight captions + pop text/counters (hook text in frame 0).
const Q = new URLSearchParams(location.search); const KEY = Q.get('s') || 'test'; const NOCAP = Q.get('nocap') === '1';
const ST = await import(`./stories/${KEY}/story.js`);
const W = 1080, H = 1920, FPS = 30, INK = '#241726', GOLD = '#ffd34a';
const font = new FontFace('LG', 'url(fonts/lg.woff2)'); await font.load(); document.fonts.add(font);
let words = [];
try { words = (await (await fetch(`./stories/${KEY}/words.json`)).json()).words; } catch (e) { words = []; }
const OVS = ST.OVERLAYS || [];
const out = document.createElement('canvas'); out.width = W; out.height = H; const g = out.getContext('2d');
const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const backOut = (x) => { x = Math.min(1, Math.max(0, x)); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const txt = (s, x, y, size, fill = '#fff', stroke = 0.12) => {
  g.font = `${size}px LG`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.lineWidth = size * stroke * 2; g.strokeStyle = INK; g.fillStyle = INK; g.strokeText(s, x + size * 0.05, y + size * 0.07); g.fillText(s, x + size * 0.05, y + size * 0.07);
  g.strokeText(s, x, y); g.fillStyle = fill; g.fillText(s, x, y);
};
// captions: chunks of <=3 words, break on punctuation / pause
const CH = []; { let cur = [];
  words.forEach((w, i) => { cur.push(i); const n = words[i + 1]; const t = cur.map((j) => words[j].w).join(' ');
    if (!n || n.seg !== w.seg || cur.length >= 3 || (t + ' ' + n.w).length > 16 || /[,.?!:;]$/.test(w.w)) { CH.push(cur); cur = []; } });
  CH.forEach((c, ci) => { c.t0 = words[c[0]].t0 - 0.03; c.t1 = words[c[c.length - 1]].t1 + 0.25; if (CH[ci + 1]) c.t1 = Math.min(c.t1, words[CH[ci + 1][0]].t0 - 0.03); }); }
const CAP_Y = ST.CAPTION_Y || 1330;
const caption = (t) => {
  const ch = CH.find((c) => t >= c.t0 && t < c.t1); if (!ch) return;
  const SIZE = 104; g.font = `${SIZE}px LG`; const toks = ch.map((j) => words[j].w.toUpperCase()); const sp = g.measureText(' ').width; const ws = toks.map((s) => g.measureText(s).width);
  const lines = [[0]]; let acc = ws[0]; for (let k = 1; k < toks.length; k++) { if (acc + sp + ws[k] > 920) { lines.push([k]); acc = ws[k]; } else { lines[lines.length - 1].push(k); acc += sp + ws[k]; } }
  const p = backOut((t - ch.t0) / 0.14), lh = SIZE * 1.1; const y0 = CAP_Y - lh * lines.length / 2 + lh / 2;
  g.save(); g.translate(W / 2, CAP_Y); g.scale(0.85 + 0.15 * p, 0.85 + 0.15 * p); g.translate(-W / 2, -CAP_Y);
  lines.forEach((ln, li) => { const tot = ln.reduce((a, k) => a + ws[k], 0) + sp * (ln.length - 1); let x = W / 2 - tot / 2;
    for (const k of ln) { const w = words[ch[k]]; const act = t >= w.t0 - 0.02 && t < w.t1 + 0.05; txt(toks[k], x + ws[k] / 2, y0 + li * lh, SIZE, act ? GOLD : '#fff', 0.13); x += ws[k] + sp; } });
  g.restore();
};
const OV = {
  big(o, lt) { const k = backOut(lt / 0.22); if (k <= 0) return; g.save(); g.translate(o.x * W, o.y * H); g.rotate(o.rot || 0); g.scale(k, k); txt(o.t, 0, 0, o.size || 160, o.c || GOLD, 0.11); if (o.sub) txt(o.sub, 0, (o.size || 160) * 0.95, (o.size || 160) * 0.62, '#fff', 0.13); g.restore(); },
  counter(o, lt) { const k = backOut(lt / 0.22); if (k <= 0) return; const v = o.from + (o.to - o.from) * ease(lt / (o.d || 1.2));
    g.save(); g.translate(o.x * W, o.y * H); g.scale(k, k); txt((o.pre || '') + v.toFixed(o.dec || 0) + (o.suf || ''), 0, 0, o.size || 200, o.c || GOLD, 0.11); if (o.sub) txt(o.sub, 0, (o.size || 200) * 0.75, (o.size || 200) * 0.32, '#fff', 0.14); g.restore(); },
  flash(o, lt) { const a = Math.max(0, 1 - lt / (o.d || 0.25)); g.fillStyle = `rgba(255,255,255,${a * (o.a || 0.8)})`; g.fillRect(0, 0, W, H); },
};
window.composeFrame = (f, q = 0.93) => {
  const t = f / FPS; g.drawImage(document.getElementById('c'), 0, 0, W, H);
  if (!NOCAP) for (const o of OVS) if (t >= o.t0 && t < (o.t1 ?? 1e9)) OV[o.type](o, t - o.t0);
  if (!NOCAP) caption(t);
  return out.toDataURL('image/jpeg', q);
};
window.ready = true;
