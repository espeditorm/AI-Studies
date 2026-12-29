"""Peças reutilizáveis para filmes 3D no Blender (módulo bpy). Metros, segundos, z para cima; o herói olha para -y."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise as mn

# ---------- tempo ----------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, t):
    u = clamp((t - a) / (b - a)); return u * u * (3 - 2 * u)
def keys(K):
    """[(tempo, valor)...] -> função suave que para em cada chave"""
    def f(t):
        if t <= K[0][0]: return K[0][1]
        for (a, x), (b, y) in zip(K, K[1:]):
            if t < b: return x + (y - x) * ss(a, b, t)
        return K[-1][1]
    return f
def rnd(i, k=0):
    x = math.sin(i * 127.1 + k * 311.7 + 7.3) * 43758.5453; return x - math.floor(x)
def drift(t, amp, seed): return Vector([mn.noise(Vector((t * .7, seed + i * 9.1, .3))) * amp for i in range(3)])

# ---------- materiais ----------
class Mat:
    """Principled + névoa por distância. m.n('MULTIPLY', a, b) encadeia contas de nós."""
    fog = ((.018, .036, .075), 5., .055)          # cor, metros limpos, densidade
    def __init__(s, name, color=(.8, .8, .8), rough=.6, fog=True, **inp):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.N = s.t.nodes
        s.b = s.N['Principled BSDF']; s.set('Base Color', color); s.set('Roughness', rough)
        for k, v in inp.items(): s.set(k.replace('_', ' '), v)
        if fog and Mat.fog:
            c, clear, k = Mat.fog
            d = s.node('ShaderNodeCameraData').outputs['View Distance']
            f = s.n('SUBTRACT', 1., s.n('EXPONENT', s.n('MULTIPLY', s.n('MAXIMUM', s.n('SUBTRACT', d, clear), 0.), -k)))
            f = s.n('MULTIPLY', f, s.node('ShaderNodeLightPath').outputs['Is Camera Ray'])
            e = s.node('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1)
            x = s.node('ShaderNodeMixShader'); s.t.links.new(f, x.inputs[0]); s.t.links.new(s.b.outputs[0], x.inputs[1]); s.t.links.new(e.outputs[0], x.inputs[2])
            s.t.links.new(x.outputs[0], s.N['Material Output'].inputs[0])
    def node(s, k): return s.N.new(k)
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif hasattr(sock.default_value, '__len__') and not isinstance(v, (int, float)): sock.default_value = (*v, 1)[:len(sock.default_value)]
        else: sock.default_value = v
    def set(s, k, v): s.put(s.b.inputs[k], v); return s
    def n(s, op, a, b=0.):
        q = s.node('ShaderNodeMath'); q.operation = op; s.put(q.inputs[0], a); s.put(q.inputs[1], b); return q.outputs[0]
    def coord(s, k='Object'): return s.node('ShaderNodeTexCoord').outputs[k]
    def noise(s, scale, detail=3., vec=None):
        q = s.node('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail
        s.t.links.new(vec or s.coord(), q.inputs['Vector']); return q.outputs[0]
    def mix(s, f, a, b):
        q = s.node('ShaderNodeMix'); q.data_type = 'RGBA'; s.put(q.inputs[0], f); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def bump(s, h, dist, strength=1.):
        q = s.node('ShaderNodeBump'); q.inputs['Strength'].default_value = strength; q.inputs['Distance'].default_value = dist
        s.t.links.new(h, q.inputs['Height']); s.t.links.new(q.outputs[0], s.b.inputs['Normal']); return s
def snow(name='neve', scale=1., blush=None):
    m = Mat(name, (.86, .89, .94), .62, Subsurface_Weight=.25, Subsurface_Radius=(.05, .06, .08), Subsurface_Scale=.6)
    h = m.n('ADD', m.n('MULTIPLY', m.noise(9 * scale), 1.), m.n('ADD', m.n('MULTIPLY', m.noise(45 * scale), .35), m.n('MULTIPLY', m.noise(210 * scale, 2), .14)))
    if blush:                                       # [(centro, raio, cor)] em coordenadas do objeto
        c = (.86, .89, .94)
        for p, r, col in blush:
            q = m.node('ShaderNodeVectorMath'); q.operation = 'DISTANCE'; m.t.links.new(m.coord(), q.inputs[0]); q.inputs[1].default_value = p
            f = m.n('MAXIMUM', m.n('SUBTRACT', 1., m.n('DIVIDE', q.outputs['Value'], r)), 0.); c = m.mix(m.n('MULTIPLY', m.n('POWER', f, .8), .75), c, col)
        m.set('Base Color', c)
    return m.bump(h, .03).m
def knit(name, c1, c2=None, cols=40., rows=60., stripe=8.):
    """tricô em V sobre UV (u em volta, v ao longo)"""
    m = Mat(name, c1, .85, Sheen_Weight=.5, Sheen_Roughness=.4)
    q = m.node('ShaderNodeSeparateXYZ'); m.t.links.new(m.coord('UV'), q.inputs[0]); u, v = q.outputs[0], q.outputs[1]
    a = m.n('ABSOLUTE', m.n('SUBTRACT', m.n('FRACT', m.n('MULTIPLY', u, cols)), .5)); r = m.n('MULTIPLY', v, rows)
    leg = m.n('SINE', m.n('MULTIPLY', a, 2 * math.pi)); st = m.n('SINE', m.n('MULTIPLY', m.n('FRACT', m.n('ADD', r, a)), math.pi))
    h = m.n('POWER', m.n('MAXIMUM', m.n('MULTIPLY', leg, st), .0001), .5); f = m.n('ADD', h, m.n('MULTIPLY', m.noise(160), .25))
    base = c1
    if c2: base = m.mix(m.n('GREATER_THAN', m.n('FRACT', m.n('DIVIDE', m.n('FLOOR', r), stripe)), .5), c1, c2)
    m.set('Base Color', m.mix(m.n('SUBTRACT', 1., h), base, tuple(x * .35 for x in c1))); return m.bump(f, .012).m
def glow(name, color, power=1.):
    m = Mat(name, (0, 0, 0), 1., fog=False); m.set('Emission Color', color); m.set('Emission Strength', power); return m.m

# ---------- malhas ----------
def mesh(name, V, F, mat, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if uv is not None:
        L = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
        L.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    for x in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(x)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def move(o, V): o.data.vertices.foreach_set('co', np.asarray(V, float).ravel()); o.data.update()
def ball(name, r, mat, seg=64, lump=0., freq=3., seed=0.):
    """esfera/elipsoide com relevo modelado à mão"""
    r = Vector(r if hasattr(r, '__len__') else (r, r, r)); V, F, n = [], [], seg // 2
    for i in range(n + 1):
        for j in range(seg):
            a, b = math.pi * i / n, 2 * math.pi * j / seg; d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
            k = 1 + lump * mn.fractal(d * freq + Vector((seed, 0, 0)), 1., 2., 3); V.append([d[q] * r[q] * k for q in range(3)])
    for i in range(n):
        for j in range(seg): F.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg))
    return mesh(name, V, F, mat)
def rbox(name, size, r, mat, seg=5):
    """caixa de cantos arredondados, centrada na origem"""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector([v.co[k] * size[k] for k in range(3)])) for v in bm.verts]
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES'); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def curve(P, n):
    """Catmull-Rom por pontos de qualquer dimensão"""
    P = np.asarray(P, float); m = len(P) - 1; out = []
    for i in range(n):
        x = i / (n - 1) * m; k = min(int(x), m - 1); t = x - k; a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, m)]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def tube_v(P, R, sides=16, W=None):
    """vértices de um tubo; R = raio ou (largura, espessura) por ponto; W = direção da largura por ponto"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    R = np.asarray(R, float); R = np.stack([R, R], 1) if R.ndim == 1 else R; w = np.array([.13, .31, .94]) if W is None else None; V = []
    for i in range(n):
        x = np.asarray(W[i], float) if W is not None else w
        x = x - T[i] * x.dot(T[i]); x /= np.linalg.norm(x) + 1e-9; w = x; y = np.cross(T[i], x)
        for j in range(sides):
            a = 2 * math.pi * j / sides; V.append(P[i] + x * math.cos(a) * R[i, 0] + y * math.sin(a) * R[i, 1])
    return np.array(V)
def tube(name, P, R, mat, sides=16, W=None, scale_v=1.):
    n = len(P); V = tube_v(P, R, sides, W); F = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    F += [tuple(range(sides))[::-1], tuple((n - 1) * sides + j for j in range(sides))]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return mesh(name, V, F, mat, [(1 - abs(1 - 2 * j / sides), L[i] * scale_v) for i in range(n) for j in range(sides)])
def pom(name, r, mat, n=900):
    V, F = [], []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z)) + Vector([rnd(i, k) - .5 for k in range(3)]) * .35; d.normalize()
        s = d.orthogonal().normalized(); t = d.cross(s); e = r * (.85 + .3 * rnd(i, 5)); w = r * .07; k = len(V)
        V += [s * w, t * w - s * w * .5, -t * w - s * w * .5, d * e * .8 + s * w, d * e * .8 + t * w - s * w * .5, d * e * .8 - t * w - s * w * .5, d * e]
        F += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4), (k + 2, k, k + 3, k + 5), (k + 3, k + 4, k + 6), (k + 4, k + 5, k + 6), (k + 5, k + 3, k + 6)]
    return mesh(name, V, F, mat)
def pine(name, H, mats, seed=0, tiers=13, per=9, snowy=1., width=.36, needles=26):
    """pinheiro de galhos com agulhas e neve pousada; mats = [agulha, neve, tronco]. Devolve (objeto, pontas dos galhos)"""
    V, F, I, tips = [], [], [], []; ns = 6
    def add(v, f, i): k = len(V); V.extend(v); F.extend([tuple(x + k for x in q) for q in f]); I.extend([i] * len(f))
    tv = [(math.cos(a * math.tau / ns) * H * .022 * (1 - z), math.sin(a * math.tau / ns) * H * .022 * (1 - z), z * H * .98) for z in (0, .5, .97) for a in range(ns)]
    add(tv, [(r * ns + a, r * ns + (a + 1) % ns, (r + 1) * ns + (a + 1) % ns, (r + 1) * ns + a) for r in range(2) for a in range(ns)], 2)
    for t in range(tiers):
        u = t / (tiers - 1); z = H * (.10 + .84 * u); L = H * width * (1 - u) ** .85 + H * .035
        for b in range(max(4, round(per * (1 - .45 * u)))):
            i = seed * 997 + t * 31 + b; a = (b + rnd(i) * .5 + t * .37) / max(4, round(per * (1 - .45 * u))) * math.tau; l = L * (.8 + .35 * rnd(i, 1)); D = Vector((math.cos(a), math.sin(a), 0)); S = Vector((-D.y, D.x, 0)); drop = .28 + .3 * rnd(i, 2) - .35 * u
            pt = lambda x: Vector((0, 0, z)) + D * l * x + Vector((0, 0, -drop * l * x * x + .10 * l * math.sin(x * 3)))
            tips.append(pt(1.)); v, f = [], []; w = H * .0065 + l * .012
            for k in range(needles):
                x = .10 + .90 * k / needles; p = pt(x); nl = l * .34 * (1 - .55 * x)
                for sd in (-1, 1):
                    for up in (-.35, .30):
                        e = p + (S * sd * (.8 + .4 * rnd(i * 7 + k, 3)) + D * .75 + Vector((0, 0, up))) * nl; c = len(v); v += [p + D * w, p - D * w, e + D * w * .3, e - D * w * .3]; f.append((c, c + 1, c + 3, c + 2))
            add(v, f, 0)
            if rnd(i, 4) < snowy * .9:
                v, f = [], []; m = 7
                for r in range(m):
                    x = .22 + .80 * r / (m - 1); p = pt(x) + Vector((0, 0, l * .03)); q = math.sin(math.pi * clamp(.06 + .9 * r / (m - 1))) ** .6 * l * (.15 + .07 * rnd(i * 3 + r, 6)) * min(1, .5 + snowy * .5)
                    for c in range(8): g = c / 8 * math.tau; v.append(p + S * math.cos(g) * q + Vector((0, 0, max(-.12, math.sin(g)) * q * .62)))
                f = [(r * 8 + c, r * 8 + (c + 1) % 8, (r + 1) * 8 + (c + 1) % 8, (r + 1) * 8 + c) for r in range(m - 1) for c in range(8)] + [tuple(range(8))[::-1], tuple((m - 1) * 8 + c for c in range(8))]; add(v, f, 1)
    o = mesh(name, V, F, mats); o.data.polygons.foreach_set('material_index', I); return o, tips
class Flakes:
    """neve caindo em laço; função pura do tempo"""
    def __init__(s, n, box, mat, size=.011, vel=(.10, -.04, -.42)):
        s.b = np.array(box, float); s.n = n; s.vel = np.array(vel); s.p = np.array([[rnd(i, k) for k in range(3)] for i in range(n)]); s.r = np.array([size * (.5 + rnd(i, 4)) for i in range(n)])
        g = (1 + 5 ** .5) / 2; s.ico = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / 1.9
        f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        s.o = mesh('flocos', np.zeros((n * 12, 3)), [tuple(x + i * 12 for x in q) for i in range(n) for q in f], mat)
    def set(s, t, eye, keep=None, kr=.4):
        a, b = s.b; q = a + ((s.p * (b - a) + s.vel * t * (.7 + .6 * s.p[:, [1, 2, 0]]) - a * 0) % (b - a)); ph = s.p[:, 0] * 40
        q = q + np.stack([np.sin(t * 1.7 + ph), np.cos(t * 1.3 + ph * 1.7), 0 * ph], 1) * .05; r = s.r.copy(); eye = np.array(eye); r[np.linalg.norm(q - eye, axis=1) < .9] = 0
        if keep is not None:                       # nada passa entre a lente e o rosto
            d = np.array(keep) - eye; L = np.linalg.norm(d); d /= L; h = (q - eye) @ d; r[(h > 0) & (h < L + .1) & (np.linalg.norm(q - eye - h[:, None] * d, axis=1) < kr * h / L + .02)] = 0
        move(s.o, (q[:, None] + s.ico[None] * r[:, None, None]).reshape(-1, 3))

# ---------- câmera, luz, render ----------
def light(kind, name, energy, color, loc=(0, 0, 0), **k):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    for a, b in k.items(): setattr(d, a, b)
    o = bpy.data.objects.new(name, d); o.location = loc; bpy.context.collection.objects.link(o); return o
def aim(o, eye, at, roll=0.): o.matrix_world = Matrix.Translation(eye) @ (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')
def start(w=720, h=1280, samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.sample_clamp_indirect = 3; c.denoising_prefilter = 'FAST'; c.caustics_reflective = c.caustics_refractive = False; c.seed = 1
    s.render.use_persistent_data = True; s.render.resolution_x = w; s.render.resolution_y = h; s.render.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'
    cam = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', cam); bpy.context.collection.objects.link(o); s.camera = o; cam.dof.use_dof = True; cam.sensor_fit = 'VERTICAL'; return s, o
def run(pose, dur, fps=24):
    """python filme.py PASTA [quadros 'a,b,c' | 'a-b' | tudo] [escala %] [amostras]. Pula quadros prontos: se cair, rode de novo."""
    out = sys.argv[1]; q = sys.argv[2] if len(sys.argv) > 2 else 'tudo'; s = bpy.context.scene; n = round(dur * fps); os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 3: s.render.resolution_percentage = int(sys.argv[3])
    if len(sys.argv) > 4: s.cycles.samples = int(sys.argv[4])
    L = range(n) if q == 'tudo' else range(int(q.split('-')[0]), int(q.split('-')[1]) + 1) if '-' in q else [int(x) for x in q.split(',')]
    for f in L:
        p = os.path.abspath(f'{out}/{f:04d}.png')
        if os.path.exists(p) and q == 'tudo': continue
        t0 = time.time(); pose(f / fps); s.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(f'QUADRO {f}/{n} {time.time() - t0:.1f}s', flush=True)
