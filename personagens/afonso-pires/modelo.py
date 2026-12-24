"""Afonso Pires, "o Pedrisco": pastor de Vilar do Ermo. Peças em pecas.py e capa.py, conserto final em conserto.py, módulos em ../camponeses/comum.

    python3 personagens/afonso-pires/modelo.py                  cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                    só uma versão
    ... modelo.py imagens [cheia|leve]                          refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                          peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402  (traz o bpy, que traz o mathutils)
from mathutils import Matrix  # noqa: E402
import conserto as K  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import assento as AS, avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

liso = M.liso
SLUG = "afonso-pires"
CLOSES = [("capa, correia e bolsa", 20, 8, (.02, -.12, 1.02), .74), ("costas da capa", 190, 10, (0, .05, .82), 1.15), ("rosto no capuz", 12, -2, (0, -.24, 1.36), .34), ("malhete na mão", 6, 34, (.05, -.36, .92), .52), ("fenda do braço e bolsa", 78, 6, (.20, -.14, .96), .66),
          ("aba jogada para trás", -52, 10, (-.12, -.06, 1.06), .66), ("faixas e sapatos", 20, 6, (0, -.12, .22), .70), ("chocalho e cinto", 4, 0, (.0, -.18, .92), .40), ("capuz de trás", 150, 14, (0, -.02, 1.34), .50), ("barra e bainha solta", 200, 4, (0, .05, .40), .80)]
PARES = {"perna_x_capa": (["_pernas", "calca_E", "calca_D"], ["capa"], None), "camisa_x_capa": (["camisa_corpo", "camisa_fralda"], ["capa"], None), "corpo_x_camisa": (["_tronco"], ["camisa_corpo"], None), "perna_x_fralda": (["_pernas", "calca_E", "calca_D"], ["camisa_fralda"], None),
         "cabeca_x_capuz": (["cabelo"], ["capuz"], None)}
PROVA = ("parada", "passo", "golpe", "erguido", "ajoelhado")
CAMADAS = [("capa", "camisa_fralda", PE.CY, .030)]
QUADRO = ((-.02, -.12, .80), 1.62)
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": .9, "cabelo_mechas": .8, "sobrancelha": 1.3, "camisa_corpo": .95, "camisa_fralda": .75, "fralda_avesso": .3, "manga_E": .85, "manga_D": .85, "calca_E": .65, "calca_D": .65,
        "capa": .80, "capa_avesso": .38, "capuz": .95, "capuz_avesso": .55, "faixa_E": .9, "faixa_D": .9, "sapato_E": .9, "sapato_D": .9, "funda": 1.2, "pedra": 1.2, "bolsa": 1., "chocalho": 1.3, "faca": .9, "correia": 1.}


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], **PE.MACROS, "alvos": {**d["humano"]["alvos"], **PE.ALVOS}}
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    c = C.Corpo(d, m, PE.NOMES)
    C.ossos_extras(c, PE.ossos(c))
    c.ob.hide_render = True
    c.design = d
    return c


def construir(c, versao):
    leve = versao == "leve"
    gola = PE.gola_de(c, leve)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ro, altas = PE.roupa(c, leve, gola)
    p.update(ro)
    p.update(PE.cobre_cabeca(c, leve, p, altas, p["cabelo"]))
    p["correia"] = PE.correia(c, p, leve)
    # ---- props ----
    b = c.arm.data.bones
    T = b["sec_arma"].matrix_local
    p["funda"] = MO.de_prop(PR.funda(versao), c, None, T, PR.pintor_funda)
    p["pedra"] = MO.de_prop(PR.pedra(versao), c, "sec_pedra", T @ Matrix.Translation((0, 0, PR.Z_PEDRA / 1000)), PR.pintor_pedra)
    p["bolsa"] = MO.de_prop(PR.bolsa(versao), c, "sec_bolsa", np.array(PR.matriz_bolsa(tuple(1000 * x for x in PE.BOLSA))), PR.pintor_bolsa)
    for nome, g in (("chocalho", PE.CHOCALHO), ("faca", PE.FACA)):
        q, f = PE.no_cinto(p, g)
        p[nome] = MO.de_prop(getattr(PR, nome)(versao), c, "Hips", np.array(PR.matriz_no_cinto(q, f, 0 if nome == "chocalho" else 12)), getattr(PR, "pintor_" + nome))
    esconder(c, p, leve)
    return p, {**p, "camisa_alta": altas["camisa"]}


def esconder(c, p, leve):
    """Tira o que a capa cobre na T-pose, longe das beiradas dela, e o que nenhuma pose de prova mostra."""
    antes = {k: p[k].n_tris() for k in ("camisa_corpo", "manga_E", "calca_E", "calca_D", "cinto", "fralda_avesso", "capa_avesso", "capuz_avesso", "camisa_gola")}
    for k, borda in (("camisa_corpo", lambda q: .020 + max((.050 if leve else .028) * (q[0] < .125) * (q[1] < 0), .060 * (q[0] > .10) * (.93 < q[2] < 1.16))), ("manga_E", lambda q: .020)):
        p[k] = p[k].filtra(~coberta(p[k], p["capa"], borda))
    c.pecas = p
    c.poses = {k: f(c)[0] for k, f in PZ.POSES.items()}
    ps = [None] + [c.poses[k] for k in PROVA]
    sobra = AE.recuar_camadas(c, p, ps, CAMADAS)
    fora = [p["capa"], p["capuz"]]
    sobra["camisa"] = AS.passar([p[k] for k in ("camisa_corpo", "manga_E")], fora, ps, teto=.011, mexe=lambda V: liso(.300, .240, V[:, 0]) * liso(-.02, .03, V[:, 0]) * liso(1.02, 1.08, V[:, 2]))
    sobra["correia"] = AS.passar([p["correia"]], [p["capa"], p["capuz"], p["camisa_corpo"]], ps, margem=.0020, alcance=.030 if leve else .018, teto=.024 if leve else .010, por_fora=True, mexe=lambda V: liso(.17, .13, V[:, 0]))
    print("camadas (mm que sobram):", sobra, flush=True)
    for k in antes:
        p[k] = p[k].filtra(a_vista(p, k, [None, *c.poses.values()]))
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def coberta(m, capa, borda, alto=.060):
    """Faces de `m` com pano da capa por cima, a mais de `borda` de qualquer beirada dela."""
    from mathutils import Vector
    from scipy.spatial import cKDTree
    b = capa.bvh()
    kd = cKDTree(np.vstack([M.reamostrar(capa.V[x], passo=.008) for x in M.contornos(capa)]))
    A = m.V[np.maximum(m.F, 0)]
    N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
    r = np.zeros(len(m.F), bool)
    for i, (p, n) in enumerate(zip(m.centros(), N)):
        h = b.ray_cast(Vector(p - n * .004), Vector(n), alto)
        r[i] = h[0] is not None and kd.query(np.array(h[0]))[0] > borda(h[0])
    return r


def a_vista(p, nome, poses):
    """Faces de `nome` de onde se vê a rua em alguma pose."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    vc = p[nome]
    outros = [m for k, m in p.items() if k[0] != "_" and k != nome]
    T, n = [], 0
    for m in outros:
        T.append(m.tris()[0] + n)
        n += len(m.V)
    T = [tuple(int(i) for i in t) for t in np.vstack(T)]
    g = np.arange(24) * np.pi * (3 - 5 ** .5)
    h = np.linspace(-.35, .85, 24)
    D = np.c_[np.cos(g) * np.sqrt(1 - h * h), np.sin(g) * np.sqrt(1 - h * h), h]
    ve = np.zeros(len(vc.F), int)
    for ps in poses:
        pos = (lambda m: m.V) if ps is None else ps.malha
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack([pos(m) for m in outros])], T)
        q = M.Malha(pos(vc), vc.F, sup="?")
        A = q.V[np.maximum(q.F, 0)]
        N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        C_ = q.centros()
        for i in range(len(C_)):
            if ve[i] < 1:
                o = Vector(C_[i] + N[i] * .0008)
                ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    v = np.zeros(len(vc.V) + 1, bool)                        # uma volta de tolerância
    v[vc.F[ve > 0]] = True
    v[-1] = False
    return (ve > 0) | v[vc.F].any(1)


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, S.tabela(c.paleta))
    p.update(medida)
    c.pecas = p
    ob, J, inf = K.aplicar(c, ob, J, inf, p, versao, [PZ.POSES[k](c)[0] for k in PROVA[:4]] + [f(c)[0] for f in PZ.BRACO.values()])
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: funda às coxas 100, ao capuz 100 na volta, mãos ao pano, bolsa ao corpo."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    pano = [p[k] for k in ("camisa_corpo", "camisa_fralda", "capa")]
    fu = p["funda"].filtra(np.ones(len(p["funda"].F), bool))
    return dict(funda_pernas=G.distancia(ps, [fu], [p["calca_E"], p["calca_D"], p["_pernas"]]), funda_capuz=G.distancia(ps, [fu], [p["capuz"]]), funda_cabeca=G.distancia(ps, [fu], [p["cabeca"]]), mao_direita_pano=G.distancia(ps, [so_mao(p["mao_D"])], pano),
                mao_esquerda_pano=G.distancia(ps, [so_mao(p["mao_E"])], pano), bolsa_pernas=G.distancia(ps, [p["bolsa"]], [p["_pernas"]]), barra_da_capa_z=round(float(ps.malha(p["capa"])[:, 2].min()) * 1000),
                sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))


if __name__ == "__main__":
    from comum import gerar as G
    G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
