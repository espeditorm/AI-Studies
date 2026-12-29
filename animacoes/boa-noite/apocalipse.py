"""Boa noite, versão apocalipse: a mesma despedida, com o mundo surreal em chamas atrás. Reusa a cena de filme.py e troca céu, floresta, luz e câmera final."""
import filme as F
from filme import *
FOG = (.16, .030, .010); Mat.fog = (FOG, 7., .040); S.cycles.transparent_max_bounces = 40
clock = []                                          # nós que recebem o tempo a cada quadro
def ticker(m): v = m.node('ShaderNodeValue'); clock.append(v.outputs[0]); return v.outputs[0]
class Tree(Mat):
    def __init__(s, t): s.t, s.N = t, t.nodes

# ===== CÉU: redemoinho de fogo em torno da lua =====
MOON = Vector((9.0, 72, 30)); MD = MOON.normalized(); w = Tree(wt); tt = ticker(w); gen = tc.outputs['Generated']
q = w.node('ShaderNodeVectorMath'); q.operation = 'DOT_PRODUCT'; wt.links.new(gen, q.inputs[0]); q.inputs[1].default_value = MD
dist = w.n('ARCCOSINE', w.n('MINIMUM', q.outputs['Value'], .9999)); ang = w.n('ADD', w.n('DIVIDE', 1.5, w.n('ADD', dist, .22)), w.n('MULTIPLY', tt, .10))
vr = w.node('ShaderNodeVectorRotate'); wt.links.new(gen, vr.inputs['Vector']); vr.inputs['Axis'].default_value = MD; wt.links.new(ang, vr.inputs['Angle'])
def n4(m, vec, scale, detail, W_, dist_=0.):
    q = m.node('ShaderNodeTexNoise'); q.noise_dimensions = '4D'; m.t.links.new(vec, q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; q.inputs['Distortion'].default_value = dist_; m.put(q.inputs['W'], W_); return q.outputs[0]
def smooth(m, a, b, x):
    q = m.node('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; m.put(q.inputs[0], x); q.inputs[1].default_value = a; q.inputs[2].default_value = b; return q.outputs[0]
cl = n4(w, vr.outputs[0], 3.6, 5, w.n('MULTIPLY', tt, .10), .8); cf = smooth(w, .42, .72, cl)
col = w.mix(cf, (.020, .004, .008), (.62, .085, .010)); col = w.mix(smooth(w, .64, .80, cl), col, (1.5, .42, .05))
col = w.mix(w.n('MULTIPLY', w.n('EXPONENT', w.n('MULTIPLY', w.n('MAXIMUM', sx.outputs[2], 0.), -7.)), .85), col, (.95, .20, .025))
wt.links.new(col, bg.inputs[0]); bg.inputs[1].default_value = .95; W.cycles.sampling_method = 'MANUAL'; W.cycles.sample_map_resolution = 128
stars.hide_render = moon.hide_render = True

# ===== LUA RACHADA que também derrete =====
lm = Mat('lua lava', (0, 0, 0), 1., fog=False); vo = lm.node('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = .30
wob = lm.node('ShaderNodeVectorMath'); wob.operation = 'ADD'; lm.t.links.new(lm.coord(), wob.inputs[0]); nn = lm.node('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .5; lm.t.links.new(lm.coord(), nn.inputs['Vector']); lm.t.links.new(nn.outputs[1], wob.inputs[1]); lm.t.links.new(wob.outputs[0], vo.inputs['Vector'])
hot = lm.n('SUBTRACT', 1., smooth(lm, .0, .16, vo.outputs[0])); sep = lm.node('ShaderNodeSeparateXYZ'); lm.t.links.new(lm.coord(), sep.inputs[0]); hot = lm.n('MAXIMUM', hot, smooth(lm, -1.0, -6.5, sep.outputs[2]))
rock = lm.mix(lm.noise(1.1, 5), (.10, .018, .012), (.50, .13, .06)); lm.set('Emission Color', lm.mix(hot, rock, (2.6, .80, .12))); lm.set('Emission Strength', 1.)
LR = 6.2; lua = ball('lua lava', LR, lm.m, 160, .03, 1.4, 3); lua.location = MOON; l0 = np.array([v.co[:] for v in lua.data.vertices])
DR = [(-3.9, .55, 4.2, .3), (-2.4, .75, 8.5, 1.1), (-.9, .50, 5.0, .0), (.7, .85, 11., .7), (2.3, .55, 6.0, 1.7), (3.7, .60, 7.8, .4)]   # x, raio, comprimento, atraso
def drip_p(d, t):
    x, r, L, a = d; k = .22 + .78 * ss(a - 1, 15.4 + a * .5, t); z0 = -math.sqrt(LR ** 2 - x * x) + .9; l = L * k; s = np.linspace(0, 1, 18)
    return np.stack([np.full(18, x) + .10 * np.sin(s * 5 + x), np.full(18, -1.), z0 - l * s], 1), r * (.50 + 1.0 * np.exp(-s * 5) + .55 * np.exp(-((s - .93) / .07) ** 2)) * np.sqrt(np.clip((1 - s) * 22, .02, 1))
drips = [tube('pingo', *drip_p(d, 0), lm.m, 16) for d in DR]; shards = []
for o in drips: o.location = MOON
for i in range(16):                                 # lascas da lua soltas no espaço
    a = 1.0 + rnd(i, 1) * 2.6; o = ball(f'lasca{i}', [.25 + .75 * rnd(i, k) ** 2 for k in (2, 3, 4)], lm.m, 12, .3, 2, i); shards.append((o, a, LR + 1.0 + 4.5 * rnd(i, 5)))
for o in [lua] + drips + [s[0] for s in shards]: o.visible_diffuse = o.visible_shadow = False

# ===== FLORESTA CARBONIZADA =====
ch = Mat('carvao vivo', (.012, .009, .008), .8); em = smooth(ch, .60, .74, ch.noise(2.6, 4)); ch.set('Emission Color', (1, .16, .015)); ch.set('Emission Strength', ch.n('MULTIPLY', em, 1.6))
ash = Mat('cinza', (.10, .075, .07), .9).m; trunk = Mat('tronco preto', (.015, .010, .008), .9).m
for n_, o in enumerate(kinds): new = pine(f'queimado{n_}', 5.2 + n_ * .8, [ch.m, ash, trunk], n_ + 1, 15, 11, 0.)[0]; new.location = (0, 200, 0); old = o.data; o.data = new.data; [setattr(q, 'data', new.data) for q in bpy.data.objects if q.data == old]
for o in kinds:
    for i, m in enumerate((ch.m, ash, trunk)): o.data.materials[i] = m
trees = [o for o in bpy.data.objects if o.name.startswith('arv')]; hs = [5.2, 6.0, 6.8]
fly = []                                            # pinheiros arrancados, de cabeça para baixo, flutuando em chamas
for i, (x, y, z, s) in enumerate([(-3.6, 17, 9.6, .50), (4.9, 21, 8.2, .46), (-6.4, 26, 14.5, .62), (1.2, 30, 16.5, .5), (-1.4, 24, 11.6, .34), (7.8, 27, 13.5, .5)]):
    o = bpy.data.objects.new(f'voa{i}', kinds[i % 3].data); o.scale = (s,) * 3; bpy.context.collection.objects.link(o); fly.append((o, Vector((x, y, z)), s, hs[i % 3]))

# ===== FOGO: cartões translúcidos com ruído que sobe =====
fm = bpy.data.materials.new('fogo'); fm.use_nodes = True; f = Tree(fm.node_tree); ft = ticker(f); uv = f.node('ShaderNodeSeparateXYZ'); f.t.links.new(f.coord('UV'), uv.inputs[0]); u, v = uv.outputs[0], uv.outputs[1]
sd = f.n('MULTIPLY', f.node('ShaderNodeObjectInfo').outputs['Random'], 50.); asp = f.node('ShaderNodeAttribute'); asp.attribute_type = 'OBJECT'; asp.attribute_name = 'sp'
def fv(kx, ky, sp): c = f.node('ShaderNodeCombineXYZ'); f.put(c.inputs[0], f.n('ADD', f.n('MULTIPLY', u, kx), sd)); f.put(c.inputs[1], f.n('SUBTRACT', f.n('MULTIPLY', v, ky), f.n('MULTIPLY', f.n('MULTIPLY', ft, asp.outputs['Fac']), sp))); return c.outputs[0]
big = n4(f, fv(2.2, 2.0, 1.35), 1., 2, f.n('ADD', sd, f.n('MULTIPLY', ft, .5))); fine = n4(f, fv(6.5, 4.2, 2.6), 1., 3, f.n('ADD', sd, f.n('MULTIPLY', ft, .9)))
xx = f.n('ABSOLUTE', f.n('ADD', f.n('SUBTRACT', u, .5), f.n('MULTIPLY', f.n('MULTIPLY', f.n('SUBTRACT', big, .5), v), 1.5)))
wid = f.n('MULTIPLY', smooth(f, -.10, .16, v), f.n('MULTIPLY', f.n('POWER', f.n('MAXIMUM', f.n('SUBTRACT', 1., v), 0.), .75), f.n('MULTIPLY', .43, f.n('POWER', f.n('ADD', v, .04), .16))))
den = f.n('SUBTRACT', f.n('SUBTRACT', 1., f.n('DIVIDE', xx, f.n('ADD', wid, .001))), f.n('MULTIPLY', f.n('SUBTRACT', 1., fine), f.n('ADD', .25, f.n('MULTIPLY', v, 1.15))))
edge = f.n('MULTIPLY', smooth(f, 0., .07, v), f.n('MULTIPLY', smooth(f, 0., .08, u), smooth(f, 1., .92, u))); I = f.n('MULTIPLY', smooth(f, -.12, .80, f.n('ADD', den, f.n('MULTIPLY', f.n('SUBTRACT', fine, .5), .9))), edge)
fc_ = f.mix(smooth(f, .05, .50, I), (.50, .012, .001), (1., .090, .002)); fc_ = f.mix(smooth(f, .55, 1., I), fc_, (1., .30, .020))
em = f.node('ShaderNodeEmission'); f.put(em.inputs[0], fc_); f.put(em.inputs[1], f.n('ADD', .35, f.n('MULTIPLY', f.n('POWER', I, 2.), 2.6))); tr = f.node('ShaderNodeBsdfTransparent'); ad = f.node('ShaderNodeMixShader'); f.t.links.new(f.n('MULTIPLY', smooth(f, .0, .55, I), .94), ad.inputs[0]); f.t.links.new(tr.outputs[0], ad.inputs[1]); f.t.links.new(em.outputs[0], ad.inputs[2]); f.t.links.new(ad.outputs[0], f.N['Material Output'].inputs[0])
card = mesh('fogo base', [(-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1)], [(0, 1, 2, 3)], fm, [(0, 0), (1, 0), (1, 1), (0, 1)]); card.location = (0, 300, 0); card['sp'] = 1.
def flame(x, y, z, w_, h):
    o = bpy.data.objects.new('fogo', card.data); o['sp'] = clamp(2.2 / h ** .5, .7, 1.8); o.location = (x, y, z); o.scale = (w_, 1, h); o.rotation_euler[2] = -math.atan2(x - .2, y + 4.5); o.visible_diffuse = o.visible_shadow = False; bpy.context.collection.objects.link(o); return o
nf = 0
for i, o in enumerate(trees):
    x, y, z = o.location; H = hs[i % 3] * o.scale.z
    if abs(x) > 3.5 + .55 * (y + 5) or y > 23: o.hide_render = abs(x) > 6 + .7 * (y + 5); continue
    for k in range(2): nf += 1; hh = H * (.75 + .55 * rnd(i, 10 + k)) * (.62 if .2 < x / (y + 5.5) < .5 and y < 14 else 1); flame(x + (rnd(i, 12 + k) - .5) * 1.1, y - .5 - k * .7, z + H * .02 + k * H * .12, hh * (.52 + .2 * rnd(i, 14 + k)), hh)
for i in range(44): x = (rnd(i, 21) - .5) * 17; y = 6.4 + 6 * rnd(i, 22); h = .7 + 1.5 * rnd(i, 23) ** 2; flame(x, y, gh(x, y) - .06, h * .95, h)
creep = []                                          # fogo rasteiro que chega perto no último plano
for i in range(56): x = (i / 55 - .5) * 11 + (rnd(i, 31) - .5) * .9; y = 2.1 + 3.6 * rnd(i, 32) + .05 * x * x; creep.append((flame(x, y, gh(x, y) - .05, 1, 1), .75 + 1.9 * rnd(i, 33) ** 1.6, rnd(i, 34)))
ffl = [[flame(0, 0, 0, 1, 1) for _ in range(3)] for _ in fly]
espelho = [flame(x, y, 0, 6., h) for x, y, h in ((-3.2, 6, 8.5), (.4, 7, 11), (3.6, 6.4, 9))]          # só a água enxerga
for o in espelho: o.visible_camera = False; o.visible_glossy = True
print('chamas nas arvores', nf, flush=True)

# ===== BRASAS E LUZ =====
wm.set('Metallic', .30); wm.set('Base Color', (.20, .50, .64)); Mat.fog = None; brasa = glow('brasa', (1, .20, .015), 3.2); emb = Flakes(2600, [(-4.5, -5., 0), (5, 9, 5.6)], brasa, .0085, (.22, -.10, .85)); emb.o.visible_diffuse = emb.o.visible_shadow = False
back = [light('AREA', f'incendio{i}', 0, (1, .25, .045), size=5.) for i in (0, 1)]; aim(back[0], (-5.5, 6.5, 3.4), (0, 0, .9)); aim(back[1], (5.5, 7.5, 3.8), (0, 0, .9))
for o in back: o.visible_camera = o.visible_glossy = False
def flick(t, s): return 1 + .16 * mn.noise(Vector((t * 3.1, s, 0))) + .10 * mn.noise(Vector((t * 7.3, s, 5)))

def pose(t):
    F.pose(t); sh = 0 if t < CUT1 - 1e-6 else 1 if t < CUT2 - 1e-6 else 2 if t < CUT3 - 1e-6 else 3; heat = ss(9.2, 11.5, t)
    for c in clock: c.default_value = t
    moon.hide_render = stars.hide_render = fl.o.hide_render = True
    for f_ in fogs: f_.inputs[0].default_value = (*FOG, 1)
    for d, o in zip(DR, drips): move(o, tube_v(*drip_p(d, t), 16))
    for i, (o, a, r) in enumerate(shards): a += t * .018; o.location = MOON + Vector((math.cos(a) * r, -1, math.sin(a) * r)); o.rotation_euler = (t * .2 + i, t * .15 * (rnd(i) - .5) + i, 0)
    for i, (o, p, s, H) in enumerate(fly):
        q = p + Vector((.35 * math.sin(t * .30 + i), 0, .10 * t + .25 * math.sin(t * .42 + i * 2))); L = H * s; tilt = math.radians(180 + 26 * math.sin(i * 2.3) + 2.2 * t * (1 if i % 2 else -1)); M = Matrix.Rotation(tilt, 4, 'Y') @ Rz(i * 50 + t * 5); M = Matrix.Translation(q) @ M @ Matrix.Translation((0, 0, -L * .5)); o.matrix_world = M @ Matrix.Scale(s, 4)
        for k, fo in enumerate(ffl[i]): e = Vector(M @ Vector((0, 0, L * (.12 + .30 * k)))); h = L * (1.15 - .12 * k); fo.location = e + Vector((0, -.6 - .2 * k, -h * .12)); fo.scale = (h * .62, 1, h)
    for o, h, r in creep: k = .02 + ss(9.3 + r * 1.2, 11.6 + r * 1.6, t) if sh == 3 else 0; o.hide_render = k == 0; o.scale = (max(.01, (.35 + h * .8) * k), 1, max(.01, h * k))
    # luz: contraluz de incêndio, rosto legível
    sun.data.color = (1, .30, .07); sun.data.energy = (3.4 + 1.4 * heat) * flick(t, 1); aim(sun, (-4.2, 7.5, 3.8), (0, 0, .8))
    for i, o in enumerate(back): o.data.energy = (330 + 170 * heat) * flick(t, 3 + i * 4)
    fill.data.color = (.50, .55, 1); fill.data.energy = (34, 40, 44, 74)[sh]; gleam.data.energy = 14 * ss(11, 13, t)
    cam_ = cam.matrix_world.translation.copy(); fp = head.matrix_world @ Vector((0, -.38, .03))
    if sh == 3:
        e = ss(9.7, 13.4, t); eye = Vector((.12, -5.5 + 1.95 * e, 1.25 + 1.40 * e)) + drift(t, .012, 15); at = Vector((.18, 0, 1.30 - .56 * e)); aim(cam, eye, at); cam.data.lens = 38 - 8 * e
        fp = Vector((.1, -.05, 1.5 - 1.45 * e)); cam.data.dof.focus_distance = (fp - eye).dot((at - eye).normalized()); cam_ = eye; aim(catch, eye + Vector((.55, .2, .55)), fp)
    emb.set(t + 20, cam_, fp, .42)
if __name__ == '__main__': run(pose, END)
