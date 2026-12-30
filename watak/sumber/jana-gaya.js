// Susun kad 4 gaya. node jana-gaya.js <folder render 3D W> <folder render 3D K>   (FON = folder Baloo 2)
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'), { potret, W } = require('./anime'), { dark, light } = require('./lukis');
const out = path.join(__dirname, '..', 'gaya'), D3 = { W: process.argv[2], K: process.argv[3] }, FON = process.env.FON;
const css = [500, 700, 800].map(w => `@font-face{font-family:B;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${FON}/baloo-2-latin-${w}-normal.woff2`).toString('base64')})}`).join('');
const PER = W.map(w => w.per);
const GAYA = [['L', '1-2d-garis-tebal', 'Gaya 1: 2D garis tebal'], ['N', '2-2d-garis-halus', 'Gaya 2: 2D garis halus'], ['W', '3-3d-lincah', 'Gaya 3: 3D lincah'], ['K', '4-3d-lembut', 'Gaya 4: 3D lembut']];
let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
const T = (x, y, s, t, c, w = 800, e = '') => `<text x="${x}" y="${y}" font-family="B" font-size="${s}" font-weight="${w}" fill="${c}" text-anchor="middle" ${e}>${t}</text>`;
const im = {}; const img = (g, w) => im[g + w.id] ||= 'data:image/png;base64,' + fs.readFileSync(path.join(D3[g], w.id + '.png'), 'base64');
let u = 0;
// gambar satu watak dalam petak w x h (tanpa nama)
function latar(g, w, X, Y) {
  const id = 'l' + (++u), [a, b] = w.bg;
  if (g === 'L') { let r = ''; for (let i = 0; i < 24; i++) { const t = i * Math.PI / 12, e = .065; r += `M${X / 2} ${Y * .46}L${X / 2 + 2000 * Math.cos(t - e)} ${Y * .46 + 2000 * Math.sin(t - e)}L${X / 2 + 2000 * Math.cos(t + e)} ${Y * .46 + 2000 * Math.sin(t + e)}Z`; } return `<rect width="${X}" height="${Y}" fill="${a}"/><path d="${r}" fill="${light(a, .4)}" opacity=".6"/>`; }
  if (g === 'N') { let c = ''; for (let i = 0; i < 7; i++) c += `<ellipse cx="${rnd() * X}" cy="${Y * (.15 + rnd() * .55)}" rx="${X * (.12 + rnd() * .16)}" ry="${Y * (.03 + rnd() * .05)}" fill="#fff" opacity=".55"/>`; return `<linearGradient id="${id}" x2="0" y2="1"><stop offset="0" stop-color="${b}"/><stop offset=".75" stop-color="${light(a, .45)}"/><stop offset="1" stop-color="${light(a, .7)}"/></linearGradient><filter id="${id}f"><feGaussianBlur stdDeviation="${X / 60}"/></filter><rect width="${X}" height="${Y}" fill="url(#${id})"/><g filter="url(#${id}f)">${c}</g>`; }
  if (g === 'W') { let s = ''; for (let i = 0; i < 90; i++) { const r = rnd(); s += `<circle cx="${rnd() * X}" cy="${rnd() * Y}" r="${X * (.0008 + r * r * r * .0035)}" fill="#dff1ff" opacity="${.3 + rnd() * .7}"/>`; } return `<radialGradient id="${id}" cy=".55" r=".75"><stop offset="0" stop-color="#2f7fd6"/><stop offset=".55" stop-color="#15479a"/><stop offset="1" stop-color="#0a1f52"/></radialGradient><rect width="${X}" height="${Y}" fill="url(#${id})"/>${s}`; }
  return `<radialGradient id="${id}" cy=".42" r=".8"><stop offset="0" stop-color="${light(a, .5)}"/><stop offset=".6" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient><rect width="${X}" height="${Y}" fill="url(#${id})"/>`;
}
function watak(g, w, X, Y, bawah) { // bawah: ruang untuk nama
  const H = Y - bawah;
  if (g === 'L' || g === 'N') { const k = X / 560; return `<g transform="translate(${X / 2} ${H - 262 * k}) scale(${k})">${potret(w, g)}</g>`; }
  const h = H * 1.0, ww = h * .75, x = (X - ww) / 2, cy = H - h * .055, id = 'c' + (++u);
  const cakera = g === 'W' ? `<filter id="${id}"><feGaussianBlur stdDeviation="${X * .012}"/></filter><ellipse cx="${X / 2}" cy="${cy}" rx="${X * .31}" ry="${X * .062}" fill="#5fe3ff" opacity=".7" filter="url(#${id})"/><ellipse cx="${X / 2}" cy="${cy}" rx="${X * .28}" ry="${X * .05}" fill="#bdf3ff" stroke="#fff" stroke-width="${X * .006}"/><ellipse cx="${X / 2}" cy="${cy}" rx="${X * .2}" ry="${X * .032}" fill="#3f9fd0" opacity=".55"/>` : `<filter id="${id}"><feGaussianBlur stdDeviation="${X * .012}"/></filter><ellipse cx="${X / 2}" cy="${cy}" rx="${X * .26}" ry="${X * .035}" fill="#2a1024" opacity=".42" filter="url(#${id})"/>`;
  return cakera + `<image href="${img(g, w)}" x="${x}" y="${-h * 0}" width="${ww}" height="${h}"/>`;
}
const petak = (g, w, X, Y, bawah = 0) => { const id = 'p' + (++u); return `<clipPath id="${id}"><rect width="${X}" height="${Y}"/></clipPath><g clip-path="url(#${id})">${latar(g, w, X, Y)}${watak(g, w, X, Y, bawah)}</g>`; };
function kad(g, w, i) {
  const X = 1000, Y = 1250, b = 190;
  const nm = g === 'W' ? T(500, 1150, 92, w.nama.toUpperCase(), '#ffb52e', 800, 'stroke="#5a1d00" stroke-width="12" paint-order="stroke" stroke-linejoin="round"') + T(500, 1206, 44, PER[i], '#e2f4ff', 700) : g === 'K' ? T(500, 1150, 92, w.nama, '#fff', 800, `stroke="${dark(w.bg[1], .5)}" stroke-width="14" paint-order="stroke" stroke-linejoin="round"`) + T(500, 1208, 44, PER[i], '#fff', 700, `stroke="${dark(w.bg[1], .5)}" stroke-width="8" paint-order="stroke"`)
    : `<rect y="${Y - b}" width="${X}" height="${b}" fill="${g === 'L' ? '#1a1016' : '#fff'}"/>` + T(500, 1155, 88, w.nama, g === 'L' ? '#fff' : '#2b1b33') + T(500, 1212, 44, PER[i], g === 'L' ? '#f5c95a' : '#7a5a6e', 500);
  return [X, Y, petak(g, w, X, Y, b) + nm];
}
function helaian(g, tajuk) { // semua watak satu gaya
  const d3 = g === 'W' || g === 'K', X = 460, Y = d3 ? 620 : 460, gp = 28, Wd = 6 * X + 7 * gp, Ht = 190 + Math.ceil(W.length / 6) * (Y + 120), bg = { L: '#fff3d9', N: '#f3f0fa', W: '#0b1f4e', K: '#fff3c9' }[g], fg = g === 'W' ? '#fff' : '#2b1b33'; let s = `<rect width="${Wd}" height="${Ht}" fill="${bg}"/>` + T(Wd / 2, 118, 84, tajuk, fg);
  W.forEach((w, i) => { const x = gp + i % 6 * (X + gp), y = 165 + (i / 6 | 0) * (Y + 120); s += `<g transform="translate(${x} ${y})">${petak(g, w, X, Y)}${T(X / 2, Y + 50, 46, w.nama, fg)}${T(X / 2, Y + 84, 28, PER[i], fg, 500, 'opacity=".75"')}</g>`; }); return [Wd, Ht, s];
}
function banding() { // 18 watak x 4 gaya, dua blok
  const X = 300, gp = 14, hs = { L: 300, N: 300, W: 400, K: 400 }, Wd = 12 * X + 13 * gp; let y = 160, s = T(Wd / 2, 108, 84, 'Bila Buku Bercerita: ' + W.length + ' watak, 4 gaya', '#2b1b33');
  for (const blok of [W.slice(0, 12), W.slice(12)]) {
    for (const [g] of GAYA) { blok.forEach((w, i) => { s += `<g transform="translate(${gp + i * (X + gp)} ${y})">${petak(g, w, X, hs[g])}</g>`; }); y += hs[g] + gp; }
    blok.forEach((w, i) => { const x = gp + i * (X + gp) + X / 2; s += T(x, y + 40, 42, w.nama, '#2b1b33') + T(x, y + 74, 25, w.per, '#7a5a6e', 500); }); y += 125;
  }
  return [Wd, y, `<rect width="${Wd}" height="${y}" fill="#fff8ea"/>` + s];
}
// Susunan keluarga: setiap kumpulan berkongsi satu latar
const KUMP = [[['Pencerita', 1], ['Keluarga Tok Wan', 2, 16, 11, 4], ['Keluarga Nek Yah', 5, 15, 10]], [['Keluarga Amar dan Amira', 19, 6, 8, 20], ['Keluarga Nuh dan Nuha', 21, 7, 9, 22]], [['Keluarga si kembar Laili dan Laila', 23, 12, 13, 24], ['Tok Mat dan anak', 3, 14], ['Orang jahat (munafik)', 17, 18]]];
const PRN = { 2: 'Ayah', 4: 'Ibu', 16: 'Anak, kakak', 11: 'Anak, adik', 5: 'Ibu, janda', 15: 'Anak, abang', 10: 'Anak, adik', 19: 'Abi', 20: 'Umi', 6: 'Anak', 8: 'Anak', 3: 'Ayah, duda', 14: 'Anak', 21: 'Abi', 22: 'Umi', 7: 'Anak', 9: 'Anak', 23: 'Ayah', 24: 'Ibu', 12: 'Anak kembar', 13: 'Anak kembar' };
const TINGGI = { 1: 1, 2: .95, 3: .95, 4: .9, 5: .9, 6: .74, 7: .72, 8: .73, 9: .70, 10: .93, 11: .95, 12: .9, 13: .9, 14: .93, 15: .99, 16: .93, 17: .99, 18: .93, 19: .98, 20: .92, 21: .98, 22: .92, 23: .97, 24: .91 };
function susunan(g, tajuk) {
  const d3 = g === 'W' || g === 'K', Wd = 3700, gp = 34, Y = d3 ? 700 : 520, fg = g === 'W' ? '#fff' : '#2b1b33', bg = { L: '#fff3d9', N: '#f3f0fa', W: '#0b1f4e', K: '#fff3c9' }[g]; let y = 190, s = T(Wd / 2, 118, 88, 'Bila Buku Bercerita: ' + tajuk, fg);
  for (const baris of KUMP) {
    const n = baris.reduce((t, k) => t + k.length - 1, 0), cw = Math.min((Wd - gp * (baris.length + 1)) / n, 560); let x = (Wd - cw * n - gp * (baris.length - 1)) / 2;
    for (const [lab, ...ids] of baris) {
      const w0 = W[ids[0] - 1], X = cw * ids.length, id = 'k' + (++u), px = i => X / 2 + (i - (ids.length - 1) / 2) * cw * (g === 'K' ? .82 : g === 'W' ? .92 : .95); let isi = latar(g, w0, X, Y);
      ids.forEach((q, i) => {
        const w = W[q - 1], k = TINGGI[q] * (g === 'W' ? { 1: .93, 3: 1.07, 14: 1.1, 15: .95 }[q] || 1 : 1), cx = px(i);
        if (d3) { const h = Y * .97 * k, ww = h * .75; isi += `<filter id="${id}s${i}"><feGaussianBlur stdDeviation="7"/></filter><ellipse cx="${cx}" cy="${Y - 32}" rx="${ww * .27}" ry="15" fill="${g === 'W' ? '#7fe6ff' : '#2a1024'}" opacity="${g === 'W' ? .75 : .4}" filter="url(#${id}s${i})"/><image href="${img(g, w)}" x="${cx - ww / 2}" y="${Y - 32 - h * .945}" width="${ww}" height="${h}"/>`; }
        else { const z = Math.min(cw / 520, .98) * (.80 + .2 * k); isi += `<g transform="translate(${cx} ${Y - 262 * z + (1 - k) * 40}) scale(${z})">${potret(w, g)}</g>`; }
      });
      s += `<clipPath id="${id}"><rect width="${X}" height="${Y}" rx="26"/></clipPath><g transform="translate(${x} ${y})"><g clip-path="url(#${id})">${isi}</g><rect x="${X / 2 - lab.length * 12.5 - 32}" y="-30" width="${lab.length * 25 + 64}" height="62" rx="31" fill="${g === 'W' ? '#ffb52e' : '#2b1b33'}"/>${T(X / 2, 15, 42, lab, g === 'W' ? '#2b1b33' : '#fff', 700)}${ids.map((q, i) => T(px(i), Y + 54, 46, W[q - 1].nama, fg) + (PRN[q] ? T(px(i), Y + 90, 30, PRN[q], fg, 500, 'opacity=".8"') : '')).join('')}</g>`; x += X + gp;
    }
    y += Y + 160;
  }
  return [Wd, y - 20, `<rect width="${Wd}" height="${y}" fill="${bg}"/>` + s];
}
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const shot = async ([w, h, s], f, omit) => { fs.mkdirSync(path.dirname(f), { recursive: true }); await p.setViewportSize({ width: w, height: Math.ceil(h) }); await p.setContent(`<style>${css}body{margin:0}svg{display:block}</style><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${s}</svg>`); await p.evaluate(() => document.fonts.ready); await p.screenshot(omit ? { path: f, omitBackground: true } : { path: f, type: 'jpeg', quality: 93 }); };
  for (const [g, d, t] of GAYA) {
    if (!fs.existsSync(D3[g] || '.') ) continue;
    await shot(helaian(g, t), `${out}/${d}/00-semua.jpg`); await shot(susunan(g, t.split(': ')[1]), `${out}/${d}/00-susunan-keluarga.jpg`);
    for (const [i, w] of W.entries()) { await shot(kad(g, w, i), `${out}/${d}/${w.id}.jpg`); if (D3[g]) { fs.mkdirSync(`${out}/${d}/lutsinar`, { recursive: true }); fs.copyFileSync(path.join(D3[g], w.id + '.png'), `${out}/${d}/lutsinar/${w.id}.png`); } else await shot([1120, 1160, `<g transform="translate(560 590) scale(2)">${potret(w, g)}</g>`], `${out}/${d}/lutsinar/${w.id}.png`, true); }
  }
  await shot(banding(), `${out}/00-banding-4-gaya.jpg`); await b.close();
})();
