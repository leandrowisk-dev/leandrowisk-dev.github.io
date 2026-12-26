"""Garcia Barreiro: que superfície vai em cada peça e onde o ofício e a arca gastaram. Os pintores comuns estão em
../camponeses/comum/pintura.py; o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele.

    python3 personagens/garcia-barreiro/materiais.py mascara cheia|leve                    o que se pode tingir: *_mascara.png aqui na pasta
    ... materiais.py variar cheia|leve GIBAO CALCA TOUCA FERRO SAIDA.jpg                    o mapa de cor já tingido (nomes em TONS)
"""
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    _r = pathlib.Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(_r / "camponeses"), str(_r.parent / "estudio"), str(_r / "garcia-barreiro")]

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "garcia-barreiro"
ARMAS = ("chuco", "faixa_ponta_1", "faixa_ponta_2")           # andam soltas do corpo: não deixam sombra assada no pano


QUALI = {"leve": dict(cor=91, normal=88, orm=86)}             # com folga para sete ações até 1,2 MB
CENTRO_X, SOBE, LARGURA = -.05, .04, 1.55
PREVIEW = 24
TPOSE = ((0, -.05, .88), 2.05)
CLOSES = [("rosto, touca e gorro", 14, 2, (0, -.10, 1.62), .42, ""), ("gorro: martelado, mossas e ferrugem", 40, 26, (0, -.05, 1.75), .34, ""), ("peito: costura funda, laços, faixa, remendo", 10, 8, (0, -.18, 1.22), .60, ""), ("costas", 190, 12, (0, .10, 1.24), .72, ""),
          ("ombro e ferro do chuço, de cima", -30, 42, (-.10, -.05, 1.44), .62, ""), ("cotovelo, remendo e punho", 238, 10, (-.30, .02, 1.16), .46, ""), ("nó da faixa, barra com barro e abertura", 30, 8, (.05, -.10, .82), .62, ""), ("calça e sapatos", 20, 8, (0, -.10, .28), .74, "")]
CLOSES_LEVE = CLOSES
CY, ZB, X_PUNHO, X_OM = -30., 640., 712., 226.
Z_OLHO, Z_BOCA, Z_QUEIXO = 1675.7, 1608.5, 1556.
LACOS = (1425., 1345., 1265., 1110., 1030., 950.)
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

# linho cru velho: um nada mais cinzento do que o design (#B7A784), que com a luz quente do estúdio puxava a amarelo
GIBAO = dict(base="#B0A186", crista="#C2B598", vale="#64543D", encardido="#77644C", avesso="#5C5141", barro="#987C61", lama="#6A523E", gasto="#CDC3AD")
# o design (#8B5560) lia-se rosa: no mapa vai o tom fundo, sem subir a claridade. Mais velho e apagado do que o do Egas (#602333)
FAIXA = dict(base="#5E2D31", crista="#713F40", vale="#2C1416", gasto="#714B47", ourela="#B8A68A", suja="#8A7A62")
LINHO = dict(base="#C2B8A0", crista="#D3CAB5", vale="#7D7259", sujo="#9A8A6E")
BUREL = dict(base="#5F5447", crista="#7C6E5F", vale="#312A23", gasto="#8B7D6B")
REMENDO = dict(base="#6B5D4E", crista="#87786A", vale="#372F27")
COURO = dict(base="#573E2D", quina="#83614A", vinco="#2A1C13")
FERRO = dict(base="#6F6C66", crista="#928E85", vale="#3C3935", ferrugem="#6B432E", ferrugem_v="#42281C", ferrugem_c="#805335")
PELE, SOL = "#B88B6E", "#9C694D"

# o que o jogo pode tingir: a cor a que cada peça chega (design.md, secção 6). O fator é alvo / base, por canal, em cor LINEAR
ALVOS = {"gibao": (GIBAO["base"], {"cru": GIBAO["base"], "ferrugem": "#87674F", "castanho": "#705C45", "cinza": "#8A867D"}),
         "calca": (BUREL["base"], {"burel": BUREL["base"], "ruiva": "#614A3B", "cinza_clara": "#7C7264"}),
         "touca": (LINHO["base"], {"crua": LINHO["base"], "castanha": "#8B7152", "cinza": "#928E85"}),
         "ferro": (FERRO["base"], {"limpo": FERRO["base"], "velho": "#575149"})}
TONS = {k: {n: tuple(np.round(lin(c) / lin(b), 2).tolist()) for n, c in v.items()} for k, (b, v) in ALVOS.items()}

I = {}


def preparar(info, versao):
    I.clear()
    d = MT._pasta_base(SLUG, versao)
    I.update(info, versao=versao, p=info["paleta"], pasta=d, campos=dict(np.load(d / "campos.npz")))
    z = np.load(d / "pontos.npz")
    I["P"], I["peca"] = z["P"], z["peca"]


def poses_de_oclusao(PZ, c):
    """Nenhuma pose a mais: a T-pose já abre a axila. De caminho guarda, ponto a ponto do atlas, o que a pintura precisa do modelo (a que
    distância está a costura do canal, a altura das pregas, a coordenada dos remendos, o través da faixa) e as poses de prova, para as fotos."""
    import json
    versao = sys.argv[3]
    d = MT._pasta_base(SLUG, versao)
    z, info = np.load(d / "pontos.npz"), json.loads((d / "info.json").read_text(encoding="utf-8"))
    P, pe = z["P"].astype(float) / 1000, z["peca"]
    r = {}
    for nm, f in _campos(c, versao == "leve").items():
        k = pe == info["pecas"].index(nm)
        r.update({f"{nm}|{a}": np.asarray(v, np.float32) for a, v in f(P[k]).items()})
    np.savez(d / "campos.npz", **r)
    if versao == "cheia":
        np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, g in PZ.POSES.items() for o, b in g(c)[0].basis.items()})
    return []


def _campos(c, leve):
    """{peça: função(P em metros) -> campos}. O desenho do canal é o da `gibao.Tinta`, para o escuro cair no vale da malha."""
    import gibao as GB
    import pecas as PE
    from comum import malha as M
    from scipy.spatial import cKDTree
    t = c.tronco
    k = PE.cores(c, "gibao")
    co = {"encardido": k["encardido"], "barro": k["barro"], "burel": PE.cores(c, "burel"), "linho": lin("#C9BFA6")}

    class Le(GB.Tinta):
        """Corre a tinta do modelador e fica com o que ela mede, em vez da cor."""
        def _pano(self, P, dist, larg, corre, meio, suj, bar):
            self.f = dict(d=dist * 1000, larg=larg * 1000, corre=corre * 1000, meio=meio, suj=suj, bar=bar)
            return np.zeros((len(P), 3)), 0 * P[:, 0]

        def _remendo(self, P, cor, rel, u, v, a, b, onde, torto=0.):
            u, v = u + torto * v, v - torto * .6 * u
            self.f.update(ru=u * 1000, rv=v * 1000, onde=onde)
            return cor, rel
    ti = Le(t, k, co, leve)

    def tronco(P):
        ti.tronco(P)
        r = [np.concatenate(a) for a in zip(*(junto(P[i:i + 200000]) for i in range(0, len(P), 200000)))]
        can, amp, kdo, dc, dg, sob, falta, L = r
        larg = L * GB.KD
        suj = .62 * liso(.050, .004, dg) + .34 * liso(.10, .02, dc) * liso(1.44, 1.36, P[:, 2]) + .22 * sob
        do, fi = (h * kdo * 1000 for h in t.pregas(P))
        f = dict(ti.f, d=np.abs(can - np.round(can)) * larg * 1000, larg=larg * 1000, meio=.25 + .75 * np.clip(amp / GB.ALM, 0, 1), suj=suj)
        return dict(f, do=do, fina=fi, dc=dc * 1000, dg=dg * 1000, sob=sob, falta=falta * 1000, can=can)

    volta = np.ptp(ti.can) + 1e-9
    L_ = np.linalg.norm(ti.G, axis=1)

    def junto(P):
        """A tinta do modelador lê o ponto mais próximo da grade dela: onde o canal inclina, a costura saía em degraus de 6 mm. Aqui ajusta-se um
        plano às doze vizinhas."""
        h, j = ti.kd.query(P, k=12)
        w = np.exp(-(h / (.75 * h[:, 5:6] + 1e-6)) ** 2)
        q = ti.can[j]
        q = q - np.where(np.abs(q - q[:, :1]) > volta / 2, np.sign(q - q[:, :1]) * np.round(volta), 0)      # a volta fecha
        w = w * (np.abs(q - q[:, :1]) < .8)                  # no alto do ombro, os canais da frente não se misturam com os das costas
        w /= w.sum(1, keepdims=True)
        A = np.concatenate([np.ones((*j.shape, 1)), (ti.V[j] - P[:, None]) * 100], 2)
        M_ = np.einsum("nk,nka,nkb->nab", w, A, A) + np.diag([1e-9, 1e-3, 1e-3, 1e-3])
        a = np.linalg.solve(M_, np.einsum("nk,nka,nk->na", w, A, q - q[:, :1])[..., None])[:, 0, 0]
        a = np.clip(a, -.5, .5)
        return [q[:, 0] + a] + [(w * v[j]).sum(1) for v in (ti.amp, ti.kdo, ti.dc, ti.dg, ti.sob, ti.falta, L_)]

    def manga(lado):
        def f(P):
            ti.f = {}
            ti.manga(lado)(P, None)
            e, s = c.junta["LeftForeArm"][0], 1 if lado == "Left" else -1
            fi = np.arctan2(P[:, 1] - t.j[1], P[:, 2] - t.j[2])
            do, fina = GB.altura_manga(abs(P[:, 0]), fi, e, s)
            return dict(ti.f, do=do * 1000, fina=fina * 1000, fi=fi, e=0 * fi + e * 1000)
        return f

    def gola(P):
        ti.gola(P, None)
        return ti.f
    # a faixa: a mesma linha média e o mesmo través de `pecas.faixa`
    n = 26 if leve else 46
    Q = M.reamostrar(np.roll(t.fx, -int(np.linalg.norm(t.fx - PE.NO, axis=1).argmin()), 0), n=n, fechada=True)
    N = np.array([M.perto(t.base, q)[1] for q in Q])
    for _ in range(4):
        N = M.unit(N + .5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)))
    L = M.unit(np.cross(N, M.unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))))
    Qd = M.reamostrar(Q, n=900, fechada=True)
    Ld = M.unit(np.stack([np.interp(np.arange(900) / 900, np.arange(n + 1) / n, np.r_[L[:, a], L[0, a]]) for a in range(3)], 1))
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Qd, axis=0), axis=1))]
    Td = M.unit(np.roll(Qd, -1, 0) - np.roll(Qd, 1, 0))
    kq = cKDTree(Qd)

    def faixa(P):
        i = kq.query(P)[1]
        w = t.larg_faixa(Qd[i])
        g = lambda p, r: np.exp(-(np.linalg.norm(Qd[i] - p, axis=1) / r) ** 2)  # noqa: E731
        return dict(x=((P - Qd[i]) * Ld[i]).sum(1) * 1000, w=w * 1000, s=(s_[i] + ((P - Qd[i]) * Td[i]).sum(1)) * 1000, no=g(PE.NO, .13), om=g(np.array([-.136, 0, 1.485]), .11))
    r = {"gibao_corpo": tronco, "gibao_beira": tronco, "manga_E": manga("Left"), "manga_D": manga("Right"), "gibao_gola": gola, "faixa": faixa}
    return r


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


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha, 0 a `larg` mm: ali o fio, que segue a UV, não casa com o do outro lado."""
    d = _beira(F)
    return liso(larg if not F.leve else 2.2 * larg, .5, d).astype(np.float32)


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


def _sem_fio(q, liso_, w):
    for a in ("cor", "rug", "h"):
        t = w[:, None] if a == "cor" else w
        q[a] = q[a] * (1 - t) + liso_[a] * t
    return q


def _tapa(q, k):
    """O que fica por cima do pano (barro, remendo, linha) não muda de cor com ele: ver `mascara`."""
    q["tapa"] = np.maximum(q.get("tapa", 0), np.clip(k, 0, 1))


def _molha(q, k):
    q["cor"] = q["cor"] * (1 - np.asarray(k))[:, None]


# ==========================================================================
# Gibão: linho grosso acolchoado
# ==========================================================================
def gibao(F, nm):
    """O volume lê-se na cor: fundo escuro e estreito na costura, encosta a meio tom, alto claro e gasto. O pano repuxa em cada ponto da linha
    e o enchimento está encaroçado: é o que o tira do plástico."""
    c = _medidas(F)
    x, y, z = F.P.T
    ax, le = np.abs(x), F.leve
    X = F.P.astype(np.float32) @ BURACO
    b, v, cr = _pal(GIBAO, "base", "vale", "crista")
    r1, r2, r3 = PT.ruido(X, 130, 4001, 2), PT.ruido(X, 42, 4002, 3, texel=F.passo), PT.ruido(X, 13, 4003, 3, texel=F.passo)
    # que almofada é esta, para cada uma ter o seu enchimento
    ca = c.can if hasattr(c, "can") else c.fi * 12 / (2 * np.pi) + 60 * (x > 0) if hasattr(c, "fi") else np.arctan2(x, -y - 26) * 16 / (2 * np.pi) + 140
    al, lado = np.floor(ca), np.where(np.remainder(ca, 1) < .5, 0., 1.)
    A = np.c_[c.corre, 37. * al]
    cheio = PT.ruido(A, 46, 4004, 2, (1.5, 1), F.passo)       # caroços do enchimento, ao comprido da almofada
    f_ = np.clip(c.d / np.maximum(c.larg / 2, 1), 0, 1)
    vol = np.sin(np.pi / 2 * f_) ** .62
    am = np.clip((c.meio - .25) / .75, 0, 1)
    fo = .35 + .65 * am
    su = np.exp(-(c.d / (2.4 if not le else 4.4)) ** 2)       # a linha da costura
    en = np.exp(-(c.d / (7.5 if not le else 9.)) ** 2)       # a encosta
    fu_ = np.clip(.80 + .55 * PT.ruido(np.c_[c.corre, 71. * al + 29. * lado], 60, 4007, 2, None, F.passo), .35, 1.1)      # funda aqui, folgada ali: por igual lia-se risca tecida
    if le:
        F.h0 = .50 * F.h0
    do = np.clip(c.do / 7.5 + c.fina / (1.3 if not le else 4.), -1, 1) if hasattr(c, "do") else 0 * c.d
    f = (.55 * liso(.30, .90, f_) * (1 + .5 * cheio) + .10 * r2 - .20) * fo - (1.0 if not le else .44) * su * fo * fu_ - (.24 if not le else .06) * en * fo
    f = f + np.where(do < 0, .42 * do, .25 * do)
    q = PT.linho(F, b, v, cr, np.clip(f, -1.1, 1.).astype(np.float32), .93, 1.6, .85)
    q["cor"] = q["cor"] * (1 + .055 * (PT._h(al, 7, 3) - .5) + .035 * r1 + (.05 if not le else .08) * cheio * vol)[:, None]
    q["h"] = q["h"] + (1.0 if not le else 1.8) * cheio * vol * fo
    # o pano franze à volta do ponto: rugas curtas, através da costura
    G = np.c_[c.corre, 53. * al + 23. * lado + .10 * c.d]
    ru = PT.ruido(G, 6.2 if not le else 17, 4005, 2, None, F.passo) * np.exp(-(c.d / (9. if not le else 14)) ** 2) * (1 - .5 * su) * fo
    q["cor"], q["h"] = q["cor"] * (1 + (.15 if not le else .12) * ru)[:, None], q["h"] + (.55 if not le else 1.) * ru
    if not le:
        am2 = PT.ruido(np.c_[c.corre + .35 * c.d, 41. * al], 15, 4006, 2, (1, 1), F.passo)      # vinco de amarrotado, a atravessar a almofada
        vi = np.exp(-(am2 / .10) ** 2) * liso(.0, .5, r2 + .3) * liso(.25, .7, f_)
        q["cor"], q["h"] = q["cor"] * (1 - .11 * vi)[:, None], q["h"] - .45 * vi
        pt = np.exp(-(c.d / 1.0) ** 2) * liso(-.2, .3, np.sin(2 * np.pi * c.corre / 8.5))      # o ponto, no fundo da costura
        PT.pinta(q, "#9C8D72", .60 * pt * fo)
        q["h"] = q["h"] + .5 * pt
    # alto da almofada: roçado, mais claro, nos ombros, no peito e onde o cotovelo passa
    uso = liso(.55, 1., f_) * liso(-.5, .6, r2 + .5 * r3) * (.45 + .55 * liso(1330, 1450, z))
    q["cor"] = PT.mix(q["cor"], lin(GIBAO["gasto"]), .34 * uso)
    # encardido: gordo e desigual na gola, nos punhos, no sovaco e debaixo da faixa; escorre para a costura
    sj = np.clip(c.suj * (1.05 + .42 * r2 + .28 * r3) * (1 - .22 * vol) + .10 * liso(.1, .8, r1) * (1 - vol), 0, .92)
    if nm[:5] == "manga":
        sj = np.maximum(sj, .72 * liso(X_PUNHO - 48, X_PUNHO - 6, ax) * (.9 + .4 * r3))
    if nm == "gibao_gola":
        sj = np.clip(sj * 1.15 + .35 * liso(.0, 1., c.corre / 45) * (.8 + .4 * r2), 0, .92)      # a volta de cima, onde o pescoço roça
    PT.pinta(q, GIBAO["encardido"], .94 * sj)
    q["rug"] = q["rug"] - .05 * sj
    ag = np.exp(-((r1 + .35 * r2 - .15) / .055) ** 2) * liso(1250, 900, z)      # orla de água que secou
    _molha(q, .09 * ag)
    if nm in ("gibao_corpo", "gibao_beira"):
        _tronco(F, q, c, f_, r2, r3)
    if nm[:5] == "manga":
        s_ = _linha(F, ax - X_OM - 1, 2.0) + .8 * _linha(F, ax - X_PUNHO + 14, 1.6, 2.6)
        _molha(q, np.clip(.22 * s_, 0, .4))
        q["h"] = q["h"] - .9 * s_
        pu = liso(4.5 if not le else 8, .5, X_PUNHO - ax + 2.5 * r3) * liso(-.5, .4, r2)
        PT.pinta(q, GIBAO["gasto"], .40 * pu)
    if hasattr(c, "ru"):
        _remendo(F, q, c, *((35., 42.5) if nm[:5] != "manga" else (45., 35.)), r3)
    return q


def _tronco(F, q, c, f_, r2, r3):
    """Abertura, costuras de montar, laços da leve e o barro do ofício."""
    x, y, z = F.P.T
    ax, le = np.abs(x), F.leve
    fr = (y < CY).astype(np.float32)
    ab = _linha(F, x, 2.8, 3.4) * fr * liso(885, 895, z)
    _molha(q, .74 * ab)
    q["h"] = q["h"] - 1.2 * ab
    for s, w, k in ((c.dc - 1.5, 2.2, .24 * (z > 1330)), (z - ZB - 16, 1.8, .32)):
        s_ = _linha(F, s, w)
        _molha(q, k * s_)
        q["h"] = q["h"] - 1.0 * s_ * (np.asarray(k) > 0)
    if le:                                                    # os laços da leve são tinta: nó e duas pontas
        k = np.zeros(len(F), np.float32)
        for zl in LACOS:
            k = np.maximum(k, liso(1.15, .8, np.maximum(ax / 15, np.abs(z - zl) / 5.5)))
            k = np.maximum(k, .8 * liso(1.2, .7, np.maximum(np.abs(ax - 5 - .22 * (zl - z)) / 4.5, np.abs(z - zl + 22) / 22)))
        PT.pinta(q, LINHO["base"], .85 * k * fr)
        _tapa(q, k * fr)
    # barro: claro e seco até ~120 da barra, em línguas; escuro na aresta; salpicos; e onde ele limpa as mãos, na anca
    X = F.P.astype(np.float32) @ BURACO
    a = np.arctan2(x, -(y - CY)) * 230
    d = z - ZB
    on = PT.ruido(np.c_[a, 0 * a], 85, 4011, 3)
    ln = 74 + 30 * on + 12 * r2 + 7 * r3 + 12 * (1 - f_)      # sobe mais pela costura
    po = liso(ln + 26, ln - 48, d) * np.clip(.74 + .30 * r2 + .26 * r3, 0, 1)
    te = liso(26 + 16 * on + 8 * r3, 2, d) * np.clip(.75 + .4 * r3, 0, 1)
    risco = PT.ruido(np.c_[a, z], 9 if not le else 20, 4012, 2, (1, 6), F.passo)
    li = np.exp(-(((ax - 142) / 46) ** 2 + ((z - 846) / 62) ** 2) ** 1.5) * fr * liso(-.15, .7, risco + .55 * r2) * liso(.15, .6, f_)
    PT.pinta(q, GIBAO["barro"], np.clip(.80 * po + .42 * li, 0, .86))
    PT.pinta(q, GIBAO["lama"], .66 * te)
    if not le:
        d1, _, v2 = T.voronoi3(F.P.astype(np.float64), 24., 4013)
        sp = liso(.15, .08, d1 / (.35 + v2)) * (v2 > .55) * liso(230, 70, d)
        PT.pinta(q, GIBAO["lama"], .50 * sp)
        te = np.maximum(te, .6 * sp)
        q["h"] = q["h"] + .35 * po * PT.ruido(X, 5, 4014, 2) + .3 * te
    q["rug"] = q["rug"] + (.98 - q["rug"]) * np.clip(po + te + li, 0, 1)
    if F.peca == "gibao_beira":
        _molha(q, np.full(len(F), .16))
    _tapa(q, .80 * po + .66 * te + .42 * li)


def _remendo(F, q, c, a, b, r3):
    """Retalho da mesma lã da calça, cosido à vista com linha crua."""
    le = F.leve
    u, v = c.ru + 1.3 * r3, c.rv
    k = liso(1.015, .98, np.maximum(np.abs(u) / a, np.abs(v) / b)) * c.onde
    if not k.any() and not (c.onde > 0).any():
        return
    b_, va, cr = _pal(REMENDO, "base", "vale", "crista")
    n = PT.ruido(np.c_[u, v], 2.6 if not le else 12, 4021, 1, (1, 5)) + PT.ruido(np.c_[u, v], 2.6 if not le else 12, 4022, 1, (5, 1))
    pano = PT.mix(np.broadcast_to(b_, (len(F), 3)), cr, np.clip(.25 + .30 * n + .3 * r3, 0, 1))
    pano = pano * (1 - .22 * (1 - np.clip(c.d / 9, 0, 1)))[:, None]      # a costura de baixo ainda se sente
    q["cor"] = PT.mix(q["cor"], pano, k)
    q["rug"] = q["rug"] * (1 - k) + .95 * k
    sai = np.minimum(a - np.abs(u), b - np.abs(v))
    som = _linha(F, sai + 1.6, 1.9) * (sai < 1.5) * c.onde
    _molha(q, .55 * som)
    q["h"] = q["h"] * (1 - .5 * k) + 1.0 * k
    co = np.where(a - np.abs(u) < b - np.abs(v), v, u)
    if not le:
        pt = liso(4.4, 3.4, np.abs(sai - 1.2)) * liso(.25, .55, np.sin(2 * np.pi * (co + .3 * sai) / 9.5)) * c.onde
        PT.pinta(q, LINHO["base"], .88 * pt)
        q["h"] = q["h"] + .6 * pt
        k = np.maximum(k, pt)
    else:
        PT.pinta(q, LINHO["base"], .40 * _linha(F, sai, 3.2) * c.onde * liso(-.4, .4, np.sin(2 * np.pi * co / 24)))
    _tapa(q, k)


# ==========================================================================
# Faixa: lã vinho, velha
# ==========================================================================
def la_vinho(F, f, uso, corte, avesso=False):
    b, v, c = _pal(FAIXA, "base", "vale", "crista")
    if avesso:
        b, v, c = b * .6, v * .6, b * .8
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    q = PT.pano(F, b, v, c, 2.1, "sarja", .95, .125, .34, .045, "caban", 230, f, dob=.92, k_foto=1.2)
    q = _sem_fio(q, PT.pano(F, b, v, c, 2.1, "sarja", .95, 0., 0., .045, None, 230, f, dob=.92, k_foto=0.), corte)
    n1, n2, n3 = PT.ruido(X, 90, 4101, 2), PT.ruido(X, 28, 4102, 3, texel=F.passo), PT.ruido(X, 9, 4103, 2, texel=F.passo)
    q["cor"] = q["cor"] * (1 + np.clip(.6 * n1 + .5 * n2, -1, 1)[:, None] * np.float32([.05, .02, -.05]))      # a tinta saiu desigual
    uso = np.clip(uso * (1 + .5 * n2 + .3 * n3), 0, 1)
    if not le:
        fio = (1 - corte) * PT.ruido(np.c_[F.u, F.v], 2.5, 4104, 1, (1, 11))
        q["cor"], q["h"] = q["cor"] * (1 + .075 * fio)[:, None], q["h"] + .12 * fio
        q = PT.encarocada(F, q, c * 1.08, np.clip(.08 + .7 * uso, 0, 1), 7., 4105)
        uso = uso * np.clip(.75 + .5 * fio, 0, 1.3)
    q["cor"] = PT.mix(q["cor"], lin(FAIXA["gasto"]), np.clip(.70 * uso, 0, .75))
    return q


def faixa(F, nm):
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    r2, r3 = PT.ruido(X, 34, 4111, 3, texel=F.passo), PT.ruido(X, 11, 4112, 3, texel=F.passo)
    k = 1. if not le else 1.25
    if nm == "faixa":
        c = _medidas(F)
        q_ = np.clip(c.x / c.w, -1.05, 1.05)
        jn = np.clip(c.no + .75 * c.om, 0, 1)
        o_ = .5 - .5 * np.cos(np.pi * (q_ * 2.65 + .35))      # as pregas ao comprido da malha
        pr = PT.ruido(np.c_[c.x, c.s], 13 if not le else 22, 4113, 2, (1, 9), F.passo)      # vincos moles, ao comprido
        f = np.clip(1.5 * (o_ - .52) * (.22 + .85 * jn) + .30 * pr + .14 * r2, -1.1, 1)
        be = c.w * (1 - np.abs(q_)) if not le else _beira(F) - 3.5
        al = c.s
        uso = .20 + .55 * c.om + .30 * liso(.1, .8, f)
        dobra = np.exp(-(np.abs(np.remainder(c.s + 90, 260) - 130) / (1.6 if not le else 4)) ** 2) * liso(-.6, .4, r2)      # vinco de guardada na arca
    elif nm == "faixa_no":
        f = np.clip(PT.dobra(F, *_pal(I["p"]["faixa"], "base", "vale", "crista")) + .45 * PT.ruido(X, 12, 4114, 1), -1.1, .8)
        be, al, uso, dobra = np.full(len(F), 99.), x, .25 * np.ones(len(F)), 0 * x
    else:
        be = z - z.min() + 1.5 * r3
        L = np.ptp(z)
        pr = PT.ruido(np.c_[F.u, F.v], 13 if not le else 20, 4115, 2, (1, 12), F.passo)
        f = np.clip(.75 * pr - .55 * liso(L - 45, L, z - z.min()) + .15 * r2, -1.1, 1)
        al, uso, dobra = y, .15 + .5 * liso(70, 10, be), 0 * x
        be = np.where(be < 17, be, 99.)
    q = la_vinho(F, f.astype(np.float32), uso, _corte(F, 4.) if nm != "faixa_no" else np.ones(len(F), np.float32))
    _molha(q, .22 * dobra)
    ou = liso(16.4, 15.2, be) if not le else liso(14., 10.5, be)             # ourela crua, encardida, com um fio vinho ao meio
    co = PT.mix(lin(FAIXA["ourela"]) * np.ones((len(F), 1)), lin(FAIXA["suja"]), np.clip(.34 + .45 * r2 + .30 * r3, 0, .85))
    if not le:
        tr = np.sin(al * 2 * np.pi / 3.4) * .10 + .08 * PT.ruido(np.c_[al, be], 2.4, 4116, 1, (6, 1))
        co = co * (1 + tr)[:, None]
        co = PT.mix(co, lin(FAIXA["base"]), .72 * np.exp(-((be - 7.8) / 1.0) ** 2) * liso(-.9, -.2, r3 + .3 * r2))
    q["cor"] = PT.mix(q["cor"], co * (.70 + .30 * liso(-.8, .3, f))[:, None], ou)
    q["rug"] = q["rug"] * (1 - ou) + .92 * ou
    _molha(q, .42 * np.exp(-((be - 16.6 * k) / (1.2 if not le else 3.)) ** 2) / (1 if not le else 1.4) + .30 * np.exp(-(be / 1.6) ** 2) * (nm == "faixa"))
    q["h"] = q["h"] + .5 * ou + 1.2 * f * (nm != "faixa_no") * (1 if not le else 1.5)
    if nm[:11] == "faixa_ponta" and not le:                   # as pontas desfiam
        fr = PT.ruido(np.c_[F.u, F.v], 2.2, 4117, 1, (1, 14))
        q["cor"] = q["cor"] * (1 - .45 * liso(9, 3, z - z.min()) * liso(.1, .6, fr))[:, None]
    _molha(q, .20 * liso(.35, .95, 1 - F.perto))
    return q


# ==========================================================================
# Linho fino, lã da calça, couro
# ==========================================================================
def linho(F, nm):
    import pecas as PE
    x, y, z = F.P.T
    X = F.P.astype(np.float32) @ BURACO
    b, v, c = _pal(LINHO, "base", "vale", "crista")
    r2, r3 = PT.ruido(X, 30, 4201, 3, texel=F.passo), PT.ruido(X, 10, 4202, 3, texel=F.passo)
    f = np.clip(1.15 * PT.dobra(F, *_pal(I["p"]["linho"], "base", "vale", "crista")) + .20 * r2, -1.1, 1)
    q = PT.linho(F, b, v, c, f, .89, 1.4, .75)
    if nm == "touca":
        bo = z - PE.borda_touca(F.P.astype(float) / 1000) * 1000
        am = PT.ruido(np.c_[y + .3 * x, z], 15 if not F.leve else 24, 4203, 2, (1, 2.2), F.passo)
        q["cor"], q["h"] = q["cor"] * (1 + .09 * am)[:, None], q["h"] + .8 * am
        PT.pinta(q, LINHO["sujo"], np.clip(.50 * liso(30, 4, bo) * (.7 + .5 * r2) + .55 * liso(-95, -140, y) * (.8 + .3 * r3) + .30 * liso(1610, 1580, z) * (.8 + .4 * r2), 0, .7))      # suor na testa e à volta da cara
        _molha(q, .30 * _linha(F, bo - 11, 1.3, 2.6))
        q["h"] = q["h"] - .7 * _linha(F, bo - 11, 1.3, 2.6)
    elif nm in ("touca_barra", "atilho"):
        PT.pinta(q, LINHO["sujo"], np.clip(.36 + .35 * r2 + .2 * r3, 0, .72))
    elif nm == "gola":
        PT.pinta(q, LINHO["sujo"], np.clip(.55 + .30 * r2, 0, .8))
    else:                                                     # laços: puídos na ponta
        PT.pinta(q, LINHO["sujo"], np.clip(.30 + .35 * r3, 0, .7))
    return q


def calca(F, nm):
    """Lã grossa sem tingir, fio aberto: mais escura e mais áspera do que a faixa."""
    x, y, z = F.P.T
    a = I["p"]["burel"]
    le = F.leve
    F0 = F.so(np.ones(len(F), bool))
    F0.cv = F.cv0
    f = np.clip(PT.dobra(F0, *_pal(a, "base", "vale", "crista")), -1.1, 1.1)
    F.cores = _pal(BUREL, "base", "vale", "crista")
    X = F.P.astype(np.float32) @ BURACO
    r, r3 = PT.ruido(X, 36, 4301, 3, texel=F.passo), PT.ruido(X, 11, 4302, 2, texel=F.passo)
    q = PT.la_aberta(F, *F.cores, 2.8, .95, np.clip(f + .16 * r, -1.1, 1.1))
    if "boca" in nm or nm == "fundilho":
        _molha(q, np.full(len(F), .42))
        return q
    me = PT.ruido(np.c_[F.u, F.v], 3.4 if not le else 12, 4303, 2, (1, 7), F.passo)
    q["cor"], q["h"] = q["cor"] * (1 + .14 * np.clip(me, -1.2, 1.2))[:, None], q["h"] + .20 * me
    kx, ky, kz = I["junta"]["LeftLeg"]
    ax = np.abs(x)
    co = liso(ky + 25, ky - 30, y) * np.exp(-((z - 640) / 120) ** 2) * np.exp(-((ax - kx) / 45) ** 2)
    jo = np.exp(-((z - kz + 14) / 56) ** 2 - ((ax - kx) / 44) ** 2) * liso(ky + 10, ky - 28, y)
    q = PT.gasto(q, .40 * co * (.8 + .4 * r) + .45 * jo, lin(BUREL["gasto"]), .90)
    # ajoelhado a fazer telha: barro seco no joelho, estalado, mais claro do que o pano
    ba = np.clip(liso(.22, .70, jo + .22 * r + .14 * r3) * (.80 + .25 * r3), 0, 1)
    PT.pinta(q, "#A58B70", .80 * ba)
    if not le:
        e1, e2, _ = T.voronoi3((F.P + 2.5 * np.c_[r3, r, r3]).astype(np.float64), 11., 4304)
        ra = liso(.09, .02, e2 - e1) * liso(.45, .85, ba)
        _molha(q, .32 * ra)
        q["h"] = q["h"] + .35 * ba - .5 * ra
    q["rug"] = q["rug"] + (.98 - q["rug"]) * ba
    cor0 = q["cor"].copy()
    q = PT.poeira(F, q, 80, 200, GIBAO["barro"], .60)
    _tapa(q, np.maximum(.80 * ba, np.clip(np.abs(q["cor"] - cor0).sum(1) / np.maximum(np.abs(lin(GIBAO["barro"]) - cor0).sum(1), 1e-3), 0, 1)))
    return q


def sapato(F, nm):
    x, y, z = F.P.T
    q = PT.couro(F, COURO, .60, quina=.9, tira=nm[:4] == "tira")
    r, r3 = PT.ruido(F.P, 26, 4311, 3, texel=F.passo), PT.ruido(F.P, 7, 4312, 2, texel=F.passo)
    if nm[:4] == "tira":
        return q
    y0 = float(y.min())
    bi = liso(y0 + 62, y0 + 6, y + 10 * r) * (z > 10) * liso(-.7, .4, r + .4 * r3)
    PT.pinta(q, COURO["quina"], .55 * bi)
    q["rug"] = q["rug"] + .12 * bi
    q = PT.terra_no_calcado(F, q, 10., 1.1)
    k = np.clip(liso(46, 10, z + 11 * r) * (.75 + .4 * r3), 0, 1)      # barro da telha agarrado ao canto da sola
    PT.pinta(q, GIBAO["barro"], .80 * k)
    q["rug"] = q["rug"] + (.95 - q["rug"]) * k
    return q


# ==========================================================================
# Pele, olhos, sobrancelha
# ==========================================================================
ROSTO = dict(sobr=1690., boca=(23.5, Z_BOCA), frente=-93., x_orelha=95., labio=(3.2, 5.0), palpebra=6.8, cilio=3.6, cilio_b=4.4, fecha=.40, cor_labio="#9A5E4C", corado="#A9694C", testa="#C09878", frio="#8E6A58", sol=.26)
SOBR = dict(base="#4A3527", ponta="#5F4836", raiz="#2E2119")


def _arco(ax):
    """Altura do meio da sobrancelha (a mesma linha de `pecas.pele`)."""
    u = np.clip((ax - 10.5) / 41.5, 0, 1)
    return Z_OLHO + 12.2 + 2.6 * np.sin(np.pi * (.10 + .74 * u)) - 3.6 * u


def cabeca(F):
    import pecas as PE
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 7) & (z > 1622) & (z < 1660))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .3, c[2] + .4), base=lin(PELE), queimado=lin(SOL), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .32 + .68 * F.longe
    q = PT.rosto(F, M, homem=True)
    n = PT.ruido(F.P, 22, 4401, 3, texel=F.passo)
    fr = liso(-85, -110, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    # barba de três dias: sombra lisa na pele e ponta de pelo solta, sem relevo nenhum
    li = Z_BOCA + 13 + .9 * np.maximum(ax - 28, 0)
    ba = liso(li + 8, li - 12, z + 3 * n) * liso(Z_QUEIXO - 48, Z_QUEIXO - 14, z) * liso(-28, -66, y)
    ba = np.maximum(ba, .62 * g(z, Z_BOCA + 12.5, 6.5) * g(ax, 0, 30) * liso(-114, -128, y))
    ba = np.clip(ba * (1 - .95 * g(ax, 0, 19) * g(z, Z_BOCA, 6.)), 0, 1)
    PT.pinta(q, "#66503F", .56 * ba * (.92 + .16 * n))
    if not F.leve:
        d, _, val = T.voronoi3((F.P * [1, 1, .62]).astype(np.float64), 1.7, 4402)
        PT.pinta(q, "#3E2F26", .34 * liso(.42, .14, d) * (val > .35) * ba * (.5 + .7 * val))
    q["rug"] = q["rug"] + .06 * ba
    L = .8 * g(ax, 6.5 + .05 * (z - 1692), .9 * w) * g(z, Z_OLHO + 16, 7) * fr      # entre os sobrolhos
    L = L + .65 * sum(g(z, zo + dz + (ax - xo - 16) * dz * .12, .75 * w) for dz in (-5.5, -.5, 4)) * liso(xo + 16, xo + 19, ax) * liso(xo + 32, xo + 23, ax)
    L = L + .85 * g(ax - 19 - .42 * (M["nariz"] + 2 - z), 0, 1.8 * w) * liso(Z_BOCA - 3, Z_BOCA + 7, z) * liso(M["nariz"] + 4, M["nariz"] - 7, z) * fr
    L = np.clip(L, 0, 1.2)
    _molha(q, .16 * L)
    q["h"] = q["h"] - .30 * L
    PT.pinta(q, "#8A6353", .34 * g(z - .10 * (ax - xo), zo - 14, 5.5) * g(ax, xo - 1, 14) * fr)      # olheira
    _molha(q, .20 * g(z, Z_OLHO + 15, 8) * fr)                # arcada debaixo do ferro
    PT.boca_entreaberta(F, q, M, "#8A5747")
    fio = PT.ruido(np.c_[ax - .9 * (z - _arco(ax)), z + .5 * ax], 1.6 * (2 if F.leve else 1), 4403, 1, (1, 4))
    if not F.leve:
        so = np.exp(-((z - _arco(ax)) / 3.9) ** 2) * liso(8, 13, ax) * liso(54, 47, ax) * np.clip(.68 + .45 * fio, 0, 1) * .62
    if F.leve:                                                # a órbita, a ~3 mm por ponto: uma sombra só, igual dos dois lados
        PT.pinta(q, "#91644D", .30 * np.exp(-(((ax - xo) / 19) ** 2 + ((z - zo) / 8) ** 2) ** 2) * fr)
        # a testa tem aqui uns três pontos de largura: não cabe um traço. Uma sombra larga centrada na malha une os bocados dela
        so = np.exp(-((z - np.interp(ax, [8, 20, 32, 44, 54], [1691, 1691, 1690.5, 1689, 1687.5])) / 6.8) ** 4) * liso(3, 9, ax) * liso(62, 52, ax)
    PT.pinta(q, SOBR["base"] if not F.leve else "#2A1B12", so * fr)      # mais escura do que se quer: a redução a 512 dilui-a na testa
    _molha(q, .26 * liso(Z_QUEIXO + 2, Z_QUEIXO - 26, z) * liso(-15, -60, y))      # a cara faz sombra no pescoço
    _molha(q, .42 * liso(-7, 3, z - PE.borda_touca(F.P.astype(float) / 1000) * 1000))
    PT.pinta(q, "#6E5644", .24 * liso(1515, 1490, z) * (.8 + .4 * n))      # encardido junto da gola
    q["rug"] = np.clip(q["rug"] + .02, .50, .78)
    return q


def olho(F, nm):
    """Na leve, o buraco da malha tem bicos: fica uma amêndoa igual dos dois lados e o resto é pele."""
    c, r = I["olho"][nm]
    q = PT.olho(F, np.array(c) - [0, 0, .6], r, "#5A4736" if not F.leve else "#4A3828", (-.27, .16) if not F.leve else (-.20, .30))
    q["cor"] = q["cor"] * .90
    if F.leve:
        dx, dz = F.x - c[0] - .6 * np.sign(c[0]), F.z - c[2]
        q["cor"] = np.broadcast_to(lin("#9C8975"), (len(F), 3)) * (1 - .45 * liso(.5, 4., dz))[:, None]
        PT.pinta(q, "#2F1E13", liso(5.8, 4.2, np.hypot(F.x - c[0], dz - .4)))
        k = liso(.78, 1.15, (dx / 10.) ** 2 + ((dz - .4) / 4.0) ** 2)
        pe = np.exp(-((dz - 4.4 + .030 * dx * dx) / 1.5) ** 2)
        PT.pinta(q, "#35231A", .70 * pe * (np.abs(dx) < 11))
        fundo = liso(7, 12, np.hypot(dx, 1.5 * dz))           # o globo está recuado: a beira fica na sombra do buraco e lia-se preta
        PT.pinta(q, lin("#AC7F65") * (1 + .75 * fundo)[:, None], k * (1 - .4 * pe))
        q["rug"] = q["rug"] + (.65 - q["rug"]) * k
    return q


def mao(F, nm):
    """Mãos de telheiro: secas, barro claro na unha e nas pregas."""
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .32, unha="#BE9A80", sujo="#6A4F3B", pelo=("#4F3B29", .16))
    x = np.abs(F.x)
    pu = I["junta"]["LeftHand"][0]
    X = F.P.astype(np.float32) @ BURACO
    r, r2 = PT.ruido(X, 16, 4411, 3, texel=F.passo), PT.ruido(X, 6, 4412, 2, texel=F.passo)
    k = np.clip(liso(.25, .95, r + .35 * r2 + .45 * (1 - F.perto)) * liso(pu + 20, pu + 95, x), 0, 1)
    PT.pinta(q, "#A88E73", .42 * k)
    q["rug"] = q["rug"] + (.86 - q["rug"]) * .7 * k
    return q


# ==========================================================================
# Ferro e freixo: o volume é de Props; aqui a matéria
# ==========================================================================
def _mossas(L, PR):
    """(fundo, beira, relevo, luz): a bacia, a beira levantada e que lado dela olha para cima."""
    G = PR.GORRO
    fu, be, h, lu = (np.zeros(len(L), np.float32) for _ in range(4))
    for g, t, r, prof in PR.MOSSAS:
        rr, z = PR._perfil(t)
        g = np.radians(g)
        p = np.float32([G[0] / 2 * rr * np.cos(g), G[1] / 2 * rr * np.sin(g), z])
        n = p / np.float32([G[0] / 2, G[1] / 2, G[2]]) ** 2
        n = n / np.linalg.norm(n)
        cima = np.float32([0, 0, 1]) - n[2] * n + np.float32([0, -.25, 0])
        cima = cima / np.linalg.norm(cima)
        e = L - p
        d = np.linalg.norm(e * np.float32([1, 1.12, .94]), axis=1) / r + .16 * PT.ruido(L, 17, 4501, 2)
        h -= prof * np.clip(1 - d * d, 0, 1) ** 1.2
        a = np.exp(-((d - 1.10) / .20) ** 2)
        h += .9 * a
        fu, be = np.maximum(fu, liso(1.0, .25, d)), np.maximum(be, a)
        lu += -(e @ cima) / r * np.exp(-((d - .60) / .36) ** 2)      # a parede de baixo apanha a luz do céu, a de cima fica escura
    return fu, be, h, np.clip(lu, -1, 1)


def _batido(L, cel, seme, duro=9.):
    """Pancadas largas de martelo, de beira mole: (tom -1 a 1 de cada uma, altura 0 fundo a 1 aresta). Ao Voronoi puro via-se o recorte das
    células, como camuflado; aqui cada ponto é a média das pancadas à volta, pesada pela distância."""
    tab = np.random.default_rng(seme).random((1 << 14, 4)).astype(np.float32)
    p = (L / cel).astype(np.float32)
    i = np.floor(p).astype(np.int64)
    sw, st, mn = 1e-9, 0., np.full(len(L), 9., np.float32)
    for a in np.ndindex(3, 3, 3):
        q = i + np.array(a) - 1
        t = tab[(q[:, 0] * 7349 + q[:, 1] * 9151 + q[:, 2] * 4877) & 0x3FFF]
        d2 = ((q + t[:, :3] - p) ** 2).sum(1)
        w = np.exp(-duro * d2)
        sw, st, mn = sw + w, st + w * (2 * t[:, 3] - 1), np.minimum(mn, d2)
    return (st / sw).astype(np.float32), np.clip(np.sqrt(mn), 0, 1)


def gorro(F, c, PR):
    """Chapa batida à mão: cada pancada é uma faceta com o seu tom, umas escuras de forja, outras puxadas pelo uso. Ferrugem sem metal."""
    L, zona, le = c["loc"].astype(np.float32), c["zona"], F.leve
    n = len(L)
    Z = PR.ZONAS
    borda, dentro = zona == Z["borda"], zona == Z["dentro"]
    n1, n2, n3 = PT.ruido(L, 70, 4511, 2), PT.ruido(L, 24, 4512, 3, texel=F.passo), PT.ruido(L, 6, 4513, 3, texel=F.passo)
    val, d1 = _batido(L + 4 * np.c_[n2, n1, -n2], 25., 4514)
    val = .5 + .62 * val
    quina = liso(.55, .85, d1)                                # a aresta entre duas pancadas
    fu, be, hm, lu = _mossas(L, PR)
    t = .43 + .56 * (val - .5) + .26 * n1 + .12 * n2 + .05 * n3 - .14 * liso(.45, .0, d1)
    t = t + .26 * quina * liso(-.2, .5, n2) + .34 * be + .55 * lu - .16 * fu * (1 - np.abs(lu))
    alto = L[:, 2] / PR.GORRO[2]
    t = np.clip(t + .12 * liso(.72, .96, alto), 0, 1)         # onde se pega para o tirar
    b, cr, v = _pal(FERRO, "base", "crista", "vale")
    cor = PT.mix(PT.mix(np.broadcast_to(v, (n, 3)), b, liso(0, .5, t)), cr, liso(.46, 1., t))
    casca = liso(.15, .55, -n1 + .45 * n2) * (1 - be) * liso(.75, .35, t)      # casca de forja: manchas largas, quase pretas
    cor = PT.mix(cor, v * .85, .26 * casca)
    suj = np.clip(.5 + .5 * n2 + .6 * n3, 0, 1) * liso(1., .45, t)      # ferro velho: baço, com fuligem miúda no fundo de cada pancada
    cor = cor * (1 - .20 * suj)[:, None]
    rug = .70 - .17 * liso(.35, 1, t) + .08 * casca + .06 * suj + .04 * n3
    if not le:
        ri = liso(.80, 1.15, PT.ruido(np.c_[L[:, 0] * .2 + L[:, 2] * .9, L[:, 1] + L[:, 0] * .7], 2.0, 4515, 1, (1, 18))) * liso(-.1, .5, n2)
        cor, rug = PT.mix(cor, cr * 1.05, .40 * ri), rug - .06 * ri
    dobrada = np.exp(-((L[:, 2] - 2.6) / 1.9) ** 2) * borda   # a volta da borda, limpa de roçar na touca
    cor = PT.mix(cor, cr, .55 * dobrada * liso(-.5, .3, n2))
    # ferrugem: banda na borda, em línguas que sobem, mais de um lado; fundo das mossas; pontos soltos
    th = np.arctan2(L[:, 1], L[:, 0]) * 105
    lin_ = PT.ruido(np.c_[th, 0 * th], 34, 4516, 3)
    la = .5 + .5 * np.clip(L[:, 0] / 95, -1, 1)
    sobe = 9 + 13 * la + 11 * lin_ + 6 * n2 + 3.5 * n3
    fe = liso(sobe + 5, sobe - 6, L[:, 2])
    esc = PT.ruido(np.c_[th, L[:, 2]], 6 if not le else 14, 4517, 2, (1, 5), F.passo)
    fe = np.maximum(fe, .75 * liso(sobe + 34, sobe, L[:, 2]) * liso(.25, .75, esc + .3 * n2))      # escorridos
    fe = np.maximum(fe, .90 * fu * liso(-.15, .55, n2 + .6 * n3 - .5 * lu))
    if not le:
        p1, _, p2 = T.voronoi3(L.astype(np.float64), 13., 4518)
        fe = np.maximum(fe, .85 * liso(.20, .08, p1 / (.4 + p2)) * (p2 > .60) * liso(.0, .5, n1 + .3))
    fe = np.clip(fe, 0, 1) * (1 - .55 * dobrada * liso(-.2, .5, n2))
    f_, fv, fc = _pal(FERRO, "ferrugem", "ferrugem_v", "ferrugem_c")
    cf = PT.mix(PT.mix(np.broadcast_to(f_, (n, 3)), fv, np.clip(.30 - .55 * n2 - .35 * n3, 0, .9)), fc, .55 * liso(.35, .95, n3 + .5 * n2))
    orla = np.exp(-((fe - .35) / .22) ** 2)                   # à volta dela o ferro escurece
    cor = cor * (1 - .30 * orla)[:, None]
    cor = PT.mix(cor, cf, .94 * liso(.25, .75, fe))
    met = .93 * (1 - liso(.20, .60, fe))
    rug = rug + (.92 - rug) * liso(.15, .65, fe)
    cor = PT.mix(cor, v * .35, .85 * dentro)
    su = np.exp(-((L[:, 2] - 7.6) / (1.5 if not le else 3)) ** 2) * ~dentro
    cor = cor * (1 - .45 * su)[:, None]
    q = PT.saida(cor, np.clip(rug, .34, .96), 1.5 * hm + (1.1 if not le else 1.8) * (d1.clip(0, 1) ** 2) + .25 * n3 * fe, met * (1 - .4 * dentro))
    q["ferro"] = np.where(dentro, 0., 1 - .6 * fe)
    return q


def chuco(F, c, PR):
    L, zona, le = c["loc"].astype(np.float32), c["zona"], F.leve
    Z = PR.ZONAS
    cor, rug, met, h = PR.pintor_chuco(c)
    q = PT.saida(cor, rug, h, met)
    w = c["mat"] == "freixo"
    s = L[:, 2] + PR.ORIGEM_S
    r1, r2 = PT.ruido(L, 60, 4601, 3, (1, 1, 4), F.passo), PT.ruido(L, 9, 4602, 2, (1, 1, 7), F.passo)
    # haste: cinzenta de tempo onde a mão não chega, mel e lisa nas pegas, veio aberto
    pg = np.maximum.reduce([np.exp(-((s + 20 * r1 - a) / 92) ** 4) for a in (620., 1060., 1190.)])
    ci = q["cor"].mean(1, keepdims=True) * lin("#8E7B64") / lin("#8E7B64").mean()
    k = w * (1 - pg) * (.55 + .25 * r1)
    q["cor"] = PT.mix(q["cor"], ci, np.clip(k, 0, .8))
    q["cor"] = q["cor"] * (1 + w * (.16 * r2 + .08 * r1 - .10 * (1 - pg)))[:, None]
    PT.pinta(q, "#5B4129", w * .42 * np.exp(-((pg - .35) / .20) ** 2))      # sebo à beira das pegas
    PT.pinta(q, GIBAO["barro"], w * .50 * liso(110, 10, s + 30 * r1))
    q["rug"] = np.where(w, np.clip(q["rug"] + .12 * (1 - pg) - .04 * pg, .36, .92), q["rug"])
    # ferro: corpo escuro de forja, fio e bico puxados à pedra. Não tem ferrugem na folha: é da arca, mas é arma
    f = ~w
    y = np.abs(L[:, 1])
    meia = np.interp(s, [1631, 1646, 1666, 1680, 1720, 1758, 1776, 1780], [6.5, 9.5, 17, 19, 12.6, 5.6, 1.6, 0])
    folha = f & (s > PR.ALVADO[1] + 2)
    if le:                                                    # poucos pontos: o fio tem de ocupar um inteiro
        fio = folha * np.maximum(liso(8.5, 4.5, meia - y), liso(1745, 1765, s))
    else:
        fio = folha * np.maximum(liso(5.2, 3.6, meia - y + .5 * r2), liso(1762, 1771, s))
    _, _, val = T.voronoi3(L.astype(np.float64), 11. if not le else 20., 4603)
    b, cr, v = _pal(FERRO, "base", "crista", "vale")
    t = np.clip(.42 + .55 * (val - .5) + .20 * r2, 0, 1)
    co = PT.mix(PT.mix(np.broadcast_to(v, (len(F), 3)), b, liso(0, .6, t)), cr, .55 * liso(.6, 1., t))
    co = PT.mix(co, cr * 1.18, fio)
    q["cor"] = np.where(folha[:, None], co, q["cor"])
    q["rug"] = np.where(folha, (.54 - .08 * t) * (1 - fio) + .27 * fio, q["rug"])
    q["met"] = np.where(folha, .95, q["met"])
    q["met"] = np.where(f & ~folha & (q["met"] < .5), 0., q["met"])      # a ferrugem do alvado não tem metal
    return q


def prop(nm, F, c):
    import props as PR
    q = {"gorro": gorro, "chuco": chuco}[nm](F, c, PR)
    if nm == "gorro":
        k = np.zeros((len(F), 4), np.float32)
        k[:, 3] = q.pop("ferro")
        np.save(I["pasta"] / "tinge_gorro.npy", k.astype(np.float16))
    return q


# ==========================================================================
def peca(nm, F):
    q = _peca(nm, F)
    sup = np.array(I["sup"])[F.sup]
    k = np.zeros((len(F), 4), np.float32)
    if nm in ("cabeca", "olho_E", "olho_D", "sobrancelha") or nm[:3] == "mao":
        return q
    for i, a in enumerate(("gibao", "burel")):
        k[:, i] = np.isin(sup, [a, a + "__avesso"])
    k[:, 2] = nm in ("touca", "touca_barra", "atilho")
    k *= 1 - np.broadcast_to(np.asarray(q.pop("tapa", 0.), np.float32), len(F))[:, None]
    if k.any():
        np.save(I["pasta"] / f"tinge_{nm}.npy", k.astype(np.float16))
    return q


def _peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        return olho(F, nm)
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm == "sobrancelha":
        if F.leve:                                            # a malha dela está meio enterrada: leva a cor da pintada na pele, e o conjunto lê-se inteiro
            return PT.saida(np.broadcast_to(lin("#5C4331"), (len(F), 3)), .70)
        q = PT.sobrancelha(F, SOBR)
        q["cor"] = PT.mix(q["cor"], lin(SOBR["base"]), .35)
        return q
    if nm in ("gibao_corpo", "gibao_beira", "gibao_gola", "manga_E", "manga_D"):
        return gibao(F, nm)
    if nm == "gibao_avesso" or nm[:10] == "manga_boca":
        q = _verso(F, "gibao")
        if nm == "gibao_avesso":
            PT.pinta(q, GIBAO["lama"], .45 * liso(730, 650, F.z + 20 * PT.ruido(F.P, 40, 4701, 3, texel=F.passo)))
        return q
    if nm[:5] == "faixa":
        return faixa(F, nm)
    if nm in ("touca", "touca_barra", "atilho", "gola", "lacos"):
        return linho(F, nm)
    if nm[:5] == "calca" or nm == "fundilho":
        return calca(F, nm)
    if nm[:6] == "sapato" or nm[:4] == "tira":
        return sapato(F, nm)
    if nm == "forro":
        s = np.array(F.nomes)[F.sup]
        q = PT.saida(F.cv * .7, .95)
        for x in np.unique(s):
            k = s == x
            r = _verso(F.so(k), x.split("__")[0])
            for a in q:
                q[a][k] = r[a]
        return q
    raise ValueError(f"peça sem material: {nm}")


def _verso(F, s):
    """O lado de dentro: o mesmo pano, na sombra."""
    z = np.full(len(F), -.25, np.float32)
    if s == "faixa":
        return la_vinho(F, z, 0 * z, np.ones(len(F), np.float32), True)
    b = lin(GIBAO["avesso"]) if s == "gibao" else lin({"linho": LINHO, "burel": BUREL}.get(s, BUREL)["base"]) * .45
    return PT.pano(F, b, b * .5, b * 1.2, 2.0, "tafeta", .95, .08, .2, .05, None, f=z)


# ==========================================================================
# Variações: o que se tinge
# ==========================================================================
def _pesos(versao):
    """(n, n, 4) ao tamanho do atlas, linha 0 em baixo: gibão, calça, touca, ferro do gorro."""
    import json

    from scipy.ndimage import distance_transform_edt
    d = MT._pasta_base(SLUG, versao)
    z, info = np.load(d / "pontos.npz"), json.loads((d / "info.json").read_text(encoding="utf-8"))
    n = info["n"]
    m, a = np.zeros((n, n), bool), np.zeros((n, n, 4), np.float32)
    iy, ix = z["iy"].astype(int), z["ix"].astype(int)
    m[iy, ix] = True
    for i, nm in enumerate(info["pecas"]):
        k, f = z["peca"] == i, d / f"tinge_{nm}.npy"
        if f.exists():
            t = np.load(f)
            if len(t) != k.sum():
                raise SystemExit(f"{f.name} é de uma pintura rápida: rode `pintar` sem `rapido` antes da máscara")
            a[iy[k], ix[k]] = t
    y, x = distance_transform_edt(~m, return_distances=False, return_indices=True)
    return MT._reduz(a[y, x], n // MT.LADO[versao])


def mascara(versao):
    """Vermelho = gibão, verde = calça, azul = touca e atilho; vermelho E verde juntos = ferro do gorro (quatro peças em três canais, sem
    alfa: o ferro é min(R, G), o gibão R menos ele, a calça G menos ele). Faixa, chuço, pele, remendos, barro, gola de dentro, laços e
    calçado ficam de fora. Corre depois de `pintar` (sem `rapido`)."""
    from PIL import Image
    a = _pesos(versao)
    # Onde o pano desbotou ou tem luz cinzenta, o ponto já traz mais azul e verde do que a cor de base; multiplicado outra vez saía
    # verde-água. Aí o peso desce até o azul e o verde não passarem do que a tinta tem.
    c = T.linear(np.asarray(Image.open(MT.imagem(MT.mapas(SLUG, versao), "cor")).convert("RGB"), np.float32) / 255)[::-1]
    for i, k in enumerate(("gibao", "calca", "touca")):
        b = lin(ALVOS[k][0]).astype(np.float32)
        s = c[..., :1] / b[0]
        a[..., i] *= np.clip((s * b[1:] / np.maximum(c[..., 1:], 1e-4)).min(-1) / .88, 0, 1)      # com folga: a irregularidade do fio não conta
    a = np.clip(np.stack([a[..., 0] + a[..., 3], a[..., 1] + a[..., 3], a[..., 2]], -1), 0, 1)
    f = pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"
    Image.fromarray((np.round(a * 15) / 15 * 255 + .5).astype(np.uint8)[::-1]).save(f, optimize=True)
    MT.diz(f.name, f.stat().st_size // 1024, "KB")


def variar(versao, *a):
    """cor x (1 + peso x (fator - 1)) por peça, em linear: a mesma conta que o shader do jogo faz."""
    from PIL import Image
    *tons, saida = a
    c = T.linear(np.asarray(Image.open(MT.imagem(MT.mapas(SLUG, versao), "cor")).convert("RGB"), np.float32) / 255)
    m = np.asarray(Image.open(pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"), np.float32) / 255
    fe = np.minimum(m[..., 0], m[..., 1])
    for (k, t), w in zip(zip(TONS, tons), (m[..., 0] - fe, m[..., 1] - fe, m[..., 2], fe)):
        c = c * (1 + w[..., None] * (np.float32(TONS[k][t]) - 1))
    Image.fromarray((np.clip(T.srgb(np.clip(c, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)).save(saida, quality=90, subsampling=0, optimize=True)


if __name__ == "__main__":
    {"mascara": mascara, "variar": variar}[sys.argv[1]](*sys.argv[2:])
