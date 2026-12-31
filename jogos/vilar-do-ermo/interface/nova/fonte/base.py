"""Ferramentas comuns das peças da interface: cena, materiais verdadeiros e formas.
Unidade: 1 = 100 px da tela de 1280 x 592. O plano da tela é XY, a câmera olha de +Z."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
import numpy as np
from shapely.geometry import Point, Polygon, LineString, MultiPolygon, box
from shapely.ops import unary_union

RAIZ = os.environ.get("NOVA_TMP", "/tmp/claude-0/s/801518026779/scratchpad/nova")
TEX = RAIZ + "/tex/"
JOGO = "/home/user/leandrowisk-dev.github.io/jogos/vilar-do-ermo/projeto/"
W, H = 1280, 592


def P(x, y, z=0.0):
    return Vector(((x - W / 2) / 100, (H / 2 - y) / 100, z))


def limpar(amostras=64, largura=W, altura=H, escala=2, transparente=True, camera=True, recorte=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = amostras
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.04
    s.render.threads_mode = "FIXED"
    s.render.threads = int(os.environ.get("FIOS", "3"))
    s.render.film_transparent = transparente
    s.render.resolution_x, s.render.resolution_y = int(largura * escala), int(altura * escala)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if transparente else "RGB"
    if camera:
        c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = largura / 100
        o = bpy.data.objects.new("cam", c); o.location = (0, 0, 20); s.collection.objects.link(o); s.camera = o
    m = bpy.data.worlds.new("w"); s.world = m; m.use_nodes = True
    return s


def mundo(forca=0.3, hdr=None, cor=(0.5, 0.55, 0.65), gira=0.0):
    nt = bpy.context.scene.world.node_tree; bg = nt.nodes["Background"]
    if hdr:
        e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(TEX + hdr)
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, gira)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], bg.inputs[0])
    else:
        bg.inputs[0].default_value = (*cor, 1)
    bg.inputs[1].default_value = forca


def luz(tipo, loc, alvo=(0, 0, 0), forca=100, cor=(1, 1, 1), tam=1.0, tam_y=None):
    l = bpy.data.lights.new("luz", tipo); l.energy = forca; l.color = cor
    if tipo == "AREA":
        l.size = tam
        if tam_y: l.shape = "RECTANGLE"; l.size_y = tam_y
    elif tipo == "SUN": l.angle = tam
    else: l.shadow_soft_size = tam
    o = bpy.data.objects.new("luz", l); o.location = loc
    o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o); return o


def render(caminho):
    bpy.context.scene.render.filepath = caminho
    bpy.ops.render.render(write_still=True)


# ---------- materiais ----------
class N:
    """Atalho para montar nós."""
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True; s.t = s.m.node_tree
        s.b = s.t.nodes["Principled BSDF"]; s.saida = s.t.nodes["Material Output"]
    def n(s, tipo, **e):
        o = s.t.nodes.new("ShaderNode" + tipo)
        for k, v in e.items():
            if k.startswith("_"): setattr(o, k[1:], v)
            else: s.liga(v, o.inputs[k.replace("__", " ")])
        return o
    def liga(s, v, ent):
        if hasattr(v, "links") or hasattr(v, "is_output"): s.t.links.new(v, ent)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and ent.type == "RGBA": ent.default_value = (*v, 1)
        else: ent.default_value = v
    def ruido(s, esc, det=6, rug=0.6, co=None, dist=0):
        o = s.n("TexNoise", Scale=esc, Detail=det, Roughness=rug, Distortion=dist)
        s.liga(co if co is not None else s.co(), o.inputs["Vector"]); return o.outputs["Fac"]
    def co(s):
        if not hasattr(s, "_co"): s._co = s.t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        return s._co
    def rampa(s, fac, *paradas):
        o = s.t.nodes.new("ShaderNodeValToRGB"); s.liga(fac, o.inputs[0]); e = o.color_ramp.elements
        while len(e) < len(paradas): e.new(0.5)
        for x, (p, c) in zip(e, paradas):
            x.position = p; x.color = (*(c if isinstance(c, (tuple, list)) else (c, c, c)), 1)
        return o.outputs[0]
    def mistura(s, f, a, b, modo="MIX"):
        o = s.t.nodes.new("ShaderNodeMix"); o.data_type = "RGBA"; o.blend_type = modo; o.clamp_factor = True
        s.liga(f, o.inputs[0]); s.liga(a, o.inputs[6]); s.liga(b, o.inputs[7]); return o.outputs[2]
    def conta(s, op, a, b=0.0):
        o = s.t.nodes.new("ShaderNodeMath"); o.operation = op; s.liga(a, o.inputs[0]); s.liga(b, o.inputs[1]); return o.outputs[0]
    def fresta(s, dist=0.12):
        """0 na fresta, 1 ao ar livre."""
        o = s.t.nodes.new("ShaderNodeAmbientOcclusion"); o.inputs["Distance"].default_value = dist; o.samples = 3
        return o.outputs["AO"]
    def aresta(s, raio=0.02):
        """1 na aresta viva, 0 na face."""
        bv = s.t.nodes.new("ShaderNodeBevel"); bv.inputs["Radius"].default_value = raio; bv.samples = 3
        g = s.t.nodes.new("ShaderNodeNewGeometry")
        d = s.t.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
        s.t.links.new(bv.outputs[0], d.inputs[0]); s.t.links.new(g.outputs["Normal"], d.inputs[1])
        return s.rampa(d.outputs["Value"], (0.80, 1.0), (0.985, 0.0))
    def relevo(s, alt, forca=0.3, dist=0.02, normal=None):
        o = s.t.nodes.new("ShaderNodeBump"); o.inputs["Strength"].default_value = forca; o.inputs["Distance"].default_value = dist
        s.liga(alt, o.inputs["Height"])
        if normal is not None: s.t.links.new(normal, o.inputs["Normal"])
        return o.outputs[0]
    def foto(s, nome, esc=0.3, dados=False, gira=0.0, caixa=0.25, desl=(0, 0, 0)):
        im = s.t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(TEX + nome, check_existing=True)
        if dados: im.image.colorspace_settings.name = "Non-Color"
        im.projection = "BOX"; im.projection_blend = caixa
        mp = s.t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (esc,) * 3; mp.inputs["Rotation"].default_value = (0, 0, gira)
        mp.inputs["Location"].default_value = desl
        s.liga(s.co(), mp.inputs[0]); s.t.links.new(mp.outputs[0], im.inputs[0]); return im.outputs[0]
    def poe(s, **k):
        nomes = {"cor": "Base Color", "rug": "Roughness", "metal": "Metallic", "nrm": "Normal", "brilho": "Emission Color", "forca": "Emission Strength",
                 "sss": "Subsurface Weight", "sss_raio": "Subsurface Radius", "sss_esc": "Subsurface Scale", "verniz": "Coat Weight", "verniz_rug": "Coat Roughness",
                 "trans": "Transmission Weight", "ior": "IOR", "alfa": "Alpha", "espec": "Specular IOR Level", "pelo": "Sheen Weight"}
        for a, v in k.items(): s.liga(v, s.b.inputs[nomes[a]])
        return s.m


def m_ferro(nome="ferro", claro=1.0, ferrugem=0.5, gasto=1.0, martelo=0.5, esc=1.0):
    """Ferro batido: pátina escura, martelado, ferrugem na fresta, aresta polida pelo uso."""
    k = N(nome); fr = k.fresta(0.16); ar = k.aresta(0.030)
    man = k.ruido(3.2 * esc, 8, 0.68); fino = k.ruido(42 * esc, 5, 0.75); medio = k.ruido(11 * esc, 8, 0.72)
    base = k.rampa(k.conta("ADD", k.conta("MULTIPLY", man, 0.55), k.conta("MULTIPLY", medio, 0.45)),
                   (0.36, tuple(c * claro for c in (0.022, 0.020, 0.019))), (0.50, tuple(c * claro for c in (0.075, 0.068, 0.062))), (0.62, tuple(c * claro for c in (0.19, 0.172, 0.152))))
    pol = k.conta("MULTIPLY", ar, k.rampa(k.ruido(7 * esc, 7, 0.7), (0.34, 0.25), (0.55, gasto)))
    cor = k.mistura(pol, base, (0.60, 0.53, 0.44))
    fe = k.conta("MULTIPLY", k.rampa(fr, (0.40, 1.0), (0.97, 0.18)), k.rampa(k.ruido(5 * esc, 10, 0.78), (0.45, 0.0), (0.60, ferrugem)))
    cor = k.mistura(fe, cor, k.mistura(fino, (0.09, 0.030, 0.012), (0.30, 0.115, 0.040)))
    cor = k.mistura(k.rampa(fr, (0.08, 0.95), (0.62, 0.0)), cor, (0.006, 0.005, 0.005))
    vor = k.n("TexVoronoi", Scale=6.5 * esc, _feature="SMOOTH_F1"); k.liga(k.co(), vor.inputs["Vector"])
    n1 = k.relevo(vor.outputs["Distance"], martelo, 0.05); n2 = k.relevo(medio, 0.45, 0.022, n1); n3 = k.relevo(fino, 0.22, 0.008, n2)
    rug = k.mistura(fe, k.mistura(pol, k.rampa(medio, (0.35, 0.60), (0.65, 0.33)), (0.22,) * 3), (0.88,) * 3)
    return k.poe(cor=cor, rug=rug, metal=k.conta("SUBTRACT", 1.0, k.conta("MULTIPLY", fe, 0.85)), nrm=n3)


def m_latao(nome="latao", escuro=0.6):
    k = N(nome); fr = k.fresta(0.12); ar = k.aresta(0.02); man = k.ruido(5, 8, 0.7)
    base = k.mistura(k.rampa(man, (0.35, 0.0), (0.65, 1.0)), (0.17, 0.095, 0.033), (0.36, 0.215, 0.080))
    cor = k.mistura(k.conta("MULTIPLY", ar, 0.9), base, (0.86, 0.62, 0.30))
    cor = k.mistura(k.rampa(fr, (0.15, 0.95), (0.85, 0.0)), cor, (0.018, 0.012, 0.008))
    return k.poe(cor=cor, rug=k.mistura(ar, k.rampa(man, (0.3, 0.34), (0.7, 0.55)), (0.22,) * 3), metal=1.0, nrm=k.relevo(k.ruido(30, 4), 0.14, 0.01))


def m_osso(nome="osso", tom=1.0, sujo=1.0):
    k = N(nome); fr = k.fresta(0.14); ar = k.aresta(0.03); man = k.ruido(4, 8, 0.7); veio = k.ruido(22, 8, 0.75)
    base = k.mistura(man, tuple(c * tom for c in (0.46, 0.35, 0.215)), tuple(c * tom for c in (0.70, 0.60, 0.43)))
    cor = k.mistura(k.conta("MULTIPLY", k.rampa(fr, (0.25, 1.0), (0.92, 0.0)), 0.95 * sujo), base, (0.075, 0.037, 0.016))
    cor = k.mistura(k.rampa(veio, (0.34, 0.75), (0.43, 0.0)), cor, (0.15, 0.08, 0.035))
    cor = k.mistura(k.conta("MULTIPLY", ar, 0.55), cor, (0.86, 0.79, 0.64))
    return k.poe(cor=cor, rug=k.rampa(man, (0.3, 0.42), (0.7, 0.62)), nrm=k.relevo(veio, 0.35, 0.015), sss=0.12, sss_raio=(0.1, 0.05, 0.02), sss_esc=0.3)


def m_cera(nome="cera", cor=(0.30, 0.012, 0.012), claro=(0.52, 0.03, 0.025)):
    k = N(nome); man = k.ruido(2.5, 6, 0.6); fr = k.fresta(0.10)
    c = k.mistura(man, cor, claro); c = k.mistura(k.rampa(fr, (0.2, 0.75), (0.9, 0.0)), c, tuple(x * 0.12 for x in cor))
    return k.poe(cor=c, rug=k.rampa(k.ruido(9, 5), (0.35, 0.36), (0.7, 0.56)), sss=0.18, sss_raio=(0.25, 0.05, 0.03), sss_esc=0.25, verniz=0.12, verniz_rug=0.3,
                 nrm=k.relevo(k.ruido(3.5, 5, 0.55), 0.32, 0.05))


def m_foto(nome, tex, esc=0.3, tinta=(1, 1, 1), tint=0.0, rug=1.0, forca=0.8, dist=0.03, gira=0.0, sat=1.0, val=1.0, sujo=0.6, fr_dist=0.25, **k2):
    k = N(nome); c = k.foto(tex + "_cor.jpg", esc, gira=gira)
    h = k.n("HueSaturation", Saturation=sat, Value=val, Color=c).outputs[0]
    if tint: h = k.mistura(tint, h, k.mistura(1.0, h, tinta, "MULTIPLY"))
    fr = k.fresta(fr_dist); h = k.mistura(k.conta("MULTIPLY", k.rampa(fr, (0.15, 1.0), (0.9, 0.0)), sujo), h, (0.004, 0.003, 0.003))
    r = k.conta("MULTIPLY", k.foto(tex + "_rug.jpg", esc, True, gira), rug)
    return k.poe(cor=h, rug=r, nrm=k.relevo(k.foto(tex + "_alt.jpg", esc, True, gira), forca, dist), **k2)


def m_luz(nome, cor, forca):
    k = N(nome); return k.poe(cor=(0, 0, 0), brilho=cor, forca=forca)


# ---------- formas ----------
def por(o, mat=None, colecao=None):
    (colecao or bpy.context.scene.collection).objects.link(o)
    if mat: o.data.materials.append(mat)
    return o


def malha(nome, v, f, mat=None, liso=True):
    m = bpy.data.meshes.new(nome); m.from_pydata([tuple(x) for x in v], [], f); m.update()
    if liso: m.shade_smooth()
    return por(bpy.data.objects.new(nome, m), mat)


def chapa(forma, z=0.0, alt=0.1, chanfro=0.03, mat=None, passos=3, nome="chapa"):
    """Forma do shapely em píxeis -> chapa com chanfro, de z a z+alt."""
    if forma.is_empty: return None
    c = bpy.data.curves.new(nome, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"
    c.extrude = max(alt / 2 - chanfro, 0.001); c.bevel_depth = chanfro; c.bevel_resolution = passos; c.offset = -chanfro
    for g in (forma.geoms if hasattr(forma, "geoms") else [forma]):
        for anel in [g.exterior, *g.interiors]:
            pts = list(anel.coords)[:-1]
            if len(pts) < 3: continue
            s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
            for p, q in zip(s.points, pts): v = P(*q); p.co = (v.x, v.y, 0, 1)
    o = bpy.data.objects.new(nome, c); o.location.z = z + alt / 2; por(o, mat); return o


def tubo(pts, raios, mat=None, lados=14, fecha=False, achata=1.0, nome="tubo", pontas=True):
    """Varre um círculo (achatado em z) por pontos 3D, com raio por ponto."""
    pts = [Vector(p) for p in pts]; n = len(pts)
    if not hasattr(raios, "__len__"): raios = [raios] * n
    v, f = [], []
    lado0 = None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if (fecha or i > 0) else p; b = pts[(i + 1) % n] if (fecha or i < n - 1) else p
        t = (b - a).normalized()
        if lado0 is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)); lat = t.cross(ref)
        else: lat = lado0 - t * lado0.dot(t)      # transporte paralelo: o tubo não torce
        lat.normalize(); lado0 = lat; cima = lat.cross(t).normalized()
        for j in range(lados):
            g = 2 * math.pi * j / lados
            v.append(p + lat * math.cos(g) * raios[i] + cima * math.sin(g) * raios[i] * achata)
    for i in range(n if fecha else n - 1):
        for j in range(lados):
            q = (i + 1) % n
            f.append((i * lados + j, i * lados + (j + 1) % lados, q * lados + (j + 1) % lados, q * lados + j))
    if pontas and not fecha:
        f.append(tuple(reversed(range(lados)))); f.append(tuple(range((n - 1) * lados, n * lados)))
    return malha(nome, v, f, mat)


def torno(perfil, centro, mat=None, lados=96, ang0=0.0, nome="torno", ruido=0.0, sem=0, quina=24):
    """Gira um perfil [(raio, z)] em volta de Z, em `centro`."""
    r0 = random.Random(sem); fs = [r0.uniform(0, 6.28) for _ in range(4)]
    v, f = [], []; n = len(perfil); c = Vector(centro)
    for i in range(lados):
        a = ang0 + 2 * math.pi * i / lados
        d = 1 + ruido * (math.sin(3 * a + fs[0]) + 0.6 * math.sin(7 * a + fs[1]) + 0.4 * math.sin(13 * a + fs[2]))
        for r, z in perfil: v.append(c + Vector((math.cos(a) * r * d, math.sin(a) * r * d, z)))
    for i in range(lados):
        for j in range(n - 1):
            q = (i + 1) % lados; f.append((i * n + j, q * n + j, q * n + j + 1, i * n + j + 1))
    o = malha(nome, v, f, mat); o.data.set_sharp_from_angle(angle=math.radians(quina)); return o


def bezier(p0, p1, p2, p3, n=24):
    p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3)); s = []
    for i in range(n + 1):
        t = i / n; u = 1 - t; s.append(p0 * u**3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t**3)
    return s


def suave(pts, n=12):
    """Catmull-Rom por pontos (qualquer dimensão)."""
    q = [np.array(p, float) for p in pts]; q = [2 * q[0] - q[1], *q, 2 * q[-1] - q[-2]]; s = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        for k in range(n):
            t = k / n; s.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    s.append(q[-2]); return s


def dividir(o, n=1):
    m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = n; return o


def rugoso(o, forca=0.02, tam=0.3, nome="r"):
    t = bpy.data.textures.new(nome, "CLOUDS"); t.noise_scale = tam; t.noise_depth = 3
    m = o.modifiers.new("d", "DISPLACE"); m.texture = t; m.strength = forca; m.texture_coords = "GLOBAL"; return o


def importar(caminho, so=None):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=caminho)
    novos = [o for o in bpy.data.objects if o not in antes]
    for o in list(novos):
        if o.name.startswith("Icosphere"): bpy.data.objects.remove(o); novos.remove(o)
    return novos
