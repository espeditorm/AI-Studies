"""python som_apocalipse.py saida.wav  -> trilha da versão em chamas, sincronizada com apocalipse.py"""
import sys, wave, numpy as np
SR, DUR = 44100, 15.417; N = int(SR * DUR); out = np.zeros((N, 2)); g = np.random.default_rng(3); T = np.arange(N) / SR
def put(t, s, vol, pan=0.):
    i = int(t * SR); s = s[:N - i]; out[i:i + len(s)] += s[:, None] * vol * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])
def band(n, lo, hi):
    X = np.fft.rfft(g.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-(np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / np.log(hi / lo) * 1.6) ** 2); s = np.fft.irfft(X, n); return s / np.abs(s).max()
def bell(f, d=1.8):
    t = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3.2), (2.0, .35, 5), (3.01, .18, 8), (5.4, .07, 14))) * np.minimum(1, t / .003)
def swish(d, lo, hi): n = int(d * SR); return band(n, lo, hi) * np.sin(np.pi * np.arange(n) / n) ** 2
for lo, hi, v, r in ((120, 420, .11, .31), (500, 1300, .028, .47)):           # vento
    for c in (0, 1): out[:, c] += band(N, lo, hi) * v * (.6 + .4 * np.sin(2 * np.pi * r * T + c * 1.1))
put(2.75, swish(.7, 900, 3200), .10, -.3)                                    # neve e lã quando ele se mexe
n = int(.38 * SR); t = np.arange(n) / SR; put(3.0, band(n, 500, 1700) * np.abs(np.sin(np.pi * 46 * t * (1 + t))) ** 14 * np.sin(np.pi * t / .38), .16, -.5)   # galho range
for k in range(5): put(3.42 + k / 2.9, swish(.30, 700, 2400), .055, -.6 + .15 * (k % 2))     # acenos
for t0, f in ((4.38, 1318.5), (4.75, 1760.)): put(t0, bell(f), .13, .5)       # o pinheirinho responde
scale = [2093, 1760, 1568, 1318.5, 1174.7, 1046.5, 880, 784, 659.3, 587.3, 523.3, 440, 392, 329.6, 261.6]
for i in range(15): put(6.1 + i * .085, bell(scale[i], 1.4), .055 + .002 * i, .6 - .04 * i)  # luz a luz, adormece
for t0, f, v in ((7.55, 523.3, .10), (7.95, 392., .09), (8.30, 329.6, .09), (8.30, 261.6, .08)): put(t0, bell(f, 2.6), v, .1)
for i in range(26):                                                          # gotas, cada vez mais juntas
    t0 = 9.8 + 3.6 * (i / 26) ** .7; f = 700 + 900 * g.random(); n = int(.16 * SR); t = np.arange(n) / SR; put(t0, np.sin(2 * np.pi * (f * t + 2600 * t * t)) * np.exp(-t * 34) * np.minimum(1, t / .002), .05 + .05 * g.random(), g.random() * 1.2 - .6)
n = int(3.4 * SR); put(10.6, band(n, 350, 1500) * np.sin(np.pi * np.arange(n) / n) ** 2 * (.6 + .4 * np.sin(np.arange(n) / SR * 21)), .09)   # agua correndo
heat = .55 + .45 * np.clip((T - 9.2) / 2.5, 0, 1)                                # o incêndio cresce quando ele derrete
for lo, hi, v, r_ in ((35, 110, .30, .23), (110, 420, .17, .61), (900, 3800, .030, 1.3)):   # ronco do fogo
    for c in (0, 1): out[:, c] += band(N, lo, hi) * v * heat * (.65 + .25 * np.sin(2 * np.pi * r_ * T + c * 1.7) + .10 * np.sin(2 * np.pi * r_ * 3.7 * T + c))
for i in range(420):                                                         # estalos de madeira
    t0 = DUR * g.random(); n = int((.004 + .022 * g.random() ** 3) * SR); put(t0, g.standard_normal(n) * np.exp(-np.arange(n) / n * 5), (.02 + .13 * g.random() ** 5) * (.6 + .4 * (t0 > 9.5)), g.random() * 1.8 - .9)
for t0, v in ((1.2, .20), (5.7, .22), (9.5, .34), (12.6, .22)):               # a lua racha ao longe
    n = int(2.2 * SR); u = np.arange(n) / SR; put(t0, (np.sin(2 * np.pi * (46 * u - 5 * u * u)) + .6 * band(n, 40, 160)) * np.exp(-u * 1.9) * np.minimum(1, u / .02), v)
for t0 in (10.9, 11.7, 12.3): put(t0, swish(1.1, 3000, 9000), .035, .1)       # chiado do vapor
for t0, f, v in ((13.7, 523.3, .09), (13.95, 659.3, .09), (14.2, 784., .09), (14.5, 1046.5, .10)): put(t0, bell(f, 1.9), v, .3)   # as luzinhas acendem
wet = np.zeros_like(out)                                                      # sala
for d, a in ((.043, .30), (.071, .24), (.113, .18), (.171, .12), (.239, .08)): k = int(d * SR); wet[k:, 0] += out[:-k, 1] * a; wet[k:, 1] += out[:-k, 0] * a
out = (out + wet) * np.minimum(1, np.minimum(T / .25, (DUR - T) / .35))[:, None]; out *= .7 / np.abs(out).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
