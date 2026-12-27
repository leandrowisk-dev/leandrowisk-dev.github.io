"""Mécia Andrade: que superfície vai em cada peça e onde o ofício gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela.
As imagens com a pintura final tiram-se aqui, sem refazer o modelo:

    python3 personagens/mecia-andrade/materiais.py folhas cheia|leve|jogo|montar           # vistas, rig_teste, silhueta e tamanho_jogo
    python3 personagens/mecia-andrade/materiais.py fotos  cheia|leve|montar                # materiais.png, preview e tpose
"""
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    _r = pathlib.Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(_r / "camponeses"), str(_r.parent / "estudio"), str(_r / "mecia-andrade")]

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "mecia-andrade"
ARMAS = ("colheres", "faixa_pontas")                          # andam soltas do corpo: não deixam sombra assada na saia
QUALI = {"leve": dict(cor=91, normal=88, orm=84)}             # com folga para as ações até 1,2 MB
CENTRO_X, SOBE, LARGURA = 0., -.04, 1.38
PREVIEW = 28
TPOSE = ((0, -.05, .86), 1.95)
CLOSES = [("rosto, risca e touca", 16, 4, (0, -.07, 1.52), .34, ""), ("nuca, atilhos e cabelo", 205, 10, (0, -.02, 1.50), .36, ""), ("ombro desbotado e faixa", -20, 34, (-.03, -.08, 1.28), .52, ""), ("os três molhos da frente", 8, 8, (.02, -.16, 1.12), .46, ""),
          ("costas: carqueja e lã", 196, 12, (0, .10, 1.13), .60, ""), ("mão e colheres", -20, 14, (-.13, -.20, .90), .44, ""), ("nó, pontas e saia", 62, 10, (.16, -.06, .80), .62, ""), ("joelho gasto, barra com pó e sapatos", 14, 10, (0, -.12, .30), .72, "")]
CLOSES_LEVE = CLOSES
CY, ZC, ZB, Z_EM, X_OM, X_ROLO, ALT_ROLO = -52., 995., 100., 1040., 196., 381., 46.
Z_BOCA = 1473.5
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados
MOLHOS = ("molho_hipericao", "molho_alecrim", "molho_marcela", "molho_carqueja")

# #80503F é o que se quer VER, e só na parte iluminada: a luz quente e o rebate das pregas empurram o tom para o tijolo, por isso o mapa vai mais
# fundo e mais amarelo do que o design
LA = dict(base="#6D442D", vale="#28170F", crista="#84543B", gasto="#91664B", puido="#8F6244", avesso="#38241A", po="#948067", lama="#483526")
LINHO = dict(base="#CBBE9E", crista="#DFD5BC", vale="#7F7357", sujo="#A6946F", nodoa="#B39E72")
TOUCA = dict(base="#D6CCB2", crista="#E6DECA", vale="#8E8267", sujo="#B3A382")
COURO = dict(base="#46311C", quina="#84613A", vinco="#22150C")
CABELO = dict(base="#71624E", claro="#BDAC8E", raiz="#392D22")
PELE, SOL, CORADO, LABIO = "#C2957D", "#A5735A", "#BC7863", "#A5594C"
# cada erva com o seu tom: fundo, base, claro, ponta; e a flor
ERVA = {"molho_hipericao": (("#1E120A", "#4A2D1B", "#74502F", "#94703F"), ("#4A2F12", "#966B2B", "#BC9246", "#D3B064")),
        "molho_alecrim": (("#17140A", "#3F391E", "#665A33", "#87764B"), None),
        "molho_marcela": (("#2E210F", "#6E5630", "#A08A52", "#BFA76E"), ("#664A1A", "#C09B4A", "#E0C67E", "#EEDDAA")),
        "molho_carqueja": (("#23220F", "#605A2A", "#8E8645", "#B09E5E"), None)}
MANCHA = ("#8E7434", "#6E6A3C", "#A58A48", "#77713A")         # o que cada uma largou no linho

I = {}


def preparar(info, versao):
    I.clear()
    d = MT._pasta_base(SLUG, versao)
    I.update(info, versao=versao, p=info["paleta"], pasta=d, campos=dict(np.load(d / "campos.npz")))
    z = np.load(d / "pontos.npz")
    I["P"], I["peca"] = z["P"], z["peca"]


def poses_de_oclusao(PZ, c):
    """Nenhuma pose a mais: a T-pose já abre a axila. De caminho guarda, ponto a ponto do atlas, o que a pintura precisa do modelo (onde se está
    na faixa, a altura das pregas e das rugas, a distância à gola e à touca) e as poses de prova, para as fotos."""
    import json
    versao = sys.argv[3]
    d = MT._pasta_base(SLUG, versao)
    z, info = np.load(d / "pontos.npz"), json.loads((d / "info.json").read_text(encoding="utf-8"))
    P, pe = z["P"].astype(float) / 1000, z["peca"]
    r = {}
    for nm, f in _campos(c).items():
        k = pe == info["pecas"].index(nm)
        r.update({f"{nm}|{a}": np.asarray(v, np.float32) for a, v in f(P[k]).items()})
        MT.diz("campos", nm, int(k.sum()))
    np.savez(d / "campos.npz", **r, nos=np.array([*c.fx.nos, c.fx.no, c.fx.L]) * 1000)
    if versao == "cheia":
        np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, g in PZ.POSES.items() for o, b in g(c)[0].basis.items()})
    return []


def _dentro(f):
    """O que a tinta provisória do modelador tem guardado (malha, rugas, medidas), para o desenho cair no relevo da malha."""
    return {a: b.cell_contents for a, b in zip(f.__code__.co_freevars, f.__closure__)}


def _campos(c):
    """{peça: função(P em metros) -> campos}."""
    import pecas as PE
    p = c.pecas
    fa, co, sa, to = (_dentro(p[k].tinta) for k in ("faixa", "vestido_corpo", "vestido_saia", "touca"))
    fx = fa["fx"]

    def faixa(P):
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        m = fa["m"]
        T_ = m.tris()[0]
        b = BVHTree.FromPolygons([tuple(v) for v in m.V], [tuple(int(x) for x in t) for t in T_])
        t = T_[[b.find_nearest(Vector(q))[2] for q in P]]
        A, B, C = (m.V[t[:, k]] for k in range(3))
        n = np.cross(B - A, C - A)
        nn = np.maximum((n * n).sum(1), 1e-18)
        w1, w2 = (np.cross(P - A, C - A) * n).sum(1) / nn, (np.cross(B - A, P - A) * n).sum(1) / nn
        w = np.clip(np.c_[1 - w1 - w2, w1, w2], 0, 1)
        w /= w.sum(1, keepdims=True)
        u, S = (fa["U_"][t] * w).sum(1), fa["S_"]
        s0 = S[t[:, 0]]
        s = (s0 + (((S[t] - s0[:, None] + fx.L / 2) % fx.L - fx.L / 2) * w).sum(1)) % fx.L
        return dict(u=u, s=s * 1000, g=fx.altura(u, s) / .0080, w=fx.largura(s) * 500)

    def corpo(P):
        x, y, z = P.T
        a = np.arctan2(x, -(y - PE.CY))
        fase, _ = co["sa"]._fase(a, 0 * a)
        from comum import roupa as R
        go = co["gola"]
        return dict(ruga=co["rugas"](P), prega=(R.onda(fase) - .62) * liso(PE.Z_EM + .055, PE.Z_EM, z), dg=np.where(np.hypot(x, y - go.cy) < .140, go.decote(P, -.001) * 1000, 99.))

    def saia(P):
        x, y, z = P.T
        a = np.arctan2(x, -(y - PE.CY))
        ha = sa["ha"]
        v = lambda q: (q + np.pi) % (2 * np.pi) - np.pi      # noqa: E731
        return dict(h=ha(a, z), luz=(ha(v(a - .05), z) - ha(v(a + .05), z)) / .1, d=(z - sa["zb"](a)) * 1000)

    def touca(P):
        return dict(ruga=to["rugas"](P), d=(P[:, 2] - PE.borda_touca(P)) * 1000)

    def cabelo(P):
        return dict(d=(P[:, 2] - PE.linha_cabelo(P, False)) * 1000, b=(P[:, 2] - PE.borda_touca(P)) * 1000)
    return {"faixa": faixa, "vestido_corpo": corpo, "vestido_cintura": corpo, "vestido_saia": saia, "touca": touca, "touca_barra": touca, "cabelo": cabelo, "cabeca": cabelo}


# ==========================================================================
# Ajudas
# ==========================================================================
def _pal(k, *n):
    return [lin(k[x]) for x in n]


def _medidas(F):
    """Os campos do modelo (`campos.npz`) nos pontos que se estão a pintar."""
    from types import SimpleNamespace

    from scipy.spatial import cKDTree
    k = I["peca"] == I["pecas"].index(F.peca)
    i = cKDTree(I["P"][k]).query(F.P, workers=2)[1]
    return SimpleNamespace(**{a.split("|")[1]: v[i] for a, v in I["campos"].items() if a.split("|")[0] == F.peca})


def _linha(F, d, w, leve=3.):
    return np.exp(-(d / (w if not F.leve else max(w, leve))) ** 2)


def _beira(F):
    """Distância (mm) à beira aberta mais próxima da peça."""
    from scipy.spatial import cKDTree
    S = F.borda.get(F.peca)
    if S is None or not len(S):
        return np.full(len(F), 99., np.float32)
    S = np.asarray(S, float) * 1000
    n = np.maximum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1).astype(int), 1) + 1
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, k)[:, None] for (a, b), k in zip(S, n)])
    return cKDTree(Q).query(F.P, workers=2)[0].astype(np.float32)


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha, 0 a `larg` mm: ali o fio, que segue a UV, não casa com o do outro lado."""
    return liso(larg if not F.leve else 2.2 * larg, .5, _beira(F)).astype(np.float32)


def _com_uv(F, u, v):
    """Os mesmos pontos com o fio a correr por outras coordenadas (mm)."""
    G = F.so(np.ones(len(F), bool))
    G.u, G.v = np.asarray(u, np.float32), np.asarray(v, np.float32)
    return G


def _sem_fio(q, liso_, w):
    for a in ("cor", "rug", "h"):
        t = w[:, None] if a == "cor" else w
        q[a] = q[a] * (1 - t) + liso_[a] * t
    return q


def _molha(q, k):
    q["cor"] = q["cor"] * (1 - np.asarray(k))[:, None]


def _r(F, cel, seme, oit=3, estica=None):
    return PT.ruido(F.P.astype(np.float32) @ BURACO, cel, seme, oit, estica, F.passo)


def _sombra(F, chave):
    a = I["p"][chave]
    return PT.dobra(F, lin(a["base"]), lin(a["vale"]), lin(a["crista"]))


# ==========================================================================
# Lã do vestido
# ==========================================================================
def la(F, f, uso=0., avesso=False, corte=None, cores=LA):
    """Lã grossa em sarja, tingida em casa com casca de castanha: fio irregular, meadas que pegaram mais ou menos tinta, borboto onde roça. f = dobra
    (-1 fundo, +1 crista); uso = onde perdeu a tinta."""
    b, v, c = _pal(cores, "base", "vale", "crista")
    if avesso:
        b = lin(cores["avesso"])
        v, c = b * .5, b * 1.2
    le = F.leve
    corte = _corte(F) if corte is None else corte
    q = PT.pano(F, b, v, c, 2.7, "sarja", .94, .125, .46, .045, "caban", 240, f, dob=.90, k_foto=1.35)
    q = _sem_fio(q, PT.pano(F, b, v, c, 2.7, "sarja", .94, 0., 0., .045, None, 240, f, dob=.90, k_foto=0.), corte)
    n1, n2, n3 = _r(F, 150, 6001, 2), _r(F, 46, 6002), _r(F, 12, 6003)
    t = np.clip(.6 * n1 + .55 * n2, -1, 1)[:, None]
    q["cor"] = q["cor"] * (1 + t * np.float32([.075, .035, -.020]))      # banho desigual: ora ruivo gasto, ora casca escura
    fio = 0.
    if not le:
        fio = (1 - corte) * (.6 * PT.ruido(np.c_[F.u, F.v], 3.2, 6004, 1, (1, 5)) + .6 * PT.ruido(np.c_[F.u, F.v], 3.2, 6008, 1, (5, 1)))
        q["cor"], q["h"] = q["cor"] * (1 + .085 * fio)[:, None], q["h"] + .20 * fio
        q["cor"] = PT.mix(q["cor"], lin("#A27F66"), .26 * liso(.95, 1.35, (1 - corte) * PT.ruido(np.c_[F.u, F.v], 2.6, 6007, 1, (1, 5))))      # pelo cru que a tinta não pegou
        q = PT.encarocada(F, q, c * 1.10, np.clip(.10 + .8 * np.asarray(uso), 0, 1), 7.5, 6005)
    else:
        q["cor"] = q["cor"] * (1 + .10 * _r(F, 13, 6006, 1))[:, None]
    uso = np.clip(uso * (1 + .35 * n3), 0, 1)
    q["cor"] = PT.mix(q["cor"], lin(cores["gasto"]), np.clip(.60 * uso * (1. if le else np.clip(.72 + .55 * fio, 0, 1.3)), 0, .8))
    q["rug"] = np.clip(q["rug"] - .05 * uso, .84, .98)
    return q


def _queda(F, s, z, seme=6101):
    """Pano pesado que cai: dobras compridas e tortas, cada uma nasce e morre à sua altura. Devolve altura de -1 a 1 (s = mm em volta)."""
    def onda(s):
        w = 24 * PT.ruido(np.c_[s, z], 190, seme, 1) + 6 * PT.ruido(np.c_[s, z], 90, seme + 1, 1)
        return (PT.ruido(np.c_[s + w, z], 66, seme + 2, 1, (1, 8.), F.passo),
                PT.ruido(np.c_[s + .20 * z + w, z], 92, seme + 3, 1, (1, 5.5), F.passo),      # estas atravessam as pregas
                PT.ruido(np.c_[s - .26 * z - w, z], 80, seme + 4, 1, (1, 5.), F.passo))

    def altura(s):
        A, M, m = onda(s), onda(s + 3), onda(s - 3)
        r = np.zeros(len(s), np.float32)
        for j, (k, cel, larg) in enumerate(((1., 66, 8.5), (.85, 92, 10.), (.7, 80, 9.))):
            # sulco com largura em mm (o valor do ruído a dividir pelo declive): só pelo valor, onde o ruído ia manso o sulco abria em nódoa
            gr = np.abs(M[j] - m[j]) / 6
            d = A[j] / np.maximum(gr, .25 / cel)
            vivo = k * liso(-.35, .35, PT.ruido(np.c_[s, z], 150, seme + 5 + j, 2)) * liso(.45, 1.1, gr * cel)
            w = larg if not F.leve else 1.7 * larg
            r += vivo * (.42 * np.exp(-((d - 2.1 * w) / (1.3 * w)) ** 2) - .95 * np.exp(-(d / w) ** 2))
        return .22 * A[0] + .18 * A[1] + r
    v = 2 * np.pi * 235                                       # a volta fecha atrás: ali misturam-se as duas pontas
    t = .5 * liso(.72, 1., np.abs(s) / (v / 2))
    return np.clip(altura(s) * (1 - t) + altura(s - np.sign(s) * v) * t, -1.15, 1.1).astype(np.float32)


def saia(F, nm):
    m = _medidas(F)
    x, y, z = F.P.T
    le = F.leve
    a = np.arctan2(x, -(y - CY))
    s = a * 235
    r1, r2, r3 = _r(F, 130, 6111, 2), _r(F, 44, 6112), _r(F, 13, 6113)
    # as oito pregas já estão na malha: na cor só fica um resto, que some e volta ao longo da queda; por cima, dobras que não seguem as pregas
    vive = np.clip(.50 + .75 * PT.ruido(np.c_[s, z], 210, 6114, 2, (.8, 1)) + .30 * r2, 0, 1)
    h = np.clip(m.h * 1.2, -1.1, 1.1)
    luz = np.clip(m.luz / max(float(np.percentile(np.abs(m.luz), 92)), 1e-3), -1.2, 1.2)
    qd = _queda(F, s, z)
    f = (np.where(h < 0, .46 * h * vive, .30 * h) + .14 * luz * vive + .62 * qd + .10 * r2).astype(np.float32)
    # quem se ajoelha deforma o pano: duas bolsas no joelho e vincos em arco por cima e por baixo delas
    fr = liso(CY - 20, CY - 70, y)
    dx, dz = np.abs(x) - 104 - 5 * np.sign(x), z - 440 - 9 * np.sign(x)
    ra = np.sqrt((dx / 62) ** 2 + (dz / 72) ** 2) + .22 * r2 + .10 * r3
    jo = np.clip(liso(1.10, .55, ra) * (.80 + .35 * r3 + .20 * r2), 0, 1) * fr
    ar = np.zeros(len(F), np.float32)
    for z0, cv, w, k in ((92, -.0055, 7., 1.), (128, -.0040, 9., .7), (-88, .0050, 7., .9), (-122, .0042, 9., .6)):
        ar += k * _linha(F, dz - z0 - cv * dx * dx + 6 * r2, .62 * w, 7.) * liso(78, 30, np.abs(dx)) * liso(-.6, .3, r1 + r2)
    ar *= fr
    f = np.clip(f - .42 * ar + .12 * jo, -1.1 if not le else -.72, 1.)
    tras = liso(CY - 10, CY + 60, y)
    zona = .34 + .50 * tras * np.exp(-((z - 800) / 95) ** 2) + .40 * liso(330, 170, z)      # onde se senta, e em baixo, onde as pregas batem
    uso = liso(.10, .75, f + .32 * r3) * liso(-.75, .55, r1 + .7 * r2) * zona
    an = np.exp(-(((np.abs(x) - 160) / 45) ** 2 + ((z - 850) / 60) ** 2)) * liso(CY + 40, CY - 20, y)      # onde ela limpa as mãos
    uso = np.maximum(uso, .45 * an * liso(-.4, .6, r3 + r2))
    q = la(F, f, uso)
    q["h"] = q["h"] + (3.0 if not le else 3.6) * qd * liso(975, 880, z) - 1.9 * ar + 1.2 * jo
    q["cor"] = PT.mix(q["cor"], lin(LA["puido"]), .62 * jo)
    q["rug"] = q["rug"] + (.86 - q["rug"]) * jo * .8
    if not le:                                                # no gasto o pelo caiu e vê-se a trama nua
        tr = np.sin(2 * np.pi * F.u / 3.4) * np.sin(2 * np.pi * F.v / 3.4)
        q["cor"], q["h"] = q["cor"] * (1 + .16 * jo * tr)[:, None], q["h"] + .30 * jo * tr
    ct = _linha(F, (np.remainder(a + .35, np.pi) - np.pi / 2) * 250, 1.6) * (np.abs(a) > .9)      # panos cosidos a prumo
    _molha(q, .30 * ct)
    q["h"] = q["h"] - .9 * ct
    fz = np.sin(a * 32 + 2.0 * np.sin(5 * a) + .8 * r2) * liso(905, 955, z) * (.6 + .4 * np.sin(7 * a + 1))      # franzido preso no cinto
    q["cor"], q["h"] = q["cor"] * (1 + .13 * fz - .46 * liso(952, 976, z))[:, None], q["h"] + 1.5 * fz
    # barra: bainha virada, ponto, pó claro em línguas e terra húmida na aresta
    d = m.d
    su = _linha(F, d - 15, 1.7)
    _molha(q, .34 * su)
    q["h"] = q["h"] + 1.0 * liso(17, 13, d) - .9 * su
    if not le:
        pt, _ = PT.pontos_de_linha(d, s, 12.5, 10., 5.5, .95)
        PT.pinta(q, "#A98B6E", .55 * pt)
    on = PT.ruido(np.c_[s, 0 * s], 95, 6121, 3)
    al = 66 + 30 * on + 12 * r2 + 7 * r3 + 10 * np.clip(h, -1, 1)
    po = liso(al + 18, al - 46, d) * np.clip(.64 + .32 * r2 + .26 * r3, 0, 1)
    PT.pinta(q, LA["po"], .58 * po)
    te = liso(24 + 14 * on + 7 * r3, 3, d) * np.clip(.72 + .4 * r3, 0, 1)
    PT.pinta(q, LA["lama"], .74 * te)
    pjo = jo * liso(-.2, .7, r2 - .6 * r3) * .08              # terra seca que não sai do joelho
    PT.pinta(q, LA["po"], pjo)
    if not le:
        d1, _, v2 = T.voronoi3(F.P.astype(np.float64), 22., 6122)
        sp = liso(.16, .08, d1 / (.35 + v2)) * (v2 > .58) * liso(210, 60, d)
        PT.pinta(q, LA["po"], .45 * sp)
    q["rug"] = q["rug"] + (.98 - q["rug"]) * np.clip(po + te, 0, 1)
    return q


def corpo(F, nm):
    """Corpo do vestido e franzido da cintura: o mesmo desenho nas duas malhas, lido só da posição."""
    m = _medidas(F)
    x, y, z = F.P.T
    le = F.leve
    r1, r2, r3 = _r(F, 120, 6201, 2), _r(F, 40, 6202), _r(F, 12, 6203)
    a = np.arctan2(x, -(y - CY))
    am = PT.ruido(np.c_[a * 150, z], 58, 6204, 2, (1.6, 1), F.passo)      # amassado do tronco: ondas mansas, quase deitadas
    pr = m.prega * np.clip(.75 + .5 * r2, .2, 1.2)
    f = np.clip(np.where(m.ruga < 0, .95 * m.ruga, .55 * m.ruga) + 1.1 * pr + .26 * am + .16 * r2, -1.1, 1.)
    ombro = liso(1262, 1335, z + 10 * r2) * liso(.05, .65, F.N[:, 2] + .25 * liso(1300, 1345, z))
    uso = .72 * ombro * np.clip(.80 + .45 * r2 + .30 * r3, 0, 1) + .34 * liso(.10, .8, f + .4 * r3) * liso(-.6, .6, r2)
    corte = np.ones(len(F), np.float32) if nm == "vestido_cintura" else _corte(F, 4.)
    q = la(F, f.astype(np.float32), uso, corte=corte)
    q["cor"] = PT.mix(q["cor"], lin(LA["gasto"]), .20 * ombro)
    q["h"] = q["h"] + (1.6 if not le else 2.4) * am + 1.6 * np.clip(m.ruga, -1, 1) * (not le)
    fecho = _linha(F, x, 1.5) * (((y < CY) & (z > 1235)) | (y > CY))      # abertura curta do peito; costura ao meio das costas
    cava = _linha(F, np.abs(x) - X_OM + 6, 1.5)
    gola = _linha(F, m.dg - 9, 1.6)
    _molha(q, np.clip(.46 * fecho + .32 * cava + .30 * gola, 0, .6))
    q["h"] = q["h"] - 1.1 * fecho - .9 * cava - .9 * gola
    if not le:
        p1, _ = PT.pontos_de_linha(np.abs(x), z, 4.6, 9., 5., .9)
        p2, _ = PT.pontos_de_linha(m.dg, a * 90, 6., 8., 4.6, .85)
        PT.pinta(q, "#A3866A", .50 * np.maximum(p1 * (((y < CY) & (z > 1235)) | (y > CY)), p2 * (m.dg < 30)))
    su = .30 * liso(1262, 1225, z) * liso(1160, 1200, z) * liso(120, 170, np.abs(x)) * liso(-.6, .5, r2 + .3)      # suor antigo na axila: escurece
    _molha(q, su + .50 * liso(ZC + 34, ZC + 12, z))
    return q


def manga(F, nm):
    x, y, z = F.P.T
    ax, le = np.abs(x), F.leve
    J = I["junta"]["LeftForeArm"]
    r2, r3 = _r(F, 36, 6301), _r(F, 11, 6302)
    fi = np.arctan2(y - J[1], z - J[2])
    f = np.clip(1.0 * _sombra(F, "castanha") + .22 * r2, -1.1, 1.)
    if nm[:4] == "rolo":
        u = (ax - (X_ROLO - ALT_ROLO)) / ALT_ROLO + .05 * np.sin(fi + .7) + .03 * r2
        v = np.exp(-((u - .335) / .055) ** 2) + np.exp(-((u - .685) / .055) ** 2)
        cr = np.maximum.reduce([np.exp(-((u - c) / .10) ** 2) for c in (.14, .51, .86)])
        f = np.clip(.35 * f + .55 * cr - 1.05 * v + .15 * r3, -1.1, 1.)
        q = la(F, f.astype(np.float32), .60 * cr * liso(-.4, .6, r2 + .4 * r3), corte=np.ones(len(F), np.float32) if le else None)
        q["h"] = q["h"] - 1.6 * v + .8 * cr
        q["cor"] = q["cor"] * (1 - .25 * liso(.10, -.02, u))[:, None]
        return q
    ombro = liso(.25, .80, F.N[:, 2] + .2 * r2) * liso(300, 215, ax)
    q = la(F, f.astype(np.float32), .70 * ombro * np.clip(.8 + .45 * r2 + .3 * r3, 0, 1) + .25 * liso(.1, .8, f))
    q["cor"] = PT.mix(q["cor"], lin(LA["gasto"]), .20 * ombro)
    _molha(q, .30 * liso(X_OM + 9, X_OM, ax) + .42 * liso(X_ROLO - ALT_ROLO - 12, X_ROLO - ALT_ROLO + 6, ax))
    fz = np.sin(fi * 22 + 1.5 * np.sin(3 * fi)) * liso(X_OM + 26, X_OM + 4, ax)      # franzido na cava
    q["cor"], q["h"] = q["cor"] * (1 + .10 * fz)[:, None], q["h"] + 1.1 * fz
    return q


# ==========================================================================
# Linho: faixa, touca, gola
# ==========================================================================
def linho(F, f, cores=LINHO, fio=1.9, rug=.89, corte=None):
    """Linho cru lavado cem vezes: fio com nós, que apanha a luz no alto; amassado miúdo de vinco vivo."""
    b, v, c = _pal(cores, "base", "vale", "crista")
    le = F.leve
    q = PT.linho(F, b, v * .92, c, np.clip(f, -1.1, 1).astype(np.float32), rug, fio, 1.55)
    q["h"] = .55 * q["h"]                                     # o fio lê-se no tom: com relevo inteiro, a luz rasante fazia dele reboco
    if corte is not None:
        q = _sem_fio(q, PT.pano(F, b, v * .92, c, fio, "tafeta", rug, 0., 0., .04, None, f=np.clip(f, -1.1, 1).astype(np.float32), k_foto=0.), corte)
    am, a2 = _r(F, 30, 6401, 2), _r(F, 46, 6402, 2)
    vi = np.exp(-(am / .10) ** 2) * liso(-.1, .5, a2)         # vinco de amarrotado: linha fina, não mancha
    q["cor"] = q["cor"] * (1 + .045 * a2 - .05 * vi)[:, None]
    q["h"] = q["h"] + .7 * a2 - .28 * vi
    if not le:
        g = PT.ruido(np.c_[F.u, F.v], 2.4, 6403, 1, (1, 14)) + PT.ruido(np.c_[F.u, F.v], 2.4, 6404, 1, (14, 1))
        g = g * (1 - (0 if corte is None else corte))
        q["cor"] = PT.mix(q["cor"], c * 1.08, .30 * liso(.6, 1.5, g))      # o fio grosso, mais claro e mais liso
        q["cor"] = q["cor"] * (1 - .10 * liso(-.5, -1.3, g))[:, None]
        q["rug"] = q["rug"] - .06 * liso(.5, 1.4, g)
    return q


def faixa(F, nm):
    """A peça que se lê de longe. O fio segue o pano (u ao través, s ao comprido); rugas da malha, vinco ao meio, e a erva que manchou."""
    m = _medidas(F)
    le = F.leve
    nos, L = I["campos"]["nos"][:5], I["campos"]["nos"][5]
    t = m.u * m.w                                             # mm ao través
    G = _com_uv(F, t, m.s)
    r2, r3 = _r(F, 34, 6411), _r(F, 10, 6412)
    dist = lambda s0: np.remainder(m.s - s0 + L / 2, L) - L / 2      # noqa: E731
    g = np.clip(m.g * 1.7, -1.2, 1.2)
    f = np.where(g < 0, .95 * g, .75 * g) + .12 * r2
    q = linho(G, f, corte=liso(6 if not le else 12, .5, np.minimum(m.s, L - m.s)).astype(np.float32))
    q["h"] = q["h"] + (1.1 if not le else 2.2) * np.clip(m.g, -1, 1)
    bd = (1 - np.abs(m.u)) * m.w                              # mm à beira
    su = _linha(F, bd - 8, 1.3, 2.4)
    me = _linha(F, t + 1.5 * r2, 1.2, 2.2) * liso(-.9, .1, r2 + .4)
    _molha(q, np.clip((.26 if not le else .14) * su + (.24 if not le else .15) * me, 0, .5))
    q["h"] = q["h"] + .7 * liso(9, 6, bd) - .8 * su - .6 * me
    if not le:
        pt, _ = PT.pontos_de_linha(bd, m.s + 300 * (m.u > 0), 6.2, 9., 5., .85)
        PT.pinta(q, LINHO["vale"], .55 * pt)
    # onde roça: ombro encardido por cima, beira escura do pescoço
    om = np.exp(-(dist(0.) / 70) ** 2)
    PT.pinta(q, LINHO["sujo"], np.clip(.26 * om * (.6 + .6 * r2) + .20 * liso(12, 0, bd) * liso(-.4, .6, r2 + r3), 0, .5))
    no = I["p"]["linho"]["nodoa"]
    d0 = dist((nos[0] + nos[1]) / 2 + 8)
    nd = liso(1.05, .72, np.hypot(d0 / 40, (m.u - .30) / .62) + .22 * r2)
    PT.pinta(q, no, .34 * nd)
    _molha(q, .10 * np.exp(-((np.hypot(d0 / 40, (m.u - .30) / .62) + .22 * r2 - .93) / .10) ** 2))      # a orla da nódoa
    for i, s0 in enumerate(nos[:4]):                          # cada erva largou a sua cor no linho, mais para o lado de baixo
        d = dist(s0)
        w = np.exp(-((d - 5) / 27) ** 2)
        k = w * np.clip(.40 + .75 * r2 + .55 * r3, 0, 1)
        PT.pinta(q, MANCHA[i], .60 * k)
        if not le:                                            # migalhas de folha presas na trama
            e, _, val = T.voronoi3(F.P.astype(np.float64), 7., 6420 + i)
            PT.pinta(q, ERVA[MOLHOS[i]][0][1], .80 * liso(.20, .12, e) * (val > .66) * np.exp(-(d / 42) ** 2))
        ap = np.exp(-(np.abs(d) / 11.) ** 3)                  # debaixo do molho, sem luz: é o que o separa do pano
        q["cor"] = PT.mix(q["cor"], lin("#4A3E29"), .74 * ap)
        q["rug"] = q["rug"] + .03 * k
    q["cor"] = PT.mix(q["cor"], lin(LINHO["vale"]), .45 * np.exp(-(dist(nos[4]) / 26) ** 2))
    return q


def pano_solto(F, nm):
    """Nó e pontas da faixa: a mesma tira, com dobra de sombra viva; a beira das pontas anda puída."""
    le = F.leve
    r2, r3 = _r(F, 30, 6431), _r(F, 10, 6432)
    f = np.clip(1.25 * _sombra(F, "linho") + .16 * r2, -1.1, 1)
    if nm == "faixa_no":
        q = linho(F, f, corte=np.ones(len(F), np.float32) * .6)
        _molha(q, .30 * np.clip(-F.curva * 3, 0, 1))
        return q
    q = linho(F, f, corte=_corte(F, 3.))
    z = F.z
    baixo = liso(760, 660, z + 14 * r2)
    PT.pinta(q, LINHO["sujo"], .34 * baixo * np.clip(.6 + .6 * r3, 0, 1))
    for z0 in (905, 800):                                     # vinco de dobrado na arca
        vi = _linha(F, z - z0 - 5 * r2, 1.4, 2.4) * liso(-.5, .5, r2 + .3)
        _molha(q, .16 * vi)
        q["h"] = q["h"] - .5 * vi
    return q


def touca(F, nm):
    x, y, z = F.P.T
    le = F.leve
    r2, r3 = _r(F, 32, 6441), _r(F, 10, 6442)
    if nm == "touca_atilho":
        q = linho(F, np.clip(_sombra(F, "linho") + .1 * r2, -1, 1), TOUCA, 1.6, .89, np.ones(len(F), np.float32))
        return q
    m = _medidas(F)
    f = np.clip(np.where(m.ruga < 0, 1.0 * m.ruga, .7 * m.ruga) + .14 * r2, -1.1, 1)
    q = linho(F, f, TOUCA, 1.6, .88, _corte(F, 4.))
    q["h"] = q["h"] + 1.6 * np.clip(m.ruga, -1, 1)
    cs = _linha(F, x, 1.3, 2.2) * liso(1540, 1560, z)
    ps = _linha(F, m.d - 13, 1.3, 2.2)
    _molha(q, np.clip(.30 * cs + .22 * ps, 0, .5) + .22 * liso(1522, 1488, z))
    q["h"] = q["h"] - .9 * cs - .7 * ps
    if not le:
        p, _ = PT.pontos_de_linha(np.abs(x), y + z, 3.6, 8., 4.6, .8)
        PT.pinta(q, TOUCA["vale"], .45 * p * liso(1540, 1560, z))
    PT.pinta(q, TOUCA["sujo"], .46 * liso(16, 2, m.d + 5 * r2) * liso(-60, -110, y) * np.clip(.7 + .5 * r3, 0, 1))      # suor na testa
    return q


def gola(F, nm):
    r2 = _r(F, 24, 6451)
    q = linho(F, np.clip(_sombra(F, "linho") + .15 * r2, -1.1, 1), LINHO, 1.6, .90, np.ones(len(F), np.float32) * .5)
    PT.pinta(q, LINHO["sujo"], np.clip(.42 + .30 * r2, 0, .7))
    if nm[:4] == "meia":
        q["cor"] = q["cor"] * .42
    return q


# ==========================================================================
# Pele, olhos, cabelo
# ==========================================================================
ROSTO = dict(sobr=1549.5, boca=(22.5, Z_BOCA), frente=-120., x_orelha=76., labio=(4.2, 6.2), palpebra=6.6, cilio=4.0, cilio_b=4.8, fecha=.50, cor_labio=LABIO, corado=CORADO, testa="#CFA68E", frio="#A47C6C", sol=.10, sulco=.45)


def _psi(P, nuca=False):
    """(através do fio, ao comprido dele). O cabelo sai da risca, corre para o lado e para trás por cima da orelha; atrás dela sobe para o carrapicho."""
    x, y, z = P.T
    ax = np.abs(x)
    if nuca:
        return .85 * (y - ax) - .45 * z, z + .5 * y
    return z + .30 * ax + .16 * (y + 140), y + ax


def _pelo(F, k=1., seme=6501):
    """Grisalho: fio escuro, fio de cinza quente e um em três quase branco. Devolve (cor, relevo)."""
    b, cl, rz = _pal(CABELO, "base", "claro", "raiz")
    n = PT.ruido(F.P, 26, seme, 2)
    r = []
    for nuca in (False, True):
        c, l_ = _psi(F.P, nuca)
        X = np.c_[c + 1.0 * n, l_]
        f1, f2 = PT.ruido(X, 1.7 * k, seme + 1, 1, (1, 26)), PT.ruido(X, 5.0 * k, seme + 2, 1, (1, 14))
        f = (.55 * f1 + .60 * f2) * (1. if not F.leve else 1.5)
        cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.95, .0, f))
        r.append((PT.mix(cor, cl, .85 * liso(.05, .85, f)), .40 * f1 + .75 * f2))
    t = liso(-32, -22, F.y + 4 * n)                           # atrás da orelha uma madeixa cobre a outra
    return PT.mix(r[0][0], r[1][0], t) * (1 - .35 * np.exp(-((t - .5) / .3) ** 2))[:, None], r[0][1] * (1 - t) + r[1][1] * t


def _arco(ax):
    """Altura (z) do meio da sobrancelha da malha, medida nela."""
    return np.interp(ax, [12, 20, 30, 38, 43, 50], [1551., 1551.2, 1551., 1550.3, 1549.4, 1548.])


def cabelo(F, nm):
    x, y, z = F.P.T
    le = F.leve
    pele = lin(PELE) * [.86, .84, .84]
    if nm == "sobrancelha":                                   # a fita da malha tem 5 de largo: só o miolo leva pelo, o resto é testa
        ax = np.abs(x)
        zc = _arco(ax)
        fio = PT.ruido(np.c_[ax - 1.1 * (z - zc), z + .4 * ax], 1.4 if not le else 4, 6511, 1, (1, 4))
        k = np.exp(-((z - zc) / 2.1) ** 2) * liso(10, 17, ax) * liso(51, 38, ax) * np.clip(.80 + .40 * fio, 0, 1)
        q = PT.saida(np.broadcast_to(lin(PELE) * [.84, .79, .77], (len(F), 3)), .62, .15 * fio * k)
        PT.pinta(q, "#54412F" if not le else "#58432F", (.88 if not le else .95) * np.clip(k * (1 if not le else 2.2), 0, 1))
        return q
    m = _medidas(F)
    cor, h = _pelo(F, 1. if not le else 3.)
    fr = liso(-100, -125, y)
    # a risca: pele clara de um e outro lado de um fio de sombra
    ri = np.exp(-(x / (1.5 if not le else 2.6)) ** 2) * fr
    so = np.exp(-(((np.abs(x) - 3.4) / 2.4)) ** 2) * fr
    cor = cor * (1 - .40 * so)[:, None]
    cor = PT.mix(cor, pele, .80 * ri)
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, lin(CABELO["raiz"]) * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .5)
    # à beira da testa o cabelo rareia: vê-se pele entre os fios, e o recorte da malha some
    fi = PT.ruido(np.c_[_psi(F.P)[0], y + np.abs(x)], 2.2 if not le else 6, 6512, 1, (1, 10))
    ra = liso(4., -1., m.d + 2.4 * fi) * liso(-20, -45, y) * (not le)
    cor = PT.mix(cor, pele, .30 * ra)
    pa = liso(1540, 1524, z + 3 * fi) * liso(-60, -72, y)     # diante da orelha acaba em penugem: patilha cheia lia-se homem
    cor = PT.mix(cor, pele * [1.04, 1.02, 1.], .90 * pa)
    _s = liso(-9, 2, m.b)                                     # some na sombra da touca
    cor = cor * (1 - .42 * _s)[:, None]
    return PT.saida(cor, np.clip(.68 - .08 * h, .55, .80), h * (1 - .8 * ra) * (1 - .9 * pa))


def cabeca(F):
    m = _medidas(F)
    x, y, z = F.P.T
    ax, g, le = np.abs(x), PT.g_, F.leve
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 6) & (z > Z_BOCA + 14) & (z < c[2] - 7))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .3, c[2] + .2), base=lin(PELE), queimado=lin(SOL), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe, F.perto = .55 + .45 * F.longe, .35 + .65 * F.perto      # menos sombra assada no queixo e na cova da cara: era o que a fazia homem
    q = PT.rosto(F, M)
    n = _r(F, 22, 6601)
    fr = liso(-112, -136, y)
    xo, zo = M["olho"]
    w = 1. if not le else 2.1
    PT.pinta(q, CORADO, .20 * g(z, zo - 30, 13) * g(ax, 46, 15) * fr)      # maçã do rosto
    PT.pinta(q, "#D3A78E", .30 * (g(z, zo - 17, 5) * g(ax, 46, 12) + g(z, Z_BOCA - 27, 9) * g(x, 0, 14)) * fr)      # luz no alto da maçã e no queixo
    PT.pinta(q, "#99705F", .24 * g(z - .10 * (ax - xo), zo - 13.5, 4.5) * g(ax, xo - 1, 13) * fr)      # olheira
    L = .55 * sum(g(z - .04 * ax, zz + 1.1 * np.sin(x * .09 + zz), .85 * w) for zz in (1564., 1574.)) * liso(42, 24, ax) * fr      # duas rugas na testa
    L = L + .80 * sum(g(z, zo + dz + (ax - xo - 15) * dz * .12, .75 * w) for dz in (-5, 0, 4.5)) * liso(xo + 15, xo + 18, ax) * liso(xo + 32, xo + 23, ax)      # canto do olho
    L = L + .45 * g(ax, 5.2 + .05 * (z - 1553), .9 * w) * g(z, 1552, 7) * fr      # as duas ao alto, entre as sobrancelhas
    L = L + .30 * sum(g(ax, a0, .7 * w) for a0 in (4., 9., 14.)) * g(z, Z_BOCA + 8, 3.5) * fr * (not le)      # riscos por cima do lábio
    q["cor"], q["h"] = q["cor"] * (1 - .14 * np.clip(L, 0, 1.2))[:, None], q["h"] - .28 * L
    lb, zb = M["boca"]                                        # o lábio com cor: cheio ao meio, a morrer nos cantos
    c_, b_ = M["labio"]
    v = np.where(z > zb, (z - zb) / np.maximum(c_ * (1 - (ax / lb) ** 2) + .4, .1), (zb - z) / np.maximum(b_ * (1 - (ax / lb) ** 2.4) + .4, .1))
    lab = liso(1.25 if not le else 1.5, .55, v) * liso(lb + 1, lb - 6, ax) * fr
    PT.pinta(q, LABIO, (np.where(z > zb, .50, .16) if not le else .62) * lab)
    q["cor"] = q["cor"] * (1 + .07 * g(z, zb - .55 * b_, 1.8 * w) * g(ax, 0, 9) * fr)[:, None]
    PT.boca_entreaberta(F, q, M, "#8E4F47")
    # cílios de cima um nada mais cheios no canto de fora
    PT.pinta(q, "#3A271D", .45 * g(z - .10 * (ax - xo), zo + 5.4, 1.5 * (1 if not le else 1.6)) * liso(xo - 8, xo + 6, ax) * liso(xo + 19, xo + 14, ax) * fr)
    # sobrancelha: um resto de pelo na pele, por baixo da fita da malha
    zs = _arco(ax)
    fio = PT.ruido(np.c_[ax - 1.1 * (z - zs), z + .4 * ax], 1.5 * (2 if le else 1), 6611, 1, (1, 4))
    PT.pinta(q, "#75604F", (.42 if not le else .46) * np.exp(-((z - zs) / (2.0 if not le else 3.)) ** 2) * liso(10, 16, ax) * liso(50, 38, ax) * fr * np.clip(.62 + .55 * fio, 0, 1))
    # raiz e penugem: fios que saem da testa e da têmpora para trás, desenhados na pele
    ps, _ = _psi(F.P)
    k_ = 1. if not le else 3.
    fi = PT.ruido(np.c_[ps, y + ax], 1.8 * k_, 6612, 1, (1, 14))
    f2 = PT.ruido(np.c_[ps, y + ax], 6.0 * k_, 6613, 1, (1, 6))
    te = liso(38, 58, ax) * liso(-60, -92, y)                 # têmpora: a penugem desce mais
    lim = (-3.5 if not le else -6.) - 7.5 * te - 3.0 * f2
    ra = liso(lim - 2.5, lim + 4., m.d + 2.6 * fi) * liso(1.5, -8, m.b - 26)
    ra = np.where(m.d > 4, 1., ra) * (z > 1455) * (1 - liso(1540, 1526, z + 3 * fi) * liso(-60, -72, y))
    fora = liso(-34, -52, y) * liso(75, 78, ax)               # a orelha fica de fora
    ra = ra * (1 - np.clip(fora + liso(74, 78, ax) * (z < 1560), 0, 1))
    pc, ph = _pelo(F, k_)
    q["cor"] = PT.mix(q["cor"], pc * .92, .88 * ra)
    q["h"] = q["h"] + .5 * ph * ra
    q["rug"] = q["rug"] + (.70 - q["rug"]) * ra
    if le:
        PT.pinta(q, "#8A5D4A", .46 * np.exp(-(((ax - xo - 1) / 17) ** 2 + ((z - zo) / 8) ** 2) ** 2) * fr)      # a órbita: a pálpebra da malha abre mais do que o globo tapa; em sombra igual dos dois lados, a frincha lê-se pestana
    _molha(q, .20 * liso(1445, 1418, z) * liso(-20, -60, y))  # a cara faz sombra no pescoço, pouca
    q["cor"] = q["cor"] * (1 + .03 * n)[:, None]
    q["rug"] = np.clip(q["rug"] + .02, .48, .75)
    return q


def olho(F, nm):
    c, r = I["olho"][nm]
    le = F.leve
    q = PT.olho(F, np.array(c) - [0, 0, .5], r, "#5C4C39" if not le else "#4A3A2A", (-.27, .20) if not le else (-.20, .30))
    q["cor"] = q["cor"] * .92
    if le:                                                    # o buraco da malha tem bicos: fica o olho, uma amêndoa igual dos dois lados, e o resto é pele
        dx, dz = F.x - c[0] - .6 * np.sign(c[0]), F.z - c[2]
        q["cor"] = np.broadcast_to(lin("#94816F"), (len(F), 3)) * (1 - .45 * liso(1., 4.5, dz) - .35 * liso(6, 11, dx * np.sign(c[0])))[:, None]
        PT.pinta(q, "#3A2A1C", liso(5.8, 4.2, np.hypot(F.x - c[0], dz - .4)))
        PT.pinta(q, "#C8BBA8", .55 * liso(1.7, .8, np.hypot(F.x - c[0] + 1.6, dz - 2.)))
        k = liso(.80, 1.20, (dx / 10.4) ** 2 + ((dz - .2) / 5.0) ** 2)
        pe = np.exp(-((dz - 4.9 + .028 * dx * dx) / 1.5) ** 2)
        PT.pinta(q, "#4A3428", .70 * pe * (np.abs(dx) < 11))
        PT.pinta(q, lin(PELE) * [.94, .90, .88], k * (1 - .4 * pe))
        q["rug"] = q["rug"] + (.60 - q["rug"]) * k
    return q


def mao(F, nm):
    """Mãos de quem trabalha com água, erva e corpo alheio: nó vermelho, unha curta, polegar e indicador amarelados, cotovelo seco."""
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .10, homem=False, unha="#D6AE9A", sujo="#6A4636")
    P = F.P * np.where(F.x[:, None] < 0, [-1, 1, 1], [1, 1, 1])
    J, Q = I["junta"], I["ponta"]
    n, n2 = _r(F, 16, 6701), _r(F, 30, 6702)
    c = np.array(J["LeftHandMiddle1"])                        # as linhas da palma saíam a tinta: ficam só no relevo e num tom
    li = sum(np.exp(-((P[:, 0] - c[0] - s_ + cv * (P[:, 1] - c[1]) ** 2 * .4) / (1.6 if not F.leve else 2.6)) ** 2) for s_, cv in ((-14, .010), (-34, .014)))
    PT.pinta(q, lin("#C49780"), .60 * np.clip(li, 0, 1) * liso(.25, -.10, F.N[:, 2]))
    ag = liso(J["LeftHand"][0] - 60, J["LeftHand"][0] + 20, P[:, 0])
    PT.pinta(q, "#A9604C", np.clip(.16 + .16 * n, 0, .4) * ag * (.40 + .60 * liso(-.3, .4, F.N[:, 2])))
    for d in ("Index", "Middle", "Ring", "Pinky"):            # os nós, à vista: vermelho por cima e a pele repuxada, mais clara, no alto
        for i, r, k in ((1, 11., .34), (2, 8., .30)):
            e = np.linalg.norm(P - np.array(J[f"LeftHand{d}{i}"]) - [0, 0, 8], axis=1)
            PT.pinta(q, "#9E5542", k * np.exp(-(e / r) ** 2))
            q["cor"] = q["cor"] * (1 + .10 * np.exp(-(e / (.42 * r)) ** 2))[:, None]
    J2 = J["LeftForeArm"]
    vei = 0.
    for y0, a_ in ((-13., .05), (6., -.03)):                  # veias do antebraço
        v = P[:, 1] - J2[1] - y0 - a_ * (P[:, 0] - J2[0]) - 4 * np.sin(P[:, 0] / 26 + y0)
        vei = vei + np.exp(-(v / (2.6 if not F.leve else 4)) ** 2) * liso(J2[0] + 60, J2[0] + 110, P[:, 0]) * liso(J["LeftHand"][0] + 55, J["LeftHand"][0] + 15, P[:, 0]) * liso(.1, .5, F.N[:, 2])
    q["cor"] = q["cor"] * (1 - np.clip(vei, 0, 1)[:, None] * np.float32([.10, .05, .02]))
    q["h"] = q["h"] + .55 * vei
    co = np.exp(-(np.linalg.norm((P - [J2[0], J2[1] + 34, J2[2]]) * [.75, 1, 1], axis=1) / 24) ** 2)      # cotovelo
    PT.pinta(q, "#94604C", .50 * co * np.clip(.8 + .4 * n, 0, 1))
    vi = np.exp(-(PT.ruido(np.c_[P[:, 0] + 2 * n2, P[:, 2]], 6, 6703, 1, (1, 5)) / .16) ** 2) * co
    _molha(q, (.16 if not F.leve else 0) * vi)
    q["h"] = q["h"] - .35 * vi
    q["rug"] = q["rug"] + .06 * co
    for d in ("Index", "Thumb"):
        e = np.linalg.norm(P - np.array(Q[f"LeftHand{d}3"]), axis=1)
        PT.pinta(q, I["p"]["pele"]["erva_nos_dedos"], .46 * np.exp(-(e / 15) ** 4) * np.clip(.8 + .4 * n, 0, 1))
    return q


# ==========================================================================
# Couro
# ==========================================================================
def cinto(F, nm):
    x, y, z = F.P.T
    F.cv = F.cv * (lin(COURO["base"]) / lin(I["p"]["couro"]["base"])).astype(np.float32)
    q = PT.couro(F, COURO, .58, quina=.25)
    r, r3 = _r(F, 26, 6801), _r(F, 7, 6802, 2)
    e = 13.5 - np.abs(z - ZC - .8 * np.sin(np.arctan2(x, -(y - CY)) * 4))
    bd = liso(3.6, .4, e + 1.2 * r3)   # as duas beiras, raspadas e cruas
    PT.pinta(q, COURO["quina"], .62 * bd * liso(-.7, .4, r + .5 * r3))
    vi = _linha(F, e - 4.6, .8, 1.8)                          # risco da faca de marcar, ao longo das beiras
    _molha(q, .46 * vi)
    q["h"] = q["h"] - .5 * vi
    if not F.leve:                                            # gretas ao través, onde a tira dobra na cinta
        gr = PT.ruido(np.c_[np.arctan2(x, -(y - CY)) * 145, z + 60 * r], 9, 6803, 2, (1, 5), F.passo)
        gr = np.exp(-(gr / .10) ** 2) * liso(-.2, .5, r + .3)
        _molha(q, .30 * gr)
        q["h"] = q["h"] - .35 * gr
    lu = np.exp(-((x + 75) / 34) ** 2) * (y < CY)             # onde a mão procura as colheres: liso
    q["rug"] = np.clip(q["rug"] - .16 * lu + .10 * bd, .36, .8)
    q["cor"] = PT.mix(q["cor"], lin("#6B4A32"), .30 * lu)
    return q


def sapato(F, nm):
    x, y, z = F.P.T
    F.cv = F.cv * (lin(COURO["base"]) / lin(I["p"]["couro"]["base"])).astype(np.float32)
    q = PT.couro(F, COURO, .60, quina=.9)
    r, r3 = _r(F, 26, 6811), _r(F, 7, 6812, 2)
    y0 = float(y.min())
    bi = liso(y0 + 60, y0 + 6, y + 10 * r) * (z > 10) * liso(-.7, .4, r + .4 * r3)
    PT.pinta(q, COURO["quina"], .60 * bi)
    q["rug"] = q["rug"] + .12 * bi
    q = PT.terra_no_calcado(F, q, 9.)
    PT.pinta(q, LA["po"], .22 * liso(45, 10, z + 10 * r) * np.clip(.7 + .4 * r3, 0, 1))
    return q


# ==========================================================================
# Colheres e molhos: o volume e o desenho são de Props; aqui a matéria e o valor
# ==========================================================================
def _rampa(t, *cores):
    """Cor pela luz do desenho (t de 0 a 1), com paragens iguais."""
    C = np.array([lin(c) if isinstance(c, str) else c for c in cores])
    x = np.linspace(0, 1, len(C))
    return np.stack([np.interp(t, x, C[:, k]) for k in range(3)], 1).astype(np.float32)


def _luz(cor, k):
    """Claridade do desenho dos Props, de 0 a 1 dentro da zona k."""
    l_ = np.sqrt(np.clip(cor @ np.float32([.3, .6, .1]), 0, 1))
    a, b = np.percentile(l_[k], [4, 97])
    return np.clip((l_ - a) / max(b - a, 1e-3), 0, 1)


def molho(F, c, PR, nm):
    from types import SimpleNamespace
    le = F.leve
    c = {**c, "ob": SimpleNamespace(name=nm, data=SimpleNamespace(polygons=range(70 if le else 300)))}
    cor, rug, met, h = PR.pintor_molho(c)
    zona, Z = c["zona"], PR.ZONAS
    L = c["loc"].astype(np.float32)
    cd = c["mat"] == "linho__cordel"
    fl = zona == Z["flor"]
    ta = ~cd & ~fl
    fundo, base, claro, ponta = ERVA[nm][0]
    ao = .5 * F.perto + .5 * F.longe
    z = L[:, 2]
    out = cor.copy()
    if ta.any():
        t = _luz(cor, ta)
        if nm == "molho_alecrim":                             # o xadrez das agulhas cruzadas lia-se camuflado: menos contraste
            t = .18 + .54 * t
        fim = liso(40, 80, np.abs(z)) * .16                   # pontas secas
        cx = _rampa(np.clip(t * 1.02 + fim, 0, 1), fundo, base, claro, ponta)
        out = np.where(ta[:, None], cx, out)
    if fl.any():
        t = _luz(cor, fl)
        out = np.where(fl[:, None], _rampa(t, *ERVA[nm][1]), out)
    if nm == "molho_alecrim" and not le:                      # o avesso da agulha do alecrim é prateado
        out = PT.mix(out, lin("#9A9070"), .35 * ta * liso(.80, 1., _luz(cor, ta)))
    out = PT.mix(out, lin(fundo) * .7, np.clip(1 - ao, 0, 1) ** 1.1 * .75 * ~cd)
    li = lin("#B9A67E")
    out = np.where(cd[:, None], PT.mix(out, li * np.clip(cor @ np.float32([.3, .6, .1]) / .45, .25, 1.25)[:, None], .8), out)
    q = PT.saida(np.clip(out, 0, 1), np.where(fl, .92, np.where(cd, .90, .84 - .06 * (nm == "molho_carqueja"))), h * (1.25 if not le else 1.6), met)
    return q


def colheres(F, c, PR):
    """Buxo. A concha fica clara, roída de panela e lavada; o cabo escureceu de mão e de sebo: de longe são duas pintas claras."""
    le = F.leve
    cor, rug, met, h = PR.pintor_colheres(c)
    zona, Z = c["zona"], PR.ZONAS
    L = c["loc"].astype(np.float32)
    w = c["mat"] == "madeira"
    lado = np.sign(L[:, 0])
    x, z = L[:, 0] - 60 * lado, L[:, 2]
    zc = -PR.COMPRIDO + PR.CONCHA[0] / 2
    e = np.hypot(x / (PR.CONCHA[1] / 2), (z - zc) / (PR.CONCHA[0] / 2))
    ce = np.isin(zona, [Z["concha_fora"], Z["concha_dentro"], Z["beira"]])
    de = np.isin(zona, [Z["concha_dentro"], Z["beira"]])
    n = PT.ruido(L, 14, 6901, 3, (1, 1, 4), F.passo)
    t = _luz(cor, w)
    veio = PT.ruido(L, 2.2 if not le else 7, 6902, 2, (1, 1, 14), F.passo)
    cc = _rampa(np.clip(.30 + .55 * t + .10 * veio, 0, 1), "#6E5232", "#B08D60", "#D6B98C", "#EAD6B2")
    ck = _rampa(np.clip(.15 + .70 * t + .12 * veio, 0, 1), "#22150C", "#4E3320", "#74512F", "#9A7347")
    k = ce * liso(zc + 30, zc + 18, z)                        # do pescoço para baixo é concha
    out = PT.mix(ck, cc, k)
    fu = de * liso(.88, .35, e + .08 * n)                     # o fundo guarda o castanho das papas, sem apagar a mancha clara
    out = PT.mix(out, lin("#8A6640"), (.52 if not le else .34) * fu)
    out = PT.mix(out, lin("#F0E0C2"), .55 * ce * np.exp(-((e - .97) / .07) ** 2))      # beira gasta
    ao = .5 * F.perto + .5 * F.longe
    out = PT.mix(out, lin("#2A1B10"), np.clip(1 - ao, 0, 1) ** 1.2 * .5)
    q = PT.saida(np.where(w[:, None], out, cor), np.where(w, np.where(k > .5, .52 + .06 * fu, .33 + .05 * n), .9), h, met)
    return q


def prop(nm, F, c):
    import props as PR
    return colheres(F, c, PR) if nm == "colheres" else molho(F, c, PR, nm)


# ==========================================================================
def peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        return olho(F, nm)
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm in ("cabelo", "sobrancelha"):
        return cabelo(F, nm)
    if nm == "vestido_saia":
        return saia(F, nm)
    if nm in ("vestido_corpo", "vestido_cintura"):
        return corpo(F, nm)
    if nm[:5] == "manga" or nm[:4] == "rolo":
        return manga(F, nm)
    if nm == "saia_avesso":
        q = la(F, np.full(len(F), -.2, np.float32), 0., True)
        PT.pinta(q, LA["lama"], .45 * liso(170, 112, F.z + 20 * _r(F, 40, 6951)))
        return q
    if nm == "faixa":
        return faixa(F, nm)
    if nm in ("faixa_no", "faixa_pontas"):
        return pano_solto(F, nm)
    if nm[:5] == "touca":
        return touca(F, nm)
    if nm == "gola" or nm[:4] == "meia":
        return gola(F, nm)
    if nm == "cinto":
        return cinto(F, nm)
    if nm[:6] == "sapato":
        return sapato(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .7, .95)
    k = np.array([a.split("__")[0] == "castanha" for a in s])
    if k.any():
        r = la(F.so(k), np.full(int(k.sum()), -.3, np.float32), 0., True)
        for a in q:
            q[a][k] = r[a]
    return q


# ==========================================================================
# Fotos com a pintura final: as mesmas folhas do modelo.py, sem refazer o modelo
# ==========================================================================
def _foto(caminho, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):
    """Como `vista.foto`, com um terço das amostras e limpeza de ruído. A 42 graus a câmera é a do jogo: a 14 m, em perspectiva, com a lente
    fechada na figura (é um recorte exato do que o campo de 32 graus vê)."""
    import math

    import bpy
    from comum import vista as VI
    ver = VI._foto_original
    am = am if limpo else max(6, am // 3)
    if el != 42:
        return ver(caminho, az, el, alvo, larg, px, am, True)
    r = bpy.ops.render.render
    novo = bpy.data.cameras.new
    from mathutils import Vector
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    s = bpy.context.scene
    c = novo("_jogo")
    c.type, c.angle, c.clip_end = "PERSP", 2 * math.atan(larg * max(1., px[1] / px[0]) / 2 / 14), 60
    o = bpy.data.objects.new("_jogo", c)
    s.collection.objects.link(o)
    o.location, o.rotation_euler = Vector(alvo) + d * 14, d.to_track_quat("Z", "Y").to_euler()
    ver(caminho, az, el, alvo, larg, (16, 16), 1, False)      # deixa o motor e as cores acertados
    s.camera, s.render.resolution_x, s.render.resolution_y = o, *px
    s.cycles.samples, s.cycles.use_denoising, s.render.filepath = am, True, str(caminho)
    r(write_still=True)
    bpy.data.objects.remove(o, do_unlink=True)


def _camera():
    from comum import vista as VI
    if not hasattr(VI, "_foto_original"):
        VI._foto_original = VI.foto
        VI.foto = _foto
    return VI


def fotos(que):
    """As de `comum/folha_materiais.py`, com a câmera do jogo a 42 graus. Se houver `antes_*.png` na pasta das fotos, abrem a folha."""
    from comum import folha_materiais as FM
    _camera()
    FM.CORPO[3] = ("câmera do jogo, 42 graus", 14, 42, (0, 0, .92), 1.38, 0)
    if que != "montar":
        return FM.tomar(SLUG, que)
    FM.montar(SLUG)
    from PIL import Image, ImageDraw
    from comum.vista import _fonte
    d = FM.FOTOS / SLUG
    fs = [(d / f, t) for f, t in (("antes_cheia.png", "cheia, câmera do jogo: antes"), ("cheia_3.png", "cheia: depois"), ("antes_leve.png", "leve: antes"), ("leve_3.png", "leve: depois"))]
    if all(f.exists() for f, _ in fs):
        g = FM.PERS / SLUG / "materiais.png"
        B = Image.open(g).convert("RGB")
        T_ = Image.new("RGB", (B.width, B.height + 860), "#2A2D3A")
        T_.paste(B, (0, 860))
        for k, (f, t) in enumerate(fs):
            T_.paste(Image.open(f).convert("RGB"), (k * 640, 0))
            ImageDraw.Draw(T_).text((k * 640 + 12, 10), t, fill="#D8DCE8", font=_fonte(17))
        T_.resize((T_.width // 2, T_.height // 2), Image.LANCZOS).save(g, optimize=True)


def folhas(que):
    """cheia | leve: tira as fotos; jogo: vizinhos e tamanho_jogo.png; montar: vistas.png e rig_teste.png."""
    import bpy
    import modelo as X
    from comum import folha_materiais as FM, gerar as G
    from mathutils import Matrix
    VI = _camera()
    X.VI = VI
    if que == "montar":
        return X.compor(X)
    if que == "jogo":
        return X.jogo()
    t = G.pasta_tmp(SLUG)
    ob, arm = MT.abrir(SLUG, que)
    FM.como_no_jogo(ob)
    VI.estudio()
    bpy.context.scene.render.use_persistent_data = True
    q, lq = (0, -.10, .87), X.QUADRO[1]
    VI.folha([(0, 5, q, lq), (180, 5, q, lq), (90, 5, q, lq), (-90, 5, q, lq), (0, 42, (0, -.12, .92), lq)], t / f"vistas_{que}.png", (520, 693), 36,
             titulos=[f"{que} · {x}" for x in ("frente", "costas", "lado esquerdo", "lado direito", "câmera do jogo, 42 graus")])
    cl = X.CLOSES if que == "cheia" else X.CLOSES[:5]
    VI.folha([x[1:] for x in cl], t / f"closes_{que}.png", (520, 520), 48, colunas=5, titulos=[f"{que} · {x[0]}" for x in cl])
    for v, g in X.LADOS_JOGO:
        VI.foto(t / f"jogo_{que}_{v}.png", g, X.CAMERA, (0, 0, .92), X.QUADRO[1], (900, 1125), 48)
    if que == "leve":
        return
    X.silhueta(ob, pathlib.Path(__file__).resolve().parent / "silhueta.png")
    ps = dict(np.load(MT._pasta_base(SLUG, "cheia") / "poses.npz"))
    for nome in X.RIG:
        for b in arm.pose.bones:
            b.matrix_basis.identity()
        for k, m in ps.items():
            if k.split("|")[0] == nome:
                arm.pose.bones[k.split("|")[1]].matrix_basis = Matrix(m.tolist())
        bpy.context.view_layer.update()
        VI.folha([(28, 8, (0, -.12, .90), 1.55), (205, 10, (0, -.12, .90), 1.55), (14, 42, (0, -.05, .88), 1.55)], t / f"rig_{nome}.png", (520, 693), 28, titulos=[nome, nome + " · costas", nome + " · 42 graus"])


if __name__ == "__main__":
    {"folhas": folhas, "fotos": fotos}[sys.argv[1]](*sys.argv[2:])
