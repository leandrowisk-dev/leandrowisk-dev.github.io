"""Senhorinha Fagundes: que superfície vai em cada peça e onde o uso gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela."""
import sys

import numpy as np

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "senhorinha-fagundes"
ARMAS = ("aguilhada",)
CENTRO_X, SOBE, LARGURA = -.05, .05, 1.46
PREVIEW = 28
TPOSE = ((0, -.05, .88), 2.05)
QUALI = {"leve": dict(cor=90, normal=88, orm=82)}             # as ações ainda vão somar: a leve tem de caber em 1,2 MB
CLOSES = [("lenço: ombro, dobras e lista", 34, 26, (.12, -.10, 1.30), .56, ""), ("bolsa, V e emendas do peito", 12, 8, (.02, -.24, 1.22), .46, ""), ("costas e ponta do lenço", 190, 14, (0, .05, 1.14), .86, ""), ("saia: pregas, desbote e lama", 30, 8, (.10, -.25, .32), .66, ""),
          ("touca, rosto e fita", 20, 6, (0, -.10, 1.56), .38, ""), ("mãos, pega e cinto", -8, 14, (-.02, -.30, 1.10), .44, ""), ("pazinha e barra", 16, 14, (.03, -.38, .13), .34, ""), ("tamancos", 62, 10, (.08, -.14, .07), .44, "")]
CLOSES_LEVE = CLOSES
CY, ZC, Z_EM, Z_BARRA = -54., 1025., 1062., 98.
LISTA, LARG = 30., 24.
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

# açafrão caseiro: o sol comeu a cor por fora e ela ficou no fundo da dobra. Um tom mais cheio do que a palha do design (#CDB27A), que
# debaixo da luz quente saía creme
ACAFRAO = dict(base="#D3AF6A", crista="#E0C893", vale="#8E6632", avesso="#927645", ralo="#DDCCA0", sujo="#87704C")
AZUL = dict(base="#616D7E", crista="#788492", vale="#353D4A", avesso="#3B434F", gasto="#979EA3", lama="#8B775C", lama_escura="#5C4C3B", po="#8A8174")
LISTA_COR = dict(base="#465776", crista="#5A6B88", vale="#2A3447", gasto="#7F8B9D")
LINHO = dict(base="#DAD2BD", crista="#E3DCCA", vale="#958A70", suor="#B39C70")

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], pasta=MT._pasta_base(SLUG, versao))
    I["parado"] = dict(np.load(I["pasta"] / "parado.npz"))


def poses_de_oclusao(PZ, c):
    """A parada. De caminho guarda, por peça, onde ela está na pose parada (o lenço é desenhado lá e na T-pose abre-se em balão), as medidas
    do pano do lenço, as doze pregas da saia e as poses de prova, para as fotos."""
    import pecas as PE
    from comum import acabamento as AC
    versao = sys.argv[3]
    ps = PZ.POSES["parada"](c)[0]
    k = {}
    for nm, m in c.pecas.items():
        if nm[0] == "_" or getattr(m, "W", None) is None:
            continue
        k[nm + "_V"], k[nm + "_P"], k[nm + "_F"] = m.V, ps.malha(m), m.tris()[0]
    le = c.pecas["lenco"]
    k["lenco_campo"] = le.campo                               # à beira do V, à de baixo, ao meio das costas, ao pescoço (m), altura da dobra
    _, w = np.unique(np.round(le.V, 6), axis=0, return_inverse=True)      # as quatro folhas soldadas: só a beira de verdade conta
    w = w.ravel()
    f3, f4 = le.F[le.F[:, 3] < 0][:, :3], le.F[le.F[:, 3] >= 0]
    E = np.vstack([f3[:, [0, 1]], f3[:, [1, 2]], f3[:, [2, 0]], f4[:, [0, 1]], f4[:, [1, 2]], f4[:, [2, 3]], f4[:, [3, 0]]])
    _, i, n = np.unique(np.sort(w[E], 1), axis=0, return_index=True, return_counts=True)
    k["lenco_beira_E"] = E[i[n == 1]]
    a, z = np.linspace(-np.pi, np.pi, 721), np.linspace(.080, PE.ZC, 120)
    A, Z = np.meshgrid(a, z, indexing="ij")
    k["prega"] = AC.tabela_da_prega(c.saia, PE.Z_BARRA - .01, PE.ZS)(A.ravel(), Z.ravel()).reshape(A.shape).astype(np.float32)
    d = MT._pasta_base(SLUG, versao)
    np.savez(d / "parado.npz", **k)
    if versao == "cheia":
        np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, f in PZ.POSES.items() for o, b in f(c)[0].basis.items()})
    return [ps]


# ==========================================================================
# Onde cada ponto está: na pose parada, no pano do lenço, junto das emendas
# ==========================================================================
def _acha(F, nm):
    """Triângulo da peça `nm` e pesos nele, de cada ponto de F. Guardado na pasta de trabalho: é a parte lenta."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    f = I["pasta"] / f"acha_{F.peca}_{nm}_{len(F)}.npz"
    if f.exists() and f.stat().st_mtime > (I["pasta"] / "parado.npz").stat().st_mtime:
        z = np.load(f)
        return z["k"], z["b"]
    V, T_ = I["parado"][nm + "_V"], I["parado"][nm + "_F"]
    b = BVHTree.FromPolygons(V.tolist(), T_.tolist())
    Q = F.P / 1000
    k = np.fromiter((b.find_nearest(Vector(q))[2] for q in Q.tolist()), np.int64, len(Q))
    A, B, C = (V[T_[k, i]] for i in range(3))
    u, v, w = B - A, C - A, Q - A
    uu, uv, vv, wu, wv = (np.einsum("ni,ni->n", a, c) for a, c in ((u, u), (u, v), (v, v), (w, u), (w, v)))
    d = np.maximum(uu * vv - uv * uv, 1e-18)
    s, t = (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d
    bar = np.clip(np.c_[1 - s - t, s, t], 0, 1).astype(np.float32)
    bar /= bar.sum(1, keepdims=True)
    np.savez(f, k=k, b=bar)
    return k, bar


def _no_ponto(F, nm, campo):
    """`campo` (um valor por vértice de `nm`) em cada ponto de F."""
    k, b = _acha(F, nm)
    return np.einsum("nk,nki->ni", b, campo[I["parado"][nm + "_F"][k]]).astype(np.float32)


def _ate(P, S, passo=1.):
    """Distância (mm) aos segmentos S (n, 2, 3)."""
    from scipy.spatial import cKDTree
    n = np.maximum((np.linalg.norm(S[:, 1] - S[:, 0], axis=1) / passo).astype(int), 1) + 1
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, k)[:, None] for (a, b), k in zip(S, n)])
    return cKDTree(Q).query(P, workers=2)[0].astype(np.float32)


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha (emenda de peças ou de ilhas), 0 a `larg` mm: ali o fio, que segue a UV, não casa."""
    S = F.borda.get(F.peca)
    if S is None or not len(S):
        return np.zeros(len(F), np.float32)
    return liso(larg if not F.leve else 2.2 * larg, .5, _ate(F.P, np.asarray(S, float) * 1000)).astype(np.float32)


def _sem_fio(F, q, liso_, w):
    """Junto do corte (w) entra a versão sem fio nem fotografia: só o que é da posição."""
    for a in ("cor", "rug", "h"):
        t = w[:, None] if a == "cor" else w
        q[a] = q[a] * (1 - t) + liso_[a] * t
    return q


def _prega(x, y, z):
    """Altura das doze pregas (-1 a 1) e o ângulo."""
    from scipy.ndimage import map_coordinates
    t = I["parado"]["prega"]
    a = np.arctan2(x, -(y - CY))
    return map_coordinates(t, [(a + np.pi) / (2 * np.pi) * (t.shape[0] - 1), np.clip((z - 80) / (ZC - 80), 0, 1) * (t.shape[1] - 1)], order=1, mode="nearest").astype(np.float32), a


def _pal(k, *n):
    return [lin(k[x]) for x in n]


# ==========================================================================
# Lenço de ombros: lã grossa cor de açafrão
# ==========================================================================
def lenco(F, nm):
    le = F.leve
    av = nm == "lenco_avesso"
    la, ba, me, te, h = _no_ponto(F, "lenco", I["parado"]["lenco_campo"]).T
    me, te = me * 1000, te * 1000
    Q = _no_ponto(F, nm, I["parado"][nm + "_P"]) * 1000       # tudo o que é mancha vive na pose parada, onde o pano foi cortado
    X = Q @ BURACO
    # à beira, em esquadro e medida nas arestas de verdade; cada lado só vê a sua, porque em baixo do V as duas quase se tocam
    o = I["parado"]
    S = o["lenco_P"][o["lenco_beira_E"]] * 1000
    ms = o["lenco_campo"][o["lenco_beira_E"], 2].mean(1) * 1000
    d = np.full(len(F), 1e3, np.float32)
    for s in (1, -1):
        k = me * s > -70
        d[k] = np.minimum(d[k], _ate(Q[k], S[ms * s > -90]))
    r1, r2, r3 = PT.ruido(X, 130, 1101, 2), PT.ruido(X, 42, 1102, 3, texel=F.passo), PT.ruido(X, 13, 1103, 3, texel=F.passo)
    f = np.clip((1.05 if not le else .85) * h + .07 * r2, -1.1, 1.1)
    b, v, c = _pal(ACAFRAO, "base", "vale", "crista")
    lb, lv, lc = _pal(LISTA_COR, "base", "vale", "crista")
    if av:
        b = lin(ACAFRAO["avesso"])
        v, c, f, lb, lc = b * .55, b * 1.15, np.clip(f, -1, .2), lb * .62, lb * .7
    # a lista de tear: na cheia a beira treme um fio; na leve corre lisa
    tr = (.55 * PT.ruido(np.c_[F.u, F.v], 3.0, 1104, 1)) if not le else 0.
    w = .9 if not le else 2.2
    ls = liso(LARG / 2 + w, LARG / 2 - w, np.abs(d - LISTA + tr)) if not le else liso(LARG / 2 + 1 + w, LARG / 2 + 1 - w, np.abs(d - LISTA))
    B, V, C = PT.mix(np.broadcast_to(b, (len(F), 3)), lb, ls), PT.mix(np.broadcast_to(v, (len(F), 3)), lv, ls), PT.mix(np.broadcast_to(c, (len(F), 3)), lc, ls)
    G = _Mista(F, Q)
    q = PT.pano(G, B, V, C, 2.9, "sarja", .95, .135, .42, .040, "caban", 230, f, dob=.86, k_foto=1.35)
    corte = _corte(F)
    m = corte > .01
    if m.any():
        q2 = PT.pano(G.so(m), B[m], V[m], C[m], 2.9, "sarja", .95, 0., 0., .040, None, 230, f[m], dob=.86, k_foto=0.)
        t = {a: q[a][m] for a in q}
        t = _sem_fio(F, t, q2, corte[m])
        for a in q:
            q[a][m] = t[a]
    fio = 0 if le else (1 - corte) * (PT.ruido(np.c_[F.u, F.v], 3.2, 1105, 1, (1, 9)) + PT.ruido(np.c_[F.u, F.v], 3.2, 1106, 1, (9, 1)))
    if not le:                                                # fio fiado em casa: ora grosso, ora fino
        q["cor"], q["h"] = q["cor"] * (1 + .060 * fio)[:, None], q["h"] + .16 * fio
    # tinta de panela: malhas mais laranja, outras já palha
    q["cor"] = q["cor"] * (1 + np.clip(.7 * r1 + .5 * r2, -1, 1)[:, None] * np.float32([.025, -.010, -.11]) * (1 - ls)[:, None])
    if av:
        return q
    # ---- o gasto: o alto das dobras, o ombro da vara (direito), a beira
    ombro = liso(60, 120, te) * liso(330, 210, te) * liso(90, 170, np.abs(me)) * np.where(me < 0, 1., .45)
    uso = .80 * liso(.35, 1.0, f + .28 * r3) * liso(-.7, .5, r2) + .55 * ombro * liso(-.5, .6, r2 + .6 * r3)
    uso = np.clip(uso, 0, 1)
    grao = 1. if le else np.clip(.78 + .34 * fio * (1 - corte), 0, 1.2)      # o pelo sai primeiro do alto do fio
    ga = PT.mix(np.broadcast_to(lin(ACAFRAO["ralo"]), (len(F), 3)), lin(LISTA_COR["gasto"]), ls)
    q["cor"] = PT.mix(q["cor"], ga, np.clip((.50 if not le else .34) * uso * grao, 0, .7))
    q["rug"] = q["rug"] - .05 * uso
    # ---- beira de 12 virada e cosida; o pelo levanta e clareia na aresta
    k = 1. if not le else 2.
    vir = PT.g_(d, 12.8, 1.5 * k)
    q["cor"], q["h"] = q["cor"] * (1 - .30 * vir / (1 if not le else 1.6))[:, None], q["h"] + 1.1 * liso(14, 11, d) - .9 * vir
    if not le and nm == "lenco":
        an = np.where(la < ba, Q[:, 2], np.arctan2(Q[:, 0], -(Q[:, 1] - CY)) * 260)      # posição ao longo da beira
        pt, _ = PT.pontos_de_linha(d, an, 9.6, 9., 5., 1.0)
        PT.pinta(q, "#93733F", .50 * pt)
        q["h"] = q["h"] - .5 * pt
    pu = liso(5.0 * k, .4, d + 2.2 * r3) * (.55 + .3 * r2)
    PT.pinta(q, ACAFRAO["ralo"], np.clip(pu, 0, .75) * (1 - ls))
    # ---- sujo: a dobra da nuca, a ponta das costas, a frente junto do cinto, onde a mão puxa
    z = Q[:, 2]
    tras = liso(CY, CY + 60, Q[:, 1])
    su = .40 * liso(70, 8, te) * tras * liso(150, 60, np.abs(me)) + .55 * liso(960, 815, z + 26 * r2 + 10 * r3) * tras + .30 * liso(1150, 1040, z + 20 * r2) * (1 - tras)
    PT.pinta(q, ACAFRAO["sujo"], np.clip(su * (.75 + .35 * r3), 0, .60) * (1 - ls))      # sebo amarelo por cima do azul daria verde
    q["cor"] = q["cor"] * (1 - .30 * ls * np.clip(su, 0, 1))[:, None]
    q["rug"] = np.clip(q["rug"], .86, 1.)
    return q


class _Mista(PT.Pontos):
    """Os mesmos pontos, com as manchas largas lidas noutra posição (a da pose parada)."""

    def __init__(self, F, P):
        self.__dict__.update(F.__dict__)
        self.P = P.astype(np.float32)

    def so(self, m):
        return PT.Pontos(**self.__dict__).so(m)


# ==========================================================================
# Vestido: azul de lavadeira
# ==========================================================================
def la_azul(F, f, uso=0., avesso=False, corte=None):
    """Sarja fina, lavada muitas vezes: a tinta ficou no fundo da prega e no meio do fio; o alto do fio já é cinza claro."""
    b, v, c = _pal(AZUL, "base", "vale", "crista")
    if avesso:
        b = lin(AZUL["avesso"])
        v, c = b * .55, b * 1.2
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    corte = _corte(F) if corte is None else corte
    q = PT.pano(F, b, v, c, 2.0, "sarja", .92, .105, .26, .035, "caban", 274, f, dob=.88, k_foto=1.05)
    q2 = PT.pano(F, b, v, c, 2.0, "sarja", .92, 0., 0., .035, None, 274, f, dob=.88, k_foto=0.)
    q = _sem_fio(F, q, q2, corte)
    n1, n2, n3 = PT.ruido(X, 150, 1201, 2), PT.ruido(X, 46, 1202, 3, texel=F.passo), PT.ruido(X, 12, 1203, 3, texel=F.passo)
    # anil de pia: malhas mais azuis, malhas mais cinza; nunca para o verde
    k = np.clip(.6 * n1 + .5 * n2, -1, 1)[:, None]
    q["cor"] = q["cor"] * (1 + k * np.float32([-.050, -.012, .035]))
    fio = 0. if le else (1 - corte) * PT.ruido(np.c_[F.u, F.v], 2.4, 1204, 1, (1, 14))
    if not le:                                                # fio a prumo mais claro, solto: pano fiado em casa
        q["cor"], q["h"] = q["cor"] * (1 + .055 * fio)[:, None], q["h"] + .10 * fio
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 7.5, 1205)      # borboto onde roça
        bo = liso(.18, .08, d1) * (val > .55) * np.clip(uso, 0, 1)
        q["cor"], q["h"] = PT.mix(q["cor"], c * 1.25, .35 * bo), q["h"] + .4 * bo
    uso = np.clip(uso * (1 + .35 * n3), 0, 1)
    grao = 1. if le else np.clip(.70 + .60 * fio, 0, 1.3)
    q["cor"] = PT.mix(q["cor"], lin(AZUL["gasto"]), np.clip(.60 * uso * grao, 0, .8))
    q["rug"] = np.clip(q["rug"] - .06 * uso, .80, .97)
    return q


def _cor_do_modelador(F):
    a = I["p"]["azul"]
    return PT.dobra(F, lin(a["base"]), lin(a["vale"]), lin(a["crista"]))


def _linha(F, d, w):
    return np.exp(-(d / (w if not F.leve else max(w, 3.0))) ** 2)


def saia(F, nm):
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    h, a = _prega(x, y, z)
    s = a * 300
    r1, r2, r3 = PT.ruido(X, 120, 1211, 2), PT.ruido(X, 44, 1212, 3, texel=F.passo), PT.ruido(X, 13, 1213, 3, texel=F.passo)
    es = PT.ruido(np.c_[s, z], 9 if not le else 22, 1214, 3, (1, 11), F.passo)      # escorrido da água: risco mole a prumo
    f = np.clip(1.15 * h + .10 * r2 + .10 * es, -1.1, 1.1).astype(np.float32)
    # desbote na crista: em pedaços, onde a perna e a mão batem, e não uma faixa igual de cima a baixo
    frente = liso(CY + 40, CY - 60, y)
    zona = .42 + .75 * frente * np.maximum(np.exp(-((z - 560) / 170) ** 2 - ((np.abs(x) - 120) / 95) ** 2), .55 * np.exp(-((z - 900) / 80) ** 2))
    zona = zona + .40 * liso(330, 190, z)                     # em baixo as pregas batem umas nas outras
    uso = liso(.28, .95, h + .32 * r3 + .20 * es) * liso(-.75, .55, r1 + .7 * r2) * zona
    q = la_azul(F, f, uso)
    # marcas de água seca: linha clara, incerta, com o pano um nada mais escuro por dentro
    n = PT.ruido(np.c_[s, 0 * s], 260, 1215, 3)
    ag = z - 330 - 70 * n - 16 * r2
    q["cor"] = q["cor"] * (1 - .055 * liso(8, -60, ag) + .085 * np.exp(-(ag / (4.5 if not le else 9)) ** 2) * liso(-.4, .5, r1))[:, None]
    # quatro panos cosidos: costura a prumo nos lados e atrás
    ct = _linha(F, (np.remainder(a + .06, np.pi / 2 * 2) - np.pi / 2) * 330, 1.6) * (np.abs(a) > .9)
    q["cor"], q["h"] = q["cor"] * (1 - .36 * ct)[:, None], q["h"] - .9 * ct
    # franzido preso no cinto: rugas curtas
    fr = np.sin(a * 38 + 1.8 * np.sin(5 * a)) * liso(955, 1005, z)
    q["cor"], q["h"] = q["cor"] * (1 + .10 * fr - .30 * liso(988, 1010, z))[:, None], q["h"] + 1.6 * fr
    # bainha virada
    d = z - (Z_BARRA + 4 * np.sin(2 * a + 1) + 3 * np.sin(5 * a))
    su = _linha(F, d - 17, 1.7)
    q["cor"], q["h"] = q["cor"] * (1 - .30 * su)[:, None], q["h"] + 1.0 * liso(18, 15, d) - .9 * su
    if not le:
        pt, _ = PT.pontos_de_linha(d, s, 14.5, 10., 5.5, .95)
        PT.pinta(q, "#A9ADAE", .65 * pt)
    return _lama(F, q, d, s, h, r2, r3)


def _lama(F, q, d, s, h, r2, r3):
    """Lama já seca: subiu desigual, estalou e largou lascas; por cima dela, o halo da água e salpicos. d = altura acima da barra."""
    le = F.leve
    on = PT.ruido(np.c_[s, 0 * s], 95, 1221, 3)
    on2 = PT.ruido(np.c_[s, 0 * s], 23, 1222, 2)
    # halo: molhou até aqui, secou, deixou pó
    ha = 62 + 34 * on + 12 * r2 + 6 * r3 + 8 * h
    po = liso(ha + 6, ha - 34, d) * np.clip(.46 + .30 * r2 + .22 * r3, 0, 1)
    PT.pinta(q, AZUL["po"], .62 * po)
    orla = np.exp(-((d - ha) / (3.5 if not le else 8)) ** 2) * liso(-.5, .4, r2)
    PT.pinta(q, AZUL["lama"], .22 * orla)
    # crosta: beira nítida, em línguas
    al = 31 + 20 * on + 9 * on2 + 6 * r3 + 7 * h
    cr = liso(al + 2.5, al - 3.5, d) if not le else liso(al + 7, al - 7, d)
    falha = liso(.30, .75, PT.ruido(F.P.astype(np.float32) @ BURACO, 17, 1223, 3, texel=F.passo) + .35 * liso(8, 40, d))      # onde a lasca caiu
    cr = cr * (1 - .85 * falha)
    if not le:
        c1, c2, val = T.voronoi3((F.P + 2.5 * np.c_[r3, r2, r3]).astype(np.float64), 12.5, 1224)
        ra = liso(.09, .015, c2 - c1)
        cor = PT.mix(lin(AZUL["lama"]) * (.86 + .30 * val + .10 * r3)[:, None], lin(AZUL["lama_escura"]) * .7, .75 * ra)
        d1, _, v2 = T.voronoi3(F.P.astype(np.float64), 21., 1225)      # salpicos
        sp = liso(.16, .08, d1 / (.35 + v2)) * (v2 > .50) * liso(190, 40, d)
    else:
        ra, val = 0., .5
        cor = lin(AZUL["lama"]) * (1 + .12 * r3)[:, None]
        d1, _, v2 = T.voronoi3(F.P.astype(np.float64), 46., 1225)
        sp = .55 * liso(.17, .07, d1) * (v2 > .6) * liso(170, 60, d)
    k = np.clip(np.maximum(.92 * cr, .72 * sp), 0, 1)
    q["cor"] = PT.mix(q["cor"], cor, k)
    q["h"] = q["h"] * (1 - .8 * k) + k * (1.1 - .8 * ra + .3 * r3)
    q["rug"] = q["rug"] + (.985 - q["rug"]) * np.clip(po + k, 0, 1)
    return q


def corpete(F, nm):
    """Corpete e franzido da cintura: o mesmo desenho nas duas malhas, lido só da posição, para a emenda não se ver."""
    x, y, z = F.P.T
    X = F.P.astype(np.float32) @ BURACO
    w = np.exp(-((z - Z_EM) / 9) ** 2)
    _acerta_ao(F, w)
    r2, r3 = PT.ruido(X, 40, 1231, 3, texel=F.passo), PT.ruido(X, 12, 1232, 3, texel=F.passo)
    f = np.clip(.9 * _cor_do_modelador(F) + .22 * r2, -1.1, 1.)
    uso = .55 * liso(.1, .8, f + .4 * r3) * liso(-.6, .6, r2) + .45 * liso(1330, 1390, z) * liso(-.5, .5, r2)
    # em volta da bolsa: a mão que lá vai todos os dias
    bo = np.maximum(np.abs(x - 20) - 65, np.abs(z - 1235) - 80)
    uso = uso + .45 * liso(26, 2, bo + 8 * r3) * (y < CY)
    q = la_azul(F, f, uso, corte=np.maximum(_corte(F, 4.), 0))
    pe = _linha(F, x, 1.4) * (y < CY)                         # abertura do peito, cosida
    q["cor"], q["h"] = q["cor"] * (1 - .42 * pe)[:, None], q["h"] - .9 * pe
    if not F.leve:
        pt, _ = PT.pontos_de_linha(np.abs(x), z, 5., 9., 5., .9)
        PT.pinta(q, "#A9ADAE", .60 * pt * (y < CY))
    if F.leve:                                                # no fundo do V, a sombra do cinto e do lenço: na malha leve as duas partes encostam sem casar
        q["cor"] = q["cor"] * (1 - .55 * liso(1100, 1058, z) * (np.abs(x) < 90) * (y < CY))[:, None]
    PT.pinta(q, AZUL["vale"], .34 * liso(4, 0, bo) * (bo > -3) * (y < CY))      # sombra da bolsa no pano
    return q


def _acerta_ao(F, w):
    """Na emenda (w = 1) as duas malhas recebem a mesma oclusão: a média das duas ali."""
    if "ao_emenda" not in I:
        z, a = np.load(I["pasta"] / "pontos.npz"), np.load(I["pasta"] / "ao.npz")
        ps = [I["pecas"].index(k) for k in ("vestido_corpo", "vestido_cintura")]
        k = np.isin(z["peca"], ps)
        P = z["P"][k]
        s = np.abs(P[:, 2] - Z_EM) < 7
        n, m = I["n"], a["perto"].shape[0]
        iy, ix = (z[q][k][s].astype(int) * m // n for q in ("iy", "ix"))
        th = np.arctan2(P[s, 0], -(P[s, 1] - CY))
        i = np.clip(((th + np.pi) / (2 * np.pi) * 48).astype(int), 0, 47)
        I["ao_emenda"] = {q: np.array([np.median(a[q][iy[i == j], ix[i == j]]) if (i == j).sum() > 8 else np.nan for j in range(48)], np.float32) for q in ("perto", "longe")}
    th = (np.arctan2(F.x, -(F.y - CY)) + np.pi) / (2 * np.pi) * 48 - .5
    for q in ("perto", "longe"):
        t = I["ao_emenda"][q]
        ok = np.isfinite(t)
        if ok.any():
            v = np.interp(th, np.arange(48)[ok], t[ok], period=48)
            F.__dict__[q] = (F.__dict__[q] * (1 - w) + v * w).astype(np.float32)


def manga(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    X = F.P.astype(np.float32) @ BURACO
    J = I["junta"]
    r2, r3 = PT.ruido(X, 40, 1241, 3, texel=F.passo), PT.ruido(X, 12, 1242, 3, texel=F.passo)
    f = np.clip(_cor_do_modelador(F) + .18 * r2, -1.1, 1.1)
    e = J["LeftForeArm"]
    co = np.exp(-((ax - e[0]) / 42) ** 2) * liso(e[1] - 5, e[1] + 25, y)
    uso = .55 * liso(.15, .9, f + .4 * r3) * liso(-.6, .5, r2) + .95 * co * liso(-.9, .3, r2 + .5 * r3)
    if nm[:4] == "rolo":                                      # as dobras do rolo: o vinco esfregado, o fundo na cor
        uso = uso + .35 * liso(.1, .8, f) + .25 * np.clip(F.curva * 3, 0, 1)
    q = la_azul(F, f, uso)
    if nm[:4] == "rolo":
        PT.pinta(q, AZUL["po"], .28 * liso(520, 565, ax) * liso(-.4, .6, r2))      # terra da mão na boca da manga
    return q


# ==========================================================================
# Linho: touca, fita, gola
# ==========================================================================
def linho(F, nm):
    import pecas as PE
    p = I["p"]["branco"]
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    b, v, c = _pal(LINHO, "base", "vale", "crista")
    f = np.clip(PT.dobra(F, lin(p["base"]), lin(p["vale"]), lin(p["crista"])), -1, 1)
    n = PT.ruido(X, 30, 1301, 3, texel=F.passo)
    q = PT.linho(F, b, v, c, np.clip(f * .8 + .10 * n, -1, 1), .88, 1.5, .62)
    am = PT.ruido(X, 17, 1302, 2, texel=F.passo)              # amassado de pano fino, passado com pedra
    q["cor"], q["h"] = q["cor"] * (1 + .035 * am)[:, None], q["h"] + .45 * am
    if nm in ("touca", "touca_barra"):
        d = z - PE.borda_touca(F.P / 1000) * 1000
        k = 1. if not le else 2.
        vi = _linha(F, x, 1.3) * liso(1625, 1645, z)
        q["cor"], q["h"] = q["cor"] * (1 - .15 * vi)[:, None], q["h"] + .5 * vi
        su = PT.g_(d, 15., 1.3 * k) * (y < 30)
        q["cor"], q["h"] = q["cor"] * (1 - .26 * su)[:, None], q["h"] - .6 * su
        if not le:
            s = np.where(np.abs(x) > 62, y - .8 * z, x)
            pt, _ = PT.pontos_de_linha(d, s, 12.2, 5., 3., .65)
            PT.pinta(q, LINHO["vale"], .55 * pt)
        suor = liso(-110, -138, y) * liso(34, 3, d + 7 * n) * (.65 + .35 * am)      # testa: amarelo de suor, com a beira da mancha
        PT.pinta(q, LINHO["suor"], .42 * np.clip(suor, 0, 1))
        PT.pinta(q, LINHO["suor"], .30 * liso(1545, 1500, z + 8 * n))      # nuca e queixo
        PT.pinta(q, LINHO["crista"], .35 * liso(1690, 1720, z))
    elif nm == "touca_fita":
        PT.pinta(q, LINHO["suor"], .22 + .10 * n)
        q["cor"] = q["cor"] * .93
    else:
        PT.pinta(q, LINHO["suor"], np.clip(.26 + .22 * n, 0, .5))
    q["rug"] = np.clip(q["rug"] - .03 * np.clip(f, 0, 1), .80, .95)
    return q


# ==========================================================================
# Couro e pau: cinto e tamancos
# ==========================================================================
COURO = dict(base="#5A3E2C", quina="#8C6748", vinco="#2C1D14")


def cinto(F, nm):
    x, y, z = F.P.T
    q = PT.couro(F, COURO, .54, quina=.35)
    q["cor"] = q["cor"] * .86
    a = np.arctan2(x, -(y - CY))
    tira = (np.abs(z - ZC) < 23) * (np.abs(a - np.radians(40)) > .10)
    k = 1. if not F.leve else 2.4
    e = np.abs(z - ZC)
    su = PT.g_(e, 15.5, 1.1 * k) * tira                       # risco do vazador a correr as duas beiras
    q["cor"], q["h"] = q["cor"] * (1 - .42 * su)[:, None], q["h"] - .6 * su
    r = PT.ruido(np.c_[a * 190, z], 26, 1401, 3, texel=F.passo)
    if not F.leve:                                            # vincos a prumo onde o cinto dobra
        r3 = PT.ruido(np.c_[a * 190 + .15 * z, z], 7, 1402, 2, (1, 5))
        vi = np.exp(-(r3 / .10) ** 2) * liso(.0, .7, r) * tira
        q["cor"], q["h"] = q["cor"] * (1 - .38 * vi)[:, None], q["h"] - .45 * vi
    PT.pinta(q, COURO["quina"], .45 * liso(18.5, 21, e + 2 * r) * tira)
    lu = liso(.5, .15, np.abs(a - np.radians(40))) * liso(-.6, .5, r)      # junto do nó: cera da mão
    PT.pinta(q, "#6E4C33", .40 * lu)
    q["rug"] = np.clip(q["rug"] - .14 * lu, .34, .85)
    return q


def tamanco(F, nm):
    x, y, z = F.P.T
    sola = z < 20.3                                          # pela altura: na malha a marca da sola apanha também faces do calcanhar
    dir_ = nm[-1] == "D"                                      # o direito, do lado da vara, está mais gasto
    q = PT.couro(F, COURO, .60, quina=1.2)
    r, r3 = PT.ruido(F.P, 26, 1411, 3, texel=F.passo), PT.ruido(F.P, 7, 1412, 2, texel=F.passo)
    k = 1. if not F.leve else 2.2
    y0 = float(y.min())
    bico = liso(y0 + 62, y0 + 8, y + 10 * r) * (~sola)
    PT.pinta(q, "#8F7055", (.55 if dir_ else .36) * bico * liso(-.6, .5, r + .4 * r3))
    q["rug"] = q["rug"] + .14 * bico
    for yc in (-60, -110, -160):                              # cravos: cabeça de ferro com o furo escuro em volta
        d = np.hypot(y - yc, z - 25.5)
        PT.pinta(q, "#1C1512", .75 * np.exp(-((d - 4.4 * k) / (1.4 * k)) ** 2) * (~sola))
        m = liso(3.9 * k, 2.9 * k, d) * (~sola)
        PT.pinta(q, "#7C766D", .85 * m)
        q["met"], q["rug"], q["h"] = q["met"] + .6 * m, q["rug"] * (1 - m) + .52 * m, q["h"] + 1.0 * m
    if sola.any():                                            # pau de amieiro: veio ao comprido, anéis no topo, quina lascada
        P = F.P[sola]
        w = I["p"]["zambujeiro"]
        b, v, c = (lin(w[t]) for t in ("sola", "sola_vale", "sola_crista"))
        xs = np.c_[P[:, 0], P[:, 2] * 1.6]
        v1 = PT.ruido(np.c_[xs[:, 0] + 3 * r[sola], P[:, 1], xs[:, 1]], 5. * k, 1413, 2, (1, 14, 1), F.passo)
        v2 = PT.ruido(np.c_[xs[:, 0], P[:, 1], xs[:, 1]], 2.1 * k, 1414, 1, (1, 18, 1))
        cor = PT.mix(np.broadcast_to(b, (len(P), 3)), v, .90 * liso(-.05, .60, v1))
        cor = PT.mix(cor, c, .55 * liso(-.1, -.8, v1))
        cor = cor * (1 + .16 * v2)[:, None]
        cor = PT.mix(cor, c * 1.12, .5 * liso(14, 18, P[:, 2] + 2 * r3[sola]))
        q["cor"][sola], q["rug"][sola], q["met"][sola] = cor, np.clip(.76 + .07 * v1, .6, .9), 0
        q["h"][sola] = -.55 * liso(.1, .8, v1) + .15 * v2
    co = PT.g_(z, 20., 1.6 * k) * (np.abs(F.N[:, 2]) < .8)
    q["cor"], q["h"] = q["cor"] * (1 - .55 * co)[:, None], q["h"] - 1.0 * co
    la = liso(30 + 10 * r, 5, z) * np.clip(.55 + .45 * r + .25 * r3, 0, 1)      # lama seca na sola e no canto da costura
    la = np.maximum(la, .55 * PT.g_(z, 23, 5) * liso(-.2, .5, r))
    PT.pinta(q, AZUL["lama"], .80 * la)
    PT.pinta(q, AZUL["po"], .26 * liso(.2, .8, F.N[:, 2]) * liso(-.3, .7, r) * (~sola))
    q["rug"] = np.clip(q["rug"] + (.96 - q["rug"]) * la, .38, .97)
    return q


# ==========================================================================
# Pele e cabelo: simples, mas de gente
# ==========================================================================
ROSTO = dict(sobr=1609., boca=(24.5, 1525.5), frente=-106., x_orelha=80., labio=(2.4, 3.8), palpebra=6.2, cilio=3.6, cilio_b=4.4, fecha=.62, cor_labio="#9A5F50", corado="#B3765F", testa="#C9A286", frio="#94705F", sol=.16, sulco=1.6)
PELE, SOL = "#BA8F75", "#9E6E53"


def cabeca(F):
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 6) & (z > 1538) & (z < 1585))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .4, c[2] + .8), base=lin(PELE), queimado=lin(SOL), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .25 + .75 * F.longe
    q = PT.rosto(F, M)
    n = PT.ruido(F.P, 24, 1501, 3, texel=F.passo)
    fr = liso(-104, -128, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    PT.manchas_de_idade(F, q, .8 * np.maximum(liso(38, 55, ax) * liso(1500, 1530, z), .7 * liso(1615, 1625, z)), "#8E6248", 13., 1502)
    PT.pinta(q, "#8E6656", .34 * g(z - .10 * (ax - xo), zo - 13, 5.5) * g(ax, xo - 1, 13) * fr)      # papo do olho
    L = .85 * sum(g(z - .04 * ax, zz + 1.2 * np.sin(x * .09 + zz), .85 * w) for zz in (1621, 1629.5, 1638)) * liso(44, 24, ax) * fr
    L = L + .7 * g(ax, 5.5 + .05 * (z - 1608), .9 * w) * g(z, 1608, 6) * fr
    L = L + .8 * sum(g(z, zo + dz + (ax - xo - 15) * dz * .12, .75 * w) for dz in (-6, -1.5, 3)) * liso(xo + 15, xo + 18, ax) * liso(xo + 33, xo + 23, ax)      # pé de galinha
    L = L + .55 * g(ax - (M["boca"][0] + 3 + .20 * (1525 - z)), 0, 1.3 * w) * liso(1524, 1519, z) * liso(1500, 1508, z) * fr      # da boca ao queixo
    if not F.leve:                                            # risquinhos por cima do lábio
        L = L + .40 * liso(.35, .9, np.cos(x * 1.55 + .3 * n)) * g(z, 1532.5, 2.6) * liso(17, 9, ax) * fr
    L = np.clip(L, 0, 1.3)
    q["cor"], q["h"] = q["cor"] * (1 - .17 * L)[:, None], q["h"] - .32 * L
    PT.boca_entreaberta(F, q, M, "#8E5A4B")
    u = np.clip((ax - 12) / 39, 0, 1)
    zs = 1608.5 + 2.6 * np.sin(np.pi * (.10 + .75 * u)) - 4.0 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 1503, 1, (1, 4))
    PT.pinta(q, "#8A8176", .55 * np.exp(-((z - zs) / 3.2) ** 2) * liso(9, 14, ax) * liso(54, 46, ax) * fr * np.clip(.6 + .6 * fio, 0, 1))
    q["cor"] = q["cor"] * (1 - .24 * liso(1494, 1470, z))[:, None]      # a cara faz sombra no pescoço
    q["rug"] = np.clip(q["rug"] + .02, .5, .75)
    return q


def pelo(F, nm):
    if nm == "sobrancelha":
        return PT.sobrancelha(F, dict(base="#8B8277", ponta="#B4ACA0", raiz="#5E564D"))
    x, y, z = F.P.T
    p = I["p"]["cabelo"]
    b, pt, rz = lin(p["base"]) * .92, lin(p["ponta"]), lin("#57504A")
    k = 1. if not F.leve else 3.
    lado = liso(50, 62, np.abs(x))
    s = np.where(lado > .5, y - .25 * (z - 1600), x)          # da testa para trás; na têmpora, para baixo da touca
    t = np.where(lado > .5, z, y + z)
    s = s + 1.2 * PT.ruido(F.P, 18, 1511, 2)
    f1, f2 = PT.ruido(np.c_[s, t], 1.5 * k, 1512, 1, (1, 22)), PT.ruido(np.c_[s, t], 4.2 * k, 1513, 1, (1, 12))
    f = .55 * f1 + .55 * f2
    cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.85, .05, f))
    cor = PT.mix(cor, pt, .75 * liso(.10, .8, f))
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .6)
    return PT.saida(cor, np.clip(.72 - .10 * liso(.1, .9, f), .55, .85), .40 * f1 + .70 * f2)


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .16, homem=False, unha="#C9A48E", sujo="#5E4030")
    PT.manchas_de_idade(F, q, 1.15 * liso(0, .4, F.N[:, 2]), "#86593F", 11., 1521)
    ax = np.abs(F.x)                                          # veias do antebraço, a caminho do punho
    ve = np.zeros(len(F), np.float32)
    for y0, a, fa in ((-16., .10, 0.), (4., -.06, 1.7), (20., .05, 3.1)):
        ve = np.maximum(ve, np.exp(-((F.y - I["junta"]["LeftHand"][1] - y0 - a * (ax - 600) - 4.5 * np.sin(ax * .035 + fa)) / (2.8 if not F.leve else 5.)) ** 2))
    ve = ve * liso(-.05, .5, F.N[:, 2]) * liso(I["junta"]["LeftHand"][0] + 10, I["junta"]["LeftHand"][0] - 25, ax)
    PT.pinta(q, "#846A5C", .17 * ve)
    q["h"] = q["h"] + .45 * ve
    n = PT.ruido(F.P, 9, 1522, 2, texel=F.passo)
    J = I["junta"]
    PT.pinta(q, "#6B4E3A", .20 * liso(.1, -.5, F.N[:, 2]) * liso(-.2, .7, n) * (np.abs(F.x) > J["LeftHand"][0]))      # palma de quem lavra
    return q


# ==========================================================================
# Bolsa e aguilhada: o desenho é o de Props; aqui mudam a cor, o brilho e o que faltava de matéria
# ==========================================================================
CORES_PROP = dict(encerado=dict(base="#40291C", crista="#77523A", vale="#1C120D", pergaminho="#D2C09A"),
                  zambujeiro=dict(base="#66492F", crista="#987148", vale="#2F2115", pega="#8A6238"),
                  ferro=dict(base="#55514C", crista="#8E8A83", vale="#2B2826", terra="#8B775C"))


def _com_cores(PR, f):
    velho = PR._cores
    d = velho()
    for k, v in CORES_PROP.items():
        d[k] = {**d[k], **v}
    PR._cores = lambda: d
    try:
        return f()
    finally:
        PR._cores = velho


def prop(nm, F, c):
    import props as PR
    if nm == "bolsa":
        c = dict(c, texel=9.)                                 # sem a trama do pano encerado: agora é couro
    cor, rug, met, h = _com_cores(PR, lambda: getattr(PR, "pintor_" + nm)(c))
    q = PT.saida(cor, rug, h, met)
    q = bolsa(F, c, q, PR) if nm == "bolsa" else aguilhada(F, c, q, PR)
    ao = .45 * F.perto + .55 * F.longe
    q["cor"] = PT.mix(q["cor"], q["cor"] * .42, np.clip(1 - ao, 0, 1) * .55)
    return q


def bolsa(F, c, q, PR):
    """Couro escuro: poro, vinco e lustro da mão; quina raspada até à flor clara. A costura e as rachas são de Props."""
    L, le = c["loc"].astype(np.float32), F.leve
    m = c["mat"] == "encerado"
    x, z = L[:, 0], L[:, 2]
    a, b = PR.BOLSA[0] / 2, PR.BOLSA[1] / 2
    n1, n2, n3 = PT.ruido(L, 45, 1601, 2), PT.ruido(L, 12, 1602, 3, texel=F.passo), PT.ruido(L, 3.2, 1603, 2, texel=F.passo)
    t = 0 * x
    if not le:
        d1, d2, val = T.voronoi3(L.astype(np.float64), 2.1, 1604)      # poro do couro
        po = liso(.16, .02, d2 - d1)
        q["cor"] = np.where(m[:, None], q["cor"] * (1 + .14 * (val - .5) - .30 * po)[:, None], q["cor"])
        q["h"] = np.where(m, q["h"] - .16 * po, q["h"])
        vi = np.exp(-(PT.ruido(np.c_[x + 5 * n2, z], 15, 1605, 2, (2.2, 1)) / .07) ** 2) * liso(-.1, .5, n1 + .3 * n2)
        q["cor"] = np.where(m[:, None], q["cor"] * (1 - .40 * vi)[:, None], q["cor"])
        q["h"] = np.where(m, q["h"] - .35 * vi, q["h"])
        t = vi
    be = np.minimum(a - np.abs(x), b - np.abs(z))
    ra = liso(5.5 if not le else 9, .5, be + 1.8 * n2) * liso(-.8, .4, n1 + .5 * n2) * m      # quina
    PT.pinta(q, "#9A6E4A", .60 * ra)
    lu = np.exp(-((x + 5) / 34) ** 2 - ((z - 6) / 26) ** 2) * m      # onde a palma pousa
    PT.pinta(q, "#5C3B27", .35 * lu)
    r = .56 + .07 * n1 + .05 * n2 - .16 * lu + .12 * ra + .08 * t
    q["rug"] = np.where(m, np.clip(.35 * q["rug"] + .65 * r, .38, .85), q["rug"])
    return q


def aguilhada(F, c, q, PR):
    L, le, zona = c["loc"].astype(np.float32), F.leve, c["zona"]
    S = L[:, 2] + PR.ORIGEM_S
    w = c["mat"] == "zambujeiro"
    n1, n2, n3 = PT.ruido(L, 34, 1611, 3, texel=F.passo), PT.ruido(L, 9, 1612, 3, texel=F.passo), PT.ruido(L, 3., 1613, 2, texel=F.passo)
    pg = np.zeros(len(F), np.float32)
    for p0, p1 in PR.PEGAS_LISAS:
        pg = np.maximum(pg, liso(p0 - 35, p0 + 25, S + 14 * n1) * liso(p1 + 35, p1 - 25, S + 14 * n1))
    pg = pg * w
    # pega: polida e mais clara no meio; o sebo escurece as duas beiras dela
    PT.pinta(q, "#A67A49", .30 * pg * liso(-.7, .6, n1))
    bo = np.exp(-((pg - .35) / .22) ** 2) * w
    q["cor"] = q["cor"] * (1 - .22 * bo)[:, None]
    q["rug"] = np.where(w, np.clip(q["rug"] + .10 * (1 - pg) - .10 * pg, .28, .92), q["rug"])
    q["h"] = np.where(w, q["h"] * (1.35 - .75 * pg), q["h"])
    # ferro: ferrugem seca, fosca e sem metal, presa no fundo da batida; o gume e a ponta ficam limpos
    fe = ~w
    if fe.any():
        ZN = PR.ZONAS
        yy = L[:, 1]
        gume = liso(20, 7, S - (9.0 * (yy / 46) ** 2 + 4.5 * (yy / 46)) + 3 * n2) * (S < 60)
        limpo = np.maximum(gume, liso(1826, 1842, S))
        a = q["h"] - np.median(q["h"][fe])
        me = q["met"] > .4
        fu = liso(-.05, .42, (.75 * n1 + .45 * n2 + .18 * n3 if not le else 1.0 * n1) - .30 * a + .22 * (zona == ZN["alvado"]) + .10) * (1 - limpo) * fe * me
        fc = PT.mix(np.broadcast_to(lin("#4A2E22"), (len(F), 3)), lin("#70482F"), liso(-.4, .8, n2 + .5 * n3))
        q["cor"] = PT.mix(q["cor"], fc, .80 * fu)
        q["met"], q["rug"] = q["met"] * (1 - .92 * fu), q["rug"] + (.93 - q["rug"]) * fu
        q["h"] = q["h"] + fu * (.25 + .22 * n3)
        PT.pinta(q, "#CBC7BD", .62 * liso(9, 3, S - (9.0 * (yy / 46) ** 2 + 4.5 * (yy / 46)) + 1.5 * n2) * (S < 60) * fe)
        if not le:                                            # riscos da pedra de amolar, a sair do gume
            ri = PT.ruido(np.c_[yy + .15 * S, S], 1.6, 1614, 1, (1, 16)) * gume * fe
            q["cor"], q["h"] = q["cor"] * (1 + .10 * ri)[:, None], q["h"] + .12 * ri
    return q


# ==========================================================================
def peca(nm, F):
    if nm in ("lenco", "lenco_beira", "lenco_avesso"):
        return lenco(F, nm)
    if nm == "vestido_saia":
        return saia(F, nm)
    if nm in ("vestido_corpo", "vestido_cintura"):
        return corpete(F, nm)
    if nm[:5] == "manga" or nm[:4] == "rolo":
        return manga(F, nm)
    if nm == "saia_avesso":
        q = la_azul(F, np.full(len(F), -.15, np.float32), 0., True)
        PT.pinta(q, AZUL["lama"], .50 * liso(160, 95, F.z + 22 * PT.ruido(F.P, 40, 1701, 3, texel=F.passo)))
        return q
    if nm[:4] == "meia":
        return la_azul(F, np.clip(_cor_do_modelador(F), -.6, 0), 0., True)
    if nm[:5] == "touca" or nm == "gola":
        return linho(F, nm)
    if nm == "cinto":
        return cinto(F, nm)
    if nm[:6] == "sapato":
        return tamanco(F, nm)
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        q = PT.olho(F, np.array(c) - [0, 0, .6], r, "#5C564E", (-.27, .20))
        q["cor"] = q["cor"] * .90
        return q
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "sobrancelha"):
        return pelo(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .7, .95)
    for x in np.unique(s):
        k = s == x
        if x.split("__")[0] != "azul":
            continue
        G = F.so(k)
        r = la_azul(G, np.full(len(G), -.3, np.float32), 0., True)
        for a in q:
            q[a][k] = r[a]
    return q
