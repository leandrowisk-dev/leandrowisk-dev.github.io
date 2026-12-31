"""Ícones das habilidades: cenas pequenas em 3D, com a mesma luz. python3 icones.py [nome ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from figuras import *
OSSO_, FRIO_, FOGO_, RAIO_ = (0.10, 0.85, 0.55), (0.25, 0.65, 1.0), (1.0, 0.36, 0.07), (0.62, 0.55, 1.0)


ACO_ = (0.46, 0.52, 0.56)          # o que é do corpo, e não da magia: aço frio


def brilhar(arq):
    """Halo de luz e contraste, como a lente faria."""
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(arq).convert("RGB"), float) / 255; alto = np.clip(a - 0.55, 0, 1) * 1.6
    im = Image.fromarray((np.clip(alto, 0, 1) * 255).astype("uint8")); h = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float) / 255 * w for r, w in ((4, 0.5), (12, 0.6), (30, 0.6)))
    a = 1 - (1 - a) * (1 - np.clip(h, 0, 1)); a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * 0.45 + a * 0.55
    Image.fromarray((a * 255).astype("uint8")).save(arq)


def palco(cor, fundo=0.5, quente=1.0, tam=2.0):
    s = limpar(72, 256, 256, 1, True, False); c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = tam
    o = bpy.data.objects.new("c", c); o.location = (0, -10, 0); o.rotation_euler = (math.radians(90), 0, 0); s.collection.objects.link(o); s.camera = o
    mundo(0.10, cor=(0.3, 0.4, 0.5))
    # clarão atrás da figura
    k = N("clarao"); g = k.t.nodes.new("ShaderNodeVectorMath"); g.operation = "LENGTH"; k.liga(k.co(), g.inputs[0])
    mp = k.t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 0, 1); k.liga(k.co(), mp.inputs[0]); k.t.links.new(mp.outputs[0], g.inputs[0])
    r = k.rampa(g.outputs["Value"], (0.05, tuple(x * fundo for x in cor)), (0.45, tuple(x * fundo * 0.32 for x in cor)), (1.0, tuple(x * 0.018 for x in cor)))
    n = k.ruido(2.2, 8, 0.7, dist=1.2); r = k.mistura(k.rampa(n, (0.35, 0.0), (0.7, 0.75)), r, (0.002, 0.003, 0.003))
    k.poe(cor=(0, 0, 0), brilho=r, forca=1.0, espec=0.0)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 2.2, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(k.m)
    luz("AREA", (-3.2, -3.4, 3.4), (0, 0, 0), 330 * quente, (1.0, 0.86, 0.68), 0.8)
    luz("AREA", (2.6, 1.7, 0.8), (0, 0, 0), 460, cor, 1.2); luz("AREA", (-2.4, 1.7, -0.6), (0, 0, 0), 200, cor, 1.2)
    return s


def lasca(p, d, comp, larg, mat, sem=0):
    r0 = random.Random(sem); d = Vector(d).normalized(); L = 9; v, f = [], []; q = d.to_track_quat("Z", "Y").to_matrix()
    prof = [(-0.5, 0.25), (-0.42, 0.62), (-0.2, 0.95), (0.05, 1.0), (0.3, 0.62), (0.48, 0.18), (0.56, 0.0)]
    for t, w in prof:
        for j in range(L):
            a = 2 * math.pi * j / L; r = larg * w * (0.62 + 0.38 * abs(math.cos(a))) * r0.uniform(0.78, 1.1)
            v.append(Vector(p) + q @ Vector((math.cos(a) * r, math.sin(a) * r, t * comp + r0.uniform(-0.05, 0.05) * comp * (t < -0.4))))
    for i in range(len(prof) - 1):
        for j in range(L): f.append((i * L + j, i * L + (j + 1) % L, (i + 1) * L + (j + 1) % L, (i + 1) * L + j))
    f.append(tuple(reversed(range(L))))
    return malha("lasca", v, f, mat, False)


def risco(p, d, comp, larg, cor, forca=3.0):
    """Rasto de luz: uma fita virada para a câmera, que se desfaz para trás e para os lados."""
    k = N("risco"); s = k.t.nodes.new("ShaderNodeTexCoord"); x = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.t.links.new(s.outputs["UV"], x.inputs[0])
    lado = k.conta("SUBTRACT", 1.0, k.conta("ABSOLUTE", k.conta("SUBTRACT", k.conta("MULTIPLY", x.outputs["X"], 2.0), 1.0)))
    a = k.conta("MULTIPLY", k.conta("POWER", lado, 1.8), k.conta("MULTIPLY", k.conta("POWER", x.outputs["Y"], 1.5), k.rampa(x.outputs["Y"], (0.80, 1.0), (1.0, 0.0))))
    em = k.t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*cor, 1); em.inputs[1].default_value = forca * 1.5
    tr = k.t.nodes.new("ShaderNodeBsdfTransparent"); mx = k.t.nodes.new("ShaderNodeMixShader"); k.liga(a, mx.inputs[0]); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], k.saida.inputs[0])
    d = Vector(d); d.y = 0; d.normalize(); l = Vector((d.z, 0, -d.x)) * larg * 1.25; p = Vector(p) + d * 0.12; q = p - d * comp * 1.2
    o = malha("risco", [q - l, q + l, p + l, p - l], [(0, 1, 2, 3)], k.m); u = o.data.uv_layers.new()
    for i, w in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = w
    o.visible_shadow = False; return o


def arco_luz(c, r, a0, a1, larg, cor, forca=1.6, y=-0.4, afina=True):
    n = 40; pts = [(c[0] + r * math.cos(math.radians(a)), y, c[1] + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    return tubo(pts, [larg * (math.sin(math.pi * i / (n - 1)) ** 0.8 if afina else 1) + 0.002 for i in range(n)], m_luz("arco", cor, forca), 10, achata=0.5)


def raio_(a, b, cor, larg=0.028, sem=0, forca=12, n=9, treme=0.13):
    r0 = random.Random(sem); a, b = Vector(a), Vector(b); pts = [a.lerp(b, i / n) + Vector((r0.uniform(-1, 1), 0, r0.uniform(-1, 1))) * treme * (0 < i < n) for i in range(n + 1)]
    tubo(pts, [larg * (1 - 0.5 * i / n) for i in range(n + 1)], m_luz("raio", cor, forca), 6)
    p = pts[n // 2]; tubo([p, p + Vector((r0.uniform(-.3, .3), 0, r0.uniform(.1, .3))), p + Vector((r0.uniform(-.4, .4), 0, r0.uniform(.3, .5)))], [larg * 0.6, larg * 0.4, 0.002], m_luz("raio", cor, forca * .7), 6)


def poe_malha(m, loc=(0, 0, 0), rot=(0, 0, 0), esc=1.0):
    o = bpy.data.objects.new("p", m); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; o.scale = (esc,) * 3; return o


def caveira(tam=1.0):
    o, a = lacaio(); m = centrar(parte(o, ["Head"]), tam); o.hide_render = a.hide_render = True; return m


def solto(arq, tam=1.0, eixo=2):
    ms = [o for o in importar(arq) if o.type == "MESH"]; dg = None; bpy.context.view_layer.update()
    r = []
    b = bmesh.new(); mats = []
    for o in ms:
        m = o.data.copy(); m.transform(o.matrix_world); base = len(mats); mats += list(o.data.materials)
        for p in m.polygons: p.material_index += base
        b.from_mesh(m); o.hide_render = True
    m = bpy.data.meshes.new("solto"); b.to_mesh(m); b.free()
    for x in mats: m.materials.append(x)
    return centrar(m, tam, eixo)


def golpe():
    palco(ACO_, 0.42); m = solto(V + "arma_t0.glb", 1.0, 1)
    co = np.array([v.co[:] for v in m.vertices]); print("arma", co.min(0), co.max(0))
    # a arma vem deitada em Y, com a cabeça num dos lados: roda para cima e aproxima
    ext = max(abs(co[:, 1].min()), co[:, 1].max()); larg = {s: np.ptp(co[(co[:, 1] * s) > 0.35][:, 0]) for s in (1, -1)}; s = max(larg, key=larg.get)
    o = poe_malha(m, (0, 0, 0), (90 if s > 0 else -90, 0, 0), 6.6)
    e = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(e); o.parent = e; o.location = (0, 0, -2.72); e.rotation_euler = (math.radians(8), math.radians(-24), math.radians(-28)); e.location = (0.05, 0, 0.02)
    arco_luz((-0.05, -0.35), 1.02, 25, 165, 0.055, (0.75, 0.86, 0.90), 1.5, 0.8); arco_luz((-0.05, -0.35), 0.90, 45, 150, 0.022, (0.85, 0.95, 1.0), 1.6, 0.8)


def estilhaco():
    palco(OSSO_, 0.6); mt = m_osso("o", 1.1, 0.7)
    d = (0.80, -0.25, 0.60)
    for p, c, l, s in (((0.10, -0.2, 0.05), 1.25, 0.155, 1), ((-0.30, 0.2, 0.46), 0.72, 0.085, 5), ((0.40, 0.1, -0.50), 0.78, 0.095, 8)):
        lasca(p, d, c, l, mt, s); q = Vector(p) - Vector(d).normalized() * c * 0.25; risco(q, d, c * 1.1, l * 1.5, OSSO_, 1.7)


def corrente():
    palco(RAIO_, 0.55); m = solto(PES + "venancio-cardo/props/livro.glb", 0.95); poe_malha(m, (-0.34, 0.1, -0.36), (12, 0, 28))
    for a, b, l, s in (((-0.25, -0.5, -0.05), (0.38, -0.5, 0.62), 0.045, 3), ((0.38, -0.5, 0.62), (0.72, -0.5, -0.05), 0.036, 5), ((0.72, -0.5, -0.05), (0.32, -0.5, -0.66), 0.028, 9)): raio_(a, b, (0.52, 0.42, 1.0), l, s, 3.2)
    for p, r in (((0.38, -0.5, 0.62), 0.085), ((0.72, -0.5, -0.05), 0.07), ((0.32, -0.5, -0.66), 0.055)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p); bpy.context.object.data.materials.append(m_luz("no", (0.6, 0.5, 1.0), 4))
    luz("POINT", (0.2, -0.9, 0.3), forca=22, cor=RAIO_, tam=0.1)


def _lacaio_solto():
    o, a = lacaio(); acoes = [x.name for x in bpy.data.actions]; print(acoes); ps = [x for x in acoes if "attack" in x or "idle" in x]
    posar(a, ps[0], 6); bpy.context.view_layer.update(); n = malha_solta(o); o.hide_render = True; bpy.data.objects.remove(n) if False else None
    n.hide_render = True; return n.data


def m_terra(): return m_foto("terra", "dark_rock_02", 0.9, (0.5, 0.36, 0.26), 0.9, forca=1.0, dist=0.06, val=1.3)


def monte(z=-0.75, alt=0.35, sem=0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=60, size=1, location=(0, 0, z)); o = bpy.context.object; o.scale = (3.2, 2.6, 1); bpy.ops.object.transform_apply(location=False, rotation=False)
    r0 = np.random.RandomState(sem); fs = r0.uniform(0, 6, 8)
    for v in o.data.vertices: x, y = v.co.x, v.co.y; v.co.z = alt * math.exp(-(x * x * 1.6 + y * y * 1.5)) + 0.03 * math.sin(x * 9 + fs[0]) * math.cos(y * 8 + fs[1]) + 0.02 * math.sin(x * 19 + fs[2] + y * 13)
    o.data.materials.append(m_terra()); bpy.ops.object.shade_smooth(); rugoso(o, 0.10, 0.12); return o


def erguer():
    palco(OSSO_, 0.95); m = _lacaio_solto(); co = np.array([v.co[:] for v in m.vertices]); zc = co[:, 2].max()
    poe_malha(m, (0.0, 0.15, -zc * 1.62 + 0.78), (0, 0, 14), 1.62); monte(-0.86, 0.22)
    luz("POINT", (0, 0.7, -0.55), forca=60, cor=OSSO_, tam=0.2)


def avancar():
    palco(OSSO_, 0.55); m = solto(V + "../../elenco/venancio-cardo/arma_t0.glb", 1.0, 1) if False else solto(PES + "venancio-cardo/props/campainha.glb", 1.12)
    poe_malha(m, (0.0, 0, -0.05), (0, 24, 20))
    for s in (1, -1):
        for i, r in enumerate((0.62, 0.80)): arco_luz((0, -0.12), r, (-38 if s > 0 else 142) + 0, (38 if s > 0 else 218), 0.040 - 0.012 * i, (0.10, 0.9, 0.5), 2.2 - i * 0.8, -0.1)


def cortejo():
    palco(OSSO_, 1.1); m = _lacaio_solto(); co = np.array([v.co[:] for v in m.vertices]); zc = co[:, 2].max()
    for x, y, e, g in ((0, 0, 1.02, 8), (-0.50, 0.7, 0.92, 22), (0.50, 0.7, 0.92, -14), (-0.24, 1.3, 0.86, 10), (0.27, 1.3, 0.86, -5)): poe_malha(m, (x, y, 0.72 - zc * e - (1.02 - e) * 0.3 + y * 0.10), (0, 0, g), e)
    luz("AREA", (0, 1.9, 1.2), (0, 0.5, 0), 160, OSSO_, 1.0)


def estalar():
    palco(OSSO_, 1.6); m = caveira(0.98); poe_malha(m, (0, 0, 0.0), (6, 0, -18)); mt = m_osso("o", 1.1, 0.6); r0 = random.Random(4)
    for i in range(15):
        a = 2 * math.pi * i / 15 + r0.uniform(-0.1, 0.1); r = r0.uniform(0.62, 0.86); lasca((math.cos(a) * r, r0.uniform(-0.3, 0.3), math.sin(a) * r), (math.cos(a), 0.1, math.sin(a)), r0.uniform(0.20, 0.42), r0.uniform(0.035, 0.07), mt, i)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; risco((math.cos(a) * 1.05, 0.7, math.sin(a) * 1.05), (math.cos(a), 0, math.sin(a)), 0.95, 0.13, (0.08, 0.85, 0.5), 1.1)
    luz("POINT", (0, 0.55, 0), forca=130, cor=OSSO_, tam=0.15)


def cova():
    palco(OSSO_, 0.8); monte(-0.86, 0.30, 3)
    o, a = lacaio(); m = centrar(parte(o, ["RightHand", "RightForeArm"], 0.5), 1.0, 0); o.hide_render = a.hide_render = True
    for x, y, z, r, e, g in ((-0.10, -0.1, -0.02, -6, 1.45, 10), (0.46, 0.2, -0.30, 20, 1.15, 80), (-0.55, 0.2, -0.32, -24, 1.10, -30), (0.18, -0.6, -0.62, 12, 0.85, 40)):
        w = poe_malha(m, (x, y, z), (0, 0, 0), e); w.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, "Y") @ Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Scale(e, 4)
    luz("POINT", (0, 0.9, -0.5), forca=80, cor=OSSO_, tam=0.2); luz("POINT", (0, -0.2, -0.62), forca=10, cor=OSSO_, tam=0.1)


def sopro():
    palco(FRIO_, 0.75, 0.7); k = N("gelo"); n = k.ruido(4, 7, 0.7)
    k.poe(cor=k.mistura(k.rampa(n, (0.4, 0.0), (0.65, 1.0)), (0.10, 0.34, 0.62), (0.75, 0.92, 1.0)), rug=0.16, trans=0.45, ior=1.3, brilho=(0.12, 0.45, 0.85), forca=0.35, nrm=k.relevo(n, 0.5, 0.05)); r0 = random.Random(2)
    for i in range(17):
        t = i / 16; a = math.radians(-2 + 94 * t + r0.uniform(-3, 3)); c = (0.62 + 0.75 * math.sin(math.pi * t)) * r0.uniform(0.75, 1.1); d = Vector((math.cos(a), r0.uniform(-0.35, 0.2), math.sin(a)))
        p = Vector((-0.72, 0, -0.72)) + d * (c * 0.55 + 0.12); lasca(p, d, c * 1.05, r0.uniform(0.055, 0.12), k.m, i)
    for i in range(14):
        a = r0.uniform(0.0, 1.57); r = r0.uniform(1.0, 1.75); lasca((-0.72 + math.cos(a) * r, -0.5, -0.72 + math.sin(a) * r), (math.cos(a), 0, math.sin(a)), r0.uniform(0.05, 0.13), 0.02, k.m, i + 40)
    luz("POINT", (-0.6, -0.8, -0.6), forca=30, cor=(0.6, 0.85, 1.0), tam=0.1)


def vela_posta():
    palco(FOGO_, 0.42); vela((0, 0, -1.02), 0.27, 1.22, m_cera_clara(luzd=1.6), 3, luzw=35, alt_chama=0.80)


def apagar():
    palco(FOGO_, 0.14); vela((0, 0, -1.02), 0.27, 1.02, m_cera_clara(luzd=0.25), 5, acesa=False)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(0.05, -0.02, 0.12)); bpy.context.object.data.materials.append(m_luz("brasa", (1, 0.25, 0.03), 16)); luz("POINT", (0.05, -0.15, 0.2), forca=6, cor=FOGO_, tam=0.05)
    for d, w, f in ((0, 0.075, 0.55), (0.11, 0.05, 0.35), (-0.07, 0.04, 0.3)):
        k = N("fumo"); lw = k.t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5; n = k.ruido(4, 6)
        a = k.conta("MULTIPLY", k.conta("POWER", k.conta("SUBTRACT", 1.0, lw.outputs["Facing"]), 1.4), k.rampa(n, (0.3, 0.25), (0.65, 0.95)))
        em = k.t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.62, 0.70, 0.78, 1); em.inputs[1].default_value = f; tr = k.t.nodes.new("ShaderNodeBsdfTransparent"); mx = k.t.nodes.new("ShaderNodeMixShader")
        k.liga(a, mx.inputs[0]); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], k.saida.inputs[0])
        pts = suave([(0.05, 0, 0.12), (0.02 + d, 0, 0.30), (0.20 + d, 0, 0.46), (0.10 + d, 0, 0.62), (-0.16 + d * 1.5, 0, 0.72), (-0.10 + d * 2, 0, 0.92), (0.12 + d * 2, 0, 1.05)], 8); tubo(pts, [w * (0.3 + 1.7 * i / len(pts)) for i in range(len(pts))], k.m, 14)


def trevas():
    palco(OSSO_, 0.8); mc = m_cera_clara(luzd=0.9); fe = m_ferro("f", 1.6)
    for i in range(7):
        k = i - 3; x = k * 0.265; z = 0.02 - abs(k) * 0.235; vela((x, 0, z - 0.42), 0.085, 0.40, mc, i, VERDE if i % 2 == 0 or True else FOGO, luzw=3.5, alt_chama=0.34, corluz=OSSO_)
        torno([(0.0, 0.0), (0.12, 0.02), (0.13, 0.05), (0.09, 0.05)], (x, 0, z - 0.46), fe, 24); tubo([(x, 0, z - 0.46), (x * 0.96, 0, -0.98)], 0.024, fe, 8)
    for s in (1, -1): tubo([(0, 0.02, -0.40), (0.86 * s, 0.02, -1.02)], 0.032, fe, 8)
    tubo([(-0.9, 0.02, -1.0), (0.9, 0.02, -1.0)], 0.04, fe, 8)


def esquiva():
    palco(ACO_, 0.45); r, ms = venancio(["peito_t0", "pes_t0"], "dash", 8, brilho=3); luz("AREA", (-1.5, -3, 2.5), (0.2, 0, 0), 330, (0.8, 0.95, 1.0), 0.6); bpy.context.view_layer.update(); co = np.array([(o.matrix_world @ v.co)[:] for o in ms for v in o.data.vertices]); print("dash", co.min(0), co.max(0))
    r.rotation_euler.z = math.radians(68); r.scale = (1.12,) * 3; r.location = (0.26, 0, -1.02)
    for z, c, w in ((0.42, 1.2, 0.10), (0.05, 1.5, 0.15), (-0.32, 1.3, 0.12), (-0.62, 1.0, 0.07)): risco((0.10, 0.5, z), (1, 0, 0.04), c, w, (0.62, 0.74, 0.80), 0.9)


def pocao():
    palco((1.0, 0.10, 0.07), 0.5); m = solto(V + "frasco_vida.glb", 1.55); poe_malha(m, (0, 0, 0), (0, 14, 20)); luz("POINT", (0, 0.5, -0.2), forca=40, cor=(1, 0.08, 0.05), tam=0.2)


def ossario():
    """A Besta do Ossário, só a cabeça: crânio de boi, os cornos inteiros no quadro e os olhos acesos."""
    palco(OSSO_, 1.0); o = [x for x in importar(JOGO + "elenco/gigante-do-ossario/gigante-do-ossario_leve.glb") if x.type in ("MESH", "ARMATURE")]; a = next(x for x in o if x.type == "ARMATURE"); o = next(x for x in o if x.type == "MESH")
    bpy.context.view_layer.update(); m = parte(o, ["cabeca", "olhos", "queixo"], .5); o.hide_render = a.hide_render = True; m = centrar(m, 1.70, 0)
    p = poe_malha(m, (0, 0, 0.02), (OSS_X, 0, -16)); bpy.context.view_layer.update(); c = np.array([(p.matrix_world @ v.co)[:] for v in m.vertices]); p.location.x -= (c[:, 0].min() + c[:, 0].max()) / 2; p.location.z -= (c[:, 2].min() + c[:, 2].max()) / 2; print("cabeca", c.min(0), c.max(0))
    for x in m.materials:
        for n in x.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked: n.inputs["Emission Strength"].default_value = 5.0
    luz("POINT", (0, 0.9, 0.1), forca=110, cor=OSSO_, tam=0.2)


OSS_X = float(os.environ.get("OSS_X", 8))


def _varinha(comp):
    m = solto(V + "arma_varinha_t1.glb", comp, 1)
    for x in m.materials:
        for n in x.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked: n.inputs["Emission Strength"].default_value = 3.0
    return m


def varinha():
    """A mesma pose do Golpe: a cabeça da arma em cima à direita, e o rasto do tiro."""
    palco(ACO_, 0.42); m = _varinha(3.0); o = poe_malha(m); o.matrix_world = Matrix.Translation((-0.52, 0, -0.62)) @ Matrix.Rotation(math.radians(24), 4, "Y") @ Matrix.Rotation(math.radians(VAR_R), 4, "Z") @ Matrix.Rotation(math.radians(VAR_G), 4, "Z") @ Matrix.Rotation(math.radians(VAR_L), 4, "X") @ Matrix.Diagonal((1.5, 1, 1.5, 1))
    risco((0.66, 0.3, 0.80), (0.70, 0, 0.80), 0.62, 0.20, OSSO_, 2.2); luz("POINT", (0.45, -0.5, 0.62), forca=16, cor=OSSO_, tam=0.1)


VAR_R = float(os.environ.get("VAR_R", 40))
VAR_G, VAR_L = float(os.environ.get("VAR_G", 90)), float(os.environ.get("VAR_L", -90))


def varinha_grande():
    """A fotografia da ficha: a varinha sozinha, em transparente, com a luz das outras peças."""
    s = palco(ACO_, 0.0); bpy.data.objects.remove(next(o for o in bpy.data.objects if o.type == "MESH")); s.render.resolution_x = s.render.resolution_y = 512; mundo(0.45, cor=(0.6, 0.62, 0.66))
    o = poe_malha(_varinha(2.15)); o.matrix_world = Matrix.Rotation(math.radians(33), 4, "Y") @ Matrix.Rotation(math.radians(VAR_R), 4, "Z") @ Matrix.Rotation(math.radians(VAR_G), 4, "Z") @ Matrix.Rotation(math.radians(VAR_L), 4, "X")


TODOS = [ossario, varinha, varinha_grande, golpe, estilhaco, corrente, erguer, avancar, cortejo, estalar, cova, sopro, vela_posta, apagar, trevas, esquiva, pocao]
if __name__ == "__main__":
    os.makedirs(RAIZ + "/ic", exist_ok=True); quais = sys.argv[1:]
    for f in TODOS:
        if quais and f.__name__ not in quais: continue
        random.seed(1)
        try: f(); render(f"{RAIZ}/ic/{f.__name__}.png"); f is varinha_grande or brilhar(f"{RAIZ}/ic/{f.__name__}.png"); print("OK", f.__name__)
        except Exception as e: import traceback; traceback.print_exc(); print("FALHOU", f.__name__)
