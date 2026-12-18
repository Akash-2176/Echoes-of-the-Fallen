/* Development helper: opens a lab page on the dev server and takes stills of the views given as JSON.
   usage: node tools/dev-shot.mjs <url> <out.png> [views json] [lab global] */
import puppeteer from 'puppeteer-core';
const [url, out, viewsJson, global = '__ridgeLab'] = process.argv.slice(2);
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, defaultViewport: { width: 1280, height: 720 }, args: ['--no-first-run'] });
const page = await browser.newPage();
page.on('console', (m) => { const t = m.text(); if (!t.startsWith('[vite]')) console.log('console:', t.slice(0, 400)); });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction(`window.${global} || window.__ridgeLabError`, { timeout: 120000 });
const err = await page.evaluate('window.__ridgeLabError');
if (err) { console.log('ERR', err); await browser.close(); process.exit(1); }
const views = viewsJson ? JSON.parse(viewsJson) : [{}];
let i = 0;
for (const v of views) {
  await page.evaluate((v, g) => window[g].set(v), v, global);
  await page.evaluate((g) => window[g].settle(), global);
  const o = views.length > 1 ? out.replace('.png', `-${i}.png`) : out;
  await page.screenshot({ path: o });
  console.log(o, JSON.stringify(await page.evaluate((g) => window[g].stats ? window[g].stats() : null, global)));
  i++;
}
console.log(JSON.stringify(await page.evaluate((g) => ({ genMs: window[g].genMs, report: window[g].report }), global)));
await browser.close();
