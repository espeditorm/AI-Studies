"""Peças de som sintetizado. T = Trilha(segundos); T.put(tempo, sinal, volume, lado); T.salvar(arquivo)"""
import wave, numpy as np
SR = 44100; rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def band(d, lo, hi):
    n = int(d * SR); X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-(np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / np.log(hi / lo) * 1.6) ** 2); s = np.fft.irfft(X, n); return s / np.abs(s).max()
def bell(f, d=1.8): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3.2), (2.0, .35, 5), (3.01, .18, 8), (5.4, .07, 14))) * np.minimum(1, t / .003)
def pad(fs, d, a=.8, b=1.2): t = tt(d); return sum(np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * .23 * t + i)) + .35 * np.sin(4 * np.pi * f * t * 1.002) for i, f in enumerate(fs)) / len(fs) * np.minimum(1, t / a) * np.minimum(1, (d - t) / b)
def swish(d, lo, hi): return band(d, lo, hi) * np.sin(np.pi * tt(d) / d) ** 2
def gota(f=1000., sobe=2600.): t = tt(.16); return np.sin(2 * np.pi * (f * t + sobe * t * t)) * np.exp(-t * 34) * np.minimum(1, t / .002)
def toque(f=180., k=45., d=.2): t = tt(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t) + .25 * rng.standard_normal(len(t)) * np.exp(-t * 200)) * np.exp(-t * k)
class Trilha:
    def __init__(s, d): s.d = d; s.t = tt(d); s.o = np.zeros((len(s.t), 2))
    def put(s, t, x, v, lado=0.):
        i = int(t * SR); x = x[:len(s.o) - i]; s.o[i:i + len(x)] += x[:, None] * v * np.array([np.cos((lado + 1) * np.pi / 4), np.sin((lado + 1) * np.pi / 4)])
    def fundo(s, lo, hi, v, r=.3, env=1.):
        for c in (0, 1): s.o[:, c] += band(s.d, lo, hi)[:len(s.t)] * v * env * (.65 + .35 * np.sin(2 * np.pi * r * s.t + c * 1.3))
    def salvar(s, p, pico=.7):
        w = np.zeros_like(s.o)
        for d, a in ((.043, .30), (.071, .24), (.113, .18), (.171, .12), (.239, .08)): k = int(d * SR); w[k:, 0] += s.o[:-k, 1] * a; w[k:, 1] += s.o[:-k, 0] * a
        o = (s.o + w) * np.minimum(1, np.minimum(s.t / .2, (s.d - s.t) / .4))[:, None]; o *= pico / np.abs(o).max(); f = wave.open(p, 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((o * 32767).astype('<i2').tobytes()); f.close()
