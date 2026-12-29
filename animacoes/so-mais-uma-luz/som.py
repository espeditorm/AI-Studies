import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.claude/skills/filme-3d/scripts"))
from trilha import *
T = Trilha(12.6); t = T.t; tela = np.clip((t - 1.15) / .1, 0, 1) * (t < 7.9)
T.fundo(150, 600, .05, .2); T.fundo(3800, 5200, .020, 6.5, .5 + .5 * np.sign(np.sin(2 * np.pi * .8 * t)))           # brisa e grilos
voo = (t < 7.05) + (t > 9.75) * np.clip((12.6 - t) / 2.4, 0, 1); f = band(12.6, 180, 900) * np.maximum(0, np.sin(2 * np.pi * 10.6 * t)) ** 2; T.put(0, f * voo, .10)      # asas
T.put(0, (np.sin(2 * np.pi * 120 * t) + .4 * np.sin(2 * np.pi * 240 * t) + .15 * np.sin(2 * np.pi * 3960 * t)) * tela, .028)      # zumbido da tela
for a, fr in ((1.15, 880), (1.27, 1318.5)): T.put(a, bell(fr, 1.), .13)
for a in (4.55, 5.25, 6.6): T.put(a, toque(420, 60), .20, .1)                    # testa no vidro
for a in (4.85, 5.42): T.put(a, bell(1568, .7), .10); T.put(a + .08, bell(2093, .7), .08)
for a in (7.02, 7.35, 7.68): T.put(a, toque(330, 14, .3), .16); 
T.put(7.88, np.sin(2 * np.pi * np.cumsum(620 * np.exp(-tt(.5) * 5)) / SR) * np.exp(-tt(.5) * 5), .20)       # apaga
T.put(8.6, pad([196, 246.9, 293.7, 392], 4.0, 1.4, 1.), .15)
for a, fr in ((8.75, 587.3), (9.3, 784), (9.9, 987.8), (10.5, 1174.7), (11.2, 1568)): T.put(a, bell(fr, 2.2), .10, .3)
T.salvar(sys.argv[1])
