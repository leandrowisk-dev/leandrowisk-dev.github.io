"""Brás Carvalhal: que superfície vai em cada peça e onde o ofício gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dele.

    python3 personagens/bras-carvalhal/materiais.py base cheia|leve                        a etapa `base` do comum, para as correias dele (ver `base`)
    ... materiais.py mascara cheia|leve                                                    o que se pode tingir: *_mascara.png aqui na pasta
    ... materiais.py variar cheia|leve TUNICA AVENTAL CABELO SAIDA.jpg                     o mapa de cor já tingido (nomes em TONS)
"""
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    _r = pathlib.Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(_r / "camponeses"), str(_r.parent / "estudio"), str(_r / "bras-carvalhal")]

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "bras-carvalhal"
ARMAS = ("pau_de_carvalho",)
QUALI = {"leve": dict(cor=85, normal=77, orm=70)}             # teto dela: 520 kB, para as ações caberem em 1,2 MB
CENTRO_X, SOBE, LARGURA = .06, .06, 1.52
PREVIEW = 26
TPOSE = ((0, -.05, .88), 2.05)
CLOSES = [("rosto, cabelo e gola", 14, 2, (0, -.10, 1.57), .38, ""), ("túnica: peito, correias e franzido", 10, 8, (0, -.20, 1.20), .54, ""), ("cesto: vime, aro e boca escura", 205, 24, (0, .26, 1.24), .74, ""), ("avental: riscos, remendo, cola e serradura", 24, 8, (.02, -.20, .80), .56, ""),
          ("manga, punho e pau", -34, 10, (-.22, -.24, .98), .46, ""), ("encaixe do pau e raios", 24, 14, (.30, -.10, 1.60), .62, ""), ("calça, remendo e sapatos", 14, 8, (0, -.10, .28), .72, ""), ("lado da cabeça", 100, 6, (0, -.04, 1.57), .40, "")]
CLOSES_LEVE = CLOSES
CY, ZC, ZC2, Z_EM, Z_BARRA, Z_OLHO, Z_BOCA = -30., 1000., 968., 1236., 620., 1573.5, 1505.5
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

# lã de ovelha castanha, fiada sem tingir: mescla de pelo claro e escuro. Um nada mais cinzenta do que a do Martim, que é terra quente
TUNICA = dict(base="#846748", vale="#43331E", crista="#A18362", avesso="#523F29", gasto="#AD9371", claro="#B8A180", escuro="#4F3F30")
CALCA = dict(base="#5F574B", vale="#35302A", crista="#7A7061", gasto="#91866F")
AVENTAL = dict(base="#C2A47E", vale="#7E6242", crista="#DBC6A6", cinza="#B3A48D", ocre="#B08C5E", sebo="#7C5E40", debrum="#6A4F34", risco="#4A392B")
COURO = dict(base="#4E3725", quina="#846341", vinco="#241810")
RAIO = dict(base="#C6AF86", crista="#DDCBA6", vale="#8F7850")      # rachado há pouco: claro, seco, fibra direita
PAU = dict(base="#876440", crista="#B08B5C", vale="#48321F", pega="#6F4F30", novo="#AD8B5E")      # carvalho velho, com óleo da mão
SERRADURA, COLA, PO = "#D3BC90", "#CDB489", "#8D7E67"

# o que o jogo pode tingir: fator por canal, em cor LINEAR, onde a máscara manda (R túnica, G avental, B cabelo)
TONS = {"tunica": {"castanho": (1, 1, 1), "palha": (1.84, 2.15, 1.98), "cinza": (.95, 1.24, 1.78), "escuro": (.50, .47, .46)},
        "avental": {"claro": (1, 1, 1), "curtido": (.66, .52, .42), "cinzento": (.74, .80, .98)},
        "cabelo": {"castanho": (1, 1, 1), "preto": (.27, .36, .59), "louro": (2.07, 2.37, 1.93)}}

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], o=dict(np.load(MT._pasta_base(SLUG, versao) / "parado.npz")))


def poses_de_oclusao(PZ, c):
    """Nenhuma pose a mais: na T-pose a roupa dele já está aberta. De caminho guarda o que a pintura precisa do modelo: a folha do avental
    (arco e altura de cada ponto), por onde passam as correias do cesto, as oito pregas da túnica e as poses de prova, para as fotos."""
    import pecas as PE
    from comum import acabamento as AC, materiais as MT
    versao = sys.argv[-1]
    f = c.folha_avental
    s, t = np.meshgrid(np.linspace(-.230, .230, 231), np.linspace(0, 1, 211))
    P, h = f(s, t)
    a, z = np.linspace(-np.pi, np.pi, 721), np.linspace(PE.Z_BARRA - .02, PE.ZC, 100)
    A, Z = np.meshgrid(a, z, indexing="ij")
    d = MT._pasta_base(SLUG, versao)
    np.savez(d / "parado.npz", av_P=P.reshape(-1, 3), av_s=s.ravel(), av_t=t.ravel(), av_h=h.ravel(), correia_E=c.trilho.L[1], correia_D=c.trilho.L[-1],
             prega=AC.tabela_da_prega(c.saia, PE.Z_BARRA - .01, PE.ZS)(A.ravel(), Z.ravel()).reshape(A.shape).astype(np.float32))
    if versao == "cheia":
        np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, g in PZ.POSES.items() for o, b in g(c)[0].basis.items()})
    return []


# ==========================================================================
# Ajudas
# ==========================================================================
def _pal(k, *n):
    return [lin(k[x]) for x in n]


def _linha(F, d, w, leve=2.6):
    return np.exp(-(d / (w if not F.leve else max(w, leve))) ** 2)


def _ate(P, Q):
    from scipy.spatial import cKDTree
    return cKDTree(np.asarray(Q)).query(P, workers=2)[0].astype(np.float32)


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha, 0 a `larg` mm: ali o fio, que segue a UV, não casa com o do outro lado."""
    S = F.borda.get(F.peca)
    if S is None or not len(S):
        return np.zeros(len(F), np.float32)
    S = np.asarray(S, float) * 1000
    n = np.maximum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1).astype(int), 1) + 1
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, k)[:, None] for (a, b), k in zip(S, n)])
    return liso(larg if not F.leve else 2.2 * larg, .5, _ate(F.P, Q)).astype(np.float32)


def _sem_fio(q, liso_, w):
    for a in ("cor", "rug", "h"):
        t = w[:, None] if a == "cor" else w
        q[a] = q[a] * (1 - t) + liso_[a] * t
    return q


def _acerta_ao(F, w):
    """Na emenda do peito com o franzido (w = 1) as duas malhas recebem a mesma oclusão: a média das duas ali."""
    if "ao_emenda" not in I:
        z, a = np.load(MT._pasta_base(SLUG, I["versao"]) / "pontos.npz"), np.load(MT._pasta_base(SLUG, I["versao"]) / "ao.npz")
        k = np.isin(z["peca"], [I["pecas"].index(n) for n in ("tunica_corpo", "tunica_cintura")])
        P = z["P"][k]
        s = np.abs(P[:, 2] - Z_EM) < 7
        n, m = I["n"], a["perto"].shape[0]
        iy, ix = (z[q][k][s].astype(int) * m // n for q in ("iy", "ix"))
        i = np.clip(((np.arctan2(P[s, 0], -(P[s, 1] - CY)) + np.pi) / (2 * np.pi) * 48).astype(int), 0, 47)
        I["ao_emenda"] = {q: np.array([np.median(a[q][iy[i == j], ix[i == j]]) if (i == j).sum() > 6 else np.nan for j in range(48)], np.float32) for q in ("perto", "longe")}
    th = (np.arctan2(F.x, -(F.y - CY)) + np.pi) / (2 * np.pi) * 48 - .5
    for q in ("perto", "longe"):
        t = I["ao_emenda"][q]
        ok = np.isfinite(t)
        if ok.any():
            F.__dict__[q] = (F.__dict__[q] * (1 - w) + np.interp(th, np.arange(48)[ok], t[ok], period=48) * w).astype(np.float32)


def serradura(F, q, k, seme=2101):
    """Serradura: pó claro que fica no fundo da trama e aparas curtas soltas. k = quanto há (0..1)."""
    X = F.P.astype(np.float32) @ BURACO
    n = PT.ruido(X, 26, seme, 3, texel=F.passo)
    if F.leve:
        m = PT.ruido(X, 13, seme + 1, 1)
        k = np.clip(k * (.55 + .5 * n + .55 * m), 0, 1)
        PT.pinta(q, SERRADURA, .46 * k)
        tapa = .46 * k
    else:
        po = np.clip(k * (.42 + .5 * n + .30 * PT.ruido(X, 3.5, seme + 2, 1)), 0, 1)
        PT.pinta(q, SERRADURA, .50 * po)
        tapa = .50 * po
        for c, s, r in ((5.2, 3, .28), (9., 4, .20)):         # aparas: compridas, deitadas para todo o lado
            d, _, v = T.voronoi3((X * [1., .42, 1.] if s == 3 else X * [.5, 1., .8]).astype(np.float64), c, seme + s)
            a = liso(r, r * .55, d) * (v < .55 * np.clip(k * (.8 + .9 * n), 0, 1))
            q["cor"] = PT.mix(q["cor"], lin(SERRADURA) * (.82 + .40 * v / .55)[:, None], .85 * a)
            q["h"] = q["h"] + .45 * a
            tapa = np.maximum(tapa, .85 * a)
        k = po
    q["tapa"] = tapa                                          # o que tapa a cor do pano não se tinge: ver `mascara`
    q["rug"] = q["rug"] + (.95 - q["rug"]) * np.clip(1.2 * k, 0, 1)
    return q


def cola(F, q, X, k, seme=2121, cel=46.):
    """Cola de carpinteiro seca: pingo grosso, cor de mel claro, liso, com a beira mais escura. X = plano (mm, y para baixo)."""
    c = cel if not F.leve else cel * 1.25
    P = np.c_[X[:, 0], X[:, 1], 0 * X[:, 0]] + .0
    i, j = np.floor(P[:, 0] / c), np.floor(P[:, 1] / c)
    m, aro = np.zeros(len(F), np.float32), np.zeros(len(F), np.float32)
    n = PT.ruido(np.c_[X, 0 * X[:, 0]], 9, seme, 2, texel=F.passo)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            h = [PT._h(i + a, j + b, seme + s) for s in range(5)]
            r = (3.2 + 6.5 * h[2] ** 2) * (1 if not F.leve else 1.5)
            x, y = P[:, 0] - (i + a + .2 + .6 * h[0]) * c, P[:, 1] - (j + b + .2 + .6 * h[1]) * c
            es = np.where((y < 0) & (h[4] > .66), np.abs(x + .12 * y) / (.42 * r) + liso(2.4 * r, 3.4 * r, -y) * 3, 9.)      # alguns escorreram: a gota acaba grossa
            d = np.minimum(np.hypot(x * (.7 + .6 * h[4]), y) / r, es) + .34 * n
            v = (h[3] < k)
            m = np.maximum(m, liso(1.06, .86, d) * v)
            aro = np.maximum(aro, np.exp(-((d - 1.0) / .16) ** 2) * v)
    PT.pinta(q, COLA, .60 * m)
    q["cor"] = q["cor"] * (1 - .30 * aro)[:, None]
    q["rug"] = q["rug"] * (1 - m) + .34 * m
    q["h"] = q["h"] * (1 - .7 * m) + .9 * m
    return q


# ==========================================================================
# Lã da túnica
# ==========================================================================
def la(F, f, uso=0., avesso=False, corte=None):
    """Pano grosso de casa: sarja de fio desigual, mescla de pelo claro e escuro, borboto onde roça."""
    b, v, c = _pal(TUNICA, "base", "vale", "crista")
    if avesso:
        b = lin(TUNICA["avesso"])
        v, c = b * .55, b * 1.2
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    corte = _corte(F) if corte is None else corte
    q = PT.pano(F, b, v, c, 2.7, "sarja", .95, .165, .50, .045, "caban", 250, f, dob=.92, k_foto=1.5)
    q = _sem_fio(q, PT.pano(F, b, v, c, 2.7, "sarja", .95, 0., 0., .045, None, 250, f, dob=.92, k_foto=0.), corte)
    n1, n2, n3 = PT.ruido(X, 140, 2001, 2), PT.ruido(X, 44, 2002, 3, texel=F.passo), PT.ruido(X, 11, 2003, 3, texel=F.passo)
    q["cor"] = q["cor"] * (1 + np.clip(.6 * n1 + .5 * n2, -1, 1)[:, None] * np.float32([.035, .005, -.045]))      # meadas de ovelhas diferentes
    cl, es = lin(TUNICA["claro"]), lin(TUNICA["escuro"])
    fio = 0.
    if not le:
        U = np.c_[F.u, F.v]
        fio = (1 - corte) * PT.ruido(U, 3.0, 2004, 1, (1, 9))
        tra = (1 - corte) * PT.ruido(U, 3.0, 2005, 1, (9, 1))
        q["cor"], q["h"] = q["cor"] * (1 + .060 * fio + .050 * tra)[:, None], q["h"] + .16 * fio + .14 * tra      # ora grosso, ora fino
        a, e = PT.ruido(U, 2.3, 2006, 1, (1, 4.5)), PT.ruido(U, 2.3, 2007, 1, (4.5, 1))
        q["cor"] = PT.mix(q["cor"], cl, .24 * liso(.55, 1.15, a) * (1 - corte))      # pelo cru, claro
        q["cor"] = PT.mix(q["cor"], es, .42 * liso(.55, 1.15, e) * (1 - corte))      # pelo escuro
        q = PT.encarocada(F, q, c * 1.02, np.clip(.10 + .75 * np.asarray(uso), 0, 1), 8., 2008)
    else:                                                    # a 512 a trama não cabe: fica a mescla, em malha de um e de dois pontos
        a = PT.ruido(X, 10.5, 2006, 1)
        q["cor"] = q["cor"] * (1 + .105 * a + .06 * n3)[:, None]
        q["cor"] = PT.mix(q["cor"], cl, .16 * liso(.35, 1., PT.ruido(X, 16, 2007, 2)))
        q["h"] = q["h"] + .5 * a
    uso = np.clip(uso * (1 + .35 * n3), 0, 1)
    q["cor"] = PT.mix(q["cor"], lin(TUNICA["gasto"]), np.clip(.50 * uso * (1. if le else np.clip(.75 + .5 * fio, 0, 1.2)), 0, .7))
    q["rug"] = np.clip(q["rug"], .86, .98)
    return q


def _dobra_do_modelo(F):
    a = I["p"]["tunica"]
    return PT.dobra(F, lin(a["base"]), lin(a["vale"]), lin(a["crista"]))


def tunica(F, nm):
    x, y, z = F.P.T
    X = F.P.astype(np.float32) @ BURACO
    r1, r2, r3 = PT.ruido(X, 90, 2011, 2), PT.ruido(X, 40, 2012, 3, texel=F.passo), PT.ruido(X, 12, 2013, 3, texel=F.passo)
    if nm == "tunica_saia":
        from scipy.ndimage import map_coordinates
        t = I["o"]["prega"]
        a = np.arctan2(x, -(y - CY))
        h = map_coordinates(t, [(a + np.pi) / (2 * np.pi) * (t.shape[0] - 1), np.clip((z - 600) / 400, 0, 1) * (t.shape[1] - 1)], order=1, mode="nearest").astype(np.float32)
        s = a * 230
        uso = .55 * liso(.25, .95, h + .3 * r3) * liso(-.7, .5, r1 + .6 * r2) + .25 * liso(700, 630, z)
        q = la(F, np.clip(1.15 * h + .12 * r2, -1.1, 1.1), uso)
        fr = np.sin(a * 30 + 1.8 * np.sin(5 * a)) * liso(890, 945, z)
        q["cor"], q["h"] = q["cor"] * (1 + .10 * fr - .30 * liso(925, 955, z))[:, None], q["h"] + 1.4 * fr
        d = z - (Z_BARRA + 5 * np.sin(2 * a + 1) + 3 * np.sin(5 * a))
        su = _linha(F, d - 14.5, 1.8)
        q["cor"], q["h"] = q["cor"] * (1 - .30 * su)[:, None], q["h"] + 1.2 * liso(16, 13, d) - 1.0 * su
        if not F.leve:
            pt, _ = PT.pontos_de_linha(d, s, 11.5, 11., 6.5, 1.1)
            PT.pinta(q, "#B9A684", .70 * pt)
            q["h"] = q["h"] + .4 * pt
        PT.pinta(q, "#BBA688", .50 * liso(4.5 if not F.leve else 8, .3, d + 2.5 * r3) * (.55 + .4 * r2))      # aresta puída
        PT.pinta(q, PO, .42 * np.clip(liso(80, 5, d + 26 * r2) * (.65 + .4 * r3), 0, 1))
        return serradura(F, q, .30 * liso(860, 640, z) * liso(-.2, .7, r2) * liso(1.2, .7, np.abs(a)), 2131)
    f = _dobra_do_modelo(F)
    if nm[:6] == "manga_" and "boca" not in nm:
        ax = np.abs(x)
        e = I["junta"]["LeftForeArm"]
        a = I["p"]["tunica"]
        F0 = F.so(np.ones(len(F), bool))
        F0.cv = F.cv0                                         # a dobra sem a serradura provisória, que lia como crista
        f = np.clip(PT.dobra(F0, lin(a["base"]), lin(a["vale"]), lin(a["crista"])) + .15 * r2, -1.1, 1.1)
        co = np.exp(-((ax - e[0]) / 40) ** 2) * liso(e[1] - 6, e[1] + 22, y)
        q = la(F, f, .45 * liso(.15, .9, f + .4 * r3) * liso(-.6, .5, r2) + .95 * co + .35 * liso(320, 240, ax) * liso(0, .6, F.N[:, 2]))
        vi, bo = _linha(F, ax - 616, 2.4), _linha(F, ax - 646, 1.4)
        q["cor"], q["h"] = q["cor"] * (1 - .42 * vi - .18 * bo)[:, None], q["h"] - 1.4 * vi - .5 * bo
        PT.pinta(q, "#5C4A35", .34 * liso(622, 652, ax) * (.7 + .4 * r2))      # punho encardido
        return serradura(F, q, .80 * liso(420, 520, ax) * liso(625, 600, ax) * np.clip(.55 + .5 * r1 + .35 * F.N[:, 2], 0, 1))
    if "boca" in nm:
        return la(F, np.clip(f, -.7, 0), 0., True)
    # ---- peito, costas e franzido da correia: o mesmo desenho nas duas malhas, só da posição
    w = np.exp(-((z - Z_EM) / 9) ** 2)
    _acerta_ao(F, w)
    d = _ate(F.P, _denso())
    ombro = liso(1330, 1395, z)
    uso = .45 * liso(.1, .85, f + .4 * r3) * liso(-.6, .6, r2) + .55 * ombro * liso(-.6, .5, r2 + .5 * r3) + .80 * np.exp(-((d - 27) / 9) ** 2) * liso(-.6, .4, r2)
    q = la(F, np.clip(f + .12 * r2, -1.1, 1.1), uso)
    lu = liso(30, 18, d)                                      # debaixo e rente à correia: calcado, liso, escuro de suor
    PT.pinta(q, "#4C3B2A", .42 * lu)
    q["rug"] = q["rug"] - .16 * np.exp(-((d - 24) / 8) ** 2)
    if F.leve:                                                # na malha leve o peito e o franzido encostam sem casar e abre-se um fio escuro: fica como costura
        co = np.exp(-((z - Z_EM) / 6) ** 2)
        q["cor"], q["h"] = q["cor"] * (1 - .34 * co)[:, None], q["h"] - .8 * co
    PT.pinta(q, "#5F4B34", .40 * np.exp(-((z - 1395) / 42) ** 2 - (x / 72) ** 2) * (.7 + .5 * r2))      # suor na gola
    return serradura(F, q, .32 * liso(1260, 1060, z) * (y < CY) * liso(-.1, .8, r1 + .4 * r2), 2141)


def _denso():
    """Por onde passam as duas correias do cesto, em pontos (mm)."""
    if "correias" not in I:
        L = []
        for k in ("correia_E", "correia_D"):
            p = I["o"][k] * 1000
            for a, b in zip(p[:-1], p[1:]):
                L.append(a + (b - a) * np.linspace(0, 1, 12)[:, None])
        I["correias"] = np.vstack(L)
    return I["correias"]


# ==========================================================================
# Avental do mestre: couro claro, riscado, remendado
# ==========================================================================
def _folha(F):
    """Arco (mm, a contar do meio) e altura abaixo da correia (mm) de cada ponto, na folha de onde o couro foi cortado."""
    from scipy.spatial import cKDTree
    o = I["o"]
    d, i = cKDTree(o["av_P"]).query(F.P / 1000, 4, workers=2)
    w = 1 / np.maximum(d, 1e-5) ** 2
    w /= w.sum(1, keepdims=True)
    return [((o[k][i] * w).sum(1) * e).astype(np.float32) for k, e in (("av_s", 1000), ("av_t", 417), ("av_h", 1 / .026))]


def avental(F, nm):
    import avental_mestre as AM
    le = F.leve
    s, t, g = _folha(F)
    b, v, c = _pal(AVENTAL, "base", "vale", "crista")
    X = np.c_[s, t, 0 * s].astype(np.float32) @ BURACO
    n = len(F)
    a = PT.ruido(X, 170, 2201, 2)
    w = np.c_[PT.ruido(X, 60, 2202, 2), PT.ruido(X, 60, 2203, 2), PT.ruido(X, 60, 2204, 2)] * 20
    m, f = PT.ruido(X + w, 70, 2205, 4, texel=F.passo), PT.ruido(X + .5 * w, 17, 2206, 3, texel=F.passo)
    g = np.clip(g * 1.35 - .1, -1, 1)
    cor = PT.mix(np.broadcast_to(b, (n, 3)), v, .62 * np.clip(-g * 1.6, 0, 1) ** .9)
    cor = PT.mix(cor, c, .55 * np.clip(g, 0, 1))
    # couro velho não é de uma cor: seco e cinzento aqui, ocre de gordura ali
    cor = PT.mix(cor, lin(AVENTAL["cinza"]), .60 * liso(-.10, .75, m))
    cor = PT.mix(cor, lin(AVENTAL["ocre"]), .62 * liso(-.05, -.80, m))
    cor = cor * (1 + .07 * a + .07 * f)[:, None]
    ag = PT.ruido(X + 1.3 * w, 125, 2207, 3, texel=F.passo)   # poça que secou
    cor = cor * (1 - (.17 if not le else .11) * np.exp(-((ag - .38) / (.045 if not le else .09)) ** 2) - .06 * liso(.38, .55, ag))[:, None]
    se = liso(.05, .75, PT.ruido(X + w, 90, 2208, 3, texel=F.passo) + .35 * f) * .55 + .75 * liso(120, 25, t) * (.7 + .4 * m) + .35 * liso(330, 417, t)
    se = np.clip(se, 0, 1)
    cor = PT.mix(cor, lin(AVENTAL["sebo"]), .42 * se)
    rug, h = .72 + .06 * f - .17 * se - .10 * np.clip(g, 0, 1), .30 * f
    if not le:
        ft = PT.foto(F, "fabric_leather_02", 300)
        z = liso(-.6, .5, a + .5 * m)
        r1, r2 = PT.ruido(X + .35 * w, 15, 2211, 2, (1, 1, 2.3), F.passo), PT.ruido(X + .35 * w, 9, 2212, 2, (2., 1, 1), F.passo)
        ru = np.maximum(np.exp(-(r1 / .080) ** 2), .7 * np.exp(-(r2 / .095) ** 2)) * z      # rugas da pele
        d1, d2, val = T.voronoi3(X.astype(np.float64), 3.6, 2213)
        po = liso(.20, .03, d2 - d1)
        cor = cor * (1 + .055 * ft + .07 * (val - .5) - .10 * po)[:, None]
        cor = PT.mix(cor, v, .34 * ru)
        h = h + .12 * ft - .22 * po - .60 * ru
        for sg, sm in ((.7, 2214), (-.9, 2215)):              # arranhão de formão e de lasca
            k = liso(.95, 1.2, PT.ruido(np.c_[s + sg * t, t - sg * s], 3., sm, 1, (1, 26))) * liso(-.2, .6, m * sg)
            cor, h = PT.mix(cor, c * 1.06, .55 * k), h - .30 * k
        rug = rug + .03 * ft + .08 * ru
    else:
        ru = np.exp(-(PT.ruido(X + .35 * w, 30, 2211, 2, (1, 1, 2.2), F.passo) / .13) ** 2) * liso(-.4, .5, a + .5 * m)
        cor, h = PT.mix(cor, v, .24 * ru), h - .5 * ru
    q = PT.saida(cor, rug, h)
    # ---- o que o ofício deixou: a mão do mestre, os riscos de medir
    mo = np.clip(AM._mao(s / 1000, t / 1000) * (1 + .3 * f), 0, 1)
    PT.pinta(q, AVENTAL["sebo"], .66 * mo)
    q["rug"] = q["rug"] * (1 - .8 * mo) + .45 * .8 * mo
    r = AM._riscos(s / 1000, t / 1000) * 1000
    ca = PT.ruido(np.c_[s, t], 14, 2216, 3, texel=F.passo)
    PT.pinta(q, AVENTAL["risco"], (np.exp(-(r / 1.45) ** 2) * np.clip(.78 + .45 * ca, .2, .95)) if not le else .62 * np.exp(-(r / 3.1) ** 2))
    q = cola(F, q, np.c_[s, t], .30 * liso(300, 220, t) * liso(30, 60, t) + .08)
    # ---- dois remendos: um pedaço de bota escura em baixo, outro de couro cru no canto
    for x0, y0, L, A, gi, fa, sm in ((112., 292., 92., 74., -.10, (.50, .42, .36), 1), (-158., 352., 66., 58., .16, (1.04, 1.10, 1.20), 2)):
        co, si = np.cos(gi), np.sin(gi)
        ps, pt = (s - x0) * co + (t - y0) * si, -(s - x0) * si + (t - y0) * co
        dentro = liso(1, -1, np.maximum(np.abs(ps) - L / 2, np.abs(pt) - A / 2))
        gr = PT.ruido(np.c_[ps, pt] + 90 * sm, 24, 2217, 4, texel=F.passo) + .5 * liso(16, 2, np.minimum(L / 2 - np.abs(ps), A / 2 - np.abs(pt)))
        q["cor"] = q["cor"] * (1 - dentro)[:, None] + dentro[:, None] * PT.mix(q["cor"], b * (1 + .24 * gr)[:, None], .80)      # outro couro: os riscos e a mancha param nele
        q = PT.ponto_grosso(F, q, ps, pt, L, A, "#E0D2B2" if sm == 1 else "#6A5138", 10.5, 5.2, 1., fa, 4.5)
        q["rug"] = q["rug"] - .08 * dentro * (sm == 1)
    # ---- cantos rachados, debrum escuro cosido
    bo = np.minimum(230 - np.abs(s), 417 - t)
    ra = liso(56, 12, np.hypot(230 - np.abs(s), 417 - t)) * np.exp(-((np.sin((np.abs(s) + t) * .22 + 3 * f)) / .22) ** 2) * (1 if not le else .5)
    PT.pinta(q, AVENTAL["risco"], .55 * ra)
    e = liso(14.8, 13.2, bo) if not le else liso(16, 12, bo)
    db = lin(AVENTAL["debrum"]) * (1 + .22 * g + .16 * f)[:, None]
    q["cor"] = PT.mix(q["cor"], db, .96 * e)
    PT.pinta(q, "#94744F", .55 * liso(3.2 if not le else 5, .2, bo + 1.2 * f) * liso(-.5, .4, m))
    q["rug"] = q["rug"] * (1 - e) + .60 * e
    q["h"] = q["h"] * (1 - .6 * e) + 1.4 * e
    q["cor"] = q["cor"] * (1 - .38 * _linha(F, bo - 14.6, 1.5) * (1 - .4 * le))[:, None]
    if not le:
        pp, _ = PT.pontos_de_linha(bo, np.where(417 - t < 230 - np.abs(s), s, t), 10.6, 9., 5.2, 1.)
        PT.pinta(q, "#CDBD98", .80 * pp)
        q["h"] = q["h"] + .4 * pp
    q = serradura(F, q, (.62 * liso(.1, -.7, g) + .30 * liso(330, 400, t) + .16) * liso(-.5, .6, m + .5 * f) * (1 - .7 * e), 2151)
    q["cor"] = q["cor"] * (1 - .42 * liso(48, 32, t))[:, None]      # sombra da correia
    ao = .4 * F.perto + .6 * F.longe
    q["cor"] = PT.mix(q["cor"], v * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .5)
    q["rug"] = np.clip(q["rug"], .34, .95)
    return q


def avental_verso(F):
    """O lado da carne: camurça fosca, mais parda."""
    b = lin(AVENTAL["ocre"]) * .62
    f, n = PT.ruido(F.P, 15, 2221, 3, texel=F.passo), PT.ruido(F.P, 60, 2222, 2)
    ao = .4 * F.perto + .6 * F.longe
    return PT.saida(PT.mix(b * (1 + .12 * f + .10 * n)[:, None], b * .4, np.clip(1 - ao, 0, 1) * .6), .93, .25 * f)


# ==========================================================================
# Calça, camisa, couro escuro
# ==========================================================================
def calca(F, nm):
    """Lã grossa cinza, tafetá de fio aberto: outro pano, ao lado da sarja da túnica."""
    x, y, z = F.P.T
    a = I["p"]["calca"]
    F0 = F.so(np.ones(len(F), bool))
    F0.cv = F.cv0
    f = np.clip(PT.dobra(F0, lin(a["base"]), lin(a["vale"]), lin(a["crista"])), -1.1, 1.1)
    F.cores = _pal(CALCA, "base", "vale", "crista")
    r, r3 = PT.ruido(F.P, 34, 2301, 3, texel=F.passo), PT.ruido(F.P, 11, 2302, 2, texel=F.passo)
    q = PT.la_aberta(F, *F.cores, 3.0, .95, f)
    if "boca" in nm:
        q["cor"] = q["cor"] * .6
        return q
    me = PT.ruido(np.c_[F.u, F.v], 3.4 if not F.leve else 12, 2303, 2, (1, 7), F.passo)
    q["cor"] = q["cor"] * (1 + .15 * np.clip(me, -1.2, 1.2))[:, None]
    q["h"] = q["h"] + .20 * me
    J = I["junta"]
    kx, ky, kz = J["LeftLeg"]
    jo = np.exp(-((z - kz + 12) / 54) ** 2 - ((np.abs(x) - kx) / 40) ** 2) * liso(ky + 10, ky - 28, y)
    q = PT.gasto(q, .62 * jo * (.8 + .35 * r), lin(CALCA["gasto"]), .88)
    if F.leve and nm[-1] == "D":                              # na leve o remendo do joelho direito é só tinta
        X0 = np.array([J["RightLeg"][0] - 4, kz - 4])
        k = (y < ky - 4).astype(np.float32)
        q = PT.ponto_grosso(F, q, x - X0[0], z - X0[1], 80., 90., "#B7A98A", 15., 6., k, (1.75, 1.62, 1.40), 5.)
    q = PT.poeira(F, q, 80, 190, "#8B7C64", .62)
    return serradura(F, q, .22 * liso(600, 420, z) * liso(320, 420, z) * (y < ky) * liso(-.2, .6, r), 2161)


def remendo(F, nm):
    b = lin(I["p"]["calca"]["remendo"])
    sup = F.cv.mean(1) > 1.75 * b.mean()                      # as linhas do ponto, que aqui são malha
    q = PT.la_aberta(F, b * 1.06, b * .5, b * 1.45, 2.6, .94, np.clip(F.curva * 2, -.5, .6))
    r = PT.ruido(F.P, 16, 2311, 3, texel=F.passo)
    q["cor"] = q["cor"] * (1 + .12 * r)[:, None]
    q["cor"][sup] = lin("#C6B894") * (1 + .15 * r[sup])[:, None]
    PT.pinta(q, "#A09278", .30 * liso(-.2, .6, r) * ~sup)
    return q


def linhos(F, nm):
    p = I["p"]["linho"]
    F.cores = _pal(p, "base", "vale", "crista")
    b, v, c = F.cores
    q = PT.linho(F, b, v * .82, c, None, .92, 1.5, .6)
    r = PT.ruido(F.P, 18, 2321, 3, texel=F.passo)
    if nm[:5] == "punho":
        PT.pinta(q, "#85704C", .42 * (.6 + .5 * r))
        PT.pinta(q, "#DCD2BA", .45 * liso(4., .4, np.abs(np.abs(F.x) - 666) + 1.5 * r))
    else:
        PT.pinta(q, "#94794F", np.clip(.34 + .30 * r, 0, .7))
        if "boca" in nm:
            q["cor"] = q["cor"] * .7
    return q


def couro(F, nm):
    x, y, z = F.P.T
    if nm == "correia_cinta":                                 # as duas voltas: vinco do vazador, furos antigos do mestre, quina raspada
        q = PT.couro(F, COURO, .60, quina=.40)
        q["cor"] = q["cor"] * .88
        a = np.arctan2(x, -(y - CY))
        for zc in (ZC, ZC2):
            e = np.abs(z - zc)
            su = _linha(F, e - 8.6, 1.) * (np.abs(a - np.radians(47)) > .14)
            q["cor"], q["h"] = q["cor"] * (1 - .40 * su)[:, None], q["h"] - .5 * su
            if not F.leve:
                fu = np.hypot((np.remainder(a * 160 + 18, 36) - 18), z - zc)
                k = liso(2.7, 1.9, fu) * (np.abs(a) > 1.0) * (np.abs(a) < 2.0)
                PT.pinta(q, "#120C09", .9 * k)
                q["h"] = q["h"] - .8 * k
            PT.pinta(q, COURO["quina"], .42 * liso(10.2, 12.4, e + 1.2 * PT.ruido(F.P, 9, 2331, 2)) * (e < 14))
        return q
    q = PT.couro(F, COURO, .62, quina=1.1, tira=nm[:4] == "tira")
    if nm[:4] == "tira":
        return q
    r, r3 = PT.ruido(F.P, 24, 2341, 3, texel=F.passo), PT.ruido(F.P, 7, 2342, 2, texel=F.passo)
    y0 = float(y.min())
    bi = liso(y0 + 66, y0 + 8, y + 12 * r) * liso(8, 20, z) * (1. if nm[-1] == "D" else .7)
    PT.pinta(q, "#8E7053", .60 * bi * liso(-.6, .5, r + .4 * r3))      # bico raspado
    q["rug"] = q["rug"] + .16 * bi
    q = PT.terra_no_calcado(F, q, 10., 1.1)
    PT.pinta(q, "#A8977A", .30 * liso(.25, .85, F.N[:, 2]) * liso(-.3, .7, r) * liso(20, 40, z))      # pó de serrar pousado em cima
    return q


# ==========================================================================
# Cabeça, mãos, cabelo
# ==========================================================================
ROSTO = dict(sobr=1586., boca=(22., Z_BOCA), frente=-100., x_orelha=68., labio=(3.4, 5.0), palpebra=6.6, cilio=3.4, cilio_b=4.2, fecha=.45, cor_labio="#A0604E", corado="#AE7255", testa="#C9A283", frio="#94705E", sol=.20)


def cabeca(F):
    import pecas as PE
    p = I["p"]["pele"]
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 6) & (z > 1520) & (z < 1565))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .3, c[2] + .6), base=lin(p["base"]) * [.98, .96, .94], queimado=lin("#A06C4E"), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .30 + .70 * F.longe
    q = PT.rosto(F, M, homem=True)
    n = PT.ruido(F.P, 22, 2401, 3, texel=F.passo)
    fr = liso(-88, -112, y)
    # barba de dois dias: rala na face, junta no queixo e no buço
    ba = liso(1520, 1500, z + 3 * n - .55 * np.maximum(ax - 26, 0)) * liso(1438, 1462, z) * liso(-26, -62, y)
    ba = np.maximum(ba, .85 * g(z, 1516.5, 5) * g(ax, 0, 22) * liso(-110, -124, y))
    ba = np.clip(ba * (1 - .95 * g(ax, 0, 18) * g(z, Z_BOCA, 6.5)) * (.55 + .45 * g(ax, 0, 34)), 0, 1)
    PT.barba_rala(F, q, ba * (.8 + .3 * n), "#46342A", "#8A6E5C", 1.6, .46)
    q["cor"] = q["cor"] * (1 - .13 * g(ax, 44, 11) * g(z, 1522, 19) * fr)[:, None]      # maçã do rosto marcada
    PT.pinta(q, "#A65C46", np.clip(.42 * liso(38, 55, ax) * liso(1446, 1418, z) * liso(-95, -40, y) * (.8 + .4 * n), 0, 1))      # onde a correia roça
    q["cor"] = q["cor"] * (1 - .26 * liso(1466, 1440, z) * liso(-15, -60, y))[:, None]      # sombra do queixo
    PT.boca_entreaberta(F, q, M)
    u = np.clip((ax - 11) / 40, 0, 1)
    zs = 1585.3 + 3.6 * np.sin(np.pi * (.08 + .74 * u)) - 4 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 2402, 1, (1, 4))
    PT.pinta(q, "#4A3525", (.62 if not F.leve else .75) * np.exp(-((z - zs) / (3.8 if not F.leve else 4.2)) ** 2) * liso(8, 13, ax) * liso(54, 47, ax) * fr * np.clip(.65 + .5 * fio, 0, 1))
    if F.leve:                                                # a órbita, a 5 mm por ponto: uma sombra só, igual dos dois lados
        xo, zo = M["olho"]
        PT.pinta(q, "#99684F", .34 * np.exp(-(((ax - xo) / 19) ** 2 + ((z - zo) / 8) ** 2) ** 2) * fr)
    f = PT.ruido(np.c_[np.where(ax > 55, y + .4 * z, x), z], 2., 2403, 2, (1, 5))
    PT.pinta(q, lin(I["p"]["cabelo"]["raiz"]) * 1.25, .88 * liso(-4.5, 3., PE.campo_cabelo(F.P.astype(float) / 1000) * 1000 + 3.2 * f))
    q["rug"] = np.clip(q["rug"], .48, .75)
    return q


def olho(F, nm):
    """O globo aparece mais do que devia no canto de fora: dali para lá é carne de pálpebra, não branco."""
    c, r = I["olho"][nm]
    q = PT.olho(F, np.array(c) - [0, 0, .6], r, "#6A5742" if not F.leve else "#4A3828", (-.27, .16) if not F.leve else (-.20, .30))
    fora = np.sign(c[0]) * (F.x - c[0])
    q["cor"] = q["cor"] * .92
    if F.leve:                                                # o buraco da malha é um polígono com bicos, maior à esquerda: fica o olho, uma amêndoa igual dos dois lados
        dx, dz = F.x - c[0] - .8 * np.sign(c[0]), F.z - c[2]
        k = liso(.80, 1.20, (dx / 9.6) ** 2 + ((dz - .2) / 4.7) ** 2)
        PT.pinta(q, "#35231A", .75 * np.exp(-((dz - 4.6 + .030 * dx * dx) / 1.5) ** 2) * (np.abs(dx) < 10.5))
        PT.pinta(q, "#A8765B", k * (1 - .5 * np.exp(-((dz - 4.6 + .030 * dx * dx) / 1.5) ** 2)))
        q["rug"] = q["rug"] + (.60 - q["rug"]) * k
    else:
        PT.pinta(q, "#A3705A", .80 * liso(9.8, 12.4, fora))
    return q


def mao(F, nm):
    p = I["p"]["pele"]
    q = PT.mao(F, I["junta"], I["ponta"], lin(p["base"]) * [.98, .96, .94], lin("#A06C4E"), .30, unha="#C6A088", sujo="#4A3828", pelo=("#4F3B29", .20))
    x = np.abs(F.x)
    pu = I["junta"]["LeftHand"][0]
    X = F.P.astype(np.float32) @ BURACO
    r, r2 = PT.ruido(X, 15, 2411, 3, texel=F.passo), PT.ruido(X, 6, 2412, 2, texel=F.passo)
    PT.pinta(q, "#5B4630", .20 * liso(pu + 60, pu + 150, x) * (.6 + .5 * r))
    k = liso(.72, .95, r + .25 * r2) * liso(pu + 70, pu + 100, x)      # cola seca nos dedos: película clara, lascada, com brilho
    PT.pinta(q, "#CDAF8C", (.50 if not F.leve else .30) * k)
    q["rug"] = q["rug"] * (1 - k) + .38 * k
    q["h"] = q["h"] + .25 * k
    return serradura(F, q, .20 * (1 - k) * liso(-.2, .5, r) * liso(pu + 90, pu - 10, x), 2171)


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    b, pt, rz = _pal(p, "base", "ponta", "raiz")
    if nm == "sobrancelha":
        return PT.sobrancelha(F, dict(base="#57402D", ponta="#6E5138", raiz="#38281C"))
    if nm == "cabelo_mechas":
        q = PT.cabelo(F, dict(p, raiz="#33241A"), 1.1)
        ti = F.v                                              # madeixa a madeixa: umas mais claras, a raiz na sombra
        q["cor"] = q["cor"] * (1 + .20 * PT.ruido(F.P, 13, 2426, 1) + .10 * np.sin(ti * .2))[:, None] * .84
        return q
    # calota: madeixas curtas que se cobrem, do redemoinho para fora
    po, ce = np.array([14., 6., 1665.]), np.array([0., -32., 1590.])
    ex = (po - ce) / np.linalg.norm(po - ce)
    e1 = np.array([1., 0, 0]) - ex[0] * ex
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ex, e1)
    d = F.P - ce
    R = np.maximum(np.linalg.norm(d, axis=1), 1)
    th = np.arccos(np.clip(d @ ex / R, -1, 1))
    az = np.arctan2(d @ e1, d @ e2)
    w = PT.ruido(F.P, 34, 2421, 2)
    k = 1. if not F.leve else 1.45
    u, y = az * 74 + 9 * w, -th * 86 + 6 * PT.ruido(F.P, 26, 2422, 2)
    h, t, fi, so = PT._telha(u, y + 400, 15 * k, (44 if not F.leve else 52) * k, 13 * k, 2.6 if not F.leve else 1.2, 2423)
    x_ = np.c_[u + 5 * np.sin(y * .10 + 9 * so), y]
    f1, f2 = PT.ruido(x_, 1.9 * (1 if not F.leve else 3), 2424, 1, (1, 18)), PT.ruido(x_, 5. * (1 if not F.leve else 1.6), 2425, 1, (1, 9))
    cor = PT.mix(np.broadcast_to(rz * (.50 if not F.leve else .30), (len(F), 3)), b * .92, liso(.12, .66 if not F.leve else .74, h + .10 * f1))
    cor = PT.mix(cor, pt * (1.08 if not F.leve else 1.22), np.clip((.85 if not F.leve else 1.1) * liso(.45, .95, t) * liso(.35, .8, h) * (.65 + .7 * f1), 0, .92))
    cor = cor * (1 + (.26 if not F.leve else .5) * (so - .5) + (.20 if not F.leve else .30) * f1 + (.14 if not F.leve else .26) * f2)[:, None]
    al = np.clip(F.cv[:, 1] / b[1], .5, 1.25)                 # os tufos que a malha tem
    cor = cor * (.55 + .45 * al)[:, None] * (.84 if not F.leve else .74)
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .45, np.clip(1 - ao, 0, 1) ** 1.3 * .6)
    return PT.saida(cor, np.clip(.72 - .10 * liso(.4, .9, h) + .04 * f2, .58, .85), (3.2 if not F.leve else 6.) * h + .35 * f1 * (not F.leve))


# ==========================================================================
# Cesto, raios, correias e pau
# ==========================================================================
def _madeira(P, k, seme, larg, comp, forca=1., anel=0.):
    """Veio ao longo de z: fibra, poro e lenho tardio. P em mm. Devolve (cor, tom, altura)."""
    a, b = PT.ruido(P, larg, seme, 2, (1, 1, comp)), PT.ruido(P, larg * 3.2, seme + 1, 2, (1, 1, comp * .7))
    t = np.clip(.6 * a + .6 * b, -1.2, 1.2) * forca
    if anel:
        q = P + np.c_[2.6 * PT.ruido(P, 40, seme + 2, 2, (1, 1, 6)), 0 * P[:, 0], 0 * P[:, 0]]
        fa = np.remainder((q[:, 0] * .8 + q[:, 1] * .6) / anel, 1)
        t = t - 1.0 * np.exp(-((fa - .8) / .15) ** 2) * forca + .15
    b_, c_, v_ = _pal(k, "base", "crista", "vale")
    cor = PT.mix(np.broadcast_to(b_, (len(P), 3)), c_, .75 * np.clip(t, 0, 1))
    return PT.mix(cor, v_, .80 * np.clip(-t, 0, 1)), t, .22 * t


def cesto(F, c):
    import props as PR
    Z, zona, L = PR.ZONAS, c["zona"], c["loc"]
    u, z = c["rel"][:, 0], c["rel"][:, 1]
    le, n = F.leve, len(F)
    P_ = I["p"]["cesto"]
    b, cr, v = lin("#AF844F"), lin("#D0AA74"), lin(P_["vale"])      # um nada mais claro e dourado do que o design (#A37B4E): de costas tem de saltar da túnica
    cz = lin("#AE966F")                                       # tira velha, que apanhou chuva
    passo = (PR.Z1 - PR.ARO - PR.Z0) / PR.FIADAS
    m = PT.ruido(L, 90, 2501, 3)
    zz = z - PR.Z0 + 1.8 * PT.ruido(np.c_[u, 0 * u, z], 60, 2502, 2)
    it, fz = np.remainder(np.floor(u / 37), 24), np.remainder(u / 37, 1) - .5
    jt, fy = np.floor(zz / passo), np.remainder(zz / passo, 1) - .5
    cima = np.remainder(it + jt, 2) < .5                      # a vertical por cima
    de, ao = np.where(cima, np.abs(fz) * 37, np.abs(fy) * passo), np.where(cima, np.abs(fy) * passo, np.abs(fz) * 37)
    larg = PT._h(np.where(cima, it, 50 + jt), 1, 7)           # nem todas as tiras têm a mesma largura
    meia, ate = np.where(cima, 15.0 + 1.8 * larg, passo / 2 - 2.6 + 1.6 * larg), np.where(cima, passo / 2, 18.5)
    junta = liso(meia - 1.2, meia + .6, de) if not le else liso(meia - 4.5, meia + 1.5, de)
    mer = liso(ate * .40, ate, ao)                            # mergulha debaixo da vizinha
    t1, t2 = PT._h(np.where(cima, it, 50 + jt), 2, 7), PT._h(np.where(cima, it, 50 + jt), 3, 7)
    a_, t_ = np.where(cima, z, u), np.where(cima, u, z)
    G = np.c_[t_, a_] + np.c_[17. * np.where(cima, it, 50 + jt), 0 * u]
    f1 = PT.ruido(G, 1.7 if not le else 6, 2503, 1, (1, 40)) if not le else 0 * u
    f2 = PT.ruido(G, 5.5 if not le else 9, 2504, 2, (1, 14), F.passo)
    no = PT.ruido(G, 16, 2505, 1, (1, 2.4))
    cor = PT.mix(np.broadcast_to(b, (n, 3)), cr, np.clip(.10 + .36 * f1 + .32 * f2 + 1.0 * (t1 - .45) + .18 * m, 0, 1))
    cor = PT.mix(cor, v, np.clip(-.40 * f1 - .34 * f2 + .75 * (.32 - t1) - .15 * m, 0, .75))
    cor = PT.mix(cor, cz * (1 + .18 * f2)[:, None], .70 * liso(.60, .85, t2))
    cor = PT.mix(cor, v * .75, .55 * liso(.75, 1.05, no))     # nó e casca
    lb = liso(meia - 5.5, meia - 2, de) * (1 - junta) * (1 - mer)
    cor = PT.mix(cor, cr * 1.14, (.55 if not le else .35) * lb)      # aresta raspada
    cor = cor * (1 - (.60 if not le else .55) * mer ** 1.3)[:, None]
    cor = PT.mix(cor, v * .16, (.97 if not le else .85) * junta)      # o escuro que se vê entre as tiras
    cor = PT.mix(cor, lin("#5B4A36"), .48 * liso(PR.Z0 + 95, PR.Z0 + 5, z + 26 * m))      # encardido de pousar no chão
    lu = liso(.15, .7, PT.ruido(L, 60, 2506, 2)) * (1 - junta)
    rug = .76 - .05 * f2 + .14 * junta - .14 * lu * (1 - mer)
    abaul = 1 - (de / np.maximum(meia, 1)) ** 2               # a tira é um nada abaulada
    h = (3.0 if not le else 5.) * (1 - mer) * (1 - junta) + .8 * np.clip(abaul, 0, 1) - 2.2 * junta + .20 * f1 + .16 * f2
    # aro dobrado e laçadas de vime
    w = np.isin(zona, [Z["aro"], Z["lasca"], Z["atado"]])
    at = zona == Z["atado"]
    K = np.c_[np.where(at, u, z), np.where(at, z, u)]
    a1, a2 = PT.ruido(K, 1.6 if not le else 6, 2507, 1, (1, 30)), PT.ruido(K, 5, 2508, 2, (1, 16), F.passo)
    ca = PT.mix(np.broadcast_to(b, (n, 3)), cr, np.clip(.62 + .4 * a1 + .4 * a2 + .25 * at, 0, 1))
    ca = PT.mix(ca, v, np.clip(-.5 * a1 - .5 * a2 - .1, 0, .8))
    pe = np.abs(np.remainder(u / PR.BASTIDOR * 16, 1) - .5) * PR.BASTIDOR / 16
    ca = ca * (1 - .50 * (zona == Z["aro"]) * liso(17, 5, pe))[:, None]
    cor, rug, h = np.where(w[:, None], ca, cor), np.where(w, .62 - .08 * a2, rug), np.where(w, .3 * a1 + .25 * a2, h)
    # por dentro: escuro a sério, é o que faz o quadrado atrás da cabeça
    w = np.isin(zona, [Z["dentro"], Z["boca"], Z["fundo"]])
    es = np.where(zona == Z["dentro"], 1.0 - .82 * liso(PR.Z1 - 2, PR.Z1 - 42, L[:, 2]), np.where(zona == Z["boca"], .16, .8))
    tr = 1 - .35 * junta * (zona == Z["dentro"])
    cor = np.where(w[:, None], lin(P_["boca"]) * (es * tr * (1 + .2 * m))[:, None], cor)
    return PT.saida(np.clip(cor, 0, 1), np.clip(np.where(w, .95, rug), .4, .97), np.where(w, 0, h))


def raios(F, c):
    """Raios rachados há pouco: madeira clara e seca, fibra direita, planos de raspilha, topo com anéis."""
    import props as PR
    Z, zona, L = PR.ZONAS, c["zona"], c["loc"].astype(np.float32)
    k = 1. if not F.leve else 2.6
    cor, t, h = _madeira(L, RAIO, 2521, 1.6 * k, 34, .75)
    x, y = np.remainder(L[:, 0] + 40, 97) - 40, np.remainder(L[:, 1] + 30, 61) - 30
    qual = np.floor((L[:, 0] + 40) / 97) * 3 + np.floor((L[:, 1] + 30) / 61)
    tom = PT._h(qual, 4, 9)
    cor = cor * (.86 + .24 * tom)[:, None] * np.where(tom > .6, 1, 0)[:, None] + cor * (.96 + .1 * tom)[:, None] * [1.02, .97, .88] * np.where(tom > .6, 0, 1)[:, None]
    s = np.remainder(L[:, 2] + 5, 700)
    fa = np.floor(np.arctan2(y, x) / (np.pi / 3))
    d = np.remainder(s / 88 + .37 * fa + .2 * PT.ruido(L, 60, 2523, 1), 1)      # a raspilha tira fitas compridas
    vara = zona == Z["vara"]
    cor = PT.mix(cor, lin(RAIO["crista"]) * 1.05, .34 * liso(.84, .98, d) * vara)
    h = h + .7 * d * vara
    topo = np.isin(zona, [Z["topo"], Z["maco_topo"], Z["tabua_topo"]])
    an = np.sin((np.hypot(x + 5, y - 4) + PT.ruido(L, 12, 2524, 2)) * 2 * np.pi / (3.4 * k))
    ct = PT.mix(np.broadcast_to(lin(RAIO["crista"]), (len(F), 3)), lin(RAIO["vale"]), np.clip(.20 - .34 * an, 0, .8))
    cor = np.where(topo[:, None], ct, cor)
    cor = cor * (1 - .86 * liso(82, 14, s) * ~topo)[:, None]      # somem no escuro da boca
    return PT.saida(np.clip(cor, 0, 1), np.clip(np.where(topo, .88, .80 - .04 * t), .6, .95), np.where(topo, .12 * an, h))


def pau(F, c):
    """Carvalho velho lavrado à enxó: mais escuro e oleoso do que os raios, facetado, polido nas duas pegas; a cabeça foi cortada depois."""
    import props as PR
    Z, zona, L = PR.ZONAS, c["zona"], c["loc"].astype(np.float32)
    le = F.leve
    S = L[:, 2] + PR.ORIGEM_S
    k = 1. if not le else 2.6
    cor, t, h = _madeira(L, PAU, 2541, 1.5 * k, 26, 1., 5.2 * k)
    a = np.arctan2(L[:, 1], L[:, 0])
    face = np.where(zona == Z["pau"], np.floor(a / (np.pi / 4)) + 4, 9 + np.floor((a + np.pi / 4) / (np.pi / 2)))
    pega = np.maximum(np.exp(-((S - 250) / 95) ** 4), np.exp(-((S - 640) / 95) ** 4))
    corpo = np.isin(zona, [Z["pau"], Z["encaixe"]])
    en = np.isin(zona, [Z["encaixe"]])
    d = np.remainder((S + 60 * np.sin(face * 7.7) + 34 * PT.ruido(L, 75, 2543, 2) + .25 * L[:, 0]) / 60, 1)
    fo = (.30 + .70 * liso(-.35, .40, PT.ruido(L, 48, 2544, 2))) * corpo * (1 - .9 * pega)
    cor = PT.mix(cor, lin(PAU["crista"]) * 1.08, (.55 if not le else .38) * fo * liso(.84, .98, d))
    cor = PT.mix(cor, lin(PAU["vale"]), (.40 if not le else .30) * fo * liso(.18, .02, d))
    qn = liso(.72, 1, np.abs(np.remainder(a / (np.pi / 4), 1) - .5) * 2) * (zona == Z["pau"])
    cor = PT.mix(cor, lin(PAU["crista"]), .42 * qn * (1 - .5 * pega))
    n = PT.ruido(L, 26, 2545, 2)
    cor = PT.mix(cor, lin(PAU["pega"]) * (1 + .22 * t)[:, None], .62 * pega * liso(-.9, .1, n + .4))
    fd = liso(.88, 1.15, PT.ruido(L, 3.2 * k, 2546, 1, (1, 1, 40))) * corpo * (1 - pega)      # fendas de seca
    cor = PT.mix(cor, lin("#2C1E12"), .75 * fd)
    cor = PT.mix(cor, lin(PAU["novo"]) * (1 + .20 * t)[:, None], .55 * en)      # a cabeça, cortada há menos tempo
    q = np.minimum(np.abs(L[:, 0]), np.abs(L[:, 1]))
    cor = PT.mix(cor, lin(PAU["crista"]) * 1.1, .50 * en * liso(26, 30, q))
    ra = zona == Z["rasgo"]
    se = PT.ruido(np.c_[L[:, 1] * .06, 0 * a, S], 1.7 * k, 2547, 2)
    cor = np.where(ra[:, None], PT.mix(np.broadcast_to(lin("#CDB488"), (len(F), 3)), lin(PAU["base"]), np.clip(.3 + .6 * se, 0, 1)) * (.45 + .55 * liso(1232, 1290, S))[:, None], cor)
    tp = zona == Z["pau_topo"]
    an = np.sin((np.hypot(L[:, 0] + 9, L[:, 1] - 5) + PT.ruido(L, 12, 2548, 2)) * 2 * np.pi / (3.6 * k))
    cor = np.where(tp[:, None], PT.mix(np.broadcast_to(lin(PAU["novo"]), (len(F), 3)), lin(PAU["vale"]), np.clip(.25 - .35 * an + .4 * (S < 50), 0, .85)), cor)
    pe = liso(95, 5, S + 24 * PT.ruido(L, 14, 2549, 3))       # a ponta que pousa no chão
    cor = PT.mix(cor, lin("#5A4A37"), .60 * pe)
    rug = .66 - .06 * t - .24 * pega + .16 * ra + .14 * tp + .18 * pe + .06 * fd
    h = h * 1.7 * (1 - .75 * pega) + 1.5 * d * fo - 1.0 * fd + .25 * se * ra
    return PT.saida(np.clip(cor, 0, 1), np.clip(rug, .38, .95), h)


def correias(F, c):
    """Correias do cesto: couro grosso, vinco duplo, rachas de través; fosco, para não brilhar no ombro como fita."""
    import props as PR
    no = c["zona"] == PR.ZONAS["no"]
    u, s = c["rel"][:, 0], c["rel"][:, 1]
    q = PT.couro(F, COURO, .68, quina=.22)
    q["cor"] = q["cor"] * .86
    n, n2 = PT.ruido(np.c_[u, s], 60, 2561, 2), PT.ruido(np.c_[u, s], 9, 2562, 2, texel=F.passo)
    top = (c["zona"] == PR.ZONAS["correia"]) & ~no
    e = 16 - np.abs(u)
    vi = _linha(F, e - 4.2, .8, 2.4) * top
    q["cor"], q["h"] = q["cor"] * (1 - .42 * vi)[:, None], q["h"] - .6 * vi
    PT.pinta(q, COURO["quina"], np.clip(.62 * liso(3.2, .4, e + .8 * n2) * top + .30 * liso(0, .8, n) * top * liso(5, 9, e), 0, .8))
    if not F.leve:
        ra = liso(.55, .85, PT.ruido(np.c_[u, s], 2.4, 2563, 2, (7, 1))) * liso(-.2, .5, n) * top
        PT.pinta(q, COURO["vinco"], .70 * ra)
        q["h"] = q["h"] - .4 * ra
    q["rug"] = np.clip(q["rug"] + .04, .56, .86)
    return q


def prop(nm, F, c):
    return {"cesto": cesto, "opc_raios": raios, "correias": correias, "pau_de_carvalho": pau}[nm](F, c)


# ==========================================================================
def peca(nm, F):
    q = _peca(nm, F)
    if "tapa" in q and nm[:6] in ("tunica", "manga_", "aventa"):
        np.save(MT._pasta_base(SLUG, I["versao"]) / f"tapa_{nm}.npy", q["tapa"].astype(np.float16))
    return q


def _peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        return olho(F, nm)
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm[:6] == "cabelo" or nm == "sobrancelha":
        return cabelo(F, nm)
    if nm[:6] == "tunica" or nm[:5] == "manga":
        return tunica(F, nm)
    if nm == "saia_avesso":
        q = la(F, np.full(len(F), -.2, np.float32), 0., True)
        PT.pinta(q, PO, .35 * liso(680, 625, F.z))
        return q
    if nm in ("avental", "avental_beirada"):
        if nm == "avental_beirada":
            f = PT.ruido(F.P, 14, 2601, 2, texel=F.passo)
            return PT.saida(lin(AVENTAL["debrum"]) * (.92 + .18 * f)[:, None], .62, .2 * f)
        return avental(F, nm)
    if nm == "avental_avesso":
        return avental_verso(F)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm == "remendo":
        return remendo(F, nm)
    if nm[:5] == "punho" or nm == "gola":
        return linhos(F, nm)
    if nm == "correia_cinta" or nm[:6] == "sapato" or nm[:4] == "tira":
        return couro(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .7, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        r = None
        if x.split("__")[0] == "tunica":
            r = la(G, np.full(len(G), -.3, np.float32), 0., True)
        elif x == "calca":
            r = PT.la_aberta(G, *_pal(CALCA, "vale", "vale", "base"), 3.0, .95, np.zeros(len(G), np.float32))
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


def base(versao):
    """A etapa `base` do comum lê, em cada prop, o osso de cada face (serve aos dedais); as correias do Brás têm os pesos na malha e não
    no objeto, e a leitura parava ali. Aqui os props vão sem o objeto, que nenhum pintor dele usa."""
    modelo = MT._modelo

    def sem_objeto(slug):
        X, PZ = modelo(slug)
        gerar = X.gerar

        def g(*a, **k):
            r = gerar(*a, **k)
            for _, _, p in r[2].props:
                p["ob"] = None
            return r
        X.gerar = g
        return X, PZ
    MT._modelo = sem_objeto
    MT.base(SLUG, versao)


# ==========================================================================
# Variações: o que se tinge
# ==========================================================================
def mascara(versao):
    """R túnica, G avental, B cabelo e sobrancelha. Tirada da superfície de cada face, do tamanho do atlas, com a margem das ilhas cheia;
    onde há serradura por cima, menos: o pó não muda de cor com o pano. Corre depois de `pintar` (sem `rapido`)."""
    import json

    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    d = MT._pasta_base(SLUG, versao)
    z, info = np.load(d / "pontos.npz"), json.loads((d / "info.json").read_text(encoding="utf-8"))
    sup, pec = np.array([x.split("__")[0] for x in info["sup"]])[z["sup"]], np.array(info["pecas"])[z["peca"]]
    todo = np.array(info["sup"])[z["sup"]]
    n = info["n"]
    m, a = np.zeros((n, n), bool), np.zeros((n, n, 3), np.float32)
    iy, ix = z["iy"].astype(int), z["ix"].astype(int)
    m[iy, ix] = True
    a[iy, ix] = np.c_[sup == "tunica", (sup == "avental") & (todo != "avental__debrum") & (pec != "avental_beirada"), sup == "cabelo"]
    for i, nm in enumerate(info["pecas"]):
        k, f = z["peca"] == i, d / f"tapa_{nm}.npy"
        if f.exists():
            t = np.load(f)
            if len(t) != k.sum():
                raise SystemExit(f"{f.name} é de uma pintura rápida: rode `pintar` sem `rapido` antes da máscara")
            a[iy[k], ix[k]] *= 1 - t[:, None]
    y, x = distance_transform_edt(~m, return_distances=False, return_indices=True)
    f = pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"
    Image.fromarray((MT._reduz(a[y, x], n // MT.LADO[versao]) * 255 + .5).astype(np.uint8)[::-1]).save(f, optimize=True)
    MT.diz(f.name, f.stat().st_size // 1024, "KB; do atlas ocupado:", {k: f"{100 * a[iy, ix, i].mean():.0f}%" for i, k in enumerate(TONS)})


def variar(versao, tunica_, avental_, cabelo_, saida):
    """cor x (1 + máscara x (fator - 1)), em linear: a mesma conta que o shader do jogo faz."""
    from PIL import Image
    c = T.linear(np.asarray(Image.open(MT.imagem(MT.mapas(SLUG, versao), "cor")).convert("RGB"), np.float32) / 255)
    m = np.asarray(Image.open(pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"), np.float32) / 255
    for i, (k, t) in enumerate((("tunica", tunica_), ("avental", avental_), ("cabelo", cabelo_))):
        c = c * (1 + m[..., i:i + 1] * (np.float32(TONS[k][t]) - 1))
    Image.fromarray((np.clip(T.srgb(np.clip(c, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)).save(saida, quality=90, subsampling=0, optimize=True)


if __name__ == "__main__":
    {"base": base, "mascara": mascara, "variar": variar}[sys.argv[1]](*sys.argv[2:])
