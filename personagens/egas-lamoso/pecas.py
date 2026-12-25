"""As peças do Egas, de dentro para fora: chama os módulos comuns com as medidas dele. A garnacha está em garnacha.py."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
CY = -.010                                   # eixo do tronco e da saia
Z1, Z2 = 1.000, .520                         # pivôs da saia
MEIA = .022                                  # meia haste: a palma encosta na face da vara

MACROS = {"weight": .95, "muscle": .72}
# o corpo do design saía de rapaz magro: aqui tem os 53 anos, o peito fundo e a barriga firme que ele pede
ALVOS = {"torso/measure-waist-circ-incr": 1., "torso/measure-shoulder-dist-incr": 1., "stomach/stomach-pregnant-incr": .30, "torso/torso-scale-depth-incr": .55, "torso/torso-scale-horiz-incr": 1., "neck/neck-scale-horiz-incr": .60,
         "neck/neck-scale-vert-decr": .30, "neck/neck-double-incr": .25, "head/head-age-incr": .95, "head/head-fat-incr": .45, "chin/chin-prominent-incr": .15, "eyebrows/eyebrows-trans-down": .25, "mouth/mouth-laugh-lines-in": .65,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-trans-down": .40, "eyes/{}-eye-bag-incr": .55, "eyes/{}-eye-corner1-down": .25}.items()}}

G_ = "sec_garnacha_"
SAIA = [G_ + k for k in ("FE", "FD", "F", "FF", "T", "TT")]
NOMES = ["sec_arma", "sec_pedra_1", "sec_pedra_2", "sec_medalha", "sec_manga_E", "sec_manga_D"] + SAIA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_pedra_1": {"RightHand": 1}, "sec_pedra_2": {"RightHand": 1}, "sec_medalha": {"Spine2": 1}, "sec_manga_E": {"LeftArm": 1}, "sec_manga_D": {"RightArm": 1},
         G_ + "FE": {"LeftUpLeg": .65, "Hips": .35}, G_ + "FD": {"RightUpLeg": .65, "Hips": .35}, **{G_ + k: {"LeftUpLeg": .25, "RightUpLeg": .25, "Hips": .5} for k in ("F", "FF")},
         **{G_ + k: {"LeftUpLeg": .2, "RightUpLeg": .2, "Hips": .6} for k in ("T", "TT")}}
MANGA = (.285, 0., 1.440)
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.7697, 1.6985, 1.655, .0297
X_COTA = .300                                # a cota some dentro da manga daqui para cima
MEDALHA = np.array([0, -.110, 1.470])


def matriz_vara(c):
    """Vara -> mundo na T-pose: deitada ao longo de Y, encostada à palma, a cabeça de ferro para o lado do polegar e o braço para o
    dos dedos: com o polegar para cima ela fica em pé, também no arquivo só com os 52 ossos."""
    return np.array(PR.matriz(tuple(1000 * palma(c, "Right", MEIA)), (0, -1, 0), (-1, 0, 0)))


def ossos(c):
    A = matriz_vara(c)
    E, P = (np.array(x) for x in PR.pendurar(PR.Matrix(A.tolist())))
    p, p1, p2 = A[:3, 3], (A @ E)[:3, 3], (A @ E @ P)[:3, 3]
    dz = np.array([0, 0, -1.])
    s = lambda x, y, z: np.array([x, y, z], float)  # noqa: E731
    L = [("sec_arma", "RightHand", p, p + A[:3, 2] * .20, None), ("sec_pedra_1", "sec_arma", p1, p1 + dz * .131, (0, -1, 0)), ("sec_pedra_2", "sec_pedra_1", p2, p2 + dz * .17, (0, -1, 0)),
         ("sec_medalha", "Spine2", MEDALHA, MEDALHA + dz * .22, None)]
    for k, lado, x in (("E", "Left", 1), ("D", "Right", -1)):
        a = s(MANGA[0] * x, MANGA[1], MANGA[2])
        L.append(("sec_manga_" + k, lado + "Arm", a, a + dz * .40, (0, -1, 0)))
    L += [(G_ + "FE", "Hips", s(.110, -.190, Z1), s(.160, -.330, .05), None), (G_ + "FD", "Hips", s(-.110, -.190, Z1), s(-.160, -.330, .05), None),
          (G_ + "F", "Hips", s(0, -.215, Z1), s(0, -.285, Z2), None), (G_ + "FF", G_ + "F", s(0, -.285, Z2), s(0, -.350, .05), None),
          (G_ + "T", "Hips", s(0, .190, Z1), s(0, .265, Z2), None), (G_ + "TT", G_ + "T", s(0, .265, Z2), s(0, .330, .05), None)]
    return L


def cores(c, k, pre=""):
    """base, vale, crista, avesso de `cores_pintadas`; `pre` escolhe a variante (sapato)."""
    d = c.design["cores_pintadas"][k]
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    b = lin(d[pre or "base"])
    p = pre + "_" if pre else ""
    return dict(base=b, vale=g(p + "vale", b * .5), crista=g(p + "crista", b * 1.2), avesso=g("avesso", b * .4) if not pre else b * .4)


# ==========================================================================
# Cabeça, mãos, cabelo e barba
# ==========================================================================
def gola_de(c, leve=False):
    return CP.Gola(c, 1.580, 1.640, .022, .0085, .0018, -.022, fundo=.045, colunas=16 if leve else 28, lado=.022)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: tira, lábio, avesso e borda da garnacha andam juntos em qualquer pose."""
    th, r = gola.th, gola._r0
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .006], 24)
    W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


def campo_cabelo(V):
    """Linha do cabelo: testa alta, entrada curta nas têmporas, costeleta, volta da orelha, nuca coberta."""
    x, y, z = V.T
    ax = abs(x)
    zl = np.interp(y, [-.156, -.144, -.124, -.106, -.090, -.076, -.058, -.036, -.018, -.002, .014, .044], [1.842, 1.840, 1.833, 1.812, 1.778, 1.728, 1.728, 1.774, 1.716, 1.668, 1.642, 1.634])
    zl = zl + .010 * np.exp(-((ax - .046) / .014) ** 2) * (y < -.09)
    f = z - zl
    o = np.sqrt(((y + .047) / .021) ** 2 + ((z - 1.749) / .038) ** 2) - 1
    f = np.where(ax > .066, np.minimum(f, o * .022), f)
    return f + .0025 * np.sin(ax * 170 + 1) * (y < -.11) + .0030 * np.sin(x * 210 + .8) * (y > .03)


def campo_barba(V):
    """Barba cheia, aparada em linha reta em cima e embaixo; bigode ligado a ela."""
    x, y, z = V.T
    ax = abs(x)
    alto = np.interp(y, [-.165, -.150, -.130, -.110, -.092, -.076, -.061], [1.688, 1.688, 1.691, 1.699, 1.716, 1.736, 1.740])
    baixo = np.interp(y, [-.160, -.130, -.106, -.086, -.066], [1.650, 1.644, 1.647, 1.655, 1.670])
    f = np.minimum(np.minimum(alto - z, z - baixo), -.054 - y)
    labio = np.sqrt((x / .025) ** 2 + ((z - 1.6930) / .0072) ** 2) - 1
    f = np.minimum(f, np.where(y < -.12, labio * .010, 9))
    buco = np.where((ax < .040) & (y < -.125), np.minimum(1.7215 - .30 * ax - z, z - 1.7046 + .55 * np.maximum(ax - .012, 0)), -9)
    canto = np.minimum(np.minimum(ax - .0255, .046 - ax), np.minimum(1.7125 - .25 * (ax - .026) - z, z - 1.684))      # o bigode desce e junta-se à barba
    f = np.maximum(f, np.where(y < -.105, canto, -9))
    return np.maximum(f, buco)


OLHO_DENSO = (.64, .34)                      # malha a mais nas pálpebras


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, claro, face = (lin(p[k]) for k in ("base", "vale", "crista", "face"))
    quei = base * .45 + face * .52
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO, -.135, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731
    cab, _ = C.cabeca(c, 820 if leve else 2300, 1.480, ajuste=gola.recuar, esconder=lambda V: liso(.004, .020, campo_cabelo(V)) - OLHO_DENSO[bool(leve)] * olho(V), orelha=.25 if leve else .35)
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .125) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.034 if leve else .008))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0095 if leve else .0065)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .014, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G = _peso_gola(c, gola)                                  # e anda com a gola
    q = np.maximum(liso(.002, -.012, ab), liso(1., .97, k))[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    boca = np.unique(np.concatenate([np.array(k) for k in M.contornos(cab)]))      # os dois lábios encostam
    q = cab.V[boca]
    boca = boca[(abs(q[:, 0]) < .030) & (abs(q[:, 2] - Z_BOCA) < .010) & (q[:, 1] < -.130)]
    cab.V[boca, 2] = Z_BOCA - .0005 + (cab.V[boca, 2] - Z_BOCA) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    ba = lin(c.paleta["cabelo"]["base"])
    f = RO.pintar(base, quei, vale, claro, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, barba=ba * .8, velho=.62, semente=9, x_boca=.0245, lado_fundo=1)
    ra = lin(c.paleta["cabelo"]["raiz"])

    def tinta(P, cor):
        cor = f(P, cor)
        cor = M.mistura(cor, np.tile(ba * .80, (len(P), 1)), .65 * liso(-.006, .004, campo_barba(P)))
        cor = cor * (1 - .30 * liso(1.664, 1.640, P[:, 2]) * liso(-.02, -.06, P[:, 1]))[:, None]      # sombra do queixo no pescoço
        return M.mistura(cor, np.tile(ra * 1.5, (len(P), 1)), .75 * liso(-.006, .004, campo_cabelo(P)))
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#9C9082", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 190 if leve else 760, c.junta["LeftHand"][0] - (.030 if leve else .040))
    n = m.normais()
    nos = np.zeros(len(m.V))
    for d in ("Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            nos += np.exp(-(np.linalg.norm(m.V - c.junta[f"LeftHand{d}{i}"], axis=1) / .009) ** 2)
    m.cor = np.tile(base * .75 + quei * .25, (len(m.V), 1)) * (1 - .16 * np.clip(nos, 0, 1) * (n[:, 2] > 0))[:, None]
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    p = c.paleta["cabelo"]
    b, pt, ra = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    alt = lambda V: .0075 + .0085 * liso(-.135, -.085, V[:, 1]) * liso(1.80, 1.85, V[:, 2]) + .0050 * liso(1.80, 1.72, V[:, 2]) * liso(-.02, .02, V[:, 1])  # noqa: E731
    cal, _ = K.calota(c, campo_cabelo, alt, "cabelo", b, 96 if leve else 500, telha=(.016, .11, .5, .0030, 4), voltas=2, alisar=3, sombra=.40)
    ru = M.Ruido(5, .012, 2)

    def tinta(P, cor):
        """Riscas do pente, da testa para a nuca; têmporas brancas."""
        x, y, z = P.T
        u = np.where(z > 1.80, x, np.sign(x) * (.070 + (1.80 - z) * .55 + .30 * (y + .05)))      # em cima corre em Y; dos lados desce para trás
        f = np.sin(u / .0052 * 2 * np.pi + 1.6 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .60 * (.5 - .5 * f) ** 1.5)
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .60 * (np.sin(u / .0131 * 2 * np.pi + ru(P * 2)) > .45))
        tem = np.exp(-(((y + .085) / .030) ** 2 + ((z - 1.775) / .035) ** 2))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .55 * tem)
        return cor * (1 - .35 * liso(.010, .000, campo_cabelo(P)))[:, None], .0007 * f
    cal.tinta = tinta
    o = {"cabelo": cal}
    ab = lambda V: .0060 + .0055 * liso(1.690, 1.665, V[:, 2]) * liso(-.09, -.13, V[:, 1])  # noqa: E731
    ba, _ = K.calota(c, campo_barba, ab, "cabelo", b, 64 if leve else 250, telha=(.010, .030, .5, .0014, 6), voltas=2, alisar=2, sombra=.40, nome="barba")
    rb = M.Ruido(9, .006, 2)

    def tinta_b(P, cor):                                     # pelo curto para baixo; queixo mais branco; a beira aparada fica nítida
        f = np.sin(P[:, 0] * 1500 + 3 * rb(P) + P[:, 2] * 200 * np.sign(P[:, 0]))
        cor = M.mistura(np.tile(b * .92, (len(P), 1)), np.tile(ra, (len(P), 1)), .55 * (.5 - .5 * f))
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .50 * (rb(P * 1.7) > .25) + .25 * np.exp(-(P[:, 0] / .018) ** 2) * (P[:, 2] < 1.69))
        return cor * (1 - .30 * liso(.004, -.001, campo_barba(P)))[:, None], .0004 * f
    ba.tinta = tinta_b
    o["barba"] = ba
    so = o["sobrancelha"] = K.sobrancelhas(c.rosto_bvh, .0110, .0500, lambda u: 1.7812 + .0036 * np.sin(np.pi * (.05 + .72 * u)) - .0018 * u, .0088, (.0018, .0002), b * .58, 4 if leve else 9, y=-.25)
    T = so.tris()[0]
    for _ in range(3):                                       # onde a pele ainda passa pela fita, a fita sai
        for w in ((1, 1, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)):
            for t in T:
                q = (np.array(w)[:, None] * so.V[t]).sum(0) / sum(w)
                h = c.rosto_bvh.ray_cast(M.Vector((q[0], -.25, q[2])), M.Vector((0, 1, 0)), .3)[0]
                if h is not None and q[1] > h[1] - .0004:
                    so.V[t, 1] -= q[1] - h[1] + .0005
    for x in o.values():
        x.W = c.w(len(x.V), Head=1)
    cal.W = C.pesos_da_pele(c, cal.V, 8)
    return o


# ==========================================================================
# Cota e sapatos
# ==========================================================================
def _manga_cota(c, lado, s, leve, co):
    """Justa, cinza-escura, do meio do braço ao punho; cinco botões de estanho do lado do mindinho."""
    e, w = c.junta["LeftForeArm"][0], c.junta["LeftHand"][0]
    fim = w - .016
    dob = [(e - .034, .85, .011, .012, 2.6 + s), (e, 1.10, .012, -.011, .5 + s), (e + .034, .85, .011, .011, 3.4 - s), (fim - .060, .7, .010, .008, 2.0 + s), (fim - .034, .6, .009, -.007, .4 * s)]
    xs = [X_COTA, .340, .390, .440, e - .046, e - .030, e - .014, e + .002, e + .018, e + .036, .590, .640, .690, .730, .752, fim] if not leve else [X_COTA, .400, e - .028, e + .008, e + .045, .66, fim]
    nm = 7 if leve else 13
    fg = lambda X: .0085 + .0030 * np.exp(-((X - e) / .06) ** 2) - .0050 * liso(.62, .74, X)  # noqa: E731
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[:3], "cota", co, s)
    f0 = g.tinta

    def tinta(P, cor):
        if f0 is not None:
            cor, rel = f0(P, cor)
        else:
            rel = np.zeros(len(P))
        x_ = abs(P[:, 0])
        fio = np.exp(-((x_ - fim + .010) / .0014) ** 2)
        return cor * (1 - .30 * fio)[:, None], rel - .0008 * fio
    g.tinta = tinta
    return g, nm, fim


def cota(c, leve):
    co = cores(c, "cota")
    es = lin(c.paleta["estanho"]["base"])
    o = {}
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        g, nm, fim = _manga_cota(c, lado, s, leve, co)
        o["cota_" + k], o["cota_boca_" + k] = g, BO.labio(g, nm, -1, .0030, .022, "cota", co["vale"], .001)
        if leve:
            continue
        b, sg = g.bvh(), 1 if lado == "Left" else -1
        j = c.junta[lado + "Arm"]
        bt = []
        for i in range(5):                                   # cinco botões, na linha do mindinho
            x = sg * (fim - .016 - .024 * i)
            d = unit(np.array([[0, .93, .37]]))[0]
            r = M.mais_longe(b, (x, j[1], j[2]), d, .15)
            q = np.array([x, j[1], j[2]]) + d * (r - .0006)
            bt.append(_botao(q, d, .0060, es))
        m = o["botoes_" + k] = M.juntar(bt, "botoes")
        m.W = AE.pesos_de(g, m.V, 4)
    return o


def _botao(q, d, r, cor):
    """Botão de estanho: calota baixa de seis lados."""
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    u = np.array([1., 0, 0])
    v = np.cross(d, u)
    an = lambda k, h: q + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * r * k + d * h  # noqa: E731
    g = M.limpar(M.grade(np.array([an(1, 0), an(.92, .0026), an(0, .0046)]), "estanho", cor, fechada=True, nome="botao"), 1e-6)
    if (g.normais() * d).sum() < 0:
        g.inverter()
    return g


def sapatos(c, leve):
    """Pretos, altos até z 160, bico redondo; só o bico aparece, e só no passo."""
    d = c.paleta["cota"]
    ba, qu, vi = (lin(d[k]) for k in ("sapato", "sapato_quina", "sapato_vinco"))
    to = c.junta["LeftFoot"]
    vs = [((to[0], -.120, .050), (0, .92, .38), .006, .0018, .045), ((to[0], -.090, .075), (0, .75, .66), .006, .0016, .045)]
    b, _ = R.calcado(c, "Left", .160, .006, .008, "cota__sapato", ba, 84 if leve else 330, 20 if leve else 60, vincos=vs, larg_sola=.003)
    y0 = b.V[:, 1].min()

    def tinta(P, cor):
        z = P[:, 2]
        cor = np.tile(ba, (len(P), 1))
        for p, n, l_, _, ext in vs:
            q = (P - np.asarray(p)) @ (np.asarray(n) / np.linalg.norm(n))
            cor = M.mistura(cor, np.tile(vi, (len(P), 1)), .6 * np.exp(-(q / .003) ** 2) * (abs(P[:, 0] - p[0]) < ext) * (z > .02))
        cor = M.mistura(cor, np.tile(qu, (len(P), 1)), .55 * liso(y0 + .05, y0 + .004, P[:, 1]) * (z > .012) + .35 * liso(.150, .158, z))
        cor = M.mistura(cor, np.tile(lin(c.paleta["vinho"]["po"]) * .5, (len(P), 1)), .35 * liso(.030, .006, z))
        return cor * (1 - .5 * np.exp(-((z - .0085) / .0020) ** 2))[:, None]
    b.tinta = tinta
    co = cores(c, "cota")
    me = R.calca(c, "Left", .46, .140, 6 if leve else 8, [.46, .28, .140] if leve else [.46, .36, .25, .140], .003, "cota", dict(co, base=co["base"] * .8), [], 1, nome="meia")
    o = {"sapato_E": b, "meia_E": me}
    o["sapato_D"], o["meia_D"] = b.espelhar(c.ossos), me.espelhar(c.ossos)
    return o


# ==========================================================================
# Vara, pedra e corrente de ofício
# ==========================================================================
def balanca(c, versao):
    from comum import montar as MO
    A = matriz_vara(c)
    E, P = (np.array(x) for x in PR.pendurar(PR.Matrix(A.tolist())))
    r = {"vara": MO.de_prop(PR.vara(versao), c, "sec_arma", A, PR.pintor_vara), "corrente_curta": MO.de_prop(PR.corrente_curta(versao), c, "sec_pedra_1", A @ E, PR.pintor_corrente_curta),
         "pedra": MO.de_prop(PR.pedra(versao), c, "sec_pedra_2", A @ E @ P, PR.pintor_pedra)}
    if versao == "leve":                                     # em props.py a argola da leve fica 14 mm acima da pedra: o fundo dela desce até entrar
        G = A @ E @ P
        z = (r["pedra"].V - G[:3, 3]) @ G[:3, 2]
        topo = z[z < -.035].max()                            # o cume da pedra; tudo o que está acima é argola
        fundo = (z > topo + .001) & (z < -.017)
        r["pedra"].V[fundo] += G[:3, 2] * (topo - .004 - z[fundo].min())
    return r


def oficio(c, p, versao, ps, poses=()):
    """A corrente de ofício, assentada no pano na pose parada. Cada elo é rígido: leva um peso só, o do pano debaixo dele; os da
    frente e a medalha vão com `sec_medalha`. `poses`: onde se confere que o pano não engole nem larga nenhum."""
    from comum import montar as MO
    nomes = ("garnacha_ombros", "garnacha_saia", "manga_E", "manga_D")
    pano = M.juntar([M.Malha(ps.malha(p[k]), p[k].F, sup="?") for k in nomes])
    pano.W = np.vstack([p[k].W for k in nomes])
    b = pano.bvh()
    meia = [(-.036, -.235, 1.312), (-.085, -.225, 1.372), (-.135, -.185, 1.455), (-.168, -.120, 1.545), (-.182, -.045, 1.615), (-.175, .030, 1.612), (-.140, .090, 1.588), (-.075, .120, 1.572), (0, .128, 1.566)]
    guia = np.array(meia + [(-x, y, z) for x, y, z in meia[-2::-1]])
    Q, N = AE.assentar(guia, b, .0012, 64, voltas=14)
    from mathutils import Vector
    from scipy.ndimage import gaussian_filter1d
    N = unit(gaussian_filter1d(N, 2.4, axis=0, mode="nearest"))      # em cima do ombro a curva é viva: o elo segue a média
    med = np.array([0, -.30, 1.250])
    h = b.ray_cast(Vector(med), Vector((0, 1, 0)), .3)[0]
    med[1] = h[1] - .004
    from scipy.spatial import cKDTree
    kd = cKDTree(Q)

    def normal(q):
        q = np.array(q) / 1000
        if np.linalg.norm(q - med) < .06:
            return (0, -1, .12)
        d, i = kd.query(q, 4)
        return tuple(unit((N[i] / np.maximum(d, 1e-4)[:, None]).sum(0)[None])[0])
    L = float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
    ob = PR.corrente_de_oficio(versao, caminho=[tuple(1000 * q) for q in Q], normal=normal, medalha_em=tuple(1000 * med))
    elo = np.array([a.value for a in ob.data.attributes["elo"].data])
    ce = {int(k): np.array(list(v)) / 1000 for k, v in ob["centros"].to_dict().items()}
    m = MO.de_prop(ob, c, "sec_medalha", np.eye(4), PR.pintor_corrente_de_oficio)
    im = c.i("sec_medalha")
    for k in np.unique(elo):
        q = ce[int(k)]
        w = MO.limitar(AE.pesos_de(pano, q[None], 5))[0]
        f = 1. if k == 99 else float(liso(.172, .150, abs(q[0])) * (q[1] < -.10))
        w = w * (1 - f)
        w[im] += f
        m.W[elo == k] = w
    # nenhum elo entra no pano: cada um sobe pela sua normal o que lhe faltar
    sobe = []
    for k in np.unique(elo):
        s = elo == k
        n = np.array(normal(tuple(1000 * ce[int(k)])))
        d = [(np.array(x[0]) - v) @ n for v, x in ((v, b.ray_cast(Vector(v + n * .03), Vector(-n), .06)) for v in m.V[s]) if x[0] is not None]
        d = np.array(d) if d else np.zeros(1)
        e = float(np.clip(d.max() + .0004 - (.0025 if k != 99 and versao == "cheia" else 0), -.012, .012))      # as pontas podem afundar 3: é lã grossa
        m.V[s] += n * e
        sobe.append(round(e * 1000, 1))
    print(f"corrente de ofício: caminho {L * 1000:.0f} mm, medalha em y {med[1] * 1000:.0f}; sobe", sobe, flush=True)
    def volta(W, V):                                         # da pose parada para a T-pose
        A = np.einsum("nb,bij->nij", W, ps.deltas())
        inv = np.linalg.inv(A[:, :3, :3])
        return np.einsum("nij,nj->ni", inv, V - A[:, :3, 3]), inv
    if poses:
        _escolher(c, m, elo, ce, normal, pano, ps, poses, volta)
    m.V, inv = volta(m.W, m.V)
    f = np.maximum(m.F, 0)
    m.prop["Nc"] = unit(np.einsum("nkij,nkj->nki", inv[f], m.prop["Nc"]))
    m.elo = elo
    return m


def _escolher(c, m, elo, ce, normal, pano, ps, poses, volta):
    """O elo é rígido e o pano do ombro dobra: entre o peso do pano e o do peito, e subindo até 5 mm, fica com o que menos afunda nas `poses`."""
    from mathutils import Vector
    pn = [(q, M.Malha(q.malha(pano), pano.F, sup="?")) for q in (ps, *poses)]
    bv = [(q, x.bvh()) for q, x in pn]
    pe = np.zeros(len(c.ossos))
    pe[c.i("Spine2")] = 1
    rel = {}
    for k in np.unique(elo):
        s = elo == k
        w0 = m.W[s][0]
        if w0[c.i("sec_medalha")] > .5:
            continue
        n = np.array(normal(tuple(1000 * ce[int(k)])))
        melhor = None
        for f in (0., .25, .5, .75, 1.):
            w = w0 * (1 - f) + pe * f
            W = np.tile(w, (int(s.sum()), 1))
            for h in (0., .0015, .003, .005):
                V, inv = volta(W, m.V[s] + n * h)
                nt = inv[0] @ n
                nota = 0.
                for q, b in bv:
                    D = np.einsum("b,bij->ij", w, q.deltas())
                    X_ = V @ D[:3, :3].T + D[:3, 3]
                    e = unit((D[:3, :3] @ nt)[None])[0]
                    d = [(np.array(x[0]) - v) @ e for v, x in ((v, b.ray_cast(Vector(v + e * .05), Vector(-e), .10)) for v in X_[::2]) if x[0] is not None]
                    d = np.array(d) if d else np.array([-.05])
                    nota += max(0., np.percentile(d, 85) - .0015) * 2 + max(0., -np.percentile(d, 85) - .004)
                if melhor is None or nota < melhor[0] - 1e-5:
                    melhor = (nota, f, h, w)
        m.V[s] += n * melhor[2]
        m.W[s] = melhor[3]
        rel[int(k)] = (melhor[1], round(melhor[2] * 1000, 1), round(melhor[0] * 1000 / len(bv), 1))
    print("elos (parte do peito, sobe, falta média mm):", rel, flush=True)
