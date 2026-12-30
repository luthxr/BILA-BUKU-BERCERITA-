// Jana semua gambar: node jana.js   (perlukan playwright + fon Baloo 2, lihat FON)
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const W = require('./watak'), { dark, light } = require('./lukis');
const out = path.join(__dirname, '..');
const FON = process.env.FON; // folder fail woff2 Baloo 2 (@fontsource/baloo-2/files)
const css = FON ? [500, 700, 800].map(w => `@font-face{font-family:B;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${FON}/baloo-2-latin-${w}-normal.woff2`).toString('base64')})}`).join('') : '';
const T = (x, y, s, t, c, w = 800) => `<text x="${x}" y="${y}" font-family="B, sans-serif" font-size="${s}" font-weight="${w}" fill="${c}" text-anchor="middle">${t}</text>`;
const shadow = (x, y, rx) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${rx * .13}" fill="#2a1430" opacity=".2"/>`;
const svg = (w, h, s) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${s}</svg>`;
const card = c => svg(1000, 1500, `<rect width="1000" height="1500" fill="#fbf2df"/><path d="M90 1290V520a410 410 0 0 1 820 0V1290Z" fill="${c.bg}"/><path d="M130 1290V520a370 370 0 0 1 740 0V1290Z" fill="${light(c.bg, .28)}"/><path d="M0 1200Q500 1140 1000 1200V1500H0Z" fill="${dark(c.bg, .12)}"/><path d="M0 1318Q500 1290 1000 1318V1500H0Z" fill="#fbf2df"/>${shadow(500, 1262, 230)}<g transform="translate(500 1262) scale(${c.k || 1})">${c.draw()}</g>${T(500, 1410, 76, c.nama, '#3b2140')}${T(500, 1462, 38, c.peranan, '#7a5a6e', 500)}`);
const polos = c => { const k = c.k || 1; return svg(1000, 1400, `<g transform="translate(500 1340) scale(${k})">${c.draw()}</g>`); };
function semua() {
  const rows = [[1, 2, 0, 3, 4], [5, 6, 9, 7, 8]], w = 2600; let s = `<rect width="${w}" height="3020" fill="#fbf2df"/>` + T(w / 2, 150, 120, 'Bila Buku Bercerita', '#3b2140') + T(w / 2, 214, 48, '10 watak', '#7a5a6e', 500);
  rows.forEach((r, i) => r.forEach((q, j) => { const c = W[q], x = 280 + j * 510, y = 1420 + i * 1400; s += `<path d="M${x - 236} ${y + 30}V${y - 860}a236 236 0 0 1 472 0V${y + 30}Z" fill="${c.bg}"/>${shadow(x, y, 190)}<g transform="translate(${x} ${y}) scale(.9)">${c.draw()}</g>${T(x, y + 100, 58, c.nama, '#3b2140')}${T(x, y + 144, 33, c.peranan, '#7a5a6e', 500)}`; }));
  return svg(w, 3020, s);
}
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const shot = async (s, f, omit) => { const [, w, h] = s.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number); await p.setViewportSize({ width: w, height: h }); await p.setContent(`<style>${css}body{margin:0}svg{display:block}</style>${s}`); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(out, f), omitBackground: !!omit }); };
  fs.mkdirSync(path.join(out, 'lutsinar'), { recursive: true });
  for (const c of W) { await shot(card(c), c.id + '.png'); await shot(polos(c), `lutsinar/${c.id}.png`, true); }
  await shot(semua(), '00-semua-watak.png'); await b.close();
})();
