"""Bunyi video perkenalan. Guna: node perkenalan.js json masa.json; python bunyi_kenal.py masa.json <keluar.wav>"""
import sys, os, json
M = json.load(open(sys.argv[1])); os.environ['SAAT'] = str(M['DUR'])
import bunyi as b, numpy as np
from bunyi import C, F_, G_, Am, E_, A, A2, letak, lagu, sapu, plop, denting, marimba, SR
fx, vo = b.fx, b.vo; K = os.environ.get('KENAL') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../aset/kenal')
lagu(0, 3.0, 118, (C, G_), [(60, .5), (64, .5), (67, .5), (72, 1), (71, .5), (72, .5), (76, 1.5)], 'ramai', 1.1)
ST = [('tenang', 96, (C, Am, F_, G_), A2), ('riang', 104, (C, F_, G_, C), A + A2), ('riang', 98, (F_, G_, C, Am), A2), ('riang', 112, (C, Am, F_, G_), A), ('riang', 116, (C, F_, C, G_), A2 + A), ('riang', 108, (F_, C, G_, C), A), ('riang', 120, (C, F_, G_, C), A + A2), ('licik', 90, (Am, E_), [(0, 4)]), ('ramai', 122, (C, F_, G_, C), A)]
for g, (s, bpm, kod, mel) in zip(M['G'], ST):
    e = g['t1'] if g is not M['G'][-1] else M['DUR'] - .4
    lagu(g['t0'], e, bpm, kod, mel, s, .8); letak(fx, sapu(), g['t0'] - .3, .3)
    for i in g['ids']:
        d = g['d'][str(i)]; letak(vo, b.ambil(f'{i:02d}', K), d['cakap'])
        if i != 99:
            letak(fx, plop(), d['cakap'] - .1, .22)
            for t in np.arange(d['masuk'], d['masuk'] + .6, .22 if i > 1 else 9): letak(fx, b.lp(b.R.randn(1500), 1100) * np.exp(-np.arange(1500) / 260), t, .2)
        if i == 13: n = int(.09 * SR); letak(fx, b.hp(b.R.randn(n), 2500) * np.exp(-np.arange(n) / 700), d['cakap'] + .9 * (d['akhir'] - d['cakap']), .5)
    if len(g['ids']) > 1 and s != 'licik': denting(g['d'][str(g['ids'][-1])]['akhir'] + .12, .06)
for t in (.35, .95): letak(fx, plop(), t, .28)
b.adun(sys.argv[2])
