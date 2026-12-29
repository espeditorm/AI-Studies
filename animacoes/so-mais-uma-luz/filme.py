"""Só mais uma luz: uma mariposa troca a lua do céu pela lua da tela, até acabar a bateria. 12 s, 3 planos."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../.claude/skills/filme-3d/scripts'))
from kit import *
CUT1, CUT2, OFF, END = 3.4, 7.0, 7.9, 12.6
Mat.fog = ((.012, .030, .060), 6., .045)
S, cam = start(); S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .55; S.cycles.diffuse_bounces = 1; S.cycles.max_bounces = 3; S.cycles.transparent_max_bounces = 12
class Tree(Mat):
    def __init__(s, t): s.t, s.N = t, t.nodes
def on(t):                                          # a tela: acende, avisa, pisca e morre
    if t < 1.15: return 0.
    x = ss(1.15, 1.35, t); return x * (1 - .75 * (.12 > abs(t - 7.35)) - .75 * (.10 > abs(t - 7.68))) * (0 if t > OFF else 1)
# ===== CÉU =====
W = bpy.data.worlds.new('ceu'); S.world = W; W.use_nodes = True; w = Tree(W.node_tree); bg = w.N['Background']; sep = w.node('ShaderNodeSeparateXYZ'); w.t.links.new(w.coord('Generated'), sep.inputs[0])
f = w.n('EXPONENT', w.n('MULTIPLY', w.n('MAXIMUM', sep.outputs[2], 0.), -4.)); w.put(bg.inputs[0], w.mix(f, (.004, .009, .030), (.025, .070, .125))); bg.inputs[1].default_value = 1.; W.cycles.sampling_method = 'NONE'
V, F_ = [], []
for i in range(520):
    a = rnd(i, 1) * math.pi; el = .04 + rnd(i, 2) * 1.2; d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * 95; r = .05 + .13 * rnd(i, 3) ** 5; u = d.orthogonal().normalized() * r; v = d.normalized().cross(u); k = len(V); V += [d + u, d + v, d - u, d - v]; F_.append((k, k + 1, k + 2, k + 3))
stars = mesh('estrelas', V, F_, glow('estrelas', (.85, .9, 1), 2.2))
mm = Mat('lua', (0, 0, 0), 1., fog=False); mm.set('Emission Color', mm.mix(mm.n('MULTIPLY', mm.n('SUBTRACT', mm.noise(.30, 5), .42), 3.5), (.62, .50, .34), (1., .90, .68))); mm.set('Emission Strength', 1.45)
moon = ball('lua', 5.6, mm.m, 64); refl = ball('lua no vidro', 5.6, mm.m, 48); refl.visible_camera = False
for o in (stars, moon, refl): o.visible_diffuse = o.visible_shadow = False
# ===== CAMPO =====
def gh(x, y): return .16 * mn.noise(Vector((x * .30, y * .30, 2))) + .03 * mn.noise(Vector((x * 1.6, y * 1.6, 7))) + max(0, math.hypot(x, y) - 9) * .06
G = 90; gx = [math.copysign(abs(i / G * 2 - 1) ** 2, i / G * 2 - 1) * 45 for i in range(G + 1)]
mesh('chao', [(x, y, gh(x, y)) for y in gx for x in gx], [(j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i) for j in range(G) for i in range(G)], Mat('terra', (.018, .030, .020), .95).m)
gm = Mat('capim', (.06, .16, .10), .55); gu = gm.node('ShaderNodeSeparateXYZ'); gm.t.links.new(gm.coord('UV'), gu.inputs[0]); gm.set('Base Color', gm.mix(gu.outputs[1], (.012, .035, .022), (.14, .32, .17)))
GB = []
def field(name, n, r0, r1, h0, h1, seed):
    P, F, uv, B, K = [], [], [], [], []
    for i in range(n):
        a = rnd(i, seed) * math.tau; d = r0 + (r1 - r0) * rnd(i, seed + 1) ** .7; x, y = d * math.cos(a), d * math.sin(a)
        if y < -1.2 and abs(x - .1) < .5 + .16 * -y or y < -3.2: continue
        if abs(x) < .45 and abs(y) < .16: continue
        h = h0 + (h1 - h0) * rnd(i, seed + 2) ** 2; h *= .55 if (abs(x) < .8 and -1.2 < y < .1) else 1; b = rnd(i, seed + 3) * math.tau; bend = h * (.18 + .45 * rnd(i, seed + 4)); wd = .006 + .009 * rnd(i, seed + 5); z = gh(x, y) - .02; k = len(P); s = Vector((-math.sin(b), math.cos(b), 0))
        for j, q in enumerate((0, .4, .75, 1)):
            c = Vector((x + math.cos(b) * bend * q * q, y + math.sin(b) * bend * q * q, z + h * q * (1 - .15 * q)))
            for sd in ((-1, 1) if j < 3 else (0,)): P.append(c + s * sd * wd * (1 - q * .6)); uv.append((0, q)); B.append(q * q * h); K.append((x, y))
        F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 6)]
    o = mesh(name, P, F, gm.m, uv); GB.append((o, np.array([p[:] for p in P]), np.array(B), np.array(K)))
field('capim perto', 5200, .15, 5., .16, .62, 11); field('capim longe', 5200, 4.5, 15, .5, 1.1, 41)
dots = []                                           # dentes-de-leão
for i, (x, y, h) in enumerate(((-.95, .30, .86), (-1.25, -.25, .60), (1.05, .55, 1.0), (.88, -.35, .50), (-.72, 1.1, 1.05))):
    tube('haste', np.array([(x + .05 * math.sin(q * 2 + i), y, gh(x, y) + h * q) for q in np.linspace(0, 1, 9)]), np.full(9, .009), gm.m, 6); p = pom('dente de leao', .085, Mat(f'pluma{i}', (.62, .68, .74), .9, Sheen_Weight=.5).m, 420); p.location = (x + .05 * math.sin(2 + i), y, gh(x, y) + h + .04)
# ===== CELULAR =====
PH = Matrix.Translation((0, 0, .80)) @ Matrix.Rotation(math.radians(-9), 4, 'X') @ Matrix.Rotation(math.radians(-5), 4, 'Y'); case = rbox('celular', (.86, .085, 1.74), .040, Mat('metal', (.10, .11, .13), .28, Metallic=.9).m, 5); case.matrix_world = PH
sm = Mat('tela', (.003, .004, .006), .035, fog=False, Coat_Weight=1., Coat_Roughness=.01); sm.set('Specular IOR Level', .9); uv = sm.node('ShaderNodeSeparateXYZ'); sm.t.links.new(sm.coord('UV'), uv.inputs[0]); X, Y = uv.outputs[0], uv.outputs[1]      # u -.5..5, v -1..1
def val(m): q = m.node('ShaderNodeValue'); return q.outputs[0]
def disc(cx, cy, r, soft=.012):
    d = sm.n('SQRT', sm.n('ADD', sm.n('POWER', sm.n('SUBTRACT', X, cx), 2.), sm.n('POWER', sm.n('SUBTRACT', Y, cy), 2.))); q = sm.node('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; sm.put(q.inputs[0], d); sm.put(q.inputs[1], sm.n('ADD', r, soft) if not isinstance(r, float) else r + soft); sm.put(q.inputs[2], r); return q.outputs[0]
def rect(cx, cy, a, b):
    k = lambda p, c, l: sm.n('LESS_THAN', sm.n('ABSOLUTE', sm.n('SUBTRACT', p, c)), l); return sm.n('MULTIPLY', k(X, cx, a), k(Y, cy, b))
pw, low, like = val(sm), val(sm), val(sm)
c = sm.mix(sm.n('MULTIPLY', sm.n('ADD', Y, 1.), .5), (.10, .24, .62), (.02, .05, .20)); c = sm.mix(disc(0., .18, .30, .10), c, (.35, .55, 1.)); c = sm.mix(disc(0., .18, .27), c, sm.mix(sm.n('MULTIPLY', sm.n('SUBTRACT', sm.noise(5., 4), .45), 4.), (.62, .74, .95), (.95, .98, 1.)))
heart = sm.n('MAXIMUM', sm.n('MAXIMUM', disc(-.048, -.50, sm.n('MULTIPLY', like, .062)), disc(.048, -.50, sm.n('MULTIPLY', like, .062))), sm.n('LESS_THAN', sm.n('ADD', sm.n('ABSOLUTE', X), sm.n('ABSOLUTE', sm.n('ADD', Y, .575))), sm.n('MULTIPLY', like, .098))); c = sm.mix(heart, c, (1., .05, .09))
for i, l in enumerate((.17, .24)): c = sm.mix(rect(0., -.72 - i * .055, l * .8, .011), c, (.55, .68, .95))
bat = sm.n('MAXIMUM', sm.n('SUBTRACT', rect(0., -.62, .15, .085), rect(0., -.62, .13, .066)), sm.n('MAXIMUM', rect(.165, -.62, .015, .035), rect(-.095, -.62, .022, .05))); c = sm.mix(low, c, sm.mix(bat, (.010, .004, .006), (1., .03, .02)))
sm.set('Emission Color', c); sm.set('Emission Strength', pw)
def rr(w_, h_, r, n=10): return [(sx * (w_ - r) + r * math.cos(a), sz * (h_ - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))]
o_ = rr(.395, .835, .055); scr = mesh('tela', [(x, -.0435, z) for x, z in o_], [tuple(range(len(o_)))[::-1]], sm.m, [(x / .79, z / .835 * 1.05) for x, z in o_], smooth=False); scr.matrix_world = PH
# ===== MARIPOSA (frente = -y) =====
root = bpy.data.objects.new('mariposa', None); bpy.context.collection.objects.link(root)
fur = Mat('pelo', (.80, .66, .46), .95, Sheen_Weight=.7).m; fur2 = Mat('pelo escuro', (.42, .25, .13), .95, Sheen_Weight=.6).m; eye = Mat('olho', (.006, .006, .010), .05, Coat_Weight=1.).m
def par(o, loc=(0, 0, 0), sc=(1, 1, 1), p=None): o.parent = p or root; o.location = loc; o.scale = sc; return o
par(pom('torax', .135, fur, 1500), (0, 0, 0), (1, 1.05, .95)); head = bpy.data.objects.new('cabeca', None); bpy.context.collection.objects.link(head); par(head, (0, -.145, .035))
for i, (y, r) in enumerate(((.13, .115), (.215, .10), (.29, .082), (.35, .06))): par(pom(f'abd{i}', r, fur2 if i % 2 else fur, 800), (0, y, -.02 - .03 * i))
par(pom('cara', .095, fur, 900), p=head); lids = []
for s in (-1, 1): par(ball('olho', .056, eye, 32), (s * .058, -.058, .012), p=head)
for s in (-1, 1):
    A = curve([(s * .03, -.04, .075), (s * .09, -.12, .17), (s * .19, -.17, .22), (s * .29, -.17, .20)], 16); par(tube('antena', A, np.linspace(.007, .003, 16), fur2, 6), p=head)
    for j in range(3, 15):
        for q in (-1, 1): L = .055 * math.sin((j - 2) / 13 * math.pi) + .012; d = Vector((s * .35, q * .8, -.35)).normalized() * L; par(tube('pente', np.array([A[j], A[j] + np.array(d)]), np.array([.0032, .0015]), fur2, 4), p=head)
wgm = Mat('asa', (.6, .45, .3), .7, Sheen_Weight=.5); q = wgm.node('ShaderNodeSeparateXYZ'); wgm.t.links.new(wgm.coord('UV'), q.inputs[0]); u_, v_ = q.outputs[0], q.outputs[1]
def md(cx, cy, ax=1., ay=1.): return wgm.n('SQRT', wgm.n('ADD', wgm.n('POWER', wgm.n('MULTIPLY', wgm.n('SUBTRACT', u_, cx), ax), 2.), wgm.n('POWER', wgm.n('MULTIPLY', wgm.n('SUBTRACT', v_, cy), ay), 2.)))
wb = wgm.mix(wgm.n('MULTIPLY', wgm.noise(9, 4), .9), (.42, .25, .13), (.86, .70, .47)); wb = wgm.mix(wgm.n('GREATER_THAN', wgm.n('ADD', u_, wgm.n('MULTIPLY', wgm.n('SINE', wgm.n('MULTIPLY', v_, 22.)), .012)), .88), wb, (.24, .12, .07))
E0 = md(.60, .48, 1.5, 1.)
for r, col in ((.20, (.20, .09, .05)), (.165, (.95, .62, .22)), (.105, (.03, .05, .14)), (.045, (.85, .92, 1.))): wb = wgm.mix(wgm.n('LESS_THAN', E0, r), wb, col)
wgm.set('Base Color', wb); wgm.set('Emission Color', wb); wgm.set('Emission Strength', .02)
def wing(L, fr, bk, s):
    n, m = 18, 10; P, uv = [], []
    for i in range(n + 1):
        a = i / n
        for j in range(m + 1): b = j / m; y = fr(a) * (1 - b) + bk(a) * b; P.append((s * (L * a), y, .03 * math.sin(math.pi * a) + .015 * math.sin(b * 9) * a)); uv.append((a, b))
    return mesh('asa', P, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], wgm.m, uv)
wings = []
for s in (-1, 1):
    wings.append((wing(.66, lambda a: -.03 - .30 * a ** .8 + .13 * a ** 6, lambda a: .06 + .20 * math.sin(a * 2.4) - .17 * a ** 4, s), s, 0)); wings.append((wing(.44, lambda a: .04 + .02 * a + .16 * a ** 5, lambda a: .14 + .36 * math.sin(a * 2.2) ** .8 - .12 * a ** 5, s), s, 1))
for o, s, k in wings: par(o, (s * .07, .02 + .06 * k, .035 - .02 * k))
legs = [par(tube('pata', curve([(s * .05, y, -.09), (s * .11, y - .05, -.13), (s * .10, y - .12, -.19)], 7), np.linspace(.009, .004, 7), fur2, 5)) for s in (-1, 1) for y in (-.06, .02)]
# ===== LUZ =====
key = light('AREA', 'tela', 0, (.42, .62, 1), size=.75); aim(key, PH @ Vector((0, -.12, .1)), PH @ Vector((0, -2, .1)), 0)
sun = light('SUN', 'luar', 1.1, (1, .84, .60)); sun.data.angle = .04; fill = light('AREA', 'azul', 14, (.32, .50, 1), size=4.); aim(fill, (-3.5, -3.5, 3), (0, 0, .8)); rim = light('AREA', 'recorte', 26, (1, .78, .50), size=1.6); redl = light('POINT', 'alerta', 0, (1, .05, .03), PH @ Vector((0, -.45, -.4)), shadow_soft_size=.2)
for l in (key, fill, rim, redl): l.visible_glossy = l.visible_camera = False
spores = Flakes(260, [(-3, -3.4, .1), (3, 5, 3.4)], glow('poeira', (.75, .85, 1), .8), .0065, (.05, -.02, .05)); spores.o.visible_shadow = False
# ===== ATUAÇÃO =====
P1 = [(0, (-1.9, 4.2, 2.35)), (.7, (-1.0, 3.2, 2.70)), (1.4, (-.25, 2.0, 2.78)), (2.1, (.55, .7, 2.55)), (2.8, (.62, -.55, 1.95)), (3.4, (.30, -.85, 1.45))]
P2 = [(3.4, (.52, -1.05, 1.42)), (4.1, (.12, -.72, 1.20)), (4.55, (.05, -.34, 1.10)), (4.8, (.10, -.60, 1.16)), (5.25, (-.05, -.33, 1.04)), (5.55, (-.10, -.62, 1.10)), (6.2, (.10, -.50, 1.16)), (6.6, (.0, -.325, 1.08)), (7.0, (.0, -.33, 1.08))]
P3 = [(7.0, (0, -.36, 1.02)), (8.0, (0, -.33, 1.02)), (9.55, (0, -.33, 1.02)), (9.8, (0, -.36, .99)), (10.3, (.10, -.55, 1.45)), (11.0, (.35, .35, 2.15)), (11.8, (.62, 2.6, 3.05)), (12.6, (.95, 5.4, 4.0))]
def path(P, t):
    T = [p[0] for p in P]; k = max(0, min(len(P) - 2, sum(t >= x for x in T) - 1)); u = clamp((t - T[k]) / (T[k + 1] - T[k])); g = lambda i: np.array(P[max(0, min(len(P) - 1, i))][1], float)
    a, b, c_, d = g(k - 1), g(k), g(k + 1), g(k + 2); return .5 * (2 * b + (c_ - a) * u + (2 * a - 5 * b + 4 * c_ - d) * u * u + (3 * b - a - 3 * c_ + d) * u ** 3)
def pose(t):
    sh = 0 if t < CUT1 - 1e-6 else 1 if t < CUT2 - 1e-6 else 2; P = (P1, P2, P3)[sh]; p = Vector(path(P, t)); vel = Vector(path(P, t + .05)) - Vector(path(P, t - .05)); sit = ss(7.0, 7.2, t) * ss(9.85, 9.6, t) if sh == 2 else 0
    fl = math.sin(t * math.tau * 5.3); p.z += .022 * -math.cos(t * math.tau * 5.3) * (1 - sit); p += drift(t * 3, .05, 3) * (1 - sit)
    if sh == 0: yaw = math.atan2(vel.x, -vel.y); pit = .15
    elif sh == 1: yaw = math.pi - .25 * math.sin(t * 2.1); pit = .28                       # de frente para a tela
    else: yaw = lerp(math.pi, math.pi + .001, 0) if t < 9.6 else math.pi - .1 * ss(9.6, 10.3, t); pit = .30 + .9 * sit
    look = ss(8.55, 9.05, t) if sh == 2 else 0
    root.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pit * (1 if sh else .5), 4, 'X') @ Matrix.Rotation(clamp(vel.x * -.9, -.4, .4) * (1 - sit), 4, 'Y')
    bob = .10 * math.sin(t * 2.3); head.rotation_euler = (bob * .4 - .75 * look * ss(10.6, 9.8, t), 0, .55 * look * ss(10.6, 9.8, t) + bob)
    rest = math.radians(8 + 4 * math.sin(t * 2.0))
    for o, s, k in wings: f_ = math.sin(t * math.tau * 5.3 - .5 * k); a = lerp(math.radians(14 + 50 * f_), rest, sit); o.rotation_euler = (0, -s * a, s * (-.10 + .30 * sit * (1 - k)) + s * .12 * math.cos(t * math.tau * 5.3) * (1 - sit))
    o1 = on(t); lw = ss(6.95, 7.0, t); pw.default_value = (.85 if lw < .5 else 1.5) * o1; low.default_value = lw; like.default_value = max(-.02, -.02 + 1.02 * ss(4.7, 4.9, t) * (1 + .35 * math.exp(-((t - 4.92) / .07) ** 2)) + .35 * math.exp(-((t - 5.45) / .08) ** 2)) if t > 4.7 else -.02
    key.data.energy = (110, 75, 0)[sh] * o1 * (1 - lw); redl.data.energy = 16 * o1 * lw
    wake = ss(8.0, 9.4, t)                          # os olhos se acostumam com o escuro
    sun.data.energy = (3.6, 2.4, 1.6 + 4.4 * wake)[sh]; fill.data.energy = (70, 60, 40 + 60 * wake)[sh]; rim.data.energy = (95, 80, 36 + 110 * wake)[sh]
    gust = lambda K: np.sin(t * 1.5 + K[:, 0] * 1.4 + K[:, 1] * .8) * .10 + np.sin(t * 3.7 + K[:, 0] * 4) * .03
    for o, P0, B, K in GB: Q = P0.copy(); q = gust(K) * B; Q[:, 0] += q; Q[:, 1] += q * .3; move(o, Q)
    if sh == 0: e = ss(-.8, 3.8, t); eye_ = Vector((-.55 + .35 * e, -5.6 + .7 * e, .95 + .15 * e)); at = Vector((.05, 0, 1.55)); lens = 34; fs = 3.; fc = Vector((0, -.05, 1)).lerp(p, .5); mp = Vector((-9.5, 70, 31))
    elif sh == 1: e = ss(2.8, 7.4, t); eye_ = Vector((1.42 - .16 * e, -2.30 + .12 * e, 1.40)); at = Vector((-.02, -.18, 1.08)); lens = 40; fs = 3.2; fc = p; mp = Vector((-40, 70, 10))
    else:
        e = ss(9.7, 12.2, t); e0 = ss(6.6, 9.8, t); eye_ = Vector((.62 - .30 * e0, -3.0 - .35 * e0 - .5 * e, 1.25 - .10 * e)); at = Vector((.02 + .25 * e, -.1, 1.02 + 1.12 * e)); lens = 40 - 8 * e; fs = 3.2; fc = Vector((0, -.2, 1.02)).lerp(p, e); mp = Vector((15, 70, 34))
    moon.location = mp; eye_ += drift(t, .012, sh * 5); aim(cam, eye_, at); cam.data.lens = lens; cam.data.sensor_height = 36; cam.data.dof.focus_distance = max(.5, (fc - eye_).dot((at - eye_).normalized())); cam.data.dof.aperture_fstop = fs
    n = (PH.to_3x3() @ Vector((0, -1, 0))).normalized(); hit = PH @ Vector((-.17, -.044, .50)); d = (hit - eye_).normalized(); refl.location = hit + (d - 2 * d.dot(n) * n) * 72; refl.hide_render = sh != 2 or t < OFF; refl.scale = (.72,) * 3
    aim(sun, Vector((mp.x * .1, 7, 4.)), (0, 0, .8)); aim(rim, p + Vector((-.9 if mp.x < 0 else .9, 1.5, 1.3)), p); spores.set(t + 20, eye_, p, .25)
def lerp(a, b, k): return a + (b - a) * k
if __name__ == '__main__': run(pose, END)
