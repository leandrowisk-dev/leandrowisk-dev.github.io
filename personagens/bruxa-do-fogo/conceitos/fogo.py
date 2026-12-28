"""O lume da Bruxa: línguas largas de fogo em volume verdadeiro, com luz própria, e as faúlhas. Metros, no mundo."""
import math

import numpy as np
from scipy import ndimage as ndi

from base import A3, C, curva, guarda, ruido, unit  # noqa: F401

@guarda
def linguas(curvas, cel=.003, folga=.05, torce=(.030, .013, .005), nasce=(0., 0., 0.), solta=.10, come=.42, estica=2.6, chato=.62, sem=0):
    """Línguas de fogo em volume. curvas: lista de pontos (x, y, z, raio) em m, da raiz à ponta.

    Cada língua é uma folha de ar quente que afina até à ponta; o espaço é torcido por redemoinhos que crescem longe da raiz
    e o corpo é comido por ruído esticado no sentido da subida: daí os fiapos, os buracos e as pontas que se soltam.
    Devolve (q, cel, canto): q = 1 no miolo, 0 onde acabou."""
    from scipy.spatial import cKDTree
    T = np.vstack([np.asarray(c, float)[:, :3] for c in curvas])
    lo, hi = T.min(0) - folga - .055, T.max(0) + folga + [.05, .055, .08]
    n = np.ceil((hi - lo) / cel).astype(int)
    G = np.stack(np.meshgrid(*[lo[e] + (np.arange(n[e]) + .5) * cel for e in range(3)], indexing="ij"), -1).reshape(-1, 3)
    G = G.astype(np.float32)
    nasce = np.asarray(nasce, np.float32)
    longe = np.clip(np.linalg.norm(G - nasce, axis=1) / solta, 0, 1.6)
    mm = lambda P: (P * 1000).astype(np.float32)  # noqa: E731
    P = G.copy()
    for k, (esc, am) in enumerate(zip((95, 42, 18), torce)):              # redemoinhos: três tamanhos, cada um deforma o anterior
        e = np.array([esc, esc, esc * 1.5], np.float32)
        w = np.stack([ruido(mm(P), e, 301 + sem * 9 + k * 3 + i) for i in range(3)], 1)
        P = P + w * (am * longe ** (1.0 if k == 0 else 1.3))[:, None] * np.array([1, 1, .55], np.float32)
    fio = np.stack([P[:, 0], P[:, 1], P[:, 2] / estica], 1)
    r1 = ruido(mm(fio), 30, 351 + sem)
    r2 = .75 * ruido(mm(fio), 13, 352 + sem) + .5 * ruido(mm(fio), 6, 353 + sem)
    q = np.zeros(len(G), np.float32)
    for i, c in enumerate(curvas):
        c = curva(np.asarray(c, float), .0015)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
        s /= s[-1]
        t = unit(np.gradient(ndi.gaussian_filter1d(c[:, :3], 6, axis=0, mode="nearest"), axis=0))
        an = i * 2.1 + sem + s * 1.6                                      # a folha vira-se pelo caminho
        u = unit(np.cross(t, [math.cos(i * 1.3), math.sin(i * 1.3), .2]))
        v = np.cross(t, u)
        lado = u * np.cos(an)[:, None] + v * np.sin(an)[:, None]
        d, j = cKDTree(c[:, :3]).query(P, workers=C.FIOS, distance_upper_bound=.12)
        ok = np.isfinite(d)
        j = np.where(ok, j, 0)
        e = P - c[j, :3]
        a = (e * lado[j]).sum(1)
        b2 = np.maximum((e * e).sum(1) - a * a, 0)
        ch = chato + (1 - chato) * np.clip(1 - s[j] * 4, 0, 1)             # redonda na boca, folha depois
        ro = np.sqrt(a * a + b2 / (ch * ch)) / np.maximum(c[j, 3], .002)
        x = np.clip(1 - ro, 0, 1)
        x = x * x * (3 - 2 * x)
        x = x ** .75 * (1 - .62 * s[j] ** 1.5)
        x = np.where(ok & (d < .11), x, 0)
        q = np.maximum(q, x) + .35 * np.minimum(q, x)
    forte = .45 + .55 * np.clip(longe, 0, 1)
    q = q - come * forte * np.clip(.42 + .55 * r1 + .28 * r2, 0, 1.4) * np.clip(1.25 - q, .15, 1)
    q = np.clip(q * 1.18, 0, 1.15)
    q = (q * (1 - .34 * np.clip(.5 + .8 * r2 - .3 * r1, 0, 1) * np.clip(q * 1.6, 0, 1))).reshape(n)      # veios escuros por dentro
    return ndi.gaussian_filter(q, .45).astype(np.float32), np.array([cel]), lo


def espia(q, cel, eixo=1):
    """Projeção rápida para escolher a forma (sem Blender)."""
    e = q ** 1.3
    s = e.sum(eixo) * cel / .045
    im = 1 - np.exp(-s[..., None] * np.array([1.6, .75, .16]) * 2.0)
    return np.transpose(im, (1, 0, 2))[::-1]


# --------------------------------------------------------------------------
# Volume no Blender
# --------------------------------------------------------------------------
def volume(Z, nome, q, cel, origem, eixos, mat, escala=1.0):
    """Põe a grade na cena: pontos com atributo + nó Volume Cube que os lê. origem = canto; eixos = colunas (3x3)."""
    import bpy
    q = np.pad(q, 1)
    n = q.shape
    me = bpy.data.meshes.new(nome)
    me.vertices.add(q.size)
    me.attributes.new("q", "FLOAT", "POINT").data.foreach_set("value", q.ravel().astype(np.float32))
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(nome, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes.new, g.links.new
    i, f = N("NodeGroupInput"), N("NodeGroupOutput")
    vc, sm, at = N("GeometryNodeVolumeCube"), N("GeometryNodeSetMaterial"), N("GeometryNodeInputNamedAttribute")
    at.data_type = "FLOAT"
    at.inputs["Name"].default_value = "q"
    vc.inputs["Min"].default_value = (0, 0, 0)
    vc.inputs["Max"].default_value = tuple((k - 1) * cel for k in n)
    for e, k in zip("XYZ", n):
        vc.inputs["Resolution " + e].default_value = k
    pos, sp = N("GeometryNodeInputPosition"), N("ShaderNodeSeparateXYZ")
    L(pos.outputs[0], sp.inputs[0])

    def mat_(op, a, b):
        m = N("ShaderNodeMath")
        m.operation = op
        for x, s in ((a, 0), (b, 1)):
            if isinstance(x, (int, float)):
                m.inputs[s].default_value = x
            else:
                L(x, m.inputs[s])
        return m.outputs[0]
    ii = [mat_("ROUND", mat_("DIVIDE", sp.outputs[e], cel), 0) for e in range(3)]
    idx = mat_("ADD", mat_("MULTIPLY", mat_("ADD", mat_("MULTIPLY", ii[0], n[1]), ii[1]), n[2]), ii[2])
    # índice inteiro acima de 2^24 perde-se em float: as grades ficam abaixo disso
    fi = N("FunctionNodeFloatToInt")
    L(idx, fi.inputs[0])
    si = N("GeometryNodeSampleIndex")
    si.data_type, si.domain = "FLOAT", "POINT"
    L(i.outputs[0], si.inputs["Geometry"])
    L(at.outputs[0], si.inputs["Value"])
    L(fi.outputs[0], si.inputs["Index"])
    L(si.outputs[0], vc.inputs["Density"])
    L(vc.outputs[0], sm.inputs["Geometry"])
    sm.inputs["Material"].default_value = bpy.data.materials[mat]
    L(sm.outputs[0], f.inputs[0])
    o.modifiers.new("v", "NODES").node_group = g
    E = np.asarray(eixos, float) * escala
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = E, np.asarray(origem, float) - E @ np.full(3, cel)
    o.matrix_world = Z.Matrix(M.tolist())
    for v in ("visible_diffuse", "visible_glossy", "visible_shadow"):
        setattr(o, v, False)                                              # quem pinta a roupa são as luzes: sem grão
    o.visible_glossy = True
    return o


def material(nome="chama", dens=34.0):
    """Pontas vermelho-laranja e transparentes, corpo laranja, miolo amarelo claro. A emissão é igual à absorção: por mais
    fundo que seja o fogo, a cor nunca passa da do miolo, e por isso não estoura a branco."""
    from cena import No, rgba
    s = No(nome)
    d = s.atr("density")

    def rampa(pts, inter):
        x = s.n("ValToRGB", e={"Fac": d})
        cr = x.color_ramp
        cr.interpolation = inter
        while len(cr.elements) < len(pts):
            cr.elements.new(.5)
        for e, (p, c) in zip(cr.elements, pts):
            e.position, e.color = p, c
        return x.outputs[0]
    cor = rampa([(q, rgba(c)) for q, c in ((.0, "#7A1603"), (.14, "#C93406"), (.32, "#F05C0C"), (.52, "#FF861C"), (.72, "#FFB238"), (.95, "#FFE08C"))], "LINEAR")
    x = s.mat("MULTIPLY", s.mat("ADD", s.faixa(d, .03, .60), s.mat("MULTIPLY", s.faixa(d, .45, 1.0), 1.4)), dens)
    e = s.n("Emission", e={"Color": cor, "Strength": x})
    e.name = "FOGO"
    a = s.n("VolumeAbsorption", e={"Color": (0, 0, 0, 1), "Density": x})
    s.t.links.new(s.n("AddShader", e={0: e, 1: a}).outputs[0], s.sai.inputs["Volume"])
    return s.m


# tocha: três a cinco línguas que nascem juntas e sobem; metros, z = alto, 0,30 de altura
TOCHA = [
    [(.0, .0, -.02, .040), (.004, .002, .04, .056), (-.010, .008, .11, .052), (.014, .004, .18, .038), (.004, .0, .25, .020), (.016, .002, .31, .005)],
    [(-.03, .008, -.01, .034), (-.044, .010, .04, .044), (-.052, .004, .10, .036), (-.034, .0, .16, .022), (-.046, .004, .22, .006)],
    [(.032, -.008, -.01, .034), (.046, -.012, .035, .044), (.060, -.006, .085, .036), (.044, .004, .14, .023), (.060, .006, .20, .006)],
    [(.0, -.03, .0, .030), (.006, -.044, .045, .038), (.020, -.040, .10, .030), (.008, -.034, .16, .007)],
]
FORMA = dict(torce=(.017, .012, .006), come=.42, solta=.13, estica=3.4)


def acende(Z, p, E, curvas, sem, escala, watts, cor, cel=.003, inclina=(0, 0), faul=0, alto=1.0):
    """Um lume com a sua luz: volume no sítio `p` (m), eixos `E`, e três luzes a quem cabe pintar a roupa."""
    k = [[(x + inclina[0] * z * abs(z) * 3, y + inclina[1] * z * abs(z) * 3, z * alto, r) for x, y, z, r in c] for c in curvas]
    q, c, lo = linguas(k, cel=cel, sem=sem, **FORMA)
    volume(Z, "chama", q, float(c[0]), p + E @ (lo * escala), E, "chama", escala)
    pr = k[0]
    for i, w in ((1, .32), (2, .42), (3, .26)):
        Z.luz("POINT", p + E @ (np.array(pr[i][:3]) * escala), None, watts * w, .035 * escala, Z.lin(cor), "luz_fogo")
    if faul:
        o = np.array([p + E @ (np.array(a[:3]) * escala) for a in pr[2:5]])
        V, F, at = faulhas(o, faul, sem, .55, tuple(E[:, 0] * .06), .035 * escala)
        Z.malha("fig_faulha", V, F, "faulha", at)


# --------------------------------------------------------------------------
# Faúlhas
# --------------------------------------------------------------------------
def faulhas(origens, n=60, sem=0, sobe=.55, vento=(0, 0, 0), espalha=.05, vida=(.15, 1.0)):
    """Riscos curtos que sobem do lume: (V, F, atributos). origens: k x 3 (m)."""
    from panos import _fio
    rg = np.random.default_rng(sem)
    V, F, cal, k = [], [], [], 0
    for _ in range(n):
        p = origens[rg.integers(len(origens))] + rg.normal(0, espalha, 3)
        t = rg.uniform(*vida) ** 1.4
        v = np.array(vento) + rg.normal(0, .16, 3) + [0, 0, sobe]
        w = rg.uniform(3, 8, 3)
        fa = rg.uniform(0, 6, 3)
        c = lambda a: p + v * a[:, None] * .75 + .045 * np.sin(a[:, None] * w + fa) * a[:, None]  # noqa: E731
        a = np.linspace(t, t + rg.uniform(.010, .050), 6)
        r = rg.uniform(.0007, .0019) * (1 - .4 * t)
        q, f = _fio(c(a), r * np.array([.3, .9, 1, 1, .8, .2]), 5)
        V.append(q)
        F.append(f + k)
        k += len(q)
        cal.append(np.full(len(q), np.clip(1.1 - t * rg.uniform(.6, 1.1), .12, 1)))
    return np.vstack(V), np.vstack(F), dict(calor=np.concatenate(cal))


def material_faulha(nome="faulha", forca=1.6):
    from cena import No, rgba
    s = No(nome)
    k = s.atr("calor")
    e = s.n("Emission", e={"Color": s.mix(k, rgba("#F0560E"), rgba("#FFB648")), "Strength": s.mat("MULTIPLY", s.mat("POWER", k, 1.6), forca)})
    e.name = "FOGO"
    return s.fim(e)


def passe(Z, arq, px, am):
    """Só o lume, com tudo o resto a tapar: (cor, transparência), para juntar por cima sem passar pela curva de filme."""
    import bpy
    s = bpy.context.scene
    so = [o for o in bpy.data.objects if o.name.split(".")[0] in ("chama", "fig_faulha")]
    for o in bpy.data.objects:
        if o.type not in ("LIGHT", "CAMERA"):
            o.hide_render, o.is_holdout = False, o not in so
    luzes = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render]
    for o in luzes:
        o.hide_render = True
    r = s.render
    r.resolution_x, r.resolution_y, r.film_transparent = *px, True
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = am, True, 0
    s.cycles.volume_step_rate = .5
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "Standard", "None", 0
    r.filepath = str(arq)
    bpy.ops.render.render(write_still=True)
    r.film_transparent = False
    for o in luzes:
        o.hide_render = False
    for o in bpy.data.objects:
        if o.type not in ("LIGHT", "CAMERA"):
            o.is_holdout = False
    for o in so:
        o.hide_render = True


def junta_lume(base, lume, dest, halo=.55):
    """Fotografia + lume + clarão no ar à volta."""
    from PIL import Image
    a = (np.asarray(Image.open(base).convert("RGB")).astype(np.float32) / 255) ** 2.2
    b = np.asarray(Image.open(lume).convert("RGBA")).astype(np.float32) / 255
    al = b[..., 3:]
    c = b[..., :3] ** 2.2 * al
    h = a.shape[0]
    g = np.zeros_like(a)
    for r, p in ((.004, .30), (.014, .26), (.045, .24), (.12, .16)):
        g += p * np.stack([ndi.gaussian_filter(c[..., k], r * h) for k in range(3)], -1)
    a = a * (1 - al * .92) + c
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(g * halo * np.array([1, .72, .45]), 0, .9))
    Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(dest)
