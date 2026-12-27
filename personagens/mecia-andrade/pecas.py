"""As peças da Mécia, de dentro para fora: chama os módulos comuns com as medidas dela. A faixa com os molhos está em faixa.py; colheres e
ervas vêm de props.py. Medidas em metros."""
import copy

import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R, saia_perna as SP

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .995, -.052                         # cinto; eixo do tronco
ZS = ZC - .010                               # onde a saia nasce, atrás do cinto
Z_BARRA = .100
Z_EM = 1.040                                 # onde o franzido da cintura emenda no corpo do vestido
X_OM = .196                                  # costura do ombro
X_ROLO, ALT_ROLO = .381, .046                # fim do rolo, 13 acima do cotovelo; altura do rolo
X_PELE = .350                                # onde começa o braço que se vê, por dentro do rolo
N_PREGAS = 8
Z1, Z2 = .860, .480                          # pivôs da saia
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.5339, 1.4735, 1.4330, .0300
PIVO_COLHERES = (-.075, -.160, .995)
PIVO_FAIXA = (.172, -.050, .940)

MACROS = {"age": 0.68, "weight": 0.3, "cupsize": .35, "firmness": .35}
# com os alvos do design saía um manequim novo de pescoço comprido: aqui, o pescoço dela, os 50 anos na cara e a orelha encostada
ALVOS = {"neck/neck-scale-vert-incr": 0, "neck/neck-scale-horiz-decr": 0.2, "neck/neck-double-incr": 0.1, "head/head-age-incr": 0.6, "head/head-oval": 0.55, "head/head-rectangular": 0, "head/head-fat-decr": 0,
         "mouth/mouth-laugh-lines-in": 0.45, "chin/chin-jaw-drop-decr": 0.35, "head/head-scale-vert-decr": 0.25, "chin/chin-width-decr": 0.35, "chin/chin-height-decr": 0.1, "chin/chin-prominent-incr": 0,
         "nose/nose-hump-incr": 0.12, "nose/nose-scale-vert-decr": 0.15, "nose/nose-volume-decr": 0.2, "mouth/mouth-upperlip-volume-incr": 0.35, "mouth/mouth-lowerlip-volume-incr": 0.35, "forehead/forehead-nubian-decr": 0.2,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-trans-down": 0.2, "eyes/{}-eye-bag-incr": 0.4, "eyes/{}-eye-corner1-down": 0.35, "eyes/{}-eye-scale-incr": 0.4, "ears/{}-ear-scale-decr": 0.3,
                                                      "ears/{}-ear-wing-decr": 0.5, "ears/{}-ear-shape-round": 0.4, "cheek/{}-cheek-volume-incr": 0.15}.items()}}

SAIA = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_FF", "sec_saia_T", "sec_saia_TT"]
NOMES = ["sec_colheres", "sec_faixa"] + SAIA
VOLTA = {"sec_colheres": {"Hips": 1}, "sec_faixa": {"Hips": .75, "LeftUpLeg": .25},
         "sec_saia_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_saia_FD": {"RightUpLeg": .65, "Hips": .35},
         **{"sec_saia_" + k: {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5} for k in ("F", "FF")}, **{"sec_saia_" + k: {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6} for k in ("T", "TT")}}


def ossos(c):
    p, f = np.array(PIVO_COLHERES), np.array(PIVO_FAIXA)
    return [("sec_colheres", "Hips", p, p - [0, 0, .130], None), ("sec_faixa", "Hips", f, f + [.045, 0, -.330], None),
            ("sec_saia_FE", "Hips", (.090, -.145, Z1), (.130, -.240, Z_BARRA), None), ("sec_saia_FD", "Hips", (-.090, -.145, Z1), (-.130, -.240, Z_BARRA), None),
            ("sec_saia_F", "Hips", (0, -.160, Z1), (0, -.215, Z2), None), ("sec_saia_FF", "sec_saia_F", (0, -.215, Z2), (0, -.270, Z_BARRA), None),
            ("sec_saia_T", "Hips", (0, .090, Z1), (0, .170, Z2), None), ("sec_saia_TT", "sec_saia_T", (0, .170, Z2), (0, .230, Z_BARRA), None)]


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante."""
    d = c.design["cores_pintadas"][k]
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    b = lin(d[pre or "base"])
    p = pre + "_" if pre else ""
    return dict(base=b, vale=g(p + "vale", b * .5), crista=g(p + "crista", b * 1.2), avesso=b * .4)


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], ZC)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos_saia(c, V):
    """Do cinto à barra: `saia_perna.pesos_centro`; no meio da frente e das costas dois ossos em cadeia, que só obedecem ao peso."""
    h = liso(ZC - .005, .925, V[:, 2])[:, None]
    W = pesos_tronco(c, V * [1, 1, 0] + [0, 0, ZC])
    return W * (1 - h) + h * SP.pesos(c, V, CY, Z1, Z2, lados=.40, centro=dict(pre="sec_saia_", largura=.100, troca=.075, atras=(.150, .095), lado=.170, coxa_lado=.45, coxa_atras=.32))


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def borda_touca(V):
    """28 atrás da raiz do cabelo na testa, desce para cima da orelha, passa por trás dela e fecha na nuca por baixo do carrapicho."""
    return np.interp(V[:, 1], [-.146, -.134, -.120, -.105, -.090, -.070, -.050, -.034, -.020, -.009, .002, .020], [1.6160, 1.6150, 1.6100, 1.6020, 1.5910, 1.5740, 1.5580, 1.5420, 1.5220, 1.5020, 1.4880, 1.4810])


def linha_cabelo(V, fina=True):
    """Raiz do cabelo: testa, têmpora, por diante e por cima da orelha, e nuca."""
    x, y = V[:, 0], V[:, 1]
    z = np.interp(y, [-.156, -.144, -.134, -.124, -.112, -.100, -.090, -.083, -.077, -.071, -.045, -.037, -.030, -.022, -.012, .000], [1.5930, 1.5925, 1.5900, 1.5820, 1.5660, 1.5500, 1.5360, 1.5270, 1.5290, 1.5420, 1.5420, 1.5320, 1.5080, 1.4880, 1.4740, 1.4640])
    return z + (.0008 * np.sin(x * 230 + y * 170 + .6) if fina else 0)


def sem_orelha(V):
    """A cabeça sem o relevo da orelha: é por aí que o pano e o cabelo passam."""
    o = liso(-.094, -.084, V[:, 1]) * liso(-.014, -.024, V[:, 1]) * liso(1.471, 1.480, V[:, 2]) * liso(1.556, 1.546, V[:, 2])
    lim = np.interp(V[:, 2], [1.476, 1.500, 1.520, 1.540, 1.556], [.0570, .0655, .0705, .0745, .0765])
    x = abs(V[:, 0])
    q = V.copy()
    q[:, 0] = np.sign(V[:, 0]) * (x * (1 - o) + np.minimum(x, lim) * o)
    return q


def sob_a_touca(V):
    """O couro cabeludo coberto entra: na malha reduzida furava o pano."""
    k = .008 * liso(.006, .022, V[:, 2] - borda_touca(V)) * (V[:, 2] > 1.481)
    return V - unit(V - np.array([0, -.060, 1.541])) * k[:, None]


def gola_de(c, leve=False):
    return CP.Gola(c, 1.344, 1.391, .012, .0052, .0016, -.038, fundo=.045, colunas=14 if leve else 24, lado=.008)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda do vestido andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


OLHO_DENSO = (.64, .34)                      # malha a mais nas pálpebras
BOCA_DENSA = (.55, .30)                      # e nos lábios


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro = (lin(p[k]) for k in ("base", "vale", "crista"))
    quei = base * .80 + vale * .18
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.133, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    labios = lambda V: np.exp(-(np.linalg.norm((V - [0, -.157, Z_BOCA - .002]) * [1, .8, 1.7], axis=1) / .028) ** 4)  # noqa: E731
    orel = lambda V: liso(.070, .076, abs(V[:, 0])) * liso(1.478, 1.488, V[:, 2]) * liso(1.594, 1.584, V[:, 2])  # noqa: E731
    cab, _ = C.cabeca(c, 740 if leve else 2900, 1.262, ajuste=lambda V: sob_a_touca(gola.recuar(V)), orelha=.10 if leve else .28,
                      esconder=lambda V: liso(.008, .024, V[:, 2] - borda_touca(V)) * (1 - orel(V)) - OLHO_DENSO[bool(leve)] * olho(V) - BOCA_DENSA[bool(leve)] * labios(V))
    f = np.maximum(cab.F, 0)
    alto = cab.V[:, 2] - borda_touca(cab.V)
    cab = cab.filtra(~((alto[f] > .018) & (cab.V[f, 2] > 1.495)).all(1))
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .125) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.030 if leve else .006))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0085 if leve else .0060)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .012, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G_ = _peso_gola(c, gola)                                 # e anda com a gola
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    if leve:                                                 # o fundo da boca vem até aos lábios: reduzido, abria um buraco
        x, y, z = cab.V.T
        f = -.1625 + (abs(x) / .0225) ** 2 * .013
        k = (abs(x) < .024) & (abs(z - Z_BOCA) < .0055) & (y < -.110)
        cab.V[k, 1] = np.minimum(y[k], f[k] + .0008)
        cab.V[k, 2] = Z_BOCA + (z[k] - Z_BOCA) * .55
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = AC.mulher(RO.pintar(base, quei, vale, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, velho=.62, semente=9, x_boca=.0212, lado_fundo=-1), lin("#97604F"), Z_BOCA, .0212, quei, Z_OLHO, X_OLHO, .55, .45)

    def tinta(P, cor):
        cor = pinta(P, cor)
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        x, y, z = P.T
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        fr = y < -.115
        te = sum(g(z + .10 * x ** 2 / .03, z0, .0015) for z0 in (1.5710, 1.5800)) * liso(.044, .028, abs(x)) * fr      # duas rugas leves na testa
        gl = sum(g(x - .010 * (z - 1.553) / .02, s_ * .0050, .0011) for s_ in (1, -1)) * liso(1.539, 1.544, z) * liso(1.570, 1.561, z) * fr      # as duas ao alto, entre as sobrancelhas
        cor = M.mistura(cor, t(vale), np.clip(.24 * np.clip(te, 0, 1) + .17 * np.clip(gl, 0, 1), 0, 1))
        ol = g(z - .10 * (abs(x) - X_OLHO), Z_OLHO - .0150, .0070) * g(abs(x), X_OLHO - .002, .015) * fr      # olheira funda
        cor = M.mistura(cor, t(vale * .82), .42 * ol)
        cor = M.mistura(cor, t(claro), .26 * g(z, Z_OLHO - .030, .010) * g(abs(x), .046, .012) * fr)      # maçã alta
        # a sombra que a cara faz no pescoço, e os dois tendões
        td = g(abs(x) - .016 - .25 * (z - 1.36), 0, .0035) * liso(1.428, 1.408, z) * (y < -.06)
        cor = M.mistura(cor, t(claro), .30 * td)
        return cor * (1 - .32 * liso(1.437, 1.415, z))[:, None], .0010 * td - .0003 * np.clip(gl, 0, 1)
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A39A8C", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    out["mao_E"] = mao(c, leve, base, vale, claro, quei)
    out["mao_D"] = out["mao_E"].espelhar(c.ossos)
    return out

def olho_a_palpebra(ob, folga=.0005, raio=.024, passo=.00025):
    """Só na leve, na malha já montada: o globo tem seis pontos na beira e ficava 4 a 7 mm atrás da pálpebra, um degrau que de perto se lia como
    canto preto. Cada ponto da beira avança, a passos, enquanto o globo não chegar a `folga` da pele que o cobre. Mexe só no y desses 12 pontos: UV, pesos, índices e
    normais não mudam, e a pintura (feita sobre a posição antiga) continua no lugar. Chama-se uma vez, depois de montar e antes de exportar. Devolve o avanço em mm."""
    from collections import Counter

    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = ob.data
    V = [v.co.copy() for v in me.vertices]
    viz = [[] for _ in V]
    for e in me.edges:
        a, b = e.vertices
        viz[a].append(b)
        viz[b].append(a)
    olho = set()
    for s in (1, -1):                                         # a calota: das ilhas pequenas à volta do olho, a de centro mais perto (a outra é a sobrancelha)
        c, visto, perto = Vector((s * X_OLHO, -.133, Z_OLHO)), set(), []
        for i in (i for i, v in enumerate(V) if (v - c).length < raio):
            if i in visto:
                continue
            ilha, fila = {i}, [i]
            while fila:
                for j in viz[fila.pop()]:
                    if j not in ilha:
                        ilha.add(j)
                        fila.append(j)
            visto |= ilha
            if len(ilha) <= 20:
                perto.append(((sum((V[k] for k in ilha), Vector()) / len(ilha) - c).length, sorted(ilha)))
        olho |= set(min(perto)[1])
    faces = [p for p in me.polygons if p.vertices[0] in olho]
    aberta = {i for e, n in Counter(k for p in me.polygons for k in p.edge_keys).items() if n == 1 for i in e}
    cantos = sorted(aberta & olho)
    prega = {i for i in aberta - olho if V[i].y > -.1362 and min((V[i] - Vector((s * X_OLHO, -.133, Z_OLHO))).length for s in (1, -1)) < raio}      # fundo da pálpebra virada para dentro: não cobre o globo, é ele que a deve tapar
    pele = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons if p.vertices[0] not in olho and not prega & set(p.vertices)])
    if len(olho) != 26 or len(cantos) != 12:
        raise RuntimeError(f"olho da leve: esperava 26 pontos e 12 na beira, achei {len(olho)} e {len(cantos)}")
    N = [n.vector.copy() for n in me.corner_normals]
    cod = me.attributes["custom_normal"]
    velho = np.empty(len(me.loops) * 2, np.int32)
    cod.data.foreach_get("value", velho)
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles if t.vertices[0] in olho]
    frente = Vector((0, 1, 0))
    W = [v.copy() for v in V]
    for s in (1, -1):
        meu = [i for i in cantos if V[i].x * s > 0]
        T = [t for t in tri if V[t[0]].x * s > 0]
        raios = [Vector((s * X_OLHO + x, -1., Z_OLHO + z)) for x in np.arange(-.020, .0201, .001) for z in np.arange(-.020, .0201, .001)]
        globo = lambda: [h[0].y if h[0] else None for h in map(lambda b, o: b.ray_cast(o, frente), [BVHTree.FromPolygons(W, T)] * len(raios), raios)]  # noqa: E731
        tapa = [h[0].y + folga if h[0] and h[1].y < 0 else -9. for h in (pele.ray_cast(o, frente) for o in raios)]
        lim = [t if g is None else None if t - folga > g else min(g, t) for g, t in zip(globo(), tapa)]      # só conta onde a pele cobre o globo
        fura = lambda: any(g is not None and m is not None and g < m - 1e-6 for g, m in zip(globo(), lim))  # noqa: E731

        def avancar(quem):
            while quem:
                for i in sorted(quem):
                    W[i].y -= passo
                    if V[i].y - W[i].y > .0136 or fura():
                        W[i].y += passo
                        quem.discard(i)
        avancar(set(meu))
    for i in cantos:
        me.vertices[i].co.y = W[i].y
    r = {i: round((V[i].y - W[i].y) * 1000, 1) for i in cantos}
    me.normals_split_custom_set(N)                            # as normais guardam-se em relação à face: as do olho refazem-se, as outras ficam como estavam
    cod = me.attributes["custom_normal"]
    novo = np.empty_like(velho)
    cod.data.foreach_get("value", novo)
    fora = np.ones(len(me.loops), bool)
    fora[[k for p in faces for k in p.loop_indices]] = False
    novo.reshape(-1, 2)[fora] = velho.reshape(-1, 2)[fora]
    cod.data.foreach_set("value", novo)
    me.update()
    return r


def mao(c, leve, base, vale, claro, quei):
    """Do rolo da manga à ponta dos dedos: palma clara, nós, veias, tendões, unha curta, a ponta do polegar e do indicador amarelada das ervas."""
    e = c.junta["LeftForeArm"]
    m, _ = C.mao_antebraco(c, "Left", 306 if leve else 1480, X_PELE, denso=lambda x: (.30 if leve else .22) * np.exp(-((x - e[0]) / .032) ** 2))
    D = ("Index", "Middle", "Ring", "Pinky")
    nos = [c.junta[f"LeftHand{d}{i}"] for d in D for i in (1, 2, 3)]
    jm, jh = c.junta["LeftHandMiddle1"], c.junta["LeftHand"]
    amarelo = lin(c.paleta["pele"]["erva_nos_dedos"])
    a = c.alta
    pontas = {}
    for d in D + ("Thumb",):                                 # ponta e eixo de cada dedo, medidos na pele
        o = c.junta[f"LeftHand{d}3"]
        V = a.V[a.W[:, c.i(f"LeftHand{d}3")] > .5]
        u = unit(c.ponta[f"LeftHand{d}3"][None] - o)[0]
        pontas[d] = (o + u * float(((V - o) @ u).max()), u)
    cima = np.array([0, 0, 1.])
    unhas = []
    for d, (q, u) in pontas.items():
        n = unit((cima - u * (cima @ u))[None])[0] if d != "Thumb" else unit(np.array([[.35, -.45, .80]]))[0]
        n = unit((n - u * (n @ u))[None])[0]
        unhas.append((q - u * .0070 + n * .0045, u, n, .0058 if d == "Thumb" else .0062 if d != "Pinky" else .0050, .0050 if d != "Pinky" else .0040))
    rm = M.Ruido(9, .015, 2)

    def tinta(P, cor):
        n_ = len(P)
        t = lambda k_: np.tile(k_, (n_, 1))  # noqa: E731
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0085) ** 2) for q in nos)
        pal = liso(jh[2] - .004, jh[2] - .018, P[:, 2]) * liso(jh[0] - .03, jh[0], P[:, 0])
        u = (P[:, 0] - jh[0]) / (jm[0] - jh[0])
        k = np.zeros(n_)
        for y0, a_ in ((-.014, .010), (.004, -.006), (.020, .004)):      # veias
            k = np.maximum(k, np.exp(-((P[:, 1] - jh[1] - y0 - a_ * u - .003 * np.sin(u * 7 + y0 * 300)) / .0018) ** 2))
        k = k * liso(-1.4, -.4, u) * liso(1.05, .8, u) * (1 - pal)
        te = np.zeros(n_)
        for d in D:                                          # tendões, do punho ao nó
            q = c.junta[f"LeftHand{d}1"]
            f = np.clip((P[:, 0] - jh[0]) / (q[0] - jh[0]), 0, 1.1)
            te = np.maximum(te, np.exp(-((P[:, 1] - (jh[1] + (q[1] - jh[1]) * f)) / .0022) ** 2))
        te = te * liso(.10, .45, u) * liso(1.05, .92, u) * (1 - pal)
        co = M.mistura(t(base * .82 + quei * .18), t(claro), .42 * pal)
        co = M.mistura(co, t(vale), .40 * np.clip(n, 0, 1) * (1 - .4 * pal))
        co = M.mistura(co, t(claro), .28 * te)
        co = co * (1 + .05 * rm(P))[:, None]
        h = .0009 * k + .0008 * te
        for d in D:                                          # pregas curtas por cima de cada junta e na dobra da palma
            for i in (2, 3):
                q = c.junta[f"LeftHand{d}{i}"]
                r = np.linalg.norm(P - q, axis=1)
                v = sum(np.exp(-((P[:, 0] - q[0] - s_) / .0008) ** 2) for s_ in (-.0022, 0, .0022)) * (r < .012)
                co = M.mistura(co, t(vale), .26 * np.clip(v, 0, 1))
                h = h - .0004 * np.clip(v, 0, 1)
        for q, u_, nn, la, co_ in unhas:                     # unha curta: mais clara, com a beira e a raiz marcadas
            r = P - q
            l_, w_, a_ = r @ u_, r @ np.cross(nn, u_), r @ nn
            z = np.maximum((abs(l_) / la) ** 2.6 + (abs(w_) / co_) ** 2.6, 0)
            on = (a_ > -.0035) * (np.linalg.norm(r, axis=1) < .014)
            co = M.mistura(co, t(claro * [1.02, .96, .94]), .60 * on * liso(1.05, .85, z))
            co = M.mistura(co, t(vale * .85), .55 * on * np.exp(-((z - 1.1) / .22) ** 2))
        for d, f in (("Index", 1.), ("Thumb", 1.)):
            q, u_ = pontas[d]
            co = M.mistura(co, t(amarelo), .42 * f * np.exp(-(np.linalg.norm(P - q + u_ * .004, axis=1) / .013) ** 4) * np.clip(.8 + .4 * rm(P * 1.7), 0, 1))
        cot = np.exp(-(np.linalg.norm((P - [e[0], e[1] + .032, e[2]]) * [.8, 1, 1], axis=1) / .020) ** 2)
        co = M.mistura(co, t(vale), .30 * cot)
        return co * (1 - .14 * k)[:, None], h
    m.tinta = tinta
    return m


def pelos(c, leve):
    """Grisalho riscado ao meio e alisado para trás, 28 à vista da testa à nuca; sobrancelha rala, a esquerda mais alta."""
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    a = sem_orelha(sob_a_touca(c.alta.V))
    risca = lambda V: np.exp(-(V[:, 0] / .0030) ** 2) * liso(-.10, -.125, V[:, 1])  # noqa: E731

    def campo(V):
        fundo = .020 if leve else .016
        return np.minimum(V[:, 2] - linha_cabelo(V), borda_touca(V) + fundo - V[:, 2])
    cal, _ = K.calota(c, campo, lambda V: .0052 - .0032 * risca(V), "cabelo", b, 110 if leve else 620, telha=(.012, .060, .5, .0016, 4), voltas=2, alisar=2, sombra=.35, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        """Fios que partem da risca e correm para o lado, ao longo da testa e por cima da orelha; um em três quase branco."""
        x, y, z = P.T
        u = z - linha_cabelo(P, False) - .22 * np.minimum(abs(x), .055)
        f = np.sin(u / .0021 * 2 * np.pi + 1.5 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * (np.sin(u / .0097 * 6.28 + 2 * ru(P)) > .25))
        d = z - linha_cabelo(P)
        cor = cor * (1 - .28 * liso(.004, -.001, d) - .30 * liso(-.010, .004, z - borda_touca(P)))[:, None]
        return cor * (1 - .55 * risca(P))[:, None], .0005 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.rosto_bvh, .0120, .0500, lambda u: 1.5480 + .0030 * np.sin(np.pi * (.10 + .75 * u)) - .0035 * u, .0052, (-.0004, .0018), ra * .85 + lin(c.paleta["pele"]["vale"]) * .15, 5 if leve else 9, y=-.27)
    so.V[:, 1] -= .0009
    cal.W, so.W = C.pesos_da_pele(c, cal.V, 8), c.w(len(so.V), Head=1)
    return {"cabelo": cal, "sobrancelha": so}


NO = np.array([0, .014, 1.489])              # onde os atilhos juntam o pano, na nuca


def touca(c, leve):
    """Linho lavado, justo: do alto da cabeça à nuca, com o carrapicho por baixo, franzido curto atrás e dois atilhos. As orelhas ficam de fora."""
    co = cores(c, "linho")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    c2 = copy.copy(c)                                        # o pano assenta na cabeça sem orelha
    c2.alta, c2._bvh = c.alta.copia(), {}
    c2.alta.V = sem_orelha(c.alta.V)

    def volume(V):
        """O carrapicho de 60 enche a nuca; em cima o pano, folgado, levanta 6 da borda e mais 6 atrás."""
        return .006 * liso(.004, .030, V[:, 2] - borda_touca(V)) + .006 * g(V, (0, .005, 1.62), (.07, .05, .05)) + .024 * g(V, (0, .032, 1.522), (.034, .040, .030))

    def rugas(P):
        """Franzido curto: leque de pregas que nasce no atilho e morre a meio do carrapicho; uma dobra mansa por cima da orelha."""
        x, y, z = P.T
        d = P - NO
        r = np.linalg.norm(d, axis=1)
        an = np.degrees(np.arctan2(x, z - NO[2] + .004))
        h = np.zeros(len(x))
        for a0, w, f in ((-74, 8, .8), (-50, 8, 1.), (-27, 7.5, .9), (-4, 7.5, 1.), (20, 7.5, .9), (43, 8, 1.), (68, 8, .8)):
            q = (an - a0) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.5) / .8) ** 2)) * liso(.006, .018, r) * liso(.085, .035, r)
        h = h * (y > -.035)
        for s, y0, w, f in ((1, -.060, .008, .5), (-1, -.066, .009, .55)):
            q = (y - y0 - .55 * (1.640 - z)) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q + 1.5) / .9) ** 2)) * liso(.035, .055, s * x) * liso(1.640, 1.625, z)
        a = np.arctan2(x, -(y + .060))                       # franzido miúdo que sai da barra, de altura desigual
        d_ = z - borda_touca(P) + .45 * np.maximum(-y - .10, 0) + .10 * np.maximum(.06 - abs(x), 0)
        f = np.sin(17 * a + 1.3 * np.sin(3 * a + 1)) * (.6 + .4 * np.sin(5 * a + 2))
        return h + .42 * f * liso(.006, .013, d_) * liso(.050 + .018 * np.sin(4 * a), .014, d_) * (y < .0)

    def tinta(P, _c):
        x, y, z = P.T
        h = rugas(P)
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        cs = np.exp(-(x / .0012) ** 2) * liso(1.54, 1.56, z)      # costura ao meio
        d = z - borda_touca(P)
        ps = np.exp(-((d - .0130) / .0012) ** 2)
        cor = M.mistura(cor, np.tile(co["vale"], (len(x), 1)), .30 * liso(1.526, 1.488, z) + .16 * liso(.012, .0, d))
        return cor * (1 - .26 * cs - .16 * ps)[:, None], .0028 * h - .0008 * cs - .0006 * ps
    ba, bo, alta, campo = CP.justo(c2, borda_touca, volume, "linho", co["base"], 190 if leve else 640, barra=.011, esp=.0024, n_barra=16 if leve else 34, folga=.0050, passo_liso=22, nome="touca", peso=lambda V, b: .30 + .30 * b + .40 * liso(-.02, .01, V[:, 1]) * liso(1.606, 1.566, V[:, 2]))
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * (.0030 * np.clip(rugas(m.V), -.8, 1) * (0 if leve else 1))[:, None]
        m.tinta = tinta
    if leve:                                                 # a barra entra por baixo do pano: sem risco preto entre os dois
        ba.V = ba.V + ba.normais(1) * (.0026 * liso(.003, .010, campo(ba.V)) * liso(.045, .020, campo(ba.V)))[:, None]
    o = {"touca": ba, "touca_barra": bo}
    q, n, _ = M.perto(alta.bvh(), NO + [0, .02, -.004])
    no, nn = q + n * .003, unit((n * [.4, 1, .3])[None])[0]
    ms = [AE.no_pano(no, nn, (0, 0, 1), (.017, .013, .011), "linho", co, voltas=2, leve=True, nome="touca_no")]
    b = c.parte("tudo")
    for s, L in ((1, .070), (-1, .060)):                     # os dois atilhos, de 5, pousam na nuca
        t = np.linspace(0, 1, 3 if leve else 5)
        P_ = np.c_[no[0] + s * (.004 + .014 * t), 0 * t, no[2] - .004 - L * t]
        for i in range(len(t)):
            h = b.ray_cast(M.Vector((P_[i, 0], .20, P_[i, 2])), M.Vector((0, -1, 0)), .4)[0]
            P_[i, 1] = max((h[1] if h else -.02) + .0045, no[1] - .002 - .05 * t[i])
        ms.append(M.varrer(P_, [(-.0027, -.0008), (-.0027, .0012), (.0027, .0012), (.0027, -.0008)], np.tile([0, 1., .15], (len(P_), 1)), "linho", co["base"] * .92))
    f = o["touca_atilho"] = M.juntar(ms, "touca_atilho")
    for m in (ba, bo, f, alta):
        m.W = c.w(len(m.V), Head=1)
    k = liso(no[2] - .010, no[2] - .070, f.V[:, 2])[:, None] * .75
    f.W = f.W * (1 - k) + k * c.w(len(f.V), Neck=1)
    return o, alta


# ==========================================================================
# Vestido
# ==========================================================================
def vestido(c, leve, gola):
    ca, li = cores(c, "castanha"), cores(c, "linho")
    cp = c.design["cores_pintadas"]["castanha"]
    pu, po = lin(cp["puido"]), lin(cp["po"])
    o, alto = {}, {}
    rb = AE.Anel(c.parte("tronco_pernas"), .18, 1.20, CY, nz=64, nt=96)
    rcin = lambda a: rb(a, np.full(np.shape(a), ZC)) + .0050  # noqa: E731   (o cinto aperta 5)
    zb = lambda a: Z_BARRA + .004 * np.sin(2 * np.asarray(a) + 1) + .003 * np.sin(5 * np.asarray(a))  # noqa: E731
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.08, CY, nz=48, nt=72)
    rq.pendurar(.88)
    sa = R.Saia(ZS, zb, rcin, (.264, .238, -.032), N_PREGAS, .044, semente=11, centro=(0, CY), nasce=.30, irregular=.32, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .232) - .010 * liso(.890, .950, z), folga_perna=.016, expoente=.62)
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.460 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .140
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.460 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .0075 + .0030 * liso(1.28, 1.20, V[:, 2]), "castanha", ca["base"], voltas=36, campo=campo, nome="vestido_corpo")
    # reto: do peito ao cinto a lã faz ponte e não desenha o corpo
    b = t.copia()
    b.alisar(190, .5)
    k = (liso(Z_EM, Z_EM + .03, t.V[:, 2]) * liso(1.285, 1.235, t.V[:, 2]) * liso(.190, .150, abs(t.V[:, 0])) * liso(CY + .03, CY - .02, t.V[:, 1]))[:, None] * .90
    t.V = t.V * (1 - k) + b.V * k
    ce = t.centros()
    an = AE.Anel([t.filtra((abs(ce[:, 0]) < .172) | (ce[:, 2] < 1.12))], Z_EM - .002, 1.25, CY, nz=36, nt=72)
    an.esticar(Z_EM - .002, 1.22, .75)
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.220, 1.150, t.V[:, 2]) * np.maximum(liso(.178, .152, abs(t.V[:, 0])), liso(1.11, 1.07, t.V[:, 2]))
    r2 = rr + np.maximum(an(th, t.V[:, 2]) - rr, 0) * k
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .100, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    at = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    rt = lambda a: at(a, np.full(np.shape(a), Z_EM + .002))  # noqa: E731

    def rugas(P):
        """Repuxos da axila para a faixa, e os que sobem do cinto, à frente e atrás. (x, z, direção, largura, força, lado: 1 frente, 0 costas)"""
        x, y, z = P.T
        h = np.zeros(len(x))
        fr = liso(CY + .02, CY - .03, y)
        for s, x0, z0, dx, dz, w, f, la in ((1, .158, 1.235, -.72, -.69, .012, 1.0, 1), (1, .150, 1.195, -.80, -.60, .012, .9, 1), (-1, .160, 1.230, -.55, -.83, .012, 1.0, 1), (-1, .148, 1.180, -.40, -.92, .011, .7, 1),
                                            (1, .060, 1.050, .30, .95, .013, .9, 1), (-1, .062, 1.050, .22, .97, .013, .9, 1), (-1, .108, 1.045, .40, .91, .012, .8, 1), (1, .104, 1.045, .46, .89, .012, .8, 1),
                                            (1, .162, 1.250, -.70, -.71, .013, 1.0, 0), (-1, .162, 1.245, -.74, -.67, .013, .9, 0), (1, .095, 1.050, .28, .96, .014, 1., 0), (-1, .088, 1.050, .20, .98, .014, 1., 0), (1, .030, 1.050, -.08, .99, .014, .8, 0),
                                            (-1, .130, 1.050, .40, .91, .012, .8, 0), (1, .055, 1.340, .62, -.78, .012, .6, 0), (-1, .055, 1.340, .60, -.80, .012, .6, 0)):
            u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
            v = v + .7 * u * u
            h += (1. if la else 1.35) * f * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .02, u) * liso(.14, .04, u) * (fr if la else 1 - fr)
        return h

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        fase, _ = sa._fase(a, 0 * a)
        pr = (R.onda(fase) - .62) * liso(Z_EM + .055, Z_EM, z)
        t_ = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        cor = R._cor_prega(np.clip(rugas(P) + 1.4 * pr, -1, 1), ca)
        cor = M.mistura(cor, t_(ca["crista"]), .40 * liso(1.290, 1.335, z))      # os ombros apanham luz e uso
        perto = np.hypot(x, y - gola.cy) < .140
        so = np.exp(-((gola.decote(P, -.001) - .009) / .0016) ** 2) * perto
        me = np.exp(-(x / .0012) ** 2) * (((y < CY) & (z > 1.235)) | (y > CY))      # abertura curta do peito; costura ao meio das costas
        om = np.exp(-((abs(x) - X_OM + .007) / .0014) ** 2)      # costura da cava
        cor = cor * (1 - .26 * so - .34 * me - .24 * om)[:, None]
        cor = M.mistura(cor, t_(ca["vale"]), .40 * liso(ZC + .030, ZC + .014, z))
        return cor, .0032 * np.clip(rugas(P), -1, 1) - .0010 * so - .0011 * me - .0008 * om
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0046)[:, None]
    # ---- franzido entre o corpo e o cinto: a lã tomba um pouco por cima dele ----
    a0, _ = sa.colunas(3 if leve else 5)
    nc = len(a0)
    fase, _ = sa._fase(a0, 0 * a0)
    on = R.onda(fase) - .60
    rc, r_t = rcin(a0), rt(a0)
    P_, Hh = [(r_t - .0035, np.full(nc, Z_EM + .009)), (r_t, np.full(nc, Z_EM))], [0 * on, 0 * on]      # a primeira volta é aba por baixo do corpo: tapa a fresta da emenda
    for z, dr, am, hh in ((ZC + .032, .0150, .0060, 1.2), (ZC + .0205, .0130, .0070, 1.), (ZC + .0140, .0075, .0040, .2)) if not leve else ((ZC + .024, .0140, .0065, 1.), (ZC + .0140, .0075, .0030, .2)):
        r = np.maximum(r_t * .25 + (rc + dr) * .75, rc + dr) if dr > .010 else rc + dr
        P_.append((np.maximum(r, rb(a0, np.full(nc, z)) + .007) + am * on, np.full(nc, z))), Hh.append(np.clip(on * 2.2 * hh, -1, 1) - (1 - min(hh, 1)) * .3)
    for z, dr in ((ZC + .008, .0010), (ZC - .004, .0002)):   # por dentro do cinto, encostado a ele: de cima não se vê o vão
        P_.append((rc + dr, np.full(nc, z))), Hh.append(-np.ones(nc))
    G = np.array([np.c_[np.sin(a0) * r, CY - np.cos(a0) * r, z] for r, z in P_])
    g = M.grade(G, "castanha", R._cor_prega(np.array(Hh), ca), fechada=True, nome="vestido_cintura")
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])[:nc] * unit((g.centros() - [0, CY, 0]) * [1, 1, 0])[:nc]).sum() < 0:
        g.inverter()
    g.W = pesos_tronco(c, g.V)
    g.tinta = tinta
    x_, y_, z_ = abs(t.V[:, 0]), t.V[:, 1], t.V[:, 2]
    peso = .30 + (.44 if leve else .28) * liso(.11, .165, x_) + .25 * liso(Z_EM + .03, Z_EM, z_) + .15 * liso(1.30, 1.33, z_)
    tl = M.reduzir(t, 262 if leve else 1000, np.clip(peso, .05, 1), uv=False)
    BO.emendar(tl, g, nc, 1, (0, CY), Z_EM)
    dentro_ = np.ones(len(tl.V), bool)                       # a malha reduzida não passa da costura do ombro: dobrava-se sobre a manga
    dentro_[np.unique(np.concatenate([np.array(k) for k in M.contornos(tl)]))] = False
    tl.V[dentro_, 0] = np.clip(tl.V[dentro_, 0], -X_OM + .010, X_OM - .010)
    We = pesos_tronco(c, g.V[nc: 2 * nc]).mean(0)                   # a emenda anda como um anel só: nem risco nem furo quando o tronco dobra
    for m_ in (tl, g):
        k = liso(.045, .003, abs(m_.V[:, 2] - Z_EM))[:, None]
        m_.W = m_.W * (1 - k) + We * k
    _decote(c, tl, gola)
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, ca)
        R.costurar(tl, mg, nm, c.junta[lado + "Arm"])
        t_ = mg.tinta                                        # cosido o corpo, o anel de dentro fica como aba curta por baixo dele: tapa a fresta
        A, jo = mg.V[nm: 2 * nm], c.junta[lado + "Arm"]
        mg.V[:nm] = A - unit((A - jo) * [0, 1, 1]) * .0070 - [np.sign(jo[0]) * .0035, 0, 0]
        mg.W[:nm] = mg.W[nm: 2 * nm]
        o["manga_" + k] = mg
        mg.tinta = t_
        ro = R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .0160, "castanha", dict(ca, base=ca["base"] * .92), colunas=10 if leve else 18, leve=leve, semente=s + 3, justo=.75)[0]
        ro.tinta = _tinta_rolo(c, lado, ca)
        o["rolo_" + k] = ro
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .02).astype(int))
    t.tinta = tl.tinta = tinta
    o["vestido_corpo"], o["vestido_cintura"], alto["vestido"] = tl, g, t
    g_ = o["gola"] = gola.malha("linho__camisa", li["base"] * .97, leve=leve, desce=.030)
    g_.W[:] = np.tile(_peso_gola(c, gola), (len(g_.V) // len(gola.th), 1))
    # ---- saia ----
    fo, de = R.malha_saia(sa, 4 if leve else 6, 8 if leve else 15, "castanha", "castanha__avesso", ca, virada=.014, dentro=.14, esp=.006 if leve else .0035, nome="vestido_saia")
    ha = AC.tabela_da_prega(sa, Z_BARRA - .01, ZS)

    def tinta_s(P, _c):
        """Vale escuro, crista clara; joelhos puídos; pó nos 60 da barra, em dente irregular."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), ca)
        jo = sum(np.exp(-(((x - s_ * .105) / .062) ** 2 + ((z - .440) / .064) ** 2) ** 1.5) for s_ in (1, -1)) * (y < CY)
        cor = M.mistura(cor, np.tile(pu * 1.12, (len(x), 1)), .62 * np.clip(jo, 0, 1) * np.clip(.75 + .35 * h, 0, 1))
        d = z - zb(a)
        n = .056 + .014 * np.sin(5 * a + 1) * np.sin(13 * a) + .006 * np.sin(41 * a + 2)
        cor = M.mistura(cor, np.tile(po * .80, (len(x), 1)), np.clip(liso(n + .014, n * .2, d) * (.50 + .20 * np.clip(h, -1, 1)), 0, 1))
        k2 = (R.onda(a * 32 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70) * liso(ZC - .070, ZC - .02, z)
        ps = np.exp(-((d - .0145) / .0016) ** 2)
        return cor * ((1 - .42 * np.clip(-k2, 0, 1)) * (1 - .24 * ps) * (1 - .45 * liso(ZC - .032, ZC - .014, z)))[:, None], .0036 * k2 - .0009 * ps
    fo.tinta = tinta_s
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    c.saia, c.rcin, c.rb = sa, rcin, rb
    o["cinto"] = R.cinto(lambda a, z: rcin(a) + (.0020 if leve else .0004), ZC, .026, .0030, "couro", lin(c.paleta["couro"]["base"]), 18 if leve else 44, (0, CY), ondula=.0010, leve=leve)
    o["cinto"].W = pesos_tronco(c, o["cinto"].V * [1, 1, 0] + [0, 0, ZC])
    return o, alto


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.305 and np.ptp(t.V[k][:, 0]) < .30 and abs(t.V[k][:, 0].mean()) < .04), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    t.V[ct] = Q
    k = liso(.050, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]      # junto da gola, os pesos dela
    G_ = _peso_gola(c, gola)
    a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
    t.W = t.W * (1 - k) + np.stack([np.interp(a, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * k
    livre = np.ones(len(t.V), bool)
    livre[ct] = False
    for _ in range(6):                                       # quem ficou por dentro da borda nova vai para fora dela e o pano relaxa
        a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
        rr = np.hypot(t.V[:, 0], t.V[:, 1] - gola.cy)
        re = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .006
        quem = livre & (rr < re) & (t.V[:, 2] > gola.base(a) - .026)
        t.V[quem, 0] = np.sin(a[quem]) * re[quem]
        t.V[quem, 1] = gola.cy - np.cos(a[quem]) * re[quem]
        V0 = t.V.copy()
        t.alisar(1, .5, liso(.040, .010, cKDTree(Q).query(t.V)[0]), borda=False)
        t.V[~livre] = V0[~livre]


def _manga(c, lado, s, leve, ca):
    """Lã justa, da cava ao rolo, com três rugas empurradas pela manga arregaçada."""
    x1 = X_ROLO - ALT_ROLO + .010
    dob = [(x1 - .016, .85, .0085, .004, .6 + s), (x1 - .040, 1., .0095, -.006, 2.4 + s), (x1 - .066, .8, .0110, .008, .3 * s), (X_OM + .030, .5, .013, .012, 3.6 - s)]
    xs = [X_OM - .020, X_OM, .214, .232, .250, .264, .277, .290, .301, .312, .323, .334, x1] if not leve else [X_OM - .018, X_OM + .002, .250, .300, x1]
    nm = 8 if leve else 16
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), lambda X: .0080 + .0030 * liso(.22, .27, X), dob if not leve else dob[1:2], "castanha", ca, s)

    def tinta(P, cor):
        x = abs(P[:, 0])
        return cor * (1 - .26 * liso(X_OM + .010, X_OM, x) - .34 * liso(x1 - .018, x1 - .004, x))[:, None]
    g.tinta = tinta
    return g, nm


def _tinta_rolo(c, lado, ca):
    j = c.junta[lado + "Arm"]
    ru = M.Ruido(17, .02, 2)

    def tinta(P, cor):
        """Três voltas: a sombra entre elas anda um pouco à roda do braço."""
        a = np.arctan2(P[:, 1] - j[1], P[:, 2] - j[2])
        u = (abs(P[:, 0]) - (X_ROLO - ALT_ROLO)) / ALT_ROLO + .05 * np.sin(a + .7) + .03 * ru(P)
        v = np.exp(-((u - .335) / .045) ** 2) + np.exp(-((u - .685) / .045) ** 2)
        return M.mistura(cor, np.tile(ca["vale"], (len(P), 1)), .75 * np.clip(v, 0, 1)), -.0016 * v
    return tinta


# ==========================================================================
# Sapatos e colheres
# ==========================================================================
def sapatos(c, leve):
    co = cores(c, "couro")
    qu, vi_ = (lin(c.paleta["couro"][k]) for k in ("quina", "vinco"))
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.115, .058), (0, .90, .42), .007, .0020, .045)]
    b, _ = R.calcado(c, "Left", .088, .0045, .0060, "couro", co["base"], 92 if leve else 300, 20 if leve else 60, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.070, .080, .085, .090]), larg_sola=.0025, bico=.003)
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(qu, (len(b.V), 1)), .70 * liso(y0 + .050, y0, b.V[:, 1]) * (b.V[:, 2] > .008))
    f0 = lambda P: np.exp(-(((P[:, 1] - to[1] + .052) / .0045) ** 2)) * liso(.030, .036, P[:, 2])  # noqa: E731

    def tinta(P, cor):                                       # a tira que o prende, só tinta: a saia tapa-a
        return M.mistura(cor, np.tile(vi_, (len(P), 1)), .75 * f0(P)), .0010 * f0(P)
    b.tinta = tinta
    li = cores(c, "linho")
    me = R.calca(c, "Left", .42, .066, 6 if leve else 8, [.42, .24, .066] if leve else [.42, .32, .22, .13, .066], .003, "linho__camisa", dict(li, base=li["base"] * .38), [], 1, nome="meia")
    return {"sapato_E": b, "sapato_D": b.espelhar(c.ossos), "meia_E": me, "meia_D": me.espelhar(c.ossos)}


def matriz_colheres(c):
    """Pendem do cinto e pousam na saia: a inclinação é a que a saia pede ali, com 3 de folga."""
    b = M.Malha(c.pecas["vestido_saia"].V, c.pecas["vestido_saia"].F, sup="?").bvh()
    px, py, pz = PIVO_COLHERES
    g = 0.
    for z in np.arange(.030, .134, .004):
        for x in np.linspace(-.028, .028, 9):
            h = b.ray_cast(M.Vector((px + x, -.5, pz - z)), M.Vector((0, 1, 0)), .5)[0]
            if h:
                g = max(g, np.arctan2(py + .010 - h.y, z))
    c.inclina_colheres = g
    print("colheres: inclinação", round(np.degrees(g), 1), flush=True)
    A = np.eye(4)
    A[1:3, 1:3] = [[np.cos(g), np.sin(g)], [-np.sin(g), np.cos(g)]]      # o fundo das conchas vai para a frente
    A[:3, 3] = PIVO_COLHERES
    return A


def colheres(c, versao):
    from comum import montar as MO
    def pintor(k):
        cor, rug, met, h = PR.pintor_colheres(k)
        if versao == "leve":                                 # a 2 mm por texel as cinco voltas viravam uma mancha preta
            w = k["mat"] != "madeira"
            cor[w] = lin(c.design["cores_pintadas"]["linho"]["base"]) * .72
        return cor, rug, met, h
    m = MO.de_prop(PR.colheres(versao), c, "sec_colheres", matriz_colheres(c), pintor)
    if versao == "leve":                                     # as voltas do cordel vinham com a face para dentro
        vira = np.array(M.SUPS)[m.sup] != "madeira"
        for i in np.unique(m.ilha[vira]):
            k = np.where((m.ilha == i) & vira)[0]
            A = m.V[np.maximum(m.F[k], 0)]
            n, ce = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), A.mean(1)
            if (n * (ce - m.V[np.unique(m.F[k][m.F[k] >= 0])].mean(0))).sum() < 0:
                for f in k:
                    q = 4 if m.F[f, 3] >= 0 else 3
                    o = np.r_[np.arange(q)[::-1], np.arange(q, 4)]
                    m.F[f], m.UV[f] = m.F[f][o], m.UV[f][o]
                    for x in ("nrm", "loc", "rel", "Nc"):
                        m.prop[x][f] = m.prop[x][f][o] * (-1 if x in ("nrm", "Nc") else 1)
    return m
