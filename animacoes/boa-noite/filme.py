"""Boa noite: um boneco de neve se despede do pinheirinho que divide o cachecol com ele, dorme, amanhece e ele vira água. 15 s, 4 planos."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../.claude/skills/filme-3d/scripts'))
from kit import *
CUT1, CUT2, CUT3, END = 2.6, 5.6, 9.2, 15.4
S, cam = start(); S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .22; S.cycles.diffuse_bounces = 1; S.cycles.max_bounces = 3

# ===== ATUAÇÃO: (tempo, valor) =====
yaw = keys([(0, 26), (2.2, 30), (2.6, 24), (5.4, 27), (5.7, 24), (6.6, 14), (7.4, 10), (8.3, 15)])        # graus, + = para o pinheirinho
pitch = keys([(0, 14), (2.0, 17), (2.6, 9), (3.0, 13), (3.4, 5), (5.3, 9), (5.7, 9), (6.5, 3), (7.3, 2), (8.3, 6)])
lean = keys([(0, 1.5), (2.2, 3.5), (2.7, 3.5), (2.95, 5), (3.45, -2.5), (5.2, -1), (5.6, 1), (7.4, 3), (8.5, 7)])
lift = keys([(2.85, 0), (3.4, 1.07), (3.6, 1), (5.15, 1), (5.75, 0)])
closed = keys([(7.35, 0), (7.6, 1)])
smile = keys([(0, .5), (4.3, .55), (4.8, 1), (9, 1)])
def wave(t): return math.sin((t - 3.35) * 2 * math.pi * 1.45) * ss(3.3, 3.6, t) * ss(5.2, 4.9, t)
def blink(t): return max([0] + [1 - abs(t - b) / .09 for b in (1.35, 4.0, 6.35) if abs(t - b) < .09])
def roll(t): return -5 * wave(t - .10) * .6 + 4 * ss(5.6, 6.6, t) + 5 * ss(7.4, 8.4, t)
N_B = 15
def bulb(i, t):                                    # o pinheirinho pisca de volta e adormece, luz a luz
    x = 1. - .8 * (math.exp(-((t - 4.38) / .09) ** 2) + math.exp(-((t - 4.75) / .09) ** 2)); off = 6.1 + i * .085
    on = 13.7 + i * .05; return x * (.9 + .1 * math.sin(t * 3 + i * 2)) * (1 - ss(off, off + .22, t) + ss(on, on + .3, t))   # e acende de novo no fim
def star(t): return (1 - .45 * (math.exp(-((t - 4.38) / .09) ** 2) + math.exp(-((t - 4.75) / .09) ** 2))) * (1 + .03 * math.sin(t * 5.1))

# ===== MATERIAIS =====
neve = snow('neve corpo', 1.); chao = snow('neve chao', 1.); coal = Mat('carvao', (.012, .012, .015), .16, Coat_Weight=.6).m
wood = Mat('galho', (.085, .045, .025), .8); wood = wood.bump(wood.noise(38), .02).m
needle = Mat('agulha', (.018, .060, .040), .6).m; needle2 = Mat('agulha viva', (.035, .115, .050), .55).m; pinesnow = Mat('neve galho', (.72, .79, .90), .7).m
red = knit('la vermelha', (.42, .028, .030), None, 22, 26); scarfm = knit('cachecol', (.50, .045, .035), (.80, .62, .38), 9, 30, 10); capm = knit('gorro', (.045, .13, .24), (.78, .74, .66), 34, 30, 12)
cream = Mat('la creme', (.80, .74, .62), .95, Sheen_Weight=.6).m
carrot = Mat('cenoura', (.80, .22, .035), .5, Subsurface_Weight=.2, Subsurface_Radius=(.03, .01, .004)); cw = carrot.node('ShaderNodeTexWave'); cw.bands_direction = 'Z'; cw.inputs['Scale'].default_value = 9; cw.inputs['Distortion'].default_value = 5; carrot.t.links.new(carrot.coord(), cw.inputs[0]); carrot = carrot.bump(cw.outputs[0], .006).m

# ===== CENÁRIO =====
def gh(x, y):
    d = math.hypot(x, y); return .10 * mn.noise(Vector((x * .35, y * .35, 1))) * min(1, d / 3) + .035 * mn.noise(Vector((x * 1.3, y * 1.3, 4))) + .10 * math.exp(-(d / .75) ** 2) + .05 * math.exp(-(math.hypot(x - 1.02, y + .30) / .3) ** 2) + max(0, d - 6) * .05
def basin(x, y):                                   # onde a água vai se juntar; o pinheirinho fica numa ilha
    d = math.hypot(x, y); return (.17 * (1 - ss(.80, 1.40, d + .22 * mn.noise(Vector((x * 1.6, y * 1.6, 9))))) - .10 * math.exp(-((d - 1.72) / .30) ** 2)) * (1 - math.exp(-(math.hypot(x - 1.02, y + .30) / .36) ** 2))
G = 240; gx = [math.copysign(abs(i / G * 2 - 1) ** 2.2, i / G * 2 - 1) * 45 for i in range(G + 1)]
ground = mesh('chao', [(x, y, gh(x, y)) for y in gx for x in gx], [(j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i) for j in range(G) for i in range(G)], chao)
kinds = [pine(f'pinheiro{k}', 5.2 + k * .8, [needle, pinesnow, wood], k + 1, 15, 11)[0] for k in range(3)]
for o in kinds: o.location = (0, 200, 0)
for i in range(120):
    a = rnd(i, 1) * math.tau; d = 6.6 + 18 * rnd(i, 2) ** 1.2; x, y = d * math.cos(a), d * math.sin(a)
    if y < 1.5 or (abs(x) < 1.6 and y < 11) or (x < 0 and d < 8.5): continue
    o = bpy.data.objects.new(f'arv{i}', kinds[i % 3].data); o.location = (x, y, gh(x, y) - .1); o.rotation_euler[2] = rnd(i, 3) * 6; s = .7 + .65 * rnd(i, 4); o.scale = (s, s, s * (1 + .2 * rnd(i, 5))); bpy.context.collection.objects.link(o)
g0 = np.array([v.co[:] for v in ground.data.vertices]); gb = np.array([basin(x, y) if abs(x) < 2.8 and abs(y) < 2.8 else 0 for x, y, _ in g0])
# céu: degradê, estrelas e lua
W = bpy.data.worlds.new('ceu'); S.world = W; W.use_nodes = True; wt = W.node_tree; bg = wt.nodes['Background']; tc = wt.nodes.new('ShaderNodeTexCoord'); sx = wt.nodes.new('ShaderNodeSeparateXYZ'); cr = wt.nodes.new('ShaderNodeValToRGB'); wt.links.new(tc.outputs['Generated'], sx.inputs[0]); wt.links.new(sx.outputs[2], cr.inputs[0]); wt.links.new(cr.outputs[0], bg.inputs[0])
E_ = cr.color_ramp.elements; E_[0].position = 0; E_[0].color = (.030, .055, .105, 1); E_[1].position = .75; E_[1].color = (.004, .010, .034, 1); e = E_.new(.22); e.color = (.012, .030, .080, 1); bg.inputs[1].default_value = 1.35
starm = glow('estrelas', (.8, .88, 1), 2.2); V, F_ = [], []
for i in range(420):
    a = rnd(i, 1) * math.pi; el = .10 + rnd(i, 2) * 1.0; d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * 90; r = .05 + .11 * rnd(i, 3) ** 4; u = d.orthogonal().normalized() * r; v = d.normalized().cross(u); k = len(V); V += [d + u, d + v, d - u, d - v]; F_.append((k, k + 1, k + 2, k + 3))
stars = mesh('estrelas', V, F_, starm); moon = ball('lua', 2.6, glow('lua', (.72, .82, 1), 1.5), 48); moon.location = (6.5, 72, 27)
for o in (stars, moon): o.visible_diffuse = o.visible_glossy = o.visible_shadow = False

# ===== PINHEIRINHO =====
TX = Vector((1.02, -.30, .05)); tree, tips = pine('pinheirinho', 1.12, [needle2, pinesnow, wood], 9, 10, 9, .22, .36, 20); tree.location = TX
pick = sorted(tips, key=lambda p: p.z); cols = [(1, .36, .05), (1, .12, .03), (1, .50, .10)]; bulbs = []
front = [p for p in pick if p.y < .12]; front = [front[int(i * (len(front) - 1) / (N_B - 1))] for i in range(N_B)]
for i, p in enumerate(front):
    m = glow(f'luz{i}', cols[i % 3], 9); b = ball(f'luz{i}', (.021, .021, .029), m, 16); b.location = TX + p + Vector((0, -.012, -.02)); b.visible_diffuse = b.visible_shadow = False; m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; bulbs.append((b, m.node_tree.nodes['Principled BSDF']))
SP = TX + Vector((0, 0, 1.20)); sv, sf = [(0, -.032, 0), (0, .032, 0)], []
for i in range(10): r = .092 if i % 2 == 0 else .042; sv.append((math.sin(i * math.pi / 5) * r, 0, math.cos(i * math.pi / 5) * r))
for i in range(10): sf += [(0, 2 + i, 2 + (i + 1) % 10), (1, 2 + (i + 1) % 10, 2 + i)]
starmat = glow('estrela', (1, .36, .04), 2); starb = starmat.node_tree.nodes['Principled BSDF']; so = mesh('estrela', sv, sf, starmat, smooth=False); so.location = SP; so.visible_diffuse = so.visible_shadow = False; tree.visible_shadow = True

# ===== BONECO =====
body = bpy.data.objects.new('corpo', None); head = bpy.data.objects.new('cabeca', None)
for o in (body, head): bpy.context.collection.objects.link(o)
def on(o, p, loc=(0, 0, 0)): o.parent = p; o.location = loc; return o
on(ball('base', (.64, .62, .57), neve, 128, .045, 2.2, 1), body, (0, 0, .52)); on(ball('peito', (.455, .44, .41), neve, 112, .04, 2.4, 5), body, (0, 0, 1.24))
for z, y in ((1.40, -.405), (1.20, -.445), (.80, -.53)): on(ball('botao', (.042, .024, .042), coal, 24, .10, 2, z), body, (.0, y, z))
parts = [o for n in ('base', 'peito', 'botao') for o in sorted((q for q in body.children if q.name.startswith(n)), key=lambda q: -q.location.z)]; p0 = [np.array([v.co[:] for v in o.data.vertices]) for o in parts[:2]]; pl = [o.location.copy() for o in parts]
HR = Vector((.43, .415, .395))
def face(yw, pt, k=1.): a, b = math.radians(yw), math.radians(pt); return Vector((math.sin(a) * math.cos(b) * HR.x, -math.cos(a) * math.cos(b) * HR.y, math.sin(b) * HR.z)) * k
skin = on(ball('rosto', HR, snow('neve rosto', 1., [(face(s * 38, -16), .15, (.95, .36, .33)) for s in (-1, 1)]), 128, .028, 2.1, 9), head)
eyes, arcs, brows = [], [], []
for s in (-1, 1):
    e = on(ball('olho', (.060, .036, .074), coal, 40), head, face(s * 21, 7, .985)); e.rotation_euler[2] = math.radians(s * 21); eyes.append(e)
    A = np.array([face(s * 21 + x * 9.5, 5 - 6.5 * (1 - x * x) + 2, 1.012) for x in np.linspace(-1, 1, 15)]); arcs.append(on(tube('olho fechado', A, .015 * np.sin(np.linspace(.35, math.pi - .35, 15)) ** .5, coal, 10), head))
    B = np.array([face(s * (21 + x * 9), 26 + 3.5 * (1 - x * x) - 1.5 * x, 1.03) for x in np.linspace(-1, 1, 9)]); brows.append(on(tube('sobrancelha', B, np.linspace(.017, .011, 9), wood, 8), head))
def mouth_p(k): return np.array([face(x * (13 + 6 * k), -15 - (3 + 6 * k) * (1 - x * x) + 0, 1.008) for x in np.linspace(-1, 1, 21)])
MR = .0165 * np.sin(np.linspace(.3, math.pi - .3, 21)) ** .5; mouth = on(tube('boca', mouth_p(1), MR, coal, 10), head)
nz = np.linspace(0, 1, 26); nose = tube('nariz', np.stack([.02 * nz ** 2, -nz * .36, .035 * np.sin(nz * 2.4)], 1), .058 * (1 - nz) ** .78 * (1 + .05 * np.sin(nz * 34)) + .004, carrot, 24); on(nose, head, face(0, -4, .93))
# gorro de dormir: base na cabeça, ponta que atrasa
CN = 44; capo = tube('gorro', np.stack([np.zeros(CN), np.zeros(CN), np.linspace(0, 1.1, CN)], 1), np.full(CN, .1), capm, 48, None, 1.); pompom = pom('pompom', .105, cream)
brim = pom('barra', .1, cream, 10); bpy.data.objects.remove(brim)
RB = 40; rim_p = lambda: np.array([(math.cos(a) * .388, math.sin(a) * .375, 0) for a in np.linspace(0, math.tau, RB)])
rim = tube('barra', rim_p(), np.stack([np.full(RB, .062), np.full(RB, .040)], 1), knit('barra', (.80, .74, .62), None, 5, 24), 16, np.tile([0, 0, 1.], (RB, 1))); capb = bpy.data.objects.new('gorro base', None); bpy.context.collection.objects.link(capb); on(capb, head, (.0, .03, .215)); capb.rotation_euler = (-.20, -.08, 0)
# cachecol de dois donos
SC = [(-.17, -.50, .98, 1), (-.16, -.475, 1.18, 1), (-.13, -.43, 1.42, 1), (.10, -.42, 1.545, 1), (.36, -.24, 1.56, 1), (.425, .05, 1.57, 1), (.24, .35, 1.58, 1), (-.10, .40, 1.58, 1), (-.38, .20, 1.57, 1), (-.41, -.10, 1.55, 1), (-.22, -.37, 1.52, 1), (.08, -.46, 1.50, 1), (.33, -.40, 1.40, .9), (.50, -.42, 1.13, .6), (.66, -.47, .87, .3), (.82, -.52, .76, .1), (.99, -.56, .74, 0), (1.22, -.46, .75, 0), (1.30, -.26, .76, 0), (1.18, -.07, .77, 0), (.97, -.03, .77, 0), (.79, -.15, .76, 0), (.78, -.38, .74, 0), (.93, -.555, .71, 0), (1.08, -.60, .60, 0), (1.12, -.605, .44, 0), (1.11, -.60, .30, 0)]
SW = [(1, 0, 0), (1, 0, 0), (.8, 0, .6)] + [(0, 0, 1)] * 21 + [(.7, 0, .7), (1, 0, 0), (1, 0, 0)]
SN = 230; sc = curve(SC, SN); sw = curve(SW, SN); sr = np.stack([.078 - .012 * ss(0, 1, 0) + 0 * sc[:, 0], .030 + 0 * sc[:, 0]], 1); scarf = tube('cachecol', sc[:, :3], sr, scarfm, 18, sw, 1.)
fr = [tube('franja', np.stack([np.full(5, x + dx) + .004 * np.sin(np.arange(5) + dx * 90), np.full(5, y), np.linspace(z, z - .11, 5)], 1), np.linspace(.009, .007, 5), cream, 6) for x, y, z in ((-.17, -.50, .985), (1.11, -.60, .305)) for dx in np.linspace(-.06, .06, 7)]
# braços de galho e luvas
def arm_r(T): return np.full(14, 1) * np.linspace(.036, .024, 14)
arms = [tube('braco', np.stack([np.linspace(0, 1, 14), np.zeros(14), np.zeros(14)], 1), arm_r(0), wood, 10) for _ in (0, 1)]; twigs = [tube('raminho', np.stack([np.linspace(0, .1, 5), np.zeros(5), np.zeros(5)], 1), np.linspace(.013, .006, 5), wood, 6) for _ in range(2)]
def mitten(side):
    import bmesh; bm = bmesh.new()
    for c, r in (((0, 0, .115), (.078, .046, .098)), ((0, 0, .05), (.060, .046, .065)), ((side * .070, 0, .085), (.030, .031, .050)), ((side * .085, 0, .108), (.027, .029, .040))):
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)))
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); o = bpy.data.objects.new('tmp', me); bpy.context.collection.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .007; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = 10; q.factor = .5
    bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = [v.co.copy() for v in ev.vertices]; F = [tuple(p.vertices) for p in ev.polygons]; bpy.data.objects.remove(o)
    m = mesh('luva', V, F, red, [(v.x * 2.6, v.z * 1.7) for v in V]); c = tube('punho', np.array([(math.cos(a) * .050, math.sin(a) * .042, .012) for a in np.linspace(0, math.tau, 24)]), np.stack([np.full(24, .030), np.full(24, .018)], 1), cream, 10, np.tile([0, 0, 1.], (24, 1))); c.parent = m; return m
mit = [mitten(1), mitten(-1)]

# ===== LUZ =====
key = light('POINT', 'estrela', 60, (1, .40, .11), SP + Vector((-.03, -.10, .05)), shadow_soft_size=.07); warm = light('POINT', 'luzinhas', 10, (1, .33, .08), TX + Vector((-.12, -.50, .55)), shadow_soft_size=.22)
sun = light('SUN', 'lua', 1.5, (.42, .62, 1)); sun.data.angle = .05; aim(sun, (-5, 7.5, 5.2), (0, 0, .8))
fill = light('AREA', 'cartao', 22, (.40, .56, 1), size=3.); aim(fill, (-3.2, -4.2, 2.6), (0, 0, 1.3)); catch = light('AREA', 'brilho', 6, (1, .80, .6), size=.6)
gleam = light('AREA', 'reflexo', 60, (1, .55, .25), size=1.5); gleam.visible_diffuse = gleam.visible_camera = False; aim(gleam, (-2.3, 4.6, 4.4), (-.1, -.2, 0))
fl = Flakes(1500, [(-4.5, -5.5, 0), (5, 9, 5.2)], Mat('floco', (.9, .93, 1), .6, fog=False, Emission_Color=(.5, .65, 1), Emission_Strength=.35).m)

# ===== DERRETER =====
wm = Mat('agua', (.10, .33, .47), .04, IOR=1.7, Metallic=.18, Coat_Weight=1., Coat_Roughness=.02); wn = wm.node('ShaderNodeTexNoise'); wn.noise_dimensions = '4D'; wn.inputs['Scale'].default_value = 3.5; wm.t.links.new(wm.coord(), wn.inputs['Vector']); wm.bump(wn.outputs[0], .03)
water = mesh('agua', [(0, 0, 0)] + [(1.75 * math.cos(a / 48 * math.tau), 1.75 * math.sin(a / 48 * math.tau), 0) for a in range(48)], [(0, a + 1, (a + 1) % 48 + 1) for a in range(48)], wm.m)
SKY1 = [(.80, .27, .11, 1), (.20, .13, .26, 1), (.03, .07, .22, 1)]
wets = [bpy.data.materials[n].node_tree.nodes['Principled BSDF'] for n in ('neve corpo', 'neve rosto')]
fogs = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; fog0 = Mat.fog[0]; sky0 = [tuple(e.color) for e in E_]
def mixc(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
WL = -.03                                          # nível final da água
def sag(t): return 1 - ss(9.9, 13.1, t) ** .9      # altura que resta: 1 inteiro, 0 poça
def melt_v(V, t):                                  # corpo em coordenadas do boneco: afunda, alarga embaixo, escorre
    a = sag(t); m = 1 - a; z = V[:, 2]; u = np.clip(z / 1.65, 0, 1); an = np.arctan2(V[:, 1], V[:, 0])
    k = 1 + .55 * m * (1 - u) - .30 * m * u + .07 * math.sin(math.pi * min(1, m * 1.1)) * np.sin(an * 9 + 2 * np.sin(z * 5)) * np.sin(an * 4 + 1)
    return np.stack([V[:, 0] * k, V[:, 1] * k, .02 + (z - .02) * a - .16 * ss(12.0, 13.2, t)], 1)
def headM4(t):
    a = sag(t); r = ss(11.2, 13.2, t); sy = 1 - .90 * r; zc = lerp3(1.86, WL + .035 + .035 * r, 1 - a); w = .012 * math.sin(t * 1.9) * r
    return Matrix.Translation((.23 * a + .02 * r, -.06 * r, zc + w * .5)) @ Rz(15 * (1 - r)) @ Matrix.Rotation(math.radians(6 - 96 * r) + w, 4, 'X') @ Matrix.Rotation(math.radians(9 * (1 - r) + 4 * r), 4, 'Y') @ Matrix.Diagonal((1 + .06 * r, sy, 1, 1)), sy, r
def lerp3(a, b, k): return a + (b - a) * k
def capM4(t, C0):
    H = headM4(min(t, 11.2))[0]; q = ss(10.9, 12.9, t); A = H @ C0; B = Matrix.Translation((-.62, .92, .05)) @ Rz(-12) @ Matrix.Rotation(math.radians(-10), 4, 'Y'); a, b = A.decompose(), B.decompose()
    M = a[1].slerp(b[1], q).to_matrix().to_4x4(); p = a[0].lerp(b[0], q); p.z = max(.05, a[0].z - (1.86 - headM4(t)[0].translation.z) + (1.86 - H.translation.z)) if q < 1 else .05; M.translation = p; return M

def Rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def headM(t):
    br = .006 * math.sin(t * 2.1); B = Matrix.Rotation(math.radians(lean(t)), 4, 'Y')
    return B, B @ Matrix.Translation((.0, -.015, 1.86 + br)) @ Rz(yaw(t)) @ Matrix.Rotation(math.radians(pitch(t)), 4, 'X') @ Matrix.Rotation(math.radians(roll(t)), 4, 'Y')
def pose(t):
    sh = 0 if t < CUT1 - 1e-6 else 1 if t < CUT2 - 1e-6 else 2 if t < CUT3 - 1e-6 else 3; B, H = headM(t); a_, sy, r_ = 1., 1., 0.
    if sh == 3: a_ = sag(t); B = Matrix.Rotation(math.radians(7 * a_), 4, 'Y'); H, sy, r_ = headM4(t)
    sq = 1 if sh == 3 else 1 - .025 * (ss(2.7, 2.95, t) - ss(2.95, 3.3, t)) + .004 * math.sin(t * 2.1); body.matrix_world = B @ Matrix.Diagonal((2 - sq, 2 - sq, sq, 1)); head.matrix_world = Matrix.Translation((0, 0, (sq - 1) * 1.7)) @ H; H = head.matrix_world.copy()
    k_ = 1 - a_
    for o, v, l in zip(parts[:2], p0, pl): move(o, melt_v(v + np.array(l), t) - np.array(l) if sh == 3 else v)
    for i, (o, l) in enumerate(zip(parts[2:], pl[2:])):
        q = Vector(melt_v(np.array([l[:]]), t)[0]) if sh == 3 else l; o.location = q.lerp(Vector(((-.52, -.62, WL + .02), (.40, -.80, WL + .02), (-.16, -1.02, WL + .02))[i]), ss(11.4, 13.2, t))
    skin.location.y = 2.1 * ss(12.5, 13.9, t); nose.scale.y = (1 - .35 * r_) / sy
    z_ = -.35 + (WL + .35) * ss(10.6, 13.3, t) if sh == 3 else -.6; water.location.z = z_; water.hide_render = sh != 3; wn.inputs['W'].default_value = t * .35
    G1 = g0.copy(); G1[:, 2] -= gb * ss(10.2, 12.8, t); move(ground, G1)
    for w_ in wets: w_.inputs['Roughness'].default_value = .62 - .34 * ss(9.6, 10.8, t); w_.inputs['Coat Weight'].default_value = .7 * ss(9.6, 11, t)
    c = closed(t); b = blink(t)
    for e, a in zip(eyes, arcs): e.hide_render = c > .55; a.hide_render = c <= .55; e.scale = (1 + .1 * max(b, c), 1, max(.10, 1 - .9 * max(b, c)))
    for i, w in enumerate(brows): w.location = (0, 0, .022 * smile(t) - .012 * c - .010 * b + (.012 * wave(t) if i else 0))
    move(mouth, tube_v(mouth_p(smile(t)), MR, 10))
    # gorro: cada anel segue a cabeça de um instante anterior
    C0 = Matrix.Translation((.0, .03, .215)) @ capb.rotation_euler.to_matrix().to_4x4(); sp = [(0, 0, -.02), (0, .0, .10), (.03, .03, .235), (.13, .10, .325), (.29, .17, .30), (.41, .21, .14), (.455, .22, -.04)]; rr = [(.400,), (.378,), (.285,), (.185,), (.120,), (.075,), (.045,)]
    P = curve(sp, CN); R = curve(rr, CN)[:, 0]; Q = []
    if sh < 3: rim.matrix_world = H @ C0
    else: CM = capM4(t, C0); rim.matrix_world = CM
    for i in range(CN):
        u = i / (CN - 1); lag = .30 * max(0, u - .3); M = headM(t - lag)[1] if lag else headM(t)[1]; M = Matrix.Translation((0, 0, (sq - 1) * 1.7)) @ M; Q.append((M @ C0) @ Vector(P[i]) if sh < 3 else CM @ Vector((P[i][0], P[i][1], P[i][2])))
    Q = np.array(Q); Wd = np.array((H @ C0 if sh < 3 else CM).to_3x3() @ Vector((0, 1, 0))); move(capo, tube_v(Q, R, 48, np.tile(Wd, (CN, 1)))); pompom.location = Q[-1] + (Q[-1] - Q[-3]) * .6 + np.array([0, 0, -.05])
    X = np.array([np.array(p[:3]) * (1 - p[3]) + np.array(B @ Vector(p[:3])) * p[3] for p in sc]); SW_ = sw
    if sh == 3:                                    # o laço do pescoço desce e emoldura o rosto na água
        for i, p in enumerate(sc):
            dn = max(0, 1.52 - p[2]) if i < 40 else 0; w4 = clamp(p[3]); en = np.array([p[0] * 1.32, p[1] * 1.32 - dn * .75 - .04, WL + .035 + .02 * math.sin(i * .5) + (.05 if 40 < i < 60 else 0)]) if w4 > .95 else np.array([p[0] + .1 * w4, p[1] - .15 * w4, WL + .04]); X[i] = X[i] * (1 - w4 * k_) + en * w4 * k_
        rad = X * [1, 1, 0]; rad /= np.linalg.norm(rad, axis=1)[:, None] + 1e-6; kk = (np.clip(sc[:, 3], 0, 1) * k_)[:, None]; tl = np.arange(SN)[:, None] < 26; SW_ = sw * (1 - kk) + np.where(tl, sw, rad) * kk
    move(scarf, tube_v(X, sr, 18, SW_))
    for o in fr[:7]: o.matrix_world = B if sh < 3 else Matrix.Translation(Vector(X[0])) @ Matrix.Rotation(math.radians(-90 * k_), 4, 'X') @ Matrix.Translation((.17, .50, -.98))
    # braço esquerdo da tela acena; o outro pousa perto do pinheirinho
    k = lift(t); w = wave(t); sho = Vector((-.40, -.08, 1.36)); rest = [Vector((-.70, -.16, 1.10)), Vector((-.86, -.30, .84))]; up = [Vector((-.74, -.30, 1.36)), Vector((-.73 - .22 * w, -.42, 1.80 - .03 * abs(w)))]; arc = Vector((-.16, -.10, 0)) * math.sin(math.pi * clamp(k))
    el, wr = rest[0].lerp(up[0], k), rest[1].lerp(up[1], k) + arc; A = [(sho, el, wr)]; w2 = .02 * math.sin(t * 1.6); A.append((Vector((.39, -.10, 1.33)), Vector((.62, -.02, 1.22)), Vector((.80, -.05, 1.04 + w2))))
    for i, (a, e, r) in enumerate(A):
        a, e, r = B @ a, B @ e, B @ r
        if sh == 3: f_ = (((-.62, -.05), (-.92, -.22), (-1.20, -.46)), ((.55, .32), (.78, .52), (1.04, .66)))[i]; a, e, r = [Vector((lerp3(p.x, q[0], k_), lerp3(p.y, q[1], k_), lerp3(p.z, .06 + .02 * j, k_))) for j, (p, q) in enumerate(zip((a, e, r), f_))]
        g = curve([a, a.lerp(e, .5) + Vector((0, 0, .015)), e, e.lerp(r, .5) + Vector((.012, 0, 0)), r], 14); move(arms[i], tube_v(g, arm_r(0), 10)); d = (r - e).normalized(); side = (e - a).cross(d).normalized(); j = Vector(g[6]); move(twigs[i], tube_v(np.array([j + (d * -.3 + Vector((-1 if i == 0 else 1, -.2, .8))).normalized() * .15 * s for s in np.linspace(0, 1, 5)]), np.linspace(.014, .006, 5), 6))
        flop = d if i else (d + Vector((-.55 * math.cos((t - 3.42) * math.tau * 1.45) * ss(3.3, 3.6, t) * ss(5.2, 4.9, t) * .6, 0, 0))).normalized(); y = Vector((0, 1, 0)); x = y.cross(flop).normalized(); y = flop.cross(x); M = Matrix((x, y, flop)).transposed().to_4x4(); M.translation = r - flop * .02; mit[i].matrix_world = M @ Matrix.Scale(1.22, 4)
    # luzes
    tot = 0
    for i, (o, m) in enumerate(bulbs): x = bulb(i, t); tot += x / N_B; m.inputs['Emission Strength'].default_value = 2.4 * x + .02
    s = star(t); starb.inputs['Emission Strength'].default_value = 3.2 * s; key.data.energy = (150, 120, 62, 62)[sh] * s; warm.data.energy = (30, 24, 12, 12)[sh] * tot; fill.data.energy = (10, 16, 26, 26)[sh]
    dw = ss(8.6, 12.2, t) if sh == 3 else 0         # amanhecer
    for e_, a, b_ in zip(E_, sky0, SKY1): e_.color = mixc(a, b_, dw)
    for f_ in fogs: f_.inputs[0].default_value = (*mixc(fog0, (.50, .23, .16), dw), 1)
    sun.data.color = mixc((.42, .62, 1), (1, .50, .20), dw); sun.data.energy = 1.5 + 6.5 * dw; aim(sun, Vector((-5, 7.5, 5.2)).lerp(Vector((-7, -2.2, 3.6)), dw), (0, 0, .8))
    fill.data.color = mixc((.40, .56, 1), (.75, .66, 1), dw); starm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.2 * (1 - dw); fl.o.hide_render = sh == 3
    gleam.data.energy = 34 * dw; gleam.hide_render = sh != 3
    # câmera
    fc = H @ Vector((0, -.38, .03))
    if sh == 0: e = ss(-.6, 3.0, t); eye = Vector((.10 - .25 * e, -6.2 + .7 * e, .95)); at = Vector((.30, 0, 1.36)); lens = 40; fs = 2.2
    elif sh == 1: e = ss(2.0, 6.0, t); eye = Vector((1.05 - .16 * e, -4.05 + .16 * e, .92)); at = Vector((.03, -.05, 1.46)); lens = 33.5; fs = 1.6
    elif sh == 3: e = ss(9.7, 13.6, t); eye = Vector((.10, -5.5 + 2.45 * e, 1.25 + 1.85 * e - .10 * ss(13, 16, t))); at = Vector((.18, -.02 + .16 * e, 1.18 - 1.13 * e)); lens = 38 - 1.5 * e; fs = 2.8; fc = at
    else: e = ss(5.0, 9.6, t); eye = Vector((.52, -3.60 + .30 * e, 1.50)); at = Vector((.47, 0, 1.75)); lens = 46; fs = 2.0
    eye += drift(t, .012, sh * 5); aim(cam, eye, at); cam.data.lens = lens; cam.data.sensor_height = 36; cam.data.dof.focus_distance = max(.5, (fc - eye).dot((at - eye).normalized())); cam.data.dof.aperture_fstop = fs
    moon.hide_render = sh in (1, 3)
    aim(catch, eye + Vector((.55, .2, .55)), fc); fl.set(t + 20, eye, fc, .5)
if __name__ == '__main__': run(pose, END)
