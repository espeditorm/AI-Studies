"""Plantou o que tinha: num deserto de lixo eletrônico, um regador-robô planta a própria lâmpada. 13 s, 3 planos."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../.claude/skills/filme-3d/scripts'))
from kit import *
CUT1, CUT2, END = 3.4, 8.0, 13.4
Mat.fog = ((.030, .085, .095), 5., .075)
S, cam = start(); S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .45; S.cycles.diffuse_bounces = 1; S.cycles.max_bounces = 3
V_ = Vector
def lerp(a, b, k): return a + (b - a) * k
def Rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
class Tree(Mat):
    def __init__(s, t): s.t, s.N = t, t.nodes
W = bpy.data.worlds.new('ceu'); S.world = W; W.use_nodes = True; w = Tree(W.node_tree); bg = w.N['Background']; q = w.node('ShaderNodeSeparateXYZ'); w.t.links.new(w.coord('Generated'), q.inputs[0]); z_ = w.n('MAXIMUM', q.outputs[2], 0.); w.put(bg.inputs[0], w.mix(w.n('EXPONENT', w.n('MULTIPLY', z_, -5.5)), w.mix(w.noise(3., 5, w.coord('Generated')), (.004, .012, .022), (.014, .040, .055)), (.060, .165, .175))); W.cycles.sampling_method = 'NONE'
# ===== MATERIAIS =====
def rusty(name, c, rough=.45, amt=.56, sc=5.):
    m = Mat(name, c, rough); n = m.noise(sc, 6); k = m.node('ShaderNodeMapRange'); k.inputs[1].default_value = amt; k.inputs[2].default_value = amt + .06; m.t.links.new(n, k.inputs[0]); m.set('Base Color', m.mix(k.outputs[0], c, m.mix(m.noise(30), (.11, .035, .012), (.26, .095, .03)))); m.set('Roughness', m.n('ADD', rough, m.n('MULTIPLY', k.outputs[0], .4))); return m.bump(k.outputs[0], .004).m
enamel = rusty('esmalte', (.62, .20, .10), .30, .60, 4.5); iron = rusty('ferro', (.10, .11, .11), .5, .5, 7); brass = Mat('latao', (.70, .44, .15), .28, Metallic=1.).m; dark = Mat('preto', (.010, .011, .013), .25, Coat_Weight=.6).m; copper = Mat('cobre', (.72, .27, .12), .35, Metallic=.9).m
grey = rusty('plastico', (.30, .30, .27), .6, .62, 3); beige = rusty('bege', (.40, .36, .27), .6, .58, 2.5); teal = rusty('azul gasto', (.08, .20, .22), .55, .55, 3); glassd = Mat('tela morta', (.006, .012, .015), .06, Coat_Weight=1.).m; board = Mat('placa', (.03, .26, .12), .35, Coat_Weight=.4).m
dust = Mat('poeira', (.20, .19, .165), .95); dn = dust.noise(3, 6); dust.set('Base Color', dust.mix(dn, (.115, .115, .105), (.27, .25, .215))); dust = dust.bump(dust.n('ADD', dust.noise(12, 5), dust.n('MULTIPLY', dust.noise(70), .35)), .035).m; soil = Mat('terra', (.050, .030, .020), 1.); soil = soil.bump(soil.noise(40), .02).m
# ===== CHÃO E LIXO =====
def gh(x, y): d = math.hypot(x, y); return .10 * mn.noise(V_((x * .4, y * .4, 3))) * min(1, d / 2) + .03 * mn.noise(V_((x * 1.7, y * 1.7, 8))) * min(1, d / 1.2) + max(0, y - 3.) * .09 + .012 * math.sin(x * 5 + y * 2)
G = 160; gx = [math.copysign(abs(i / G * 2 - 1) ** 2, i / G * 2 - 1) * 45 for i in range(G + 1)]
mesh('chao', [(x, y, gh(x, y)) for y in gx for x in gx], [(j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i) for j in range(G) for i in range(G)], dust)
def join(name, parts):
    import bmesh; bm = bmesh.new(); mats = []; bpy.context.view_layer.update()
    for o in parts:
        base = len(mats); mats += list(o.data.materials); me = o.data.copy(); me.transform(o.matrix_world); [setattr(p, 'material_index', p.material_index + base) for p in me.polygons]; bm.from_mesh(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); [me.materials.append(m) for m in mats]; [bpy.data.objects.remove(o) for o in parts]; o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def B(size, loc, mat, r=.01, seg=2): o = rbox('p', size, r, mat, seg); o.location = loc; return o
def tv(c): return join('tv', [B((.62, .46, .50), (0, .05, .25), c, .05, 3), B((.50, .04, .38), (-.02, -.18, .26), glassd, .03, 3), B((.30, .30, .34), (0, .33, .25), c, .05), B((.04, .03, .04), (.26, -.19, .12), dark, .01)])
def ring(R, r, n, mat): return tube('aro', np.array([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, math.tau, n)]), np.full(n, r), mat, 8)
def gear(): return join('engrenagem', [tube('disco', np.array([(0, 0, -.03), (0, 0, .03)]), np.array([.20, .20]), iron, 32)] + [B((.07, .06, .055), (.21 * math.cos(a), .21 * math.sin(a), 0), iron, .008) for a in np.linspace(0, math.tau, 12, endpoint=False)])
kinds = [tv(beige), tv(grey), tv(teal), join('teclado', [B((.52, .19, .04), (0, 0, .02), beige, .012)] + [B((.034, .030, .02), (-.22 + i * .040, -.06 + j * .038, .046), grey, .005) for i in range(12) for j in range(4)]), gear(), join('celular', [B((.18, .36, .025), (0, 0, .012), dark, .012), B((.16, .32, .006), (0, 0, .026), glassd, .002)]), join('placa', [B((.36, .28, .012), (0, 0, 0), board, .003)] + [B((.03 + .06 * rnd(i, 1), .03 + .05 * rnd(i, 2), .03), ((rnd(i, 3) - .5) * .28, (rnd(i, 4) - .5) * .2, .018), dark if i % 3 else brass, .004) for i in range(11)]), join('gabinete', [B((.24, .50, .56), (0, 0, .28), grey, .02), B((.18, .02, .05), (0, -.25, .46), dark, .004), B((.18, .02, .05), (0, -.25, .38), dark, .004)]), ring(.30, .055, 36, dark)]
for o in kinds: o.location = (0, 300, 0)
nk = 0
def put(k, x, y, z, s, rot): global nk; nk += 1; o = bpy.data.objects.new(f'lixo{nk}', kinds[k].data); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = rot; bpy.context.collection.objects.link(o)
heaps = [(-3.4, 3.4, 1.5, 1.9), (3.5, 3.0, 1.4, 1.7), (-.3, 7.5, 2.4, 2.1), (6.4, 7.5, 2.4, 3.2), (-6.6, 8, 2.6, 3.8), (1.9, 13, 3, 3.2), (-3.5, 15, 3, 4.4), (8, 17, 4, 5.8)]
for h, (cx, cy, R, H) in enumerate(heaps):
    for i in range(46):
        a = rnd(i, 50 + h) * math.tau; d = R * rnd(i, 70 + h) ** .6; x, y = cx + d * math.cos(a), cy + d * math.sin(a); z = gh(x, y) + H * (1 - d / R) ** 1.1 * (.75 + .3 * rnd(i, 90 + h)) - .1; put(int(rnd(i, 20 + h) * 9), x, y, z, (.9 + .7 * rnd(i, 30 + h)) * (1 + cy * .035), (rnd(i, 1 + h) * 1.4 - .7, rnd(i, 2 + h) * 1.4 - .7, rnd(i, 3 + h) * 6.28))
    e = mesh('monte', [(cx + R * r * math.cos(a), cy + R * r * math.sin(a), gh(cx, cy) + H * .82 * (1 - r) ** 1.1 - .15) for r in np.linspace(0, 1.1, 9) .clip(0, 1) for a in np.linspace(0, math.tau, 25)[:-1]], [(i * 24 + j, (i + 1) * 24 + j, (i + 1) * 24 + (j + 1) % 24, i * 24 + (j + 1) % 24) for i in range(8) for j in range(24)], iron)
for i in range(70):
    x = (rnd(i, 5) - .5) * 9; y = -2.6 + 6.5 * rnd(i, 6)
    if (abs(y) < .95 and abs(x) < 3.4) or (y < -.6 and abs(x) < 1.25): continue
    k = (3, 4, 5, 6, 8, 6, 5)[i % 7]; put(k, x, y, gh(x, y) + .01, .55 + .5 * rnd(i, 7), (rnd(i, 8) * .5 - .25, rnd(i, 9) * .5 - .25, rnd(i, 10) * 6.28))
for i, (x, y, s, r, t_) in enumerate(((-4.6, 11, 6.5, .5, .16), (5.2, 14.5, 8.5, -.45, -.12))): put(i, x, y, gh(x, y) - .9, s, (-.08, t_, r))    # televisões gigantes, como monumentos
MP = V_((.22, -.05, 0)); MP.z = gh(MP.x, MP.y); mound = ball('canteiro', (.24, .22, .085), soil, 48, .25, 4, 2); mound.location = MP
# ===== ROBÔ-REGADOR (frente = -y, pés em z=0) =====
body = bpy.data.objects.new('corpo', None); bpy.context.collection.objects.link(body)
def on(o, loc=(0, 0, 0)): o.parent = body; o.location = loc; return o
def lathe(name, prof, mat, seg=48): P = np.array(prof); return tube(name, np.stack([0 * P[:, 0], 0 * P[:, 0], P[:, 1]], 1), P[:, 0], mat, seg)
on(lathe('lata', [(.02, .300), (.225, .302), (.240, .312), (.236, .330), (.232, .45), (.222, .62), (.226, .640), (.216, .655), (.19, .70), (.13, .735), (.085, .745), (.02, .746)], enamel, 64)); on(ring(.234, .012, 49, iron), (0, 0, .345)); on(ring(.224, .012, 49, iron), (0, 0, .635)); on(lathe('soquete', [(.02, .74), (.060, .742), (.062, .755), (.054, .76), (.060, .77), (.054, .78), (.060, .79), (.052, .80), (.01, .80)], brass, 32))
on(tube('bico', curve([(0, -.20, .40), (0, -.33, .46), (0, -.42, .58), (0, -.50, .66)], 20), np.linspace(.052, .026, 20), enamel, 20)); rose = on(tube('crivo', np.array([(0, -.48, .642), (0, -.545, .70), (0, -.56, .713)]), np.array([.028, .072, .070]), brass, 28)); on(tube('alca', curve([(0, .20, .62), (0, .38, .68), (0, .42, .50), (0, .23, .38)], 24), np.full(24, .017), iron, 12))
for a in range(10): on(ball('rebite', .010, brass, 10), (.232 * math.cos(a * .628), .232 * math.sin(a * .628), .585))
def segs(n, r): return tube('membro', np.stack([np.zeros(n), np.zeros(n), np.linspace(0, .3, n)], 1), np.full(n, r), iron, 10)
legs = [segs(14, .019) for _ in (0, 1)]; feet = [ball('pe', (.062, .095, .040), enamel, 32) for _ in (0, 1)]; arms = [segs(16, .015) for _ in (0, 1)]; hands = [ball('mao', .036, brass, 24) for _ in (0, 1)]; shs = [on(ball('ombro', .036, brass, 20), (s * .225, -.02, .60)) for s in (-1, 1)]
# lâmpada-cabeça: rosca em z=0
BP = [(.004, -.055), (.028, -.052), (.045, -.035), (.040, -.028), (.047, -.018), (.041, -.010), (.048, 0), (.045, .012)]; GP = [(.045, .010), (.050, .030), (.072, .060), (.108, .100), (.130, .150), (.128, .195), (.104, .240), (.060, .268), (.015, .278)]
def bulbmat(name): m = Mat(name, (.55, .45, .32), .12, fog=False, Coat_Weight=1., Emission_Color=(1, .33, .06)); return m.m, m.b
def bulb(name, s=1.):
    m, b = bulbmat(name); o = lathe('vidro ' + name, np.array(GP) * s, m, 40); r = lathe('rosca ' + name, np.array(BP) * s, brass, 24); r.parent = o; o.visible_shadow = r.visible_shadow = False; o.visible_diffuse = False; return o, b
head, hb = bulb('cabeca'); eyes = []
for s in (-1, 1): e = ball('olho', (.017, .010, .026), dark, 20); e.parent = head; e.location = (s * .046, -.1185, .160); eyes.append(e)
smile = tube('sorriso', np.array([(x, -.128 + .22 * abs(x) ** 1.6, .118 + 6 * x * x) for x in np.linspace(-.026, .026, 11)]), .0048 * np.sin(np.linspace(.4, math.pi - .4, 11)) ** .5, dark, 8); smile.parent = head
# ===== ÁRVORE DE CABOS =====
br = []                                             # (curva, raio, início, duração)
def grow(p, d, L, r, t0, lv, seed):
    P = [p]; dd = d.normalized(); n = 7
    for i in range(1, n): dd = (dd + V_([(rnd(seed * 13 + i, k) - .5) * (.34 if lv else .22) for k in (1, 2, 3)]) + V_((0, 0, .06 if lv < 2 else -.10))).normalized(); P.append(P[-1] + dd * L / (n - 1))
    C = curve(P, 26); du = .55 + .35 * L; br.append((C, r, t0, du, lv))
    if lv < 2:
        m = (6, 4)[lv]
        for j in range(m): u = (.50 + .48 * j / (m - 1)) if lv == 0 else (.35 + .62 * j / (m - 1)); a = j * 2.4 + seed; q = V_(C[int(u * 25)]); side = V_((math.cos(a), math.sin(a) * .8, 0)); up = .55 if lv == 0 else .20; grow(q, side + V_((0, 0, up + .5 * (u - .5))), L * (.52 if lv == 0 else .52) * (.85 + .3 * rnd(seed + j, 9)), r * (.50 if lv == 0 else .55), t0 + du * u * .9, lv + 1, seed * 7 + j + 1)
grow(MP + V_((0, 0, .04)), V_((.05, .05, 1)), 1.75, .062, 8.75, 0, 3)
bark = Mat('cabo', (.06, .055, .05), .5, Coat_Weight=.3); q = bark.node('ShaderNodeSeparateXYZ'); bark.t.links.new(bark.coord('UV'), q.inputs[0]); tw = bark.n('FRACT', bark.n('ADD', bark.n('MULTIPLY', q.outputs[1], 9.), bark.n('MULTIPLY', q.outputs[0], 1.5))); bark.set('Base Color', bark.mix(bark.n('GREATER_THAN', tw, .66), (.035, .033, .034), bark.mix(bark.n('GREATER_THAN', tw, .83), (.55, .20, .08), (.04, .25, .16)))); bark = bark.bump(bark.n('SINE', bark.n('MULTIPLY', tw, 6.28)), .006).m
bo = [tube('galho', C, r * np.linspace(1, .35, 26), bark, 12 if lv < 2 else 7) for C, r, _, _, lv in br]
tb, LF = [], []                                     # lâmpadas e folhas-placa
for i, (C, r, t0, du, lv) in enumerate(br):
    if lv == 0: continue
    tip = V_(C[-1]); s = (.48 if lv == 1 else .33) * (.85 + .4 * rnd(i, 3)); o, b = bulb(f'fruto{i}', s); tb.append((o, b, tip, t0 + du + .05, s, i))
    for j in range(12 if lv == 2 else 11): u = int((.25 + .72 * rnd(i * 9 + j, 4)) * 25); LF.append((V_(C[u]), i * 9 + j, t0 + du * u / 25 + .15))
Q0 = np.array([(0, 0, 0), (.5, .24, 0), (1, .20, 0), (1.12, 0, 0), (1, -.20, 0), (.5, -.24, 0)]); leaf = mesh('folhas', np.zeros((len(LF) * 6, 3)), [tuple(range(i * 6, i * 6 + 6)) for i in range(len(LF))], [board, copper], smooth=False); leaf.data.polygons.foreach_set('material_index', [1 if i % 7 == 0 else 0 for i in range(len(LF))])
LR = []
for p, i, t0 in LF: a = rnd(i, 5) * math.tau; M = (Rz(math.degrees(a)) @ Matrix.Rotation(-.5 + 1.1 * rnd(i, 6), 4, 'Y') @ Matrix.Rotation(rnd(i, 7) * 1.6 - .8, 4, 'X')).to_3x3(); LR.append(np.array(M) * (.10 + .08 * rnd(i, 8)))
LP = np.array([p[:] for p, _, _ in LF]); LT = np.array([t for *_, t in LF]); LR = np.array(LR); print('galhos', len(br), 'lampadas', len(tb), 'folhas', len(LF), flush=True)
drops = [ball('gota', (.0055, .0055, .019), Mat('agua', (.35, .65, .75), .08, Coat_Weight=1., Emission_Color=(.35, .75, .85), Emission_Strength=.4).m if i == 0 else None, 12) for i in range(90)]
for o in drops[1:]: o.data = drops[0].data
wet = ball('molhado', (.17, .15, .03), Mat('lama', (.018, .011, .008), .12, Coat_Weight=1.).m, 40, .2, 4, 5); wet.location = MP + V_((0, 0, .02))
# ===== LUZ =====
key = light('POINT', 'cabeca', 0, (1, .46, .14), shadow_soft_size=.11); tl = [light('POINT', f'copa{i}', 0, (1, .46, .15), p, shadow_soft_size=.35) for i, p in enumerate(((-.35, -.75, 1.55), (.75, -.55, 1.8), (.2, .7, 2.0)))]
moon = light('SUN', 'crepusculo', 1.5, (.40, .80, .90)); moon.data.angle = .10; aim(moon, (4.5, 6, 5.0), (0, 0, .5)); fill = light('AREA', 'cartao', 60, (.35, .68, .80), size=3.2); aim(fill, (-3, -4, 3), (0, 0, .6)); fill.visible_glossy = False
motes = Flakes(500, [(-4, -3.6, .05), (4.5, 7, 4.2)], Mat('po', (.7, .75, .7), 1., fog=False, Emission_Color=(.6, .75, .7), Emission_Strength=.22).m, .0055, (.22, -.02, -.04))
# ===== ATUAÇÃO =====
YAW = 52; DIR = V_((math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0)); HOME = MP - DIR * .80
HP = [(4.85, None), (5.25, (0, -.36, 1.02)), (5.75, (0, -.62, .55)), (6.05, (0, -.80, .115))]
def limb(a, b, bend, n): m = (a + b) / 2 + bend; return curve([a, a.lerp(m, .6) + bend * .12, m, m.lerp(b, .5) + bend * .08, b], n)
def pose(t):
    sh = 0 if t < CUT1 - 1e-6 else 1 if t < CUT2 - 1e-6 else 2; st = .17
    if sh == 0:                                     # caminha da esquerda para a direita
        x = -1.45 + .50 * t; yaw = 90 - 8 * math.sin(t * .9); s = x / (2 * st); R0 = Rz(yaw); bob = .018 * abs(math.sin(s * math.tau)); pos = V_((x, .05, bob + gh(x, .05))); pitch = 3; ro = 5 * math.sin(s * math.tau)
    elif sh == 1:
        kn = ss(5.1, 5.9, t) * ss(6.75, 6.35, t); pour = ss(6.55, 6.95, t) * ss(8.3, 7.75, t); x = HOME.x; yaw = YAW; pos = HOME + V_((0, 0, -.10 * kn + .006 * math.sin(t * 2.2))); pitch = 4 + 26 * kn * ss(5.2, 5.9, t) + 17 * pour; ro = 3 * math.sin(t * 9) * ss(4.0, 4.1, t) * ss(4.85, 4.75, t)
    else:                                           # sentado, espera, e a luz volta
        jump = ss(12.15, 12.3, t) * ss(12.55, 12.35, t); yaw = YAW - 14 * ss(9.2, 10.5, t); pos = HOME - DIR * .12 + V_((0, 0, -.215 + .004 * math.sin(t * 2) + .035 * jump)); pitch = -5 - 9 * ss(9.3, 10.6, t) + 9 * ss(11.3, 12.0, t); ro = 2 * math.sin(t * 1.3)
    R_ = Rz(yaw) @ Matrix.Translation((0, 0, .30)) @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(ro), 4, 'Y') @ Matrix.Translation((0, 0, -.30)); M = Matrix.Translation(pos) @ R_; body.matrix_world = M; Y0 = Matrix.Translation(V_((pos.x, pos.y, 0))) @ Rz(yaw)
    for i, s in enumerate((-1, 1)):
        hip = M @ V_((s * .10, 0, .31))
        if sh == 0: q = pos.x / (2 * st) + i * .5; n = math.floor(q); f = q - n; u = ss(.6, 1, f); fx = (n + u - i * .5 + .3) * 2 * st; up = .085 * math.sin(math.pi * clamp((f - .6) / .4)); fp = V_((fx, .05 - s * .10, gh(fx, .05) + .035 + up)); kd = V_((.10 + .3 * up, 0, 0))
        elif sh == 1: fp = Y0 @ V_((s * .13, .03, 0)); fp.z = gh(fp.x, fp.y) + .035; kd = Rz(yaw) @ V_((s * .05, -.06 - 1.0 * max(0, -pos.z + HOME.z), 0))
        else: fp = Y0 @ V_((s * .15, -.30, 0)); fp.z = gh(fp.x, fp.y) + .055; kd = Rz(yaw) @ V_((s * .02, 0, .14))
        move(legs[i], tube_v(limb(hip, fp + V_((0, 0, .02)), kd, 14), np.full(14, .019), 10)); feet[i].matrix_world = Matrix.Translation(fp + (Rz(yaw) @ V_((0, -.03, 0)))) @ Rz(yaw) @ Matrix.Rotation(-.9 if sh == 2 else 0, 4, 'X')
    neck = M @ Matrix.Translation((0, 0, .795)); H = neck; off = 0.
    look = Rz(0)
    if sh == 0: look = Rz(-18 * math.sin(t * 1.7) - 14) @ Matrix.Rotation(.10 * math.sin(t * 2.1 + 1), 4, 'X')
    elif sh == 1 and t < 4.85: look = Rz(42 * math.sin((t - 4.0) * 7.4) * ss(4.0, 4.1, t) * ss(4.85, 4.7, t)) @ Matrix.Translation((0, 0, .03 * ss(4.0, 4.85, t))) @ Matrix.Rotation(.20 * ss(3.4, 3.8, t) * ss(4.1, 3.95, t), 4, 'X')
    H = neck @ look
    if sh == 1 and t >= 4.85:
        G0 = [(4.85, neck @ V_((0, 0, .03)))] + [(a, Matrix.Translation(HOME) @ Rz(YAW) @ V_(b)) for a, b in HP[1:]]; k = max(0, sum(t >= g[0] for g in G0) - 1)
        p = G0[-1][1] if k >= len(G0) - 1 else G0[k][1].lerp(G0[k + 1][1], ss(G0[k][0], G0[k + 1][0], t) if k in (0, 2) else (t - G0[k][0]) / (G0[k + 1][0] - G0[k][0])); H = Matrix.Translation(p) @ Rz(YAW - 62 * ss(5.0, 5.7, t))
    if sh == 2: d = ss(11.35, 12.1, t); H = neck @ Matrix.Translation((0, 0, .85 * (1 - d))) @ Rz(200 * (1 - d) - 30 * ss(12.3, 12.7, t))
    if sh == 2 and t < 9: H = Matrix.Translation(HOME) @ Rz(YAW) @ Matrix.Translation(V_(HP[-1][1]) + V_((0, 0, -.42 * ss(8.15, 8.85, t)))) @ Rz(-62)   # afunda na terra
    head.matrix_world = H; head.hide_render = sh == 2 and 9 <= t < 11.3; [setattr(o, 'hide_render', head.hide_render) for o in head.children]
    fl = 1 - .5 * (math.exp(-((t - 4.35) / .05) ** 2) + math.exp(-((t - 4.62) / .05) ** 2)) - .7 * math.exp(-((t - 5.95) / .05) ** 2); on_ = (1. if sh == 0 else fl * ss(6.30, 6.12, t) if sh == 1 else ss(11.35, 11.7, t)) * (1 + .03 * math.sin(t * 13)); hb.inputs['Emission Strength'].default_value = 1.55 * on_ + .01; key.location = H @ V_((0, -.03, .16)); key.data.energy = (38, 34, 26)[sh] * on_
    c = ss(5.98, 6.12, t) if sh == 1 else (1 if t < 9 else ss(12.25, 12.12, t)) if sh == 2 else 0; bl = max([0] + [1 - abs(t - b) / .08 for b in (1.2, 2.7, 3.75, 5.4, 12.75) if abs(t - b) < .08])
    for e in eyes: e.scale = (1, 1, max(.08, 1 - max(bl, c)))
    # mãos
    for i, s in enumerate((-1, 1)):
        a = M @ V_((s * .235, -.02, .60)); rest = M @ V_((s * .33, -.05 + (.10 * math.sin(pos.x / (2 * st) * math.tau + i * math.pi) if sh == 0 else 0), .36))
        if sh == 1: k = ss(3.6, 4.0, t) * ss(6.45, 6.15, t); hp = H @ V_((0, 0, .11 if t < 5 else .13)); hp = hp + (Rz(YAW) @ V_((s * .135, 0, 0))); tgt = rest.lerp(hp, k)
        elif sh == 2: k = ss(11.7, 12.1, t) * .0 + ss(12.25, 12.5, t); tgt = (M @ V_((s * .30, -.22, .33))).lerp(M @ V_((s * .42, -.10, .80 + .03 * math.sin(t * 14))), k)
        else: tgt = rest
        move(arms[i], tube_v(limb(a, tgt, (Rz(yaw) @ V_((s * .09, .05, -.04))), 16), np.full(16, .015), 10)); hands[i].location = tgt
    # água
    tip = M @ V_((0, -.56, .713)); fd = (M.to_3x3() @ V_((0, -.72, .62))).normalized(); pr = ss(6.85, 7.0, t) * ss(7.95, 7.8, t) if sh == 1 else 0
    for i, o in enumerate(drops):
        a = ((t * 2.6 + rnd(i, 1)) % 1) * .42; v = fd * .55 + V_([(rnd(i, k) - .5) * .30 for k in (2, 3, 4)]); p = tip + V_([(rnd(i, k) - .5) * .09 for k in (5, 6, 7)]) + v * a + V_((0, 0, -4.9 * a * a)); o.location = p; o.hide_render = pr < .5 or p.z < MP.z + .05 or (p - H @ V_((0, 0, .16))).length < .115
    wk = ss(7.0, 7.9, t); wet.scale = (max(.01, wk),) * 3; mound.scale = (1 + .06 * wk,) * 3
    # árvore
    for o, (C, r, t0, du, lv) in zip(bo, br):
        k = clamp((t - t0) / du) if sh == 2 else 0; k = 1 - (1 - k) ** 2; o.hide_render = k <= 0
        if k > 0: u = np.linspace(0, k * 25, 26); i0 = np.minimum(u.astype(int), 24); f = (u - i0)[:, None]; P = C[i0] * (1 - f) + C[i0 + 1] * f; move(o, tube_v(P, r * (.35 + .65 * k) * np.linspace(1, .30, 26), 12 if lv < 2 else 7))
    tot = 0
    for o, b, tip_, t0, s, i in tb:
        g = clamp((t - t0) / .35) if sh == 2 else 0; g = g * g * (3 - 2 * g) * (1 + .25 * math.sin(math.pi * g)); o.hide_render = o.children[0].hide_render = g <= 0; lit = ss(t0 + .15, t0 + .5, t) if sh == 2 else 0; tot += lit / len(tb); o.matrix_world = Matrix.Translation(tip_) @ Matrix.Rotation(math.pi + .16 * math.sin(t * 1.6 + i), 4, 'X') @ Matrix.Rotation(.12 * math.sin(t * 1.3 + i * 2), 4, 'Y') @ Matrix.Scale(max(.001, g), 4); b.inputs['Emission Strength'].default_value = 1.6 * lit * (1 + .06 * math.sin(t * 5 + i)) + .01
    lg = np.clip((t - LT) / .45, 0, 1) if sh == 2 else np.zeros(len(LT)); lg = lg * lg * (3 - 2 * lg); sway = .010 * np.sin(t * 2 + LP[:, 0] * 5); Lv = np.einsum('ijk,lk->ilj', LR, Q0) * lg[:, None, None] + LP[:, None]; Lv[:, :, 0] += sway[:, None]; move(leaf, Lv.reshape(-1, 3)); leaf.hide_render = sh < 2
    sprout = ss(8.55, 8.9, t) if sh == 2 else 0
    for i, l in enumerate(tl): l.data.energy = (95, 85, 70)[i] * tot + (2.2 * sprout * (1 - tot) if i == 0 else 0); l.location = V_(((-.35, -.75, 1.55), (.75, -.55, 1.8), (.2, .7, 2.0))[i]).lerp(MP + V_((-.02, -.16, .22)), 1 - ss(.0, .25, tot) if i == 0 else 0)
    fill.data.energy = (105, 110, 120)[sh]; motes.o.hide_render = False
    # câmera
    if sh == 0: e = t / 3.4; eye = V_((-.75 + .75 * e, -3.0 + .2 * e, .60)); at = V_((-.55 + .75 * e, 0, .80)); lens = 32; fs = 2.8; fo = H @ V_((0, -.12, .15))
    elif sh == 1: e = ss(3.2, 6.6, t); eye = V_((.50 - .10 * e, -2.20 + .16 * e, .94 - .10 * e)); at = V_((-.20 + .10 * e, -.0, .80 - .22 * e)); lens = 40; fs = 2.8; fo = H @ V_((0, -.1, .15)) if t < 6.3 else MP + V_((-.25, -.1, .4))
    else: e = ss(8.4, 11.6, t); eye = V_((.30 - .15 * e, -2.2 - 2.05 * e, .50 + .42 * e)); at = V_((-.10 + .20 * e, 0, .46 + .84 * e)); lens = 36 - 2 * e; fs = 3.2; fo = V_((-.1, -.1, .6))
    eye += drift(t, .012, sh * 5); aim(cam, eye, at); cam.data.lens = lens; cam.data.sensor_height = 36; cam.data.dof.focus_distance = max(.5, (fo - eye).dot((at - eye).normalized())); cam.data.dof.aperture_fstop = fs; motes.set(t + 20, eye, fo, .25)
if __name__ == '__main__': run(pose, END)
