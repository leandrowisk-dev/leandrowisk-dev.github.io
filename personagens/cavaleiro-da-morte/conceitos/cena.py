"""Cena, materiais, luz, câmeras e acabamento das imagens do Cavaleiro da Morte (Cycles em CPU).

Nasceu da `cena.py` do Gigante do Ossário; os materiais de ferro, couro, malha, pano, geada, crina e brasa são daqui.
"""
import math
import pathlib

import bpy
import numpy as np
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
PERS = AQUI.parents[1]
BRASA = "#E03018"


def lin(h, k=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c)


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    return s


# ==========================================================================
# Malhas
# ==========================================================================
def malha(nome, V, F, mat, atrib=None, liso=True):
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32)
    me = bpy.data.meshes.new(nome)
    k = F.shape[1]
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(F), liso))
    me.update(calc_edges=True)
    for n, x in (atrib or {}).items():
        x = np.asarray(x, np.float32)
        a = me.attributes.new(n, "FLOAT_VECTOR" if x.ndim > 1 else "FLOAT", "POINT")
        a.data.foreach_set("vector" if x.ndim > 1 else "value", x.ravel())
    o = bpy.data.objects.new(nome, me)
    if mat:
        me.materials.append(bpy.data.materials[mat])
    bpy.context.scene.collection.objects.link(o)
    return o


def ossos(nome, lista, mat="osso", sem=0):
    """Junta uma lista de Osso numa malha só (com veio, cova, dente e tom de cada osso)."""
    rg = np.random.default_rng(sem + 11)
    V, F, loc, cav, den, tom, n = [], [], [], [], [], [], 0
    for o in lista:
        V.append(o.V)
        F.append(o.F + n)
        t = rg.uniform(0, 1) if o.tom is None else o.tom
        loc.append(o.loc + rg.uniform(-40, 40, 3))
        cav.append(o.cav)
        den.append(o.dente)
        tom.append(np.full(len(o.V), t))
        n += len(o.V)
    return malha(nome, np.vstack(V), np.vstack(F), mat, dict(loc=np.vstack(loc), cav=np.concatenate(cav), dente=np.concatenate(den), tom=np.concatenate(tom)))


# ==========================================================================
# Materiais
# ==========================================================================
class No:
    """Atalho para escrever nós em linha."""

    def __init__(s, nome):
        s.m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.t.nodes.clear()
        s.sai = s.t.nodes.new("ShaderNodeOutputMaterial")

    def n(s, tipo, **k):
        x = s.t.nodes.new("ShaderNode" + tipo)
        ent = k.pop("e", {})
        for a, v in k.items():
            setattr(x, a, v)
        for a, v in ent.items():
            i = x.inputs[a]
            if isinstance(v, bpy.types.NodeSocket):
                s.t.links.new(v, i)
            elif isinstance(v, bpy.types.Node):
                s.t.links.new(v.outputs[0], i)
            else:
                i.default_value = v
        return x

    def mat(s, op, a, b=0.0, c=0.0):
        return s.n("Math", operation=op, e={0: a, 1: b, 2: c}).outputs[0]

    def faixa(s, x, a, b, c=0.0, d=1.0):
        return s.n("MapRange", interpolation_type="SMOOTHSTEP", e={"Value": x, "From Min": a, "From Max": b, "To Min": c, "To Max": d}).outputs[0]

    def mix(s, f, a, b, modo="MIX"):
        x = s.t.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", modo
        for i, v in ((x.inputs["Factor"], f), ([q for q in x.inputs if q.type == "RGBA"][0], a), ([q for q in x.inputs if q.type == "RGBA"][1], b)):
            if isinstance(v, bpy.types.NodeSocket):
                s.t.links.new(v, i)
            else:
                i.default_value = v
        return next(q for q in x.outputs if q.type == "RGBA")

    def atr(s, nome, vet=False):
        return s.n("Attribute", attribute_name=nome).outputs["Vector" if vet else "Fac"]

    def ruido(s, vec, esc, det=4, rug=.6, estica=None):
        if estica:
            vec = s.n("VectorMath", operation="MULTIPLY", e={0: vec, 1: estica}).outputs[0]
        return s.n("TexNoise", e={"Vector": vec, "Scale": esc, "Detail": det, "Roughness": rug}).outputs[0]

    def fim(s, bsdf):
        s.t.links.new(bsdf.outputs[0], s.sai.inputs["Surface"])
        return s.m


def rgba(h, k=1.0):
    return (*lin(h, k), 1)


def mat_osso(nome="osso", claro="#DDD0AE", meio="#A0835A", fundo="#241810", terra="#2A2018", limo=0.0, oa=.30, alto_terra=.55):
    s = No(nome)
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    cav, tom, dente = s.atr("cav"), s.atr("tom"), s.atr("dente")
    larga = s.ruido(loc, 5.5, 5, .62)
    veio = s.ruido(loc, 6, 5, .65, (5, 5, .9))
    grao = s.ruido(loc, 90, 3, .6)
    # cor: osso claro nas quinas, mel no corpo, castanho nas covas
    c = s.mix(s.faixa(larga, .42, .70), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(veio, .50, .72), .30), c, rgba("#8A7350"))
    c = s.mix(s.faixa(cav, -.15, -1.0, 0, .55), c, rgba("#F3EBD3"))
    c = s.mix(s.faixa(cav, .30, 1.35, 0, .70), c, rgba(fundo))
    c = s.mix(s.mat("MULTIPLY", s.faixa(tom, .0, 1.0), .28), c, rgba("#8A7350"), "MULTIPLY")
    # sujeira que se junta onde a luz não entra
    ao = s.n("AmbientOcclusion", samples=4, e={"Distance": oa}).outputs["AO"]
    suj = s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", larga, .5), .55))
    c = s.mix(s.faixa(suj, .46, .10, 0, .9), c, rgba(terra))
    z = s.n("SeparateXYZ", e={0: pos}).outputs[2]
    chao = s.faixa(s.mat("ADD", z, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(pos, 7, 4), .5), .7)), alto_terra, .0, 0, .85)
    c = s.mix(chao, c, rgba("#4A3A29"))
    # rachas compridas, poucas
    v = s.n("VectorMath", operation="MULTIPLY", e={0: s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 8.0}).outputs[1], "Scale": .10}).outputs[0]}).outputs[0], 1: (9, 9, 1.5)}).outputs[0]
    vo = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": v, "Scale": 1.0}).outputs[0]
    onde = s.faixa(s.ruido(loc, 3.1, 2), .57, .63)
    racha = s.mat("MULTIPLY", s.faixa(vo, .030, .006), onde)
    c = s.mix(s.mat("MULTIPLY", racha, .85), c, rgba("#1E150E"))
    c = s.mix(s.mat("MULTIPLY", dente, .75), c, s.mix(s.faixa(larga, .4, .7), rgba("#EDE3C4"), rgba("#A88A55")))
    poro = s.n("TexVoronoi", e={"Vector": loc, "Scale": 60.0, "Randomness": 1.0}).outputs[0]
    furo = s.mat("MULTIPLY", s.faixa(poro, .26, .10), s.faixa(s.ruido(loc, 6, 3), .50, .66))
    c = s.mix(s.mat("MULTIPLY", furo, .6), c, rgba("#3A2A1B"))
    h = s.mat("ADD", s.mat("MULTIPLY", grao, .30), s.mat("MULTIPLY", veio, .8))
    h = s.mat("SUBTRACT", s.mat("SUBTRACT", h, s.mat("MULTIPLY", racha, 1.6)), s.mat("MULTIPLY", furo, .9))
    b = s.n("Bump", e={"Strength": .55, "Distance": .010, "Height": h}).outputs[0]
    c, r, _ = _geada(s, c, s.faixa(larga, .3, .7, .48, .72), loc, pos)
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .35})
    return s.fim(p)


def mat_simples(nome, a, b, esc=12, rug=.7, metal=0.0, relevo=.5, quina=None, dist=.006, estica=None):
    s = No(nome)
    pos = s.n("NewGeometry").outputs["Position"]
    n1 = s.ruido(pos, esc, 6, .65, estica)
    c = s.mix(s.faixa(n1, .36, .64), rgba(a), rgba(b))
    ao = s.n("AmbientOcclusion", samples=4, e={"Distance": .12}).outputs["AO"]
    c = s.mix(s.faixa(ao, .6, .15, 0, .8), c, rgba("#0B0908"))
    bmp = s.n("Bump", e={"Strength": relevo, "Distance": dist, "Height": s.ruido(pos, esc * 4, 5, .65)}).outputs[0]
    e = {"Base Color": c, "Roughness": rug, "Normal": bmp, "Metallic": metal, "Specular IOR Level": .3}
    if metal:
        fer = s.faixa(n1, .42, .56)
        e["Metallic"] = s.mat("SUBTRACT", 1.0, fer)
        e["Roughness"] = s.faixa(n1, .4, .6, .42, .9)
    return s.fim(s.n("BsdfPrincipled", e=e))


def mat_chao():
    """Terra batida que se perde no escuro do fundo a partir de 5 m."""
    s = No("chao")
    pos = s.n("NewGeometry").outputs["Position"]
    n1, n2 = s.ruido(pos, 1.3, 7, .65), s.ruido(pos, 14, 6, .7)
    c = s.mix(s.faixa(n1, .35, .65), rgba("#40372D"), rgba("#1F1A16"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .5, .75), .5), c, rgba("#5A4D3D"))
    b = s.n("Bump", e={"Strength": .8, "Distance": .03, "Height": n2}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n1, .3, .7, .55, .95), "Normal": b, "Specular IOR Level": .25})
    r = s.n("VectorMath", operation="LENGTH", e={0: pos}).outputs["Value"]
    e = s.n("Emission", e={"Color": rgba(NEVOA), "Strength": 1.0})
    return s.fim(s.n("MixShader", e={0: s.faixa(r, 4.0, 19), 1: p, 2: e}))


def _geada(s, c, rug, loc, pos):
    """Geada: camada clara e fosca que se parte em grão. Devolve (cor, rugosidade, máscara)."""
    n, m = s.ruido(pos, 22, 7, .78), s.ruido(pos, 240, 3, .8)
    g = s.faixa(s.mat("ADD", s.atr("geada"), s.mat("ADD", s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), 2.2), s.mat("MULTIPLY", s.mat("SUBTRACT", m, .5), .9))), .40, 1.05)
    c = s.mix(s.mat("MULTIPLY", g, .88), c, rgba("#BCC9D2"))
    return c, s.mat("ADD", s.mat("MULTIPLY", rug, s.mat("SUBTRACT", 1.0, g)), s.mat("MULTIPLY", g, .85)), g


def mat_ferro(nome="ferro", cor="#5E636A", fundo="#383B40", gasto="#9A9EA1", rug=(.36, .60), sujo="#33261D"):
    """Ferro forjado: metal inteiro, tom que muda em manchas largas, película escura e quina a descoberto."""
    s = No(nome)
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    quina, dentro, tom = s.atr("quina"), s.atr("dentro"), s.atr("tom")
    larga, media, fina = s.ruido(loc, 4.2, 5, .6), s.ruido(loc, 17, 6, .68), s.ruido(loc, 85, 5, .7)
    risco = s.ruido(loc, 30, 4, .7, (1, 1, .12))
    c = s.mix(s.faixa(larga, .36, .66), rgba(cor), rgba(fundo))
    c = s.mix(s.mat("MULTIPLY", s.faixa(media, .50, .74), .55), c, rgba(fundo))
    c = s.mix(s.mat("MULTIPLY", tom, .30), c, rgba("#8E8A86"), "MULTIPLY")
    c = s.mix(s.mat("MULTIPLY", s.faixa(risco, .60, .76), .18), c, rgba(gasto))
    # pó de ferrugem: só no que a luz não vê
    ao = s.n("AmbientOcclusion", samples=4, e={"Distance": .045}).outputs["AO"]
    so = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", media, .5), .6)), .80, .25)
    c = s.mix(s.mat("MULTIPLY", so, .75), c, rgba(sujo))
    # quina gasta, partida pelo ruído
    q = s.faixa(s.mat("ADD", quina, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 19, 7, .75), .5), 2.6)), .52, 1.10)
    c = s.mix(s.mat("MULTIPLY", q, .80), c, rgba(gasto))
    r = s.faixa(s.mat("ADD", s.mat("MULTIPLY", media, .6), s.mat("MULTIPLY", larga, .4)), .34, .66, rug[0], rug[1])
    r = s.mat("ADD", r, s.mat("MULTIPLY", so, .30))
    r = s.mat("SUBTRACT", r, s.mat("MULTIPLY", q, .08))
    c = s.mix(dentro, c, rgba("#0B0B0D"))
    r = s.mat("MAXIMUM", r, s.mat("MULTIPLY", dentro, .8))
    c, r, g = _geada(s, c, r, loc, pos)
    metal = s.mat("SUBTRACT", s.mat("SUBTRACT", 1.0, s.mat("MULTIPLY", so, .7)), g)
    h = s.mat("ADD", s.mat("ADD", s.mat("MULTIPLY", media, .5), s.mat("MULTIPLY", fina, .10)), s.mat("MULTIPLY", g, .5))
    b = s.n("Bump", e={"Strength": .20, "Distance": .004, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": s.mat("MAXIMUM", metal, 0.0), "Specular IOR Level": .4}))


def mat_couro(nome="couro", claro="#33261D", escuro="#150E0A"):
    s = No(nome)
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    n1, n2 = s.ruido(loc, 9, 6, .66), s.ruido(loc, 60, 5, .7)
    poro = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": loc, "Scale": 260.0}).outputs[0]
    c = s.mix(s.faixa(n1, .36, .66), rgba(claro), rgba(escuro))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", s.atr("quina"), s.mat("MULTIPLY", s.mat("SUBTRACT", n1, .5), 1.2)), .30, .9), .45), c, rgba("#5E4836"))
    ao = s.n("AmbientOcclusion", samples=4, e={"Distance": .03}).outputs["AO"]
    c = s.mix(s.faixa(ao, .8, .2, 0, .8), c, rgba("#0C0806"))
    r = s.faixa(n1, .3, .7, .42, .68)
    c, r, g = _geada(s, c, r, loc, pos)
    h = s.mat("ADD", s.mat("MULTIPLY", n2, .5), s.mat("ADD", s.mat("MULTIPLY", s.faixa(poro, .0, .12), .35), s.mat("MULTIPLY", n1, 1.2)))
    b = s.n("Bump", e={"Strength": .45, "Distance": .003, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .35}))


def mat_malha(nome="malha", passo=.0095):
    """Cota de malha desenhada: filas de argolas que alternam o tombo; o vão entre elas é preto."""
    s = No(nome)
    w = s.n("SeparateXYZ", e={0: s.atr("tela", True)})
    u, v = s.mat("DIVIDE", w.outputs[0], passo), s.mat("DIVIDE", w.outputs[1], passo * .72)
    fila = s.mat("FLOOR", v)
    par = s.mat("MULTIPLY", s.mat("FLOORED_MODULO", fila, 2.0), .5)
    x = s.mat("SUBTRACT", s.mat("FRACT", s.mat("ADD", u, par)), .5)
    y = s.mat("SUBTRACT", s.mat("FRACT", v), .5)
    r = s.mat("SQRT", s.mat("ADD", s.mat("MULTIPLY", s.mat("MULTIPLY", x, x), 1.25), s.mat("MULTIPLY", s.mat("MULTIPLY", y, y), .62)))
    aro = s.faixa(s.mat("ABSOLUTE", s.mat("SUBTRACT", r, .36)), .17, .02)
    h = s.mat("ADD", aro, s.mat("MULTIPLY", s.mat("MULTIPLY", x, s.mat("SUBTRACT", s.mat("MULTIPLY", s.mat("FLOORED_MODULO", fila, 2.0), 2.0), 1.0)), .7))
    n = s.ruido(s.n("NewGeometry").outputs["Position"], 9, 5)
    c = s.mix(s.faixa(aro, .25, .8), rgba("#070708"), s.mix(s.faixa(n, .4, .65), rgba("#7A7F86"), rgba("#4A4038")))
    b = s.n("Bump", e={"Strength": .9, "Distance": .0032, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .42, "Metallic": s.faixa(aro, .3, .7, 0, .95), "Normal": b}))


def mat_la(nome="ferrugem", claro="#6B4738", meio="#472C23", escuro="#1F120D", trama=300, corte=True, medio="#472A20", desbota="#836454", brilho=.14):
    """Lã grossa desbotada: crista clara, vale escuro, trama, pelo, geada na barra; rasgo que desfia (atributo `vivo`)."""
    s = No(nome)
    uv, pos = s.atr("tela", True), s.n("NewGeometry").outputs["Position"]
    n1, n2 = s.ruido(uv, 3.0, 6, .65), s.ruido(uv, 16, 6, .7, (1, .35, 1))
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .48, .74), .6), c, rgba(medio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.ruido(uv, 5, 4), .56, .74), .45), c, rgba(desbota))                  # desbotado
    ao = s.n("AmbientOcclusion", samples=4, e={"Distance": .12}).outputs["AO"]
    c = s.mix(s.faixa(ao, .85, .25, 0, .85), c, rgba(escuro))
    c = s.mix(s.mat("MULTIPLY", s.atr("beira"), .7), c, rgba("#2A1711"))
    c = s.mix(s.mat("MULTIPLY", s.atr("ponto"), .85), c, rgba("#C9BC9C"))
    c = s.mix(s.atr("avesso"), c, rgba("#22130E"))
    w = s.n("SeparateXYZ", e={0: uv})
    a1, a2 = s.mat("MULTIPLY", w.outputs[0], trama * 6.283), s.mat("MULTIPLY", w.outputs[1], trama * 6.283)
    fio = s.mat("SINE", s.mat("ADD", a1, s.mat("MULTIPLY", s.mat("SINE", a2), 1.4)))
    h = s.mat("ADD", s.mat("MULTIPLY", fio, .16), s.mat("ADD", s.mat("MULTIPLY", s.ruido(uv, 70, 5, .7), .9), s.mat("MULTIPLY", n2, .8)))
    c, r, g = _geada(s, c, .92, uv, pos)
    b = s.n("Bump", e={"Strength": .55, "Distance": .004, "Height": s.mat("ADD", h, g)}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .12, "Sheen Weight": brilho, "Sheen Roughness": .5, "Sheen Tint": rgba("#A08678")})
    viv = s.mat("ADD", s.atr("vivo"), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(uv, 120, 5, .7, (1, .22, 1)), .5), .9))
    return s.fim(s.n("MixShader", e={0: s.mat("GREATER_THAN", viv, 0.0), 1: s.n("BsdfTransparent"), 2: p}))


def mat_crina(nome="crina"):
    s = No(nome)
    t, k = s.atr("ao_longo"), s.atr("tom")
    c = s.mix(k, rgba("#141216"), rgba("#2C272C"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", t, s.mat("MULTIPLY", s.mat("SUBTRACT", k, .5), .5)), .80, 1.05), .85), c, rgba("#B9C5CE"))
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .38, "Specular IOR Level": .6, "Anisotropic": .6}))


def mat_madeira(nome="madeira"):
    s = No(nome)
    loc, pos = s.atr("loc", True), s.n("NewGeometry").outputs["Position"]
    v, n = s.ruido(loc, 34, 6, .7, (1, 1, .05)), s.ruido(loc, 5, 4)
    c = s.mix(s.faixa(v, .36, .66), rgba("#47392E"), rgba("#17110C"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n, .45, .7), .5), c, rgba("#2B211A"))
    c = s.mix(s.mat("MULTIPLY", s.atr("quina"), .5), c, rgba("#8A755C"))
    c, r, g = _geada(s, c, .68, loc, pos)
    b = s.n("Bump", e={"Strength": .6, "Distance": .004, "Height": v}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .3}))


def mat_brasa(nome="brasa", forca=8.0):
    """Carvão aceso por dentro: miolo claro nas fendas, crosta escura, sem chama."""
    s = No(nome)
    pos = s.n("NewGeometry").outputs["Position"]
    lento, n = s.ruido(pos, 13, 3, .5), s.ruido(pos, 60, 5, .65)
    torto = s.n("VectorMath", operation="ADD", e={0: pos, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": pos, "Scale": 30.0}).outputs[1], "Scale": .04}).outputs[0]}).outputs[0]
    vo = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": torto, "Scale": 38.0, "Smoothness": .6}).outputs[0]
    q = s.mat("ADD", s.faixa(vo, .30, .85), s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), .9))                # o vão entre carvões acende
    q = s.mat("MULTIPLY", s.mat("MAXIMUM", q, 0.0), s.faixa(lento, .36, .60, .25, 1.0))
    c = s.mix(s.faixa(q, .05, .45), rgba("#4A0705"), s.mix(s.faixa(q, .45, .95), rgba("#D3240F"), rgba("#FF6236")))
    return s.fim(s.n("Emission", e={"Color": c, "Strength": s.faixa(q, .0, .9, .06 * forca, forca)}))


def mat_negro(nome="negro"):
    s = No(nome)
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": rgba("#060607"), "Roughness": .95, "Specular IOR Level": .05}))


def atributo(o, nome, x):
    a = o.data.attributes.new(nome, "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(x, np.float32))


def materiais():
    mat_osso("osso", claro="#EAE4D2", meio="#D3C7AC", fundo="#3A2C1F", terra="#463827", oa=.07, alto_terra=-5)
    mat_ferro("ferro")
    mat_ferro("ferro2", "#858A90", "#565A60", "#B4B8BB", (.38, .62))
    mat_couro()
    mat_malha()
    mat_la()
    mat_crina()
    mat_madeira()
    mat_brasa()
    mat_brasa("brasa_olho", 13.0)
    mat_negro()
    mat_simples("pedra", "#4A4640", "#26231F", 6, .9, relevo=.8, dist=.02)
    mat_chao()


# ==========================================================================
# Luz, chão, câmera
# ==========================================================================
def luz(tipo, pos, alvo, forca, tam=1.0, cor=(1, 1, 1), nome="luz"):
    l = bpy.data.lights.new(nome, tipo)
    l.energy, l.color = forca, cor
    if tipo == "AREA":
        l.shape, l.size = "DISK", tam
    elif tipo == "SUN":
        l.angle = tam
    else:
        l.shadow_soft_size = tam
    o = bpy.data.objects.new(nome, l)
    o.location = pos
    if alvo is not None:
        o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def tirar(*prefixos):
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in prefixos:
            bpy.data.objects.remove(o, do_unlink=True)


NEVOA, NOITE = "#353E4B", "#12161E"


def ambiente(cor="#0B0D12", forca=1.0, camera=None, alto=None):
    w = bpy.data.worlds.get("ceu") or bpy.data.worlds.new("ceu")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    o, m = t.nodes.new("ShaderNodeOutputWorld"), t.nodes.new("ShaderNodeMixShader")
    a, b, p = t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeLightPath")
    a.inputs[0].default_value, a.inputs[1].default_value = rgba(cor), forca
    b.inputs[0].default_value, b.inputs[1].default_value = rgba(camera or cor), 1
    if camera and alto:                                      # névoa: clara no horizonte, escura no alto
        g, x, f, c = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeMapRange"), t.nodes.new("ShaderNodeMix")
        c.data_type, f.interpolation_type = "RGBA", "SMOOTHSTEP"
        f.inputs["From Min"].default_value, f.inputs["From Max"].default_value = -.02, .26
        q = [i for i in c.inputs if i.type == "RGBA"]
        q[0].default_value, q[1].default_value = rgba(camera), rgba(alto)
        t.links.new(g.outputs["Generated"], x.inputs[0])
        t.links.new(x.outputs[2], f.inputs["Value"])
        t.links.new(f.outputs[0], c.inputs["Factor"])
        t.links.new(next(i for i in c.outputs if i.type == "RGBA"), b.inputs[0])
    t.links.new(p.outputs["Is Camera Ray"], m.inputs[0])
    t.links.new(a.outputs[0], m.inputs[1])
    t.links.new(b.outputs[0], m.inputs[2])
    t.links.new(m.outputs[0], o.inputs[0])


def camera(pos, alvo, fov=None, escala=None, shift=(0, 0)):
    tirar("cam")
    c = bpy.data.cameras.new("cam")
    c.clip_end = 200
    if escala:
        c.type, c.ortho_scale = "ORTHO", escala
    else:
        c.sensor_fit = "VERTICAL"
        c.angle_y = math.radians(fov)
    c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new("cam", c)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def orbita(az, el, d):
    """az 0 = de frente; positivo = a câmera vai para a esquerda dele (+X)."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d


def render(arq, px, am=64, exposicao=0.0, transparente=False, limpa=True, look="AgX - Medium High Contrast", fios=3):
    s = bpy.context.scene
    r = s.render
    r.engine = "CYCLES"
    r.threads_mode, r.threads = "FIXED", fios
    s.cycles.samples, s.cycles.max_bounces, s.cycles.diffuse_bounces = am, 6, 3
    s.cycles.transparent_max_bounces = 24
    s.cycles.volume_step_rate, s.cycles.volume_bounces = 1.0, 0
    s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, .04
    s.cycles.sample_clamp_indirect = 4.0
    s.cycles.use_denoising = limpa
    if limpa:
        s.cycles.denoiser = "OPENIMAGEDENOISE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = *px, 100
    r.film_transparent = transparente
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if transparente else "RGB"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = look
    s.view_settings.exposure = exposicao
    for m in ("filename", "date", "time", "render_time", "camera", "scene", "frame", "hostname", "memory"):
        if hasattr(r, "use_stamp_" + m):
            setattr(r, "use_stamp_" + m, False)
    r.filepath = str(arq)
    bpy.ops.render.render(write_still=True)


def silhueta(arq, px, camera_=None):
    """Preto sobre claro: sem luz, sem material (só o Cavaleiro)."""
    s = bpy.context.scene
    m = bpy.data.materials.get("_preto")
    if not m:
        n = No("_preto")
        m = n.fim(n.n("Emission", e={"Color": (0, 0, 0, 1), "Strength": 0.0}))
    s.view_layers[0].material_override = m
    some = [o for o in bpy.data.objects if o.name.split(".")[0] in ("chao", "chao_pedras") or o.name.startswith("escala_")]
    antes = [o.hide_render for o in some]
    for o in some:
        o.hide_render = True
    w = s.world
    ambiente("#E9E6DE", 1)
    s.world = bpy.data.worlds["ceu"]
    t = s.view_settings.view_transform
    r = s.render
    r.engine, r.film_transparent = "CYCLES", False
    s.cycles.samples, s.cycles.use_denoising = 12, False
    r.resolution_x, r.resolution_y = px
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "Standard", "None", 0
    r.filepath = str(arq)
    bpy.ops.render.render(write_still=True)
    s.view_layers[0].material_override = None
    for o, a in zip(some, antes):
        o.hide_render = a


# ==========================================================================
# Venâncio e Lacaio (o .glb do jogo, no quadro de uma ação)
# ==========================================================================
def personagem(slug, acao, quadro, pos, rot):
    antes, aa = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(PERS / slug / f"{slug}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    a = next(o for o in novos if o.type == "ARMATURE")
    ac = next(x for x in bpy.data.actions if x not in aa and x.name.split(".")[0] == acao)
    ad = a.animation_data or a.animation_data_create()
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    ad.action = ac
    if ac.slots:
        ad.action_slot = ac.slots[0]
    i, f = ac.frame_range
    bpy.context.scene.frame_set(int(round(i + (f - i) * quadro)))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    M = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    out = []
    for o in novos:
        if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            q = bpy.data.objects.new("escala_" + slug, me)
            q.matrix_world = M @ o.matrix_world
            out.append(q)
    for o in novos:
        bpy.data.objects.remove(o, do_unlink=True)
    for q in out:
        bpy.context.scene.collection.objects.link(q)
    return out


# ==========================================================================
# Acabamento: brilho da luz e escurecimento das beiras
# ==========================================================================
def acabar(arq, brilho=.42, raio=.010, vinheta=.26):
    """Halo curto só na brasa e escurecimento das beiras."""
    from PIL import Image
    from scipy import ndimage as ndi
    a = np.asarray(Image.open(arq).convert("RGB")).astype(np.float32) / 255
    h, w, _ = a.shape
    fogo = np.clip(a[..., 0] - .62, 0, 1) * np.clip((a[..., 0] - a[..., 2] - .28) * 3, 0, 1) * np.clip((a[..., 0] - a[..., 1] - .18) * 4, 0, 1)
    b = np.zeros_like(a)
    fonte = np.array([1.0, .22, .10], np.float32) * np.clip(fogo * 3.2, 0, 1)[..., None]
    for k, p in ((.35, .5), (1, .6), (3, .6)):
        b += p * np.stack([ndi.gaussian_filter(fonte[..., i], raio * k * h) for i in range(3)], -1)
    a = 1 - (1 - a) * (1 - np.clip(b * brilho * 2, 0, .9))
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x / w - .5) * 1.25, (y / h - .5) * 1.1)
    a *= (1 - vinheta * np.clip((r - .30) / .45, 0, 1) ** 1.6)[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(arq, optimize=True)
