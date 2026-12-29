import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.claude/skills/filme-3d/scripts"))
from trilha import *
T = Trilha(13.4); t = T.t
T.fundo(110, 420, .12, .17); T.fundo(600, 1500, .025, .41)                       # vento no lixão
st = .17
for k in range(-8, 14):                                                          # passos: o pé pousa quando q é inteiro
    for i in (0, 1):
        a = ((k - i * .5) * 2 * st + 1.45) / .50
        if 0 < a < 3.35: T.put(a, toque(210 + 40 * i, 38), .13, -.4 + a * .2); T.put(a, swish(.12, 1200, 4000), .05); T.put(a + .09, toque(1250, 60, .1), .03)
for i in range(4): T.put(4.02 + i * .22, swish(.17, 1800, 5200) * (np.sin(2 * np.pi * 70 * tt(.17)) > 0), .12)      # rosca
T.put(4.85, bell(1046.5, .8), .10); T.put(6.03, toque(95, 22, .35), .30); T.put(6.03, swish(.25, 400, 1800), .10)
T.put(6.12, np.sin(2 * np.pi * np.cumsum(520 * np.exp(-tt(.6) * 4)) / SR) * np.exp(-tt(.6) * 4), .10)
for i in range(40): T.put(6.95 + rng.random() * .95, gota(700 + 1300 * rng.random()), .03 + .04 * rng.random(), .2)
T.put(6.9, swish(1.1, 1500, 6000), .07); T.put(8.15, swish(.7, 150, 700), .10)
for i in range(16): T.put(8.75 + i * .13, toque(300 + 34 * i, 40, .12), .055)     # o tronco torce e sobe
esc = [392, 440, 493.9, 587.3, 659.3, 784, 880, 987.8, 1174.7, 1318.5, 1568, 1760]
for i in range(30): T.put(10.05 + i * .055, bell(esc[(i * 5) % 12], 1.6), .035 + .001 * i, rng.random() * 1.4 - .7)      # lâmpadas acendem
T.put(9.9, pad([98, 196, 246.9, 293.7, 392], 3.5, 1.0, .8), .20)
for a, fr in ((12.1, 784), (12.22, 987.8), (12.36, 1174.7), (12.6, 1568)): T.put(a, bell(fr, 1.5), .13)
T.salvar(sys.argv[1])
