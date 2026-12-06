// node automation/map_2d/render_map.mjs <config.json> <outdir>
// node automation/map_2d/render_map.mjs <config.json> <outdir>
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const [,, configPath, outdir] = process.argv;
if (!configPath || !outdir) {
  console.error('Usage: node render_map.mjs <config.json> <outdir>');
  process.exit(1);
}

const data = JSON.parse(fs.readFileSync(configPath, 'utf-8'));
fs.mkdirSync(outdir, { recursive: true });

const fps = data.fps || 30;
const totalFrames = Math.ceil((data.duration || 10) * fps);
const htmlPath = 'file://' + path.resolve('automation/map_2d/map_engine.html');

const exe = process.env.CHROME || '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome';
const browser = await chromium.launch({
  executablePath: fs.existsSync(exe) ? exe : undefined,
});
const page = await browser.newPage({
  viewport: { width: data.width || 1080, height: data.height || 1920 },
});

await page.goto(htmlPath);
await page.evaluate((d) => window.initMap(d), data);
await page.waitForFunction(() => window.ready);

for (let f = 0; f < totalFrames; f++) {
  const dataUrl = await page.evaluate((frame) => window.renderFrame(frame), f);
  const fp = path.join(outdir, `f${String(f).padStart(4, '0')}.jpg`);
  fs.writeFileSync(fp, Buffer.from(dataUrl.split(',')[1], 'base64'));
}

console.log(`Rendered ${totalFrames} 2D map frames -> ${outdir}`);
await browser.close();
