"""Roçadoura grande do lacaio de elite, o mandador (setor Props). Ver props_elite.md. `props.py` e a roçadoura aprovada não mudam.

    import props_elite
    ob = props_elite.rocadoura_elite("cheia", m, uv_origem=...)      # ou "leve"; os mesmos argumentos de props.rocadoura
    props.posicionar(ob, arm)                                       # sec_arma, como a comum

É a MESMA malha da comum (mesmos triângulos, mesmas ilhas de UV), com a lâmina levada para outro contorno: cabo, encaixe e cravo ficam
iguais ao milésimo. Por isso ela lê o atlas do lacaio como ele está: nenhum pixel novo e nada muda de lugar.
Referencial, pegas e zonas: os de `props.py` (origem na palma direita parada, +Z para a lâmina, -Y para o bico).

    python3 props_elite.py            regrava props/rocadoura_elite.glb e _leve.glb, com o pedaço do atlas que ela usa
    python3 props_elite.py folha      regrava props/rocadoura_elite.png
"""
import math
import pathlib
import sys
from types import SimpleNamespace

import bpy
from mathutils import Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(AQUI), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import props                                                                 # noqa: E402

COMUM = SimpleNamespace(total=1640.0, curva0=1510.0, raio=95.0, fecha=70.0, bico=78.0, antes_da_ponta=45.0, fio=9.0,
                        fio_u=(31.0, 37.0), costas_u=(31.0, 33.0), sobe=170.0, sobe_costas=lambda t: t,
                        gancho=(48.0, 26.0, 95.0), dentes=((61, 2.2, 5, 6), (152, 3.0, 5, 8)))
# base 31 + 35 = 66; no meio 51 + 47 = 98; 60 a 35° do arco; bico a 128 da linha do fio
ELITE = SimpleNamespace(total=1810.0, curva0=1636.0, raio=140.0, fecha=70.0, bico=128.0, antes_da_ponta=60.0, fio=14.0,
                        fio_u=(31.0, 51.0), costas_u=(35.0, 47.0), sobe=262.0, sobe_costas=lambda t: math.sin(t * math.pi / 2),
                        gancho=(66.0, 42.0, 122.0), dentes=((104, 3.0, 8, 9), (236, 4.0, 8, 11)))
ORIGEM_S, PEGAS, PEGAS_LOCAL, ZONAS = props.ORIGEM_S, props.PEGAS, props.PEGAS_LOCAL, props.ZONAS
posicionar, matriz_na_pose, pega, ponto = props.posicionar, props.matriz_na_pose, props.pega, props.ponto


# ==========================================================================
# Contorno por parâmetros: com COMUM dá, ponto por ponto, o de props._contornos
# ==========================================================================

def _curva(P):
    """(início do arco do fio, centro da elipse das costas): largura certa a 35° do arco e bico sobre a elipse."""
    c, sn = math.cos(math.radians(35)), math.sin(math.radians(35))
    f = math.radians(P.fecha)
    reta = (P.bico - P.raio * (1 - math.cos(f))) / math.sin(f)
    fu, cu = P.fio_u[1], P.costas_u[1]

    def topo(st):
        k = math.sqrt(max(1 - ((st + (P.raio + P.antes_da_ponta) * sn - P.curva0) / (P.total - P.curva0)) ** 2, 0))
        return (fu + P.raio * (1 - c) - P.antes_da_ponta * c + cu * k) / (1 - k)

    def erro(st):
        t = topo(st)
        s = st + P.raio * math.sin(f) + reta * math.cos(f)
        return t + (t + cu) * math.sqrt(max(1 - ((s - P.curva0) / (P.total - P.curva0)) ** 2, 0)) - (fu + P.bico)
    ult = P.total - P.raio * math.sin(f) - reta * math.cos(f)                 # daqui para cima o bico sairia da elipse
    xs = [ult - .25 - .5 * k for k in range(140)]
    for hi, lo in zip(xs, xs[1:]):                                            # a solução mais perto do fim
        if erro(hi) * erro(lo) <= 0:
            a, b = lo, hi
            for _ in range(60):
                m = (a + b) / 2
                a, b = (a, m) if erro(a) * erro(m) <= 0 else (m, b)
            return a, topo(a), reta
    raise ValueError("sem curva para estas medidas")


def contornos(P, cheia):
    """(fio, divisa da faixa afiada, costas, gancho), em (u, s). Mesmo número de pontos para qualquer P."""
    arco0, topo_u, reta = _curva(P)
    f = math.radians(P.fecha)
    fu, cu = P.fio_u[1], P.costas_u[1]
    bico = (fu + P.bico, arco0 + P.raio * math.sin(f) + reta * math.cos(f))
    k = (P.curva0 - 1300) / 210
    em = lambda s: 1300 + (s - 1300) * k if s > 1300 else s                    # noqa: E731  (as alturas da comum, esticadas)

    def rf(s):
        return P.fio_u[0] + (fu - P.fio_u[0]) * math.sin(min((s - 1300) / P.sobe, 1) * math.pi / 2)

    def rc(s):
        return -(P.costas_u[0] + (cu - P.costas_u[0]) * P.sobe_costas(min((s - 1300) / P.sobe, 1)))
    na = 10 if cheia else 7
    arco = [(fu + P.raio * (1 - math.cos(t)), arco0 + P.raio * math.sin(t), t) for t in (f * q / na for q in range(na + 1))]
    ombro = [(14, 1287), (23, 1292.5)] if cheia else [(14, 1290)]
    fio = ombro + [(P.fio_u[0], 1300)]
    if cheia:
        fio += [(rf(em(1312)), em(1312))]
        for d, fundo, l0, l1 in P.dentes:
            s0 = 1300 + d
            fio += [(rf(s0 - l0), s0 - l0), (rf(s0) - fundo, s0), (rf(s0 + l1), s0 + l1)]
        fio += [(rf(em(1500)), em(1500))]
    else:
        fio += [(rf(em(s)), em(s)) for s in (1314, 1395, 1470)]
    fio += [(a[0], a[1]) for a in arco] + [bico]
    ds = [1300 + P.dentes[0][0], 1300 + P.dentes[1][0]]
    div = [(P.fio_u[0], 1300)] + [(rf(s) - P.fio, s) for s in ([em(1315), *ds, em(1502)] if cheia else [em(1318), em(1395), em(1470)])]
    for u, s, t in arco:
        larg = P.fio * (1 - max(0, (t - math.radians(48)) / math.radians(22)) * 0.38)
        div.append((u - larg * math.cos(t), s + larg * math.sin(t)))
    div.append(bico)
    comp, sai, onde = P.gancho
    gs, kc, ko = 1300 + onde, comp / 48, sai / 26
    raiz = [(rc(s), s) for s in (gs + 13 * kc, gs + comp)]
    costas = [(-a * (P.costas_u[0] / 31 if a > 20 else 1), s) for a, s in ombro] + [(-P.costas_u[0], 1300)]
    if cheia:
        costas.append((rc(em(1345)), em(1345)))
    costas += raiz + ([(rc(em(1476)), em(1476))] if cheia else [])
    ncos = 11 if cheia else 8
    fim = math.pi / 2 + math.asin((bico[0] - topo_u) / (topo_u + cu))
    for q in range(ncos):
        t = fim * q / ncos
        costas.append((topo_u - (topo_u + cu) * math.cos(t), P.curva0 + (P.total - P.curva0) * math.sin(t)))
    costas.append(bico)
    if cheia:
        g = [(2.2, 43.6), (8.5, 39.8), (17, 33.2), (23.6, 22.5), (26, 9), (25, 3.2), (20.8, 0), (16.8, 2.2), (15, 8), (14.4, 16.5), (11.2, 22), (6.6, 22.6), (2.6, 19)]
    else:
        g = [(3.5, 42), (17, 33), (24.5, 20), (26, 8), (23.3, 0), (18.3, 0.4), (15.5, 7), (12, 20), (5, 21.5)]
    base = rc(gs)
    return fio, div, costas, [raiz[1]] + [(base - o * ko, gs + c * kc) for o, c in g] + [raiz[0]]


def _pontos(P, cheia):
    """Todos os pontos (u, s) onde a lâmina tem vértices, sempre na mesma ordem: é o que casa a comum com a de elite."""
    fio, div, costas, gancho = contornos(P, cheia)
    bico, ig = costas[-1], costas.index(gancho[-1])
    completo = costas[:ig] + list(reversed(gancho)) + costas[ig + 2:]
    gset, cz = set(gancho[1:-1]), 1.2 if cheia else 0.0
    rec = props._recuar(completo, lambda i, p: cz if p in gset else 0 if p == bico else min(cz, math.dist(p, bico) * .035))
    return fio + div + completo + rec


# ==========================================================================
# A peça
# ==========================================================================

def _levar(ob, versao):
    """Leva os vértices da lâmina do contorno comum para o de elite. A espessura fica: 7 nas costas, 1,5 no fio."""
    cheia = versao == "cheia"
    de = {}
    for a, b in zip(_pontos(COMUM, cheia), _pontos(ELITE, cheia)):
        de[(round(a[0], 2), round(a[1], 2))] = b
    me = ob.data
    z = me.attributes["zona"].data
    lam = {v for p in me.polygons if z[p.index].value in (ZONAS["lamina"], ZONAS["fio"], ZONAS["costas"]) for v in p.vertices}
    for i in lam:
        co = me.vertices[i].co
        u, s = -co.y * 1000, co.z * 1000 + ORIGEM_S
        k = min(de, key=lambda q: (q[0] - u) ** 2 + (q[1] - s) ** 2)
        if math.dist(k, (u, s)) > .03:
            raise ValueError(f"vértice da lâmina fora do contorno: u {u:.2f}, s {s:.2f}")
        me.vertices[i].co = ponto(de[k][1], de[k][0], co.x * 1000)
    me.update()


def rocadoura_elite(versao="cheia", m=None, uv_origem=(0.0, 0.0)):
    """A roçadoura de 1810: 1 malha chamada `rocadoura`, com as UV, as zonas e os materiais da comum."""
    normais = props._normais

    def leva_e_alisa(ob, grupos):                            # o contorno muda antes das normais, para elas nascerem certas
        _levar(ob, versao)
        normais(ob, grupos)
    # o empacotador de UV só repete o desenho do atlas pronto se partir do mesmo estado de seleção
    bpy.context.tool_settings.mesh_select_mode = (True, False, False)
    bpy.context.scene.tool_settings.use_uv_select_sync = False
    props._normais = leva_e_alisa
    try:
        return props.rocadoura(versao, m, uv_origem)
    finally:
        props._normais = normais


# ==========================================================================
# Avulso: só o pedaço do atlas do lacaio que a peça usa
# ==========================================================================

def _imagens(versao, pasta):
    """Recorta o bloco da roçadoura dos mapas do lacaio pronto. Devolve {mapa: caminho} e o retângulo (u0, v0, largura, altura)."""
    import numpy as np
    from PIL import Image
    import uv as U
    x, y = U.ROCADOURA[0], U.ROCADOURA[1]
    antes = set(bpy.data.objects), set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=str(AQUI / ("lacaio-do-ermo.glb" if versao == "cheia" else "lacaio-do-ermo_leve.glb")))
    novas = [i for i in bpy.data.images if i not in antes[1]]
    out = {}
    for nome in ("cor", "normal", "orm"):
        im = next(i for i in novas if nome in i.name.lower())
        L, A = im.size
        px = np.empty(L * A * im.channels, np.float32)
        im.pixels.foreach_get(px)
        px = px.reshape(A, L, im.channels)[..., :3]
        k = L / 1024
        c = px[int(y * k):int((y + 492) * k), int(x * k):int((x + 256) * k)]
        out[nome] = pasta / f"rocadoura_elite_{nome}.png"
        Image.fromarray((np.clip(c[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(out[nome])
    for o in [o for o in bpy.data.objects if o not in antes[0]]:
        bpy.data.objects.remove(o, do_unlink=True)
    for i in novas:
        bpy.data.images.remove(i)
    return out


def pintada(versao="cheia", comum=False):
    """A peça com os mapas do lacaio pronto, já em cena. `comum=True` = a roçadoura aprovada, para comparar."""
    import tempfile
    pasta = pathlib.Path(tempfile.mkdtemp())
    arq = _imagens(versao, pasta)
    mat = bpy.data.materials.new("rocadoura" if comum else "rocadoura_elite")
    mat.use_nodes = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = .3
    tex = {}
    for nome, p in arq.items():
        t = tex[nome] = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(p))
        t.image.pack()
        t.image.colorspace_settings.name = "sRGB" if nome == "cor" else "Non-Color"
    L.new(tex["cor"].outputs[0], b.inputs["Base Color"])
    nm, sp = N.new("ShaderNodeNormalMap"), N.new("ShaderNodeSeparateColor")
    L.new(tex["normal"].outputs[0], nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    L.new(tex["orm"].outputs[0], sp.inputs[0])
    L.new(sp.outputs[1], b.inputs["Roughness"])
    L.new(sp.outputs[2], b.inputs["Metallic"])
    ob = (props.rocadoura if comum else rocadoura_elite)(versao, {"madeira": mat, "ferro": mat})
    ob.name = ob.data.name = "rocadoura_comum" if comum else "rocadoura_elite"
    for d in ob.data.uv_layers.active.data:                  # o bloco passa a ser a textura inteira
        d.uv = (d.uv[0] * 1024 / 256, d.uv[1] * 1024 / 492)
    me = ob.data
    while len(me.materials) > 1:
        me.materials.pop(index=len(me.materials) - 1)
    return ob


if __name__ == "__main__":
    from blender_lib import preparar_cena
    if "folha" in sys.argv:
        import folha_elite
        folha_elite.rodar(sys.modules["__main__"], [a for a in sys.argv[1:] if a != "folha"])
        sys.exit()
    for v, arq in (("cheia", "rocadoura_elite"), ("leve", "rocadoura_elite_leve")):
        preparar_cena()
        o = pintada(v)
        props.exportar_avulso(o, AQUI / "props" / f"{arq}.glb")
        print(f"[lacaio] props: {arq} {sum(len(p.vertices) - 2 for p in o.data.polygons)} triângulos")
