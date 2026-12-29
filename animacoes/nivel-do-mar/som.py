import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.claude/skills/filme-3d/scripts"))
from trilha import *
T = Trilha(12.4); t = T.t; sub = np.clip((t - 7.95) / .25, 0, 1)
T.fundo(60, 240, .20, .13, 1 + .6 * sub); T.fundo(400, 1800, .09, .45, (1 - sub) * (.4 + .6 * t / 8)); T.fundo(90, 420, .16, .31, sub)      # mar, água na sala, submerso
for i in range(8): T.put(i + .2, toque(1500 if i % 2 else 1150, 110, .08), .09, -.5)          # relógio
for i in range(38): a = 8. * rng.random() ** .8; T.put(a, gota(500 + 900 * rng.random()), .02 + .05 * rng.random(), rng.random() * 1.4 - .7)
for a in (4.35, 5.45): T.put(a, toque(900, 50), .09)
T.put(6.0, rng.choice([-1., 1.], int(.35 * SR)) * (np.sin(2 * np.pi * 40 * tt(.35)) > 0) * np.exp(-tt(.35) * 3), .035, .7)       # abajur em curto
T.put(7.75, swish(.9, 200, 1500), .42)                                          # a água cobre a câmera
for i in range(46): a = 8.1 + 4 * rng.random(); T.put(a, gota(260 + 420 * rng.random(), 1200), .03 + .05 * rng.random(), rng.random() * 1.6 - .8)
T.put(8.7, pad([146.8, 220, 277.2, 370], 3.7, 1.0, .9), .17)
for k, (a, fr) in enumerate(((8.8, 554.4), (9.12, 740), (9.44, 880), (9.76, 1108.7), (10.4, 880), (10.72, 1108.7), (11.04, 1480), (11.75, 1174.7))): T.put(a, bell(fr, 1.8), .09, .3 * (-1) ** k)
T.salvar(sys.argv[1])
