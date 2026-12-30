// Alat lukisan asas. Titik (0,0) = lantai di tengah watak, y negatif = ke atas.
let n = 0;
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const dark = (c, t = .28) => mix(c, '#2a1430', t);
const light = (c, t = .25) => mix(c, '#fff6e0', t);
// bentuk dengan bayang lembut + garis luar
function S(d, c, o = {}) {
  const id = 'k' + (++n), { sx = -16, sy = -6, lw = 5, extra = '' } = o;
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${dark(c, .2)}"/><path d="${d}" fill="${c}" transform="translate(${sx} ${sy})"/>${extra}</g><path d="${d}" fill="none" stroke="${dark(c, .55)}" stroke-width="${lw}" stroke-linejoin="round"/>`;
}
const L = (d, c, w = 4, o = 1) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${o}"/>`;
const F = (d, c, o = 1) => `<path d="${d}" fill="${c}" opacity="${o}"/>`;
const E = (x, y, rx, ry, c, o = 1) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${c}" opacity="${o}"/>`;
const G = (x, y, s, r = 0, k = 1) => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${k})">${s}</g>`;
const EP = (x, y, rx, ry) => `M${x - rx} ${y}A${rx} ${ry} 0 1 1 ${x + rx} ${y}A${rx} ${ry} 0 1 1 ${x - rx} ${y}Z`;
// lengan: lengkung a -> b -> c, lebar w0 -> w1
function limb(a, b, c, w0, w1, col, o = {}) {
  b = [0, 1].map(i => b[i] * .8 + (a[i] + c[i]) * .1); // siku tak terlalu melengkung
  const l = [], r = [];
  for (let i = 0; i <= 14; i++) {
    const t = i / 14, u = 1 - t, x = u * u * a[0] + 2 * u * t * b[0] + t * t * c[0], y = u * u * a[1] + 2 * u * t * b[1] + t * t * c[1];
    let dx = 2 * u * (b[0] - a[0]) + 2 * t * (c[0] - b[0]), dy = 2 * u * (b[1] - a[1]) + 2 * t * (c[1] - b[1]);
    const m = Math.hypot(dx, dy) || 1, w = (w0 + (w1 - w0) * t) / 2;
    l.push([x - dy / m * w, y + dx / m * w]); r.unshift([x + dy / m * w, y - dx / m * w]);
  }
  const p = q => q.map(v => v.map(k => k.toFixed(1)).join(' ')).join('L');
  const s = w0 / 2;
  const d = `M${p(l)}L${p(r)}A${s} ${s} 0 0 0 ${l[0].map(k => k.toFixed(1)).join(' ')}Z`;
  let ex = o.extra || '';
  const e1 = l[14], e2 = r[0];
  if (o.cuff) ex += L(`M${e1}L${e2}`, o.cuff, o.cw || 26);
  return S(d, col, { ...o, sx: -9, sy: -4, extra: ex });
}
// tangan: pergelangan di (0,0), jari ke arah +y
function hand(x, y, r, skin, type = 'relax', k = 1, flip = 1) {
  const ln = dark(skin, .5); let s;
  if (type === 'grip') s = S('M-24 -8C-32 6 -30 34 -18 40C-4 46 14 44 24 36C32 26 30 2 22 -8C8 -16 -12 -16 -24 -8Z', skin, { sx: -5, sy: -3, lw: 4 }) + L('M-10 40L-10 22M4 43L4 24M17 39L16 22', ln, 3.5);
  else if (type === 'open') {
    const f = ['M-14 26L-24 62', 'M-4 28L-6 72', 'M7 27L12 68', 'M16 22L28 54', 'M-18 10L-42 26'];
    s = f.map(d => L(d, ln, 21)).join('') + S('M-17 -10C-26 6 -26 30 -14 36C0 42 18 38 23 26C26 10 22 -4 17 -10Z', skin, { sx: -4, sy: -2, lw: 4 }) + f.map(d => L(d, skin, 14)).join('') + E(0, 16, 15, 14, skin);
  } else s = S('M-16 -10C-24 12 -22 38 -13 54C-4 63 12 61 18 46C23 30 20 8 16 -10Z', skin, { sx: -5, sy: -2, lw: 4 }) + L('M-3 56L-3 36M8 55L8 36', ln, 3.2) + S('M-15 4C-28 12 -32 28 -26 38C-20 42 -14 34 -13 24Z', skin, { sx: -3, sy: 0, lw: 4 });
  return `<g transform="translate(${x} ${y}) rotate(${r}) scale(${k * flip} ${k})">${s}</g>`;
}
const facePath = (w, h, j, t = 1.2) => `M${-w} 0C${-w} ${-h * t} ${w} ${-h * t} ${w} 0C${w} ${h * .58} ${j} ${h} 0 ${h}C${-j} ${h} ${-w} ${h * .58} ${-w} 0Z`;
// muka: ciri dianjak dx supaya nampak menoleh sedikit
function face(o) {
  const { w = 92, h = 112, j = 52, skin, dx = 5, ey = 6, ex = 40, er = 17, eh = 21, iris = '#4a2c1a', brow = '#2b1a16', bw = 9, mood = 'happy', smile = 1, ears = true, blush = '#e8705a', lash = false, old = false } = o;
  const ln = dark(skin, .5), t = [];
  if (ears) for (const s of [-1, 1]) t.push(S(EP(s * (w - 1), 14, 18, 25), skin, { sx: -4, sy: 0, lw: 4.5 }), L(`M${s * (w + 5)} 5Q${s * (w - 6)} 14 ${s * (w + 3)} 24`, ln, 3.2, .6));
  t.push(S(facePath(w, h, j), skin, { sx: -12, sy: -7 }));
  t.push(E(dx - ex - 14, 48, 19, 12, blush, mood === 'evil' ? .12 : .32), E(dx + ex + 14, 48, 19, 12, blush, mood === 'evil' ? .12 : .32));
  for (const s of [-1, 1]) {
    const x = dx + s * ex;
    if (mood === 'closed') { t.push(L(`M${x - er} ${ey + 5}Q${x} ${ey - 16} ${x + er} ${ey + 5}`, brow, 6.5)); }
    else {
      const id = 'k' + (++n);
      const evil = mood === 'evil';
      const eye = evil ? `M${x - s * er * 1.2} ${ey + 5}Q${x - s * 2} ${ey - 8} ${x + s * er * 1.3} ${ey - 13}Q${x + s * er * 1.1} ${ey + 13} ${x} ${ey + 14}Q${x - s * er} ${ey + 14} ${x - s * er * 1.2} ${ey + 5}Z` : EP(x, ey, er, eh);
      const ir = evil ? 10 : er * .8;
      t.push(`<clipPath id="${id}"><path d="${eye}"/></clipPath><g clip-path="url(#${id})">${F(eye, '#fffdf6')}${E(x + 2, ey + 2, ir, evil ? 11 : eh * .82, iris)}${E(x + 2, ey + 3, ir * .55, evil ? 7 : eh * .5, '#160c10')}${E(x + 2, ey + eh * .55, ir * .6, eh * .2, light(iris, .4), .6)}${E(x - 3, ey - (evil ? 1 : 7), evil ? 3 : 5.2, evil ? 3 : 6, '#fff')}${E(x + 8, ey + 7, 2.4, 2.6, '#fff')}</g>`);
      if (evil) t.push(L(`M${x - s * er * 1.25} ${ey + 5}Q${x - s * 2} ${ey - 9} ${x + s * er * 1.4} ${ey - 15}`, '#1b1016', 6.5));
      else t.push(L(`M${x - er} ${ey - 5}C${x - er} ${ey - eh - 5} ${x + er} ${ey - eh - 5} ${x + er} ${ey - 5}`, '#2b1a16', lash ? 7 : 5.5));
      if (lash) t.push(L(`M${x + s * er} ${ey - (evil ? 14 : 7)}l${s * 10} -7M${x + s * (er - 3)} ${ey - (evil ? 15 : 13)}l${s * 7} -9`, '#2b1a16', 4));
    }
    const by = ey - eh - 17;
    if (mood === 'evil') t.push(L(`M${x - s * 21} ${by + 17}Q${x + s * 6} ${by - 4} ${x + s * 27} ${by - 7}`, brow, bw));
    else t.push(L(`M${x - s * 17} ${by + 2}Q${x + s * 3} ${by - 10} ${x + s * 20} ${by + 4}`, brow, bw));
    if (old) t.push(L(`M${x + s * 27} ${ey + 1}l${s * 11} -5M${x + s * 27} ${ey + 9}l${s * 11} 3`, ln, 3.2, .55), L(`M${x - s * 10} ${ey + 29}Q${x} ${ey + 34} ${x + s * 13} ${ey + 27}`, ln, 3.2, .45));
  }
  const nw = o.nose || 9;
  t.push(L(`M${dx + 3 - nw} 38Q${dx + 4} ${mood === 'evil' ? 51 : 47} ${dx + 5 + nw} 37`, ln, 4.5));
  if (old) t.push(L(`M${dx - 30} 46Q${dx - 40} 56 ${dx - 40} 68M${dx + 36} 46Q${dx + 46} 56 ${dx + 45} 68`, ln, 3.4, .5));
  const my = o.my || 66, lip = o.lip;
  if (mood === 'evil') t.push(lip ? F(`M${dx - 23} ${my + 6}Q${dx} ${my - 5} ${dx + 5} ${my}Q${dx + 16} ${my - 6} ${dx + 32} ${my - 9}Q${dx + 16} ${my + 18} ${dx - 23} ${my + 6}Z`, lip) : '', L(`M${dx - 24} ${my + 6}Q${dx + 10} ${my + 9} ${dx + 33} ${my - 10}`, '#5a1a28', 5));
  else if (smile > 1) { const m = 24 * (o.mw || 1), d = `M${dx - m} ${my - 6}Q${dx + 2} ${my + 1} ${dx + m + 4} ${my - 6}Q${dx + m - 2} ${my + 22} ${dx + 2} ${my + 23}Q${dx - m + 4} ${my + 22} ${dx - m} ${my - 6}Z`; const id = 'k' + (++n); t.push(`<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})">${F(d, '#7c2230')}<rect x="${dx - m}" y="${my - 10}" width="${m * 2 + 8}" height="15" fill="#fffaf0"/>${E(dx + 2, my + 22, 14, 9, '#ea7d78')}</g>`, L(d, lip || '#6b2028', lip ? 5 : 4)); }
  else t.push(lip ? F(`M${dx - 20} ${my}Q${dx - 5} ${my - 7} ${dx + 2} ${my - 2}Q${dx + 9} ${my - 7} ${dx + 24} ${my}Q${dx + 2} ${my + 21} ${dx - 20} ${my}Z`, lip) : '', L(`M${dx - 24} ${my - 2}Q${dx + 2} ${my + 17} ${dx + 28} ${my - 2}`, '#6b2a28', 5));
  return t.join('');
}
// tudung: bahagian luar, muka, kemudian lilitan bawah dagu
function tudung(c, f, o = {}) {
  const { w = 118, top = -132, drop = 250, sh = 150, inner = dark(c, .4), extra = '', fw = 84, fh = 102 } = o;
  const d = `M0 ${top}C${w * .85} ${top} ${w * 1.08} -50 ${w} 20C${w * .96} 70 ${w * .85} 95 ${sh * .8} 130C${sh * 1.1} 165 ${sh * 1.08} ${drop * .8} ${sh * .72} ${drop * .92}Q20 ${drop * 1.12} ${-sh * .72} ${drop * .92}C${-sh * 1.08} ${drop * .8} ${-sh * 1.1} 165 ${-sh * .8} 130C${-w * .85} 95 ${-w * .96} 70 ${-w} 20C${-w * 1.08} -50 ${-w * .85} ${top} 0 ${top}Z`;
  const ln = dark(c, .4), id = 'k' + (++n), op = `M${-fw} 4C${-fw} ${-fh * 1.12} ${fw} ${-fh * 1.12} ${fw} 4C${fw} ${fh * .7} ${fw * .5} ${fh} 0 ${fh}C${-fw * .5} ${fh} ${-fw} ${fh * .7} ${-fw} 4Z`;
  return S(d, c, { extra: extra + L(`M${-w * .5} 118Q0 190 ${w * .95} 128M${-w * .75} 128Q-10 235 ${sh * .85} 175M${w * .75} -70Q${w * .98} -10 ${w * .8} 60`, ln, 4.5, .55) })
    + `<clipPath id="${id}"><path d="${op}"/></clipPath><g clip-path="url(#${id})">${f}${L(op, inner, 26, .95)}${L(op, '#2a1430', 40, .12)}</g>` + L(op, dark(c, .55), 4.5)
    + S(`M${-fw * .93} 50C${-fw * .6} ${fh * 1.0} ${fw * .5} ${fh * 1.02} ${fw * .95} 44C${fw * 1.12} 80 ${fw * .7} 142 ${fw * .1} 146C${-fw * .7} 146 ${-fw * 1.12} 90 ${-fw * .93} 50Z`, c, { extra: L(`M${-fw * .85} 82Q0 142 ${fw * .92} 74M${-fw * .6} 116Q0 146 ${fw * .7} 106`, ln, 4, .5) });
}
// jubah / baju labuh
const robe = (sh, hem, top, bot, waist = sh * .92) => `M${-sh * .35} ${top}C${-sh * .8} ${top + 8} ${-sh} ${top + 24} ${-sh} ${top + 70}C${-waist} ${top + 200} ${-waist} ${(top + bot) / 2} ${-hem} ${bot}Q0 ${bot + 26} ${hem} ${bot}C${waist} ${(top + bot) / 2} ${waist} ${top + 200} ${sh} ${top + 70}C${sh} ${top + 24} ${sh * .8} ${top + 8} ${sh * .35} ${top}Z`;
const shoe = (x, c, s = 1, k = 1) => G(x, 0, S('M-34 -36C-40 -14 -42 0 -38 2L48 2C56 -8 44 -24 22 -30L14 -44Z', c, { sx: -5, sy: -4, lw: 4.5 }) + L('M-38 -4L50 -4', dark(c, .6), 6), 0, k).replace('scale(' + k + ')', `scale(${s * k} ${k})`);
function buku(c, w = 74, h = 100) { // buku tertutup, tengah di (0,0)
  return S(`M${-w / 2} ${-h / 2}h${w}q6 0 6 6v${h - 12}q0 6 -6 6h${-w}Z`, c, { sx: -4, sy: -3 }) + F(`M${-w / 2 + 3} ${-h / 2 + 3}h9v${h - 6}h-9Z`, dark(c, .35)) + L(`M${-w / 2 + 22} ${-h / 2 + 14}h${w - 34}v${h - 28}h${-w + 34}Z`, '#f3cf7a', 3);
}
module.exports = { mix, dark, light, S, L, F, E, G, EP, limb, hand, face, facePath, tudung, robe, shoe, buku };
