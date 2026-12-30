"""Nível do mar: a casa inunda e o peixinho do aquário é o único que gosta da notícia. 12 s, 3 planos."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../.claude/skills/filme-3d/scripts'))
from kit import *
CUT1, CUT2, END = 3.2, 6.6, 12.4
Mat.fog = ((.05, .12, .15), 8., .02)
S, cam = start(); S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .5; S.cycles.diffuse_bounces = 2; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 16
def lerp(a, b, k): return a + (b - a) * k
def link(m, a, b): m.t.links.new(a, b)
# ===== MATERIAIS =====
wall = Mat('papel de parede', (.20, .33, .30), .85); q = wall.node('ShaderNodeSeparateXYZ'); link(wall, wall.coord(), q.inputs[0]); st = wall.n('GREATER_THAN', wall.n('FRACT', wall.n('MULTIPLY', q.outputs[0], 3.2)), .5); wall.set('Base Color', wall.mix(wall.n('MULTIPLY', wall.noise(2.5, 4), .5), wall.mix(st, (.16, .30, .28), (.24, .40, .36)), (.10, .17, .16))); wall = wall.m
wood = Mat('madeira', (.16, .075, .035), .45, Coat_Weight=.3); q = wood.node('ShaderNodeTexWave'); q.inputs['Scale'].default_value = 1.6; q.inputs['Distortion'].default_value = 7; link(wood, wood.coord(), q.inputs[0]); wood.set('Base Color', wood.mix(q.outputs[1], (.10, .042, .020), (.24, .12, .055))); wood = wood.bump(q.outputs[1], .003).m
white = Mat('pintura', (.72, .70, .62), .5).m; velvet = Mat('veludo', (.50, .055, .045), .8, Sheen_Weight=1., Sheen_Roughness=.3); velvet = velvet.bump(velvet.noise(70), .003).m
brass = Mat('latao', (.75, .48, .16), .25, Metallic=1.).m; dark = Mat('preto', (.015, .015, .018), .3, Coat_Weight=.5).m; paper = Mat('papel', (.82, .78, .68), .8).m; blue = Mat('capa azul', (.05, .14, .30), .6).m; yellow = Mat('borracha', (.92, .55, .04), .3, Coat_Weight=.4, Subsurface_Weight=.2, Subsurface_Radius=(.03, .02, .005)).m; orange = Mat('bico', (.9, .22, .03), .35).m; green = Mat('alga', (.05, .28, .10), .5, Subsurface_Weight=.1).m
def thin(name, tint, gl=1., rough=.02, bumpk=0., face=False):   # vidro e superfície d'água: transparente com reflexo na borda, sem refração
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes; tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rough; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.33; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = gl; mx = N.new('ShaderNodeMixShader')
    if face: lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; po = N.new('ShaderNodeMath'); po.operation = 'POWER'; po.inputs[1].default_value = 3.5; t.links.new(lw.outputs['Facing'], po.inputs[0])   # sem reflexo interno total, que deixa o vidro preto
    t.links.new(po.outputs[0] if face else fr.outputs[0], mu.inputs[0]); t.links.new(mu.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(g.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], N['Material Output'].inputs[0]); no = None
    if bumpk:
        tc = N.new('ShaderNodeTexCoord'); no = N.new('ShaderNodeTexNoise'); no.noise_dimensions = '4D'; no.inputs['Scale'].default_value = 2.6; t.links.new(tc.outputs['Object'], no.inputs['Vector']); b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = bumpk; t.links.new(no.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], g.inputs['Normal']); t.links.new(b.outputs[0], fr.inputs['Normal'])
    return m, no, tr, mu
# ===== CASA (parede do fundo em y=2; herói sobre a mesa na origem) =====
def box(name, size, loc, mat, r=.01, rot=0): o = rbox(name, size, r, mat, 3); o.location = loc; o.rotation_euler[2] = rot; return o
WX, WZ, WW, WH = .62, 1.98, 1.30, 1.50                # janela
box('p1', (4, .12, 4.4), (WX - WW / 2 - 2, 2.06, 1.6), wall); box('p2', (4, .12, 4.4), (WX + WW / 2 + 2, 2.06, 1.6), wall); box('p3', (WW + .3, .12, 2.), (WX, 2.065, WZ + WH / 2 + 1), wall); box('p4', (WW + .3, .12, 2.), (WX, 2.065, WZ - WH / 2 - 1), wall)
box('pe', (.1, 7, 4.4), (-2.1, -1.4, 1.6), wall); box('pd', (.1, 7, 4.4), (2.5, -1.4, 1.6), wall); box('teto', (5, 7, .1), (.2, -1.4, 3.75), white)
for i in range(16): box('tabua', (.305, 7, .06), (-2.1 + i * .31, -1.4, -.03 + .004 * rnd(i)), wood, .008)
box('contrapiso', (5.2, 7.2, .04), (.2, -1.4, -.09), wood)   # tapa as frestas entre as tábuas
box('rodape', (4.6, .04, .18), (.2, 1.98, .09), white)
for x in (-1, 1): box('caixilho', (.07, .16, WH + .14), (WX + x * WW / 2, 2.0, WZ), white)
for z in (-1, 1): box('caixilho', (WW + .14, .18, .07), (WX, 1.99, WZ + z * WH / 2), white)
box('travessa', (.035, .05, WH), (WX, 2.03, WZ), white); box('travessa', (WW, .05, .035), (WX, 2.03, WZ + .1), white)
curt = Mat('cortina', (.62, .42, .22), .85, Sheen_Weight=.4).m
for s in (-1, 1):
    n = 60; P = [(WX + s * (WW / 2 + .02 + .34 * i / n * (1 if j else .8)), 1.86 + .045 * math.sin(i / n * 26), (WZ + WH / 2 + .16) if j == 0 else .34) for j in (0, 1) for i in range(n + 1)]; mesh('cortina', P, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], curt)
tube('varao', np.array([(x, 1.86, WZ + WH / 2 + .18) for x in np.linspace(WX - 1.15, WX + 1.15, 5)]), np.full(5, .018), brass, 12)
# relógio e quadro
ck = tube('relogio', np.array([(-.95, 1.98, 2.72), (-.95, 1.90, 2.72)]), np.array([.24, .24]), dark, 48); fc = tube('mostrador', np.array([(-.95, 1.91, 2.72), (-.95, 1.892, 2.72)]), np.array([.205, .205]), paper, 48)
hands = [box('ponteiro', (.018, .010, l), (0, 0, 0), dark, .003) for l in (.13, .18)]
for i in range(12): a = i * math.tau / 12; box('hora', (.010, .008, .030), (-.95 + .175 * math.sin(a), 1.888, 2.72 + .175 * math.cos(a)), dark, .002).rotation_euler[1] = a
frame = box('moldura', (.62, .05, .50), (-1.02, 1.96, 1.95), brass, .02); pic = Mat('retrato', (.3, .5, .6), .6); q = pic.node('ShaderNodeSeparateXYZ'); link(pic, pic.coord(), q.inputs[0]); hz = pic.n('ADD', q.outputs[2], pic.n('MULTIPLY', pic.n('SINE', pic.n('MULTIPLY', q.outputs[0], 14.)), .025)); pic.set('Base Color', pic.mix(pic.n('GREATER_THAN', hz, -.03), (.60, .38, .16), (.50, .70, .78))); pc = rbox('deserto', (.52, .06, .40), .004, pic.m, 2); pc.location = (-1.02, 1.955, 1.95)
# mesa e aquário
TZ = .80; top = tube('mesa', np.array([(0, 0, TZ - .05), (0, 0, TZ - .005), (0, 0, TZ)]), np.array([.50, .51, .495]), wood, 64); tube('pe da mesa', np.array([(0, 0, z) for z in (0, .03, .06, .2, .45, .65, .75)]), np.array([.24, .22, .07, .045, .06, .045, .12]), wood, 32)
BR = .30; BC = Vector((0, 0, TZ + .265)); RIM = BC.z + BR * .80
def bowl(name, R, a0, a1, mat, seg=72, n=30):
    P = [(R * math.sin(lerp(a0, a1, i / n)) * math.cos(j / seg * math.tau), R * math.sin(lerp(a0, a1, i / n)) * math.sin(j / seg * math.tau), R * math.cos(lerp(a0, a1, i / n))) for i in range(n + 1) for j in range(seg)]
    return mesh(name, P, [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(n) for j in range(seg)], mat)
glass, *_ = thin('vidro', (.94, .98, .98), .55, face=True); bw = bowl('aquario', BR, math.acos(.80), 2.72, glass); bw.location = BC
rimo = tube('borda', np.array([(math.cos(a) * BR * .60, math.sin(a) * BR * .60, RIM) for a in np.linspace(0, math.tau, 49)]), np.full(49, .010), Mat('borda vidro', (.7, .85, .85), .1, Coat_Weight=1.).m, 10)
bwm, bwn, _, _ = thin('agua do aquario', (.80, .94, .95), .8, .02, .006); lev = tube('agua no aquario', np.array([(0, 0, BC.z + .125), (0, 0, BC.z + .13)]), np.array([.26, .26]), bwm, 48)
grav = [ball('pedrinha', .018 + .014 * rnd(i, 3), (white, blue, orange)[i % 3], 10, .2, 3, i) for i in range(46)]
for i, o in enumerate(grav): a = rnd(i, 1) * math.tau; d = .15 * rnd(i, 2) ** .5; o.location = (d * math.cos(a), d * math.sin(a), BC.z - math.sqrt(BR ** 2 - d * d) + .028 + .012 * rnd(i, 5))
weeds = [(tube('alga', np.array([(0, 0, z) for z in np.linspace(0, .2, 12)]), np.linspace(.010, .003, 12), green, 6), x, y, h, i) for i, (x, y, h) in enumerate(((-.10, .08, .26), (-.06, .11, .20), (-.13, .04, .17)))]
# poltrona, abajur, bichos boiando
def group(name, parts): e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); [setattr(p, 'parent', e) for p in parts]; return e
arm = group('poltrona', [box('assento', (.78, .74, .26), (0, 0, .36), velvet, .09), box('encosto', (.80, .24, .86), (0, .34, .72), velvet, .10), box('braco e', (.20, .74, .30), (-.42, -.02, .56), velvet, .09), box('braco d', (.20, .74, .30), (.42, -.02, .56), velvet, .09)] + [box('pezinho', (.05, .05, .24), (x * .32, y * .30, .12), wood, .01) for x in (-1, 1) for y in (-1, 1)])
shade = Mat('cupula', (.85, .62, .32), .8, fog=False, Emission_Color=(1, .46, .13), Emission_Strength=1.1).m; lampo = group('abajur', [tube('haste', np.array([(0, 0, 0), (0, 0, .02), (0, 0, .04), (0, 0, 1.45)]), np.array([.16, .15, .015, .015]), brass, 24), tube('cupula', np.array([(0, 0, 1.30), (0, 0, 1.62)]), np.array([.24, .15]), shade, 40)])
duck = group('pato', [ball('corpo', (.105, .14, .085), yellow, 40), ball('cabeca', .072, yellow, 32), ball('bico', (.034, .040, .014), orange, 20), ball('oe', .011, dark, 12), ball('od', .011, dark, 12), ball('rabo', (.035, .06, .03), yellow, 16)])
for o, l in zip(duck.children, [None] * 9): pass
for n_, l in (('corpo', (0, 0, 0)), ('cabeca', (0, -.085, .115)), ('bico', (0, -.160, .105)), ('oe', (-.032, -.145, .135)), ('od', (.032, -.145, .135)), ('rabo', (0, .135, .035))): next(o for o in duck.children if o.name.startswith(n_)).location = l
books = [group(f'livro{i}', [box('capa', (.24, .33, .045), (0, 0, 0), m, .006), box('miolo', (.225, .335, .034), (.012, -.004, 0), paper, .002)]) for i, m in enumerate((blue, velvet, green))]
boot = group('bota', [tube('cano', curve([(0, .02, .34), (0, .02, .20), (0, .01, .07)], 10), np.linspace(.075, .070, 10), yellow, 24), ball('pe bota', (.070, .135, .062), yellow, 32)]); next(o for o in boot.children if o.name.startswith('pe')).location = (0, -.06, .055)
# mar lá fora
sea, sean, _, _ = thin('mar', (.05, .16, .19), 1.2, .08, .10); sbox = mesh('mar', [(-60, 2.2, 0), (60, 2.2, 0), (60, 160, 0), (-60, 160, 0)], [(0, 1, 2, 3)], sea); seabed = mesh('fundo mar', [(-60, 2.2, -.4), (60, 2.2, -.4), (60, 160, -.4), (-60, 160, -.4)], [(0, 1, 2, 3)], Mat('mar fundo', (.02, .10, .12), .9, fog=False, Emission_Color=(.03, .11, .13), Emission_Strength=.6).m)
out = mesh('mar na janela', [(x, 2.35, 0) for x in np.linspace(-1.2, 2.4, 49)] + [(x, 2.35, -3) for x in np.linspace(-1.2, 2.4, 49)], [(i, i + 1, 50 + i, 49 + i) for i in range(48)], None or [glow('mar vidro', (.012, .20, .22), 1.)]); OV = np.array([v.co[:] for v in out.data.vertices]); out.visible_shadow = False
roofs = [group(f'casa{i}', [mesh('telhado', [(-1.6, -1.2, 0), (1.6, -1.2, 0), (1.6, 1.2, 0), (-1.6, 1.2, 0), (-1.6, 0, 1.3), (1.6, 0, 1.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], Mat(f'telha{i}', (.26, .085, .05), .8).m, smooth=False), box('chamine', (.3, .3, 1.0), (.8, .3, 1.1), dark, .02)]) for i in range(3)]
W = bpy.data.worlds.new('ceu'); S.world = W; W.use_nodes = True
class Tree(Mat):
    def __init__(s, t): s.t, s.N = t, t.nodes
w = Tree(W.node_tree); bg = w.N['Background']; q = w.node('ShaderNodeSeparateXYZ'); link(w, w.coord('Generated'), q.inputs[0]); z_ = w.n('MAXIMUM', q.outputs[2], 0.); cl = w.noise(3.5, 5, w.coord('Generated')); w.put(bg.inputs[0], w.mix(w.n('EXPONENT', w.n('MULTIPLY', z_, -7.)), w.mix(cl, (.05, .10, .15), (.22, .30, .36)), (1.0, .52, .24))); bg.inputs[1].default_value = 1.; W.cycles.sampling_method = 'NONE'
# água da casa
wat, watn, wtr, wmu = thin('agua', (.42, .72, .74), 1.6, .03, .035); g = 90; WP = np.array([(-2.05 + 4.5 * i / g, -5.0 + 7.0 * j / g, 0) for j in range(g + 1) for i in range(g + 1)]); water = mesh('agua', WP, [(j * (g + 1) + i, j * (g + 1) + i + 1, (j + 1) * (g + 1) + i + 1, (j + 1) * (g + 1) + i) for j in range(g) for i in range(g)], wat); water.visible_shadow = False
# ===== PEIXE (frente = -y) =====
fish = bpy.data.objects.new('peixe', None); bpy.context.collection.objects.link(fish); fm = Mat('escama', (.95, .26, .02), .28, Coat_Weight=.8, Subsurface_Weight=.25, Subsurface_Radius=(.03, .012, .004)); q = fm.node('ShaderNodeSeparateXYZ'); link(fm, fm.coord(), q.inputs[0]); belly = fm.n('MULTIPLY', fm.n('SUBTRACT', -.012, q.outputs[2]), 26.); q2 = fm.node('ShaderNodeClamp'); link(fm, belly, q2.inputs[0]); fm.set('Base Color', fm.mix(q2.outputs[0], (.95, .20, .012), (1., .62, .26))); vo = fm.node('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 75; link(fm, fm.coord(), vo.inputs['Vector']); fm = fm.bump(vo.outputs[0], .004).m
finm = Mat('nadadeira', (1., .36, .05), .45, Subsurface_Weight=.3, Subsurface_Radius=(.03, .015, .005), Emission_Color=(1, .20, .02), Emission_Strength=.10).m; ew = Mat('olho branco', (.92, .92, .88), .1, Coat_Weight=1.).m; ek = Mat('pupila', (.004, .004, .006), .04, Coat_Weight=1.).m
fb = ball('corpo peixe', (.050, .082, .058), fm, 64); fb.parent = fish; FB0 = np.array([v.co[:] for v in fb.data.vertices]); FB0[:, 2] *= 1 - .25 * np.clip(FB0[:, 1] / .082, 0, 1); FB0[:, 0] *= 1 - .45 * np.clip(FB0[:, 1] / .082, 0, 1)
eyes = []
for s in (-1, 1):
    e = ball('olho', .0225, ew, 28); e.parent = fish; e.location = (s * .038, -.050, .020); p_ = ball('pupila', .0165, ek, 24); p_.parent = fish; eyes.append((e, p_, s))
mth = tube('boca', np.array([(math.cos(a) * .010, -.0815, -.012 + math.sin(a) * .010) for a in np.linspace(0, math.tau, 17)]), np.full(17, .0045), finm, 8); mth.parent = fish
def fin_v(root, out, nx, ny, t, ph, amp):              # leque de tecido que ondula
    P = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx, j / ny; a, b = root[0].lerp(root[1], v), out[0].lerp(out[1], v); c = a.lerp(b, u); L = (b - a).length; c = c + (b - a) * (.16 * math.sin(v * math.pi * 3 + .6) * u * u) - (b - a) * (.30 * u * math.sin(math.pi * v) * (1 if amp > 0 else 0)); c.x += abs(amp) * u * math.sin(t * 9 - u * 2.6 + ph + v * .8); P.append(c)
    return P
def fin(nx=8, ny=14): o = mesh('nadadeira', [(0, 0, 0)] * ((nx + 1) * (ny + 1)), [(i * (ny + 1) + j, i * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j) for i in range(nx) for j in range(ny)], finm); o.parent = fish; return o
V_ = Vector; tail, dors, pl, pr, anal = fin(), fin(), fin(), fin(), fin()
bub = [ball('bolha', 1., glass, 20) for _ in range(34)]
# ===== LUZ =====
sun = light('SUN', 'poente', 5., (1, .55, .24)); sun.data.angle = .03; aim(sun, (2.6, 8, 4.4), (0, 0, 1.0)); lp = light('POINT', 'abajur', 60, (1, .45, .14), (0, 0, 0), shadow_soft_size=.12); fill = light('AREA', 'cartao', 45, (.45, .72, .85), size=2.6); aim(fill, (-1.6, -3.8, 2.8), (0, 0, 1)); topl = light('AREA', 'claridade', 0, (.45, .90, .95), size=2.2); aim(topl, (.3, -.2, 3.5), (0, 0, 0)); kf = light('AREA', 'no peixe', 2.2, (1, .86, .66), size=.5)
for l in (fill, topl, kf, lp): l.visible_glossy = l.visible_camera = False
fogs = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; fogm = []
for m in bpy.data.materials:                        # densidade da névoa: nó que multiplica por -k
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value + .02) < 1e-6 and not n.inputs[1].is_linked: fogm.append(n.inputs[1]); fogm.append(None); s_ = n.inputs[0].links[0].from_node.inputs[0].links[0].from_node; fogm[-1] = s_.inputs[1]
# ===== ATUAÇÃO =====
LV = keys([(0, .16), (3.2, .34), (3.21, .52), (6.6, .93), (6.61, 1.02), (8.3, 1.36), (9.4, 1.62), (12.4, 2.15)])
def level(t): return LV(t)
def fpos(t):
    """posição, guinada (0 = olha para a câmera), arfagem"""
    if t < CUT1: a = t * 1.9 + 2.4; return V_((.125 * math.cos(a), .115 * math.sin(a), BC.z - .01 + .02 * math.sin(t * 2.3))), a + math.pi if False else math.atan2(-math.sin(a), -math.cos(a)), .06 * math.sin(t * 2)
    if t < CUT2:                                     # nariz no vidro, olha a água subir
        k = ss(3.2, 4.1, t); return V_((lerp(.10, .03, k), lerp(.02, -.135, k) + .008 * math.sin(t * 5), BC.z + .01 + .012 * math.sin(t * 2.6) + .03 * ss(5.6, 6.4, t))), lerp(1.2, .10, k) + .25 * math.sin(t * 1.3) * k, -.10 + .30 * ss(4.3, 4.9, t) - .45 * ss(5.4, 6.1, t)
    P = [(6.6, (0, -.08, 1.07)), (8.1, (-.02, -.05, 1.09)), (8.8, (.02, -.01, 1.20)), (9.3, (.06, -.06, 1.40)), (10.0, (.30, -.38, 1.52)), (10.8, (.14, -.95, 1.42)), (11.5, (-.03, -1.25, 1.42)), (12.5, (-.05, -1.36, 1.44))]
    T = [p[0] for p in P]; g_ = lambda t: (lambda k: (lambda u, a, b, c, d: .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))(clamp((t - T[k]) / (T[k + 1] - T[k])), *[np.array(P[clamp(int(k + i), 0, len(P) - 1)][1], float) for i in (-1, 0, 1, 2)]))(max(0, min(len(P) - 2, sum(t >= x for x in T) - 1)))
    p = V_(g_(t)); v = V_(g_(t + .06)) - V_(g_(t - .06)); m = ss(8.6, 9.2, t); f = ss(11.0, 11.7, t); yw = math.atan2(v.x, -v.y) if v.length > 1e-4 else 0; yw = lerp(lerp(.15, yw, m), .30 + .12 * math.sin(t * 2), f); return p + V_((0, 0, .012 * math.sin(t * 2.4))), yw, lerp(0, clamp(math.atan2(v.z, math.hypot(v.x, v.y) + 1e-4), -1, 1.1), m) * (1 - f)
def floaty(o, p, z0, half, L, t, i, rot):           # parado até a água alcançar, depois boia
    k = ss(0, .25, L - z0); o.matrix_world = Matrix.Translation((p[0] + .06 * k * math.sin(t * .7 + i), p[1] + .05 * k * math.cos(t * .6 + i), max(z0, L - half) + .012 * k * math.sin(t * 2 + i * 1.7))) @ Matrix.Rotation(rot + .25 * k * math.sin(t * .4 + i), 4, 'Z') @ Matrix.Rotation(.10 * k * math.sin(t * 1.3 + i), 4, 'X') @ Matrix.Rotation(.12 * k * math.sin(t * 1.1 + i * 2), 4, 'Y')
def pose(t):
    sh = 0 if t < CUT1 - 1e-6 else 1 if t < CUT2 - 1e-6 else 2; L = level(t); p, yw, pt = fpos(t)
    wv = .012 * np.sin(WP[:, 0] * 4 + t * 2.4) + .010 * np.sin(WP[:, 1] * 5 - t * 2.9 + WP[:, 0]) ; Q = WP.copy(); Q[:, 2] = L + wv; move(water, Q); watn.inputs['W'].default_value = t * .6; bwn.inputs['W'].default_value = t * .5; sean.inputs['W'].default_value = t * .4
    LO = max(1.52 + .10 * t / 3, L + .10); sbox.location.z = LO; seabed.location.z = LO - .1; OQ = OV.copy(); OQ[:49, 2] = LO + .02 * np.sin(OV[:49, 0] * 7 + t * 2.2) + .012 * np.sin(OV[:49, 0] * 15 - t * 3.1); move(out, OQ)
    for i, (o, x, y) in enumerate(zip(roofs, (3.6, -2.2, 9.), (13, 21, 27))): o.location = (x, y, LO - .3 - .1 * i); o.rotation_euler[2] = .3 + i
    floaty(arm, (-1.18, .72), 0, .52, L, t, 1, .5); floaty(boot, (.62, -.55), .0, .10, L, t, 2, .7); floaty(duck, (.72 - .10 * t * (sh == 1) * .4, .25) if sh < 2 else (-.55, -.25), .05, .02, L, t, 3, -.5 + t * .1)
    for i, (b, (x, y)) in enumerate(zip(books, ((-.55, -.35), (-.75, .1), (.95, -.1)))): floaty(b, (x, y), .025, .0, L, t, 4 + i, i * 1.3)
    flot = ss(.9, 1.5, L); lampo.matrix_world = Matrix.Translation((1.62, 1.35, .0)) @ Matrix.Rotation(.10 * flot * math.sin(t), 4, 'Y'); buzz = 1. if t < 6.0 else .3 + .7 * (math.sin(t * 40) > 0) if t < 6.35 else 0.
    bpy.data.materials['cupula'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.1 * buzz; lp.location = (1.62, 1.30, 1.45); lp.data.energy = 150 * buzz
    for o, sp, l in zip(hands, (.02, .24), (.13, .18)): a = -t * sp * 2.2 - (1.1 if l < .15 else 0); o.matrix_world = Matrix.Translation((-.95, 1.880, 2.72)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Translation((0, 0, l / 2 - .01))
    for (o, x, y, h, i) in weeds: z = np.linspace(0, 1, 12); move(o, tube_v(np.stack([x + .03 * z * np.sin(t * 1.7 + z * 3 + i), y + .02 * z * np.cos(t * 1.4 + z * 3 + i), BC.z - .235 + z * h], 1), np.linspace(.011, .003, 12), 6))
    # peixe
    M = Matrix.Translation(p) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Rotation(-pt, 4, 'X') @ Matrix.Rotation(.10 * math.sin(t * 1.9), 4, 'Y'); fish.matrix_world = M @ Matrix.Scale(1.18, 4)
    B = FB0.copy(); y = np.clip((B[:, 1] + .02) / .1, 0, 1); B[:, 0] += .016 * y ** 1.5 * math.sin(t * 9 + .9); move(fb, B); tx = .016 * math.sin(t * 9 + .9)
    move(tail, fin_v((V_((tx, .072, .012)), V_((tx, .072, -.012))), (V_((tx, .20, .085)), V_((tx, .185, -.080))), 8, 14, t, 0, .040)); move(dors, fin_v((V_((0, -.030, .050)), V_((0, .055, .036))), (V_((0, .030, .105)), V_((0, .098, .062))), 8, 14, t, 1, .012)); move(anal, fin_v((V_((0, .020, -.050)), V_((0, .058, -.034))), (V_((0, .070, -.095)), V_((0, .10, -.06))), 8, 14, t, 2, .012))
    for o, s in ((pl, -1), (pr, 1)): fl = .035 * math.sin(t * 7 + (s > 0)); move(o, fin_v((V_((s * .044, -.022, -.004)), V_((s * .044, -.006, -.024))), (V_((s * .105, .030 + fl, .012 + fl)), V_((s * .085, .045 + fl, -.052))), 8, 14, t, s, .008))
    look = V_((0, -.4, -.9)) if 4.3 < t < 5.3 else V_((.0, -1, .5)) if 5.4 < t < 6.6 else V_((0, -1, 0)); bl = max([0] + [1 - abs(t - b) / .09 for b in (1.6, 4.05, 5.32, 7.6, 11.75) if abs(t - b) < .09])
    for e, q_, s in eyes: d = (V_((s * .75, -.70, .02)) + look * .55).normalized(); q_.location = e.location + d * .0085; e.scale = (1, 1, 1 - .9 * bl); q_.scale = (1, 1, 1 - .9 * bl)
    mo = .55 + .45 * math.sin(t * 5.5); mth.scale = (.7 + .5 * mo, 1, .5 + .8 * mo); mth.location = (0, 0, -.012 * (1 - (.5 + .8 * mo)) )
    for i, o in enumerate(bub):
        if i < 8: a = (t * .55 + rnd(i, 1)) % 1; o.location = (p.x + .02 * math.sin(i + t * 3), p.y - .05, min(p.z, BC.z) + a * .14); r = .004 + .004 * rnd(i, 2); o.hide_render = o.location.z > BC.z + .125 and sh < 2
        else: a = (t * (.22 + .2 * rnd(i, 3)) + rnd(i, 1)) % 1; o.location = (-1.2 + 2.6 * rnd(i, 4) + .03 * math.sin(t * 3 + i), -1.4 + 2.6 * rnd(i, 5), .5 + a * 1.5); r = .006 + .016 * rnd(i, 2) ** 2; o.hide_render = sh < 2 or o.location.z > L - .02
        o.scale = (r,) * 3
    # câmera
    if sh == 0: e = ss(-.8, 3.6, t); eye = V_((-.42 + .20 * e, -3.05 + .75 * e, 1.42 - .05 * e)); at = V_((.10, 0, 1.40 - .12 * e)); lens = 34; fs = 2.4; fo = V_((0, -.2, BC.z))
    elif sh == 1: e = ss(2.8, 7.0, t); eye = V_((.10 - .06 * e, -1.02 + .05 * e, 1.10 + .06 * e)); at = V_((.02, 0, 1.075)); lens = 40; fs = 2.8; fo = p
    else: e = ss(6.4, 9.6, t); e2 = ss(9.8, 12.3, t); eye = V_((-.10, -2.35 + .15 * e, 1.27 + .02 * e)); at = V_((.03, 0, 1.24 + .20 * e + .02 * e2)); lens = 33; fs = 3.6; fo = p
    eye += drift(t, .010, sh * 5); aim(cam, eye, at); cam.data.lens = lens; cam.data.sensor_height = 36; cam.data.clip_start = .02; cam.data.dof.focus_distance = max(.3, (fo - eye).dot((at - eye).normalized())); cam.data.dof.aperture_fstop = fs
    # debaixo d'água: tudo azula
    uw = ss(-.05, .06, L - eye.z); fc_ = (.012, .20, .235)
    for f_ in fogs: f_.inputs[0].default_value = (*[lerp(a, b, uw) for a, b in zip((.05, .12, .15), fc_)], 1)
    for a, b in zip(fogm[::2], fogm[1::2]): a.default_value = lerp(-.02, -.26, uw); b.default_value = lerp(8., 1.1, uw)
    fogs[-1:] = fogs[-1:]; sun.data.energy = lerp(5., 6., uw); sun.data.color = (1, lerp(.55, .85, uw), lerp(.24, .62, uw)); fill.data.energy = lerp(130, 60, uw); fill.data.color = (lerp(.45, .20, uw), .75, .85); topl.data.energy = 85 * uw; aim(kf, eye + V_((.35, .1, .45)), p); kf.data.energy = (5., 4., 11.)[sh]
    wmu.inputs[1].default_value = lerp(1.6, 1.0, uw)
if __name__ == '__main__': run(pose, END)
