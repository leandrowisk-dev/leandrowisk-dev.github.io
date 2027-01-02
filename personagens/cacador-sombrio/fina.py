"""As formas finas do desenho aprovado, em descanso e já nas medidas do modelo (m). Vêm do código do conceito, com as correções da ficha.

`forma_(nome)` devolve (V, N, F, quina). A malha do jogo tira daqui a forma; o relevo tira daqui a normal e as beiras gastas. Nada disto se grava no repositório.
"""

import numpy as np

import esqueleto as E
import homem as Hm
import base as Ba
import campo as C
import vestes as Ve
import lua_nova as Ca
import palco
from base import chapa, forma, gauss, haste, liso, peca, ruido, smax, smin, unit
from homem import Corpo

Ba.MODULOS = Ba.MODULOS + ("fina",)
MEMO = {}


def _so(V, N, F, q, faces):
    us, inv = np.unique(F[faces], return_inverse=True)
    return V[us], N[us], inv.reshape(-1, 3), q[us]


def leva(p, avesso=False):
    """Placa (mm do conceito) -> (V, N, F, quina) no modelo. avesso=False tira a face de dentro, que nunca se vê."""
    F = p.F if avesso else p.F[~(p.dentro[p.F] > .5).all(1)]
    V, N, F, q = _so(np.asarray(p.V, float), np.asarray(p.N, float), F, np.asarray(p.quina, float), np.ones(len(F), bool))
    return E.sobe(V / 1000.), N, F, q


# --------------------------------------------------------------------------
# Gibão: tronco, sovacos e mangas numa só forma
# --------------------------------------------------------------------------
BARRA = 842.


def _corte_gibao(q):
    """Barra, decote, punho, racha de cada lado e uma à frente."""
    ax = np.abs(q.x)
    bar = BARRA + 5 * np.sin(np.arctan2(q.x, -(q.y + 25)) * 3 + 1)
    g = np.where(ax < 300, bar - q.z, -60.)
    r = np.hypot(q.x, (q.y + 20) * 1.02)
    g = smax(g, np.where(q.z > 1500, 66 - r, -60.), 6)
    g = smax(g, 20 * liso(985, 845, q.z) - np.abs(q.y + 30 + .15 * (985 - q.z)) - 200 * (ax < 60) - 60 * (q.z > 985), 5)
    g = smax(g, 14 * liso(1000, 845, q.z) - np.abs(q.x + 14) - 200 * (q.y > -30) - 60 * (q.z > 1000), 5)
    return np.maximum(g, ax - 742)


def _fora_gibao(P):
    c, b = Corpo(70), Corpo(10, "braco")
    ax = np.abs(P[:, 0])
    q = c(P)
    s, a = Ve._gomos(q)
    cin = gauss(q.z - 1120, 75)
    e = 9.5 * s ** .62 - 2.6 * gauss(s, .10)
    e = e * (1 - .35 * cin) * (1 - .55 * liso(1420, 1500, q.z)) + (1.6 * ruido(P, (60, 60, 26), 41) + 2.0 * ruido(P, (90, 90, 60), 42)) * s + 2.6 * cin * Ve.vinca(P, (120, 120, 24), 43) * s
    e = e + 20 * liso(1060, 850, q.z) + 6 * (q.y < -30) * liso(3, -3, q.x + 14 - .12 * (q.z - 1100)) * (q.z < 1120)
    hg = np.maximum(q.h - 7 - e, ax - 262)
    M = np.stack([ax, P[:, 1], P[:, 2]], 1)
    an = np.arctan2(P[:, 2] - 1484, -(P[:, 1] + 20))
    sa = np.abs(np.sin(an * 4 + .3))
    co = gauss(ax - 458, 80)
    p = Ve.vinca(M + np.stack([20 * np.cos(an), 0 * an, 0 * an], 1).astype(np.float32), (44, 120, 120), 61)
    m = 7.5 * sa ** .65 * (1 - .55 * co) * liso(190, 300, ax) + 2.2 * ruido(M, (30, 70, 70), 62) + 3.4 * co * np.clip(p, -.2, 1) + 2.6 * liso(330, 250, ax) * Ve.vinca(M, (30, 80, 80), 63) * liso(200, 240, ax) - 2 * liso(330, 250, ax)
    hm = np.maximum(np.maximum(b.h(M) - 6 - m + 26 * liso(262, 172, ax) ** 1.5, 172 - ax), np.maximum(1388 - P[:, 2], np.abs(P[:, 1] + 20) - 135))
    return smin(hg, hm, 34), q


@peca
def gibao():
    """Uma peça soldada: o sovaco é uma curva cheia, sem beira."""
    def f(P):
        h, q = _fora_gibao(P)
        return smax(h, _corte_gibao(q), 2.5).astype(np.float32)

    def quina(P):
        h, q = _fora_gibao(P)
        s, _ = Ve._gomos(q)
        ax = np.abs(q.x)
        sa = np.abs(np.sin(np.arctan2(q.z - 1484, -(q.y + 20)) * 4 + .3))
        w = np.where(ax < 215, .55 * liso(.72, 1, s), .5 * liso(.75, 1, sa) * (1 - gauss(ax - 458, 70)))
        g = _corte_gibao(q)
        return np.maximum(w, .8 * liso(-9, -2, g)), ((h < -9) & (g > -3)).astype(np.float32)
    return f, quina, (-760, -250, 815), (760, 170, 1625), 3.0


# --------------------------------------------------------------------------
# Bota: 0,300 de comprido, biqueira redonda, cano liso, sola de 0,008 rente ao couro, sem salto
# --------------------------------------------------------------------------
PE = [(198, 23, 44, 42, 30), (199, -16, 54, 54, 35), (199, -72, 46, 48, 40), (198, -124, 36, 38, 44), (196, -166, 29, 30, 43), (193, -196, 24, 24, 36)]
PEITO = [(-232, 27), (-196, 34), (-160, 43), (-120, 54), (-90, 74), (-62, 98), (-38, 116), (0, 114), (30, 84), (60, 66)]      # y, altura do couro acima da sola
SOLA = 8.                                                             # grossura à vista (mm); o chão fica em z -12,5


def _cano():
    """Raio do cano à volta do eixo da perna: lido do corpo e alisado. A grelha do corpo, usada a direito, deixava o couro aos quadrados."""
    c = Corpo(10)
    an, z = np.linspace(-np.pi, np.pi, 72, endpoint=False), np.arange(70., 492., 6.)
    r = np.arange(24., 112., 1.)
    A, Z, R = np.meshgrid(an, z, r, indexing="ij")
    h = c.h(np.stack([199 + R * np.sin(A), -20 - R * np.cos(A), Z], -1).reshape(-1, 3).astype(np.float32)).reshape(A.shape)
    fora = h > (6.0 + 4 * liso(330, 200, z))[None, :, None]
    k = np.where(fora.any(-1), fora.argmax(-1), len(r) - 1)
    from scipy import ndimage as ndi
    return ndi.gaussian_filter(r[k], (2.2, 2.6), mode=("wrap", "nearest"))


@peca
def bota():
    from scipy import ndimage as ndi
    from scipy.interpolate import PchipInterpolator
    R = _cano()
    pl = lambda P: haste(np.stack([P[:, 0], P[:, 1], 0 * P[:, 2] + 26], 1), [(p[0], p[1], 26, 60, p[4]) for p in PE], ref=(0, 0, 1))  # noqa: E731

    def corpo_(P):
        x, y, z = P[:, 0] - 199, P[:, 1] + 20, P[:, 2]
        a = (np.arctan2(x, -y) / (2 * np.pi) + .5) * 72
        ra = ndi.map_coordinates(R, [a, np.clip((z - 70) / 6, 7.5, len(R[0]) - 1)], order=1, mode="grid-wrap")
        cano = np.hypot(x, y) - ra * (1 - .16 * liso(70, 0, z))
        la = np.interp(-P[:, 1], [-q[1] for q in PE], [q[4] for q in PE]) - 2.2
        t = PchipInterpolator(*np.array(PEITO).T)(np.clip(P[:, 1], -232, 60))
        q = np.clip(1 + (pl(P) + 2.2) / la, 0, None)
        pe = ((q ** 2.5 + (np.maximum(z + 12.5 - SOLA, 0) / t) ** 2.5) ** (1 / 2.5) - 1) * np.minimum(la, t)
        mole = gauss(z - 196 - .35 * y + 4 * np.sin(x / 17), 11) * liso(-.2, .9, y / (np.hypot(x, y) + 1e-6)) + .8 * gauss(z - 226 + .45 * y, 12) * liso(.1, .9, x / (np.hypot(x, y) + 1e-6))
        return smin(cano, pe, 20) - 5.0 * Ve._fole(P) - 2.6 * mole

    def f(P):
        z = P[:, 2]
        d = smax(smax(corpo_(P), z - 470, 3), SOLA - 14 - z, 2)
        sola = smax(pl(P) - .4, np.abs(z + 12.5 - SOLA / 2) - SOLA / 2, 4)      # canto boleado
        return smin(d, sola, 1.5).astype(np.float32)

    def quina(P):
        z = P[:, 2]
        return np.maximum(.45 * liso(.55, .95, Ve._fole(P)), .6 * gauss(z + 12.5 - SOLA, 3.0)), ((z > 466)).astype(np.float32)
    return f, quina, (95, -260, -20), (300, 110, 490), 2.1


LINGUA = [(22, 1374), (104, 1398), (146, 1478), (161, 1560), (80, 1560), (62, 1500)]


@peca
def lingua():
    """Chata: sai da gola e mete-se atrás do broche, sem volume no ombro; uma só dobra."""
    c = Corpo(70)
    corte = lambda q: smax(forma(q.x, q.z, LINGUA, 10), q.y + 6, 6)  # noqa: E731

    def extra(q):
        do = np.interp(q.z, [1400, 1560], [84, 128])
        return np.interp(q.z, [1400, 1470, 1530], [36, 35, 25]) + 5.5 * gauss(q.x - do, 11) * liso(1390, 1440, q.z) + 1.2 * ruido(q.P, 50, 461)
    f, w = chapa(c, corte, sobe=0, esp=6, rolo=3, chanfro=6, cai=1.5, extra=extra, martelo=0)
    return f, w, (0, -260, 1350), (190, 30, 1600), 1.9


# --------------------------------------------------------------------------
# Capuz
# --------------------------------------------------------------------------
def figura_base():
    """A figura do conceito em descanso, com tudo o que fica por baixo da capa e da gola."""
    ps = Hm.Pose()
    f = Ba.Figura(ps)
    f.solta(gibao(), "ardosia", colide=True)
    Ve.par(f, Ve.gola(), "ardosia")
    for l in ("Left", "Right"):
        Ve.par(f, Ve.calca(), "calca", l)
    Ve.cintos(f)
    Ve.couraca(f)
    return f


def _cabeca():
    """Cara com rugas e olhos, pela cena do conceito."""
    import cena as Z
    Z.limpar()
    f = Ba.Figura(Hm.Pose())
    palco.cara(f, (0, -palco.MIRA, 1.75))
    a, o = f.panos
    V, F = np.asarray(a[1], float), np.asarray(a[2])
    return V, unit(C.normais(V, F)), F, np.zeros(len(V)), np.asarray(o[1], float), np.asarray(o[2]), np.asarray(o[4]["iris"], float)


def _luva():
    p = Ve.luva()
    c = Hm.Pose().h0("LeftHand") * 1000
    V = (p.V - c) * np.where(p.V[:, :1] > c[0], E.MAO, 1 + (E.MAO - 1) * liso(745, 769, p.V[:, :1])) + c
    return E.sobe(V / 1000.), np.asarray(p.N, float), p.F, np.asarray(p.quina, float)


SIMPLES = {"gibao": gibao, "bota": bota, "ponta": lambda: Ca.ponta_capuz(), "lingua": lingua}
COSTURADAS = {"gola_la": Ve.gola, "carcela": Ve.colchetes, "calca": Ve.calca, "coxote": Ve.coxote, "dobra": Ve.canhao, "punho": Ve.punho, "bracal": Ve.bracal, "peitoral": Ve.peitoral,
              "lamina_0": lambda: Ve.lamina(0), "lamina_1": lambda: Ve.lamina(1), "cinto_0": lambda: Ve.cinto(0), "cinto_1": lambda: Ve.cinto(1),
              "ombro_0": lambda: Ve.ombreira(0), "ombro_1": lambda: Ve.ombreira(1), "ombro_2": lambda: Ve.ombreira(2), "mascara": Ca.mascara, "capuz": Ca.capuz}


def _clipa(pol, conv):
    """Polígono cortado por outro, convexo."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(conv, np.roll(conv, -1, 0)))
    conv = conv if a > 0 else conv[::-1]
    for p, q in zip(conv, np.roll(conv, -1, 0)):
        d = lambda r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])  # noqa: E731,B023
        out = []
        for u, v in zip(pol, np.roll(pol, -1, 0)):
            if d(u) >= 0:
                out.append(u)
            if (d(u) >= 0) != (d(v) >= 0):
                out.append(u + (v - u) * d(u) / (d(u) - d(v)))
        pol = np.array(out)
    return pol


def forma_(nome):
    if nome not in MEMO:
        if nome == "luva":
            MEMO[nome] = _luva()
        elif nome == "cara":
            r = C.guardar("mod_cara", _cabeca, repr(Hm.HOMEM), repr(Hm.ROSTO), 3)
            MEMO["cara"] = (E.sobe(r[0]), *r[1:4])
            MEMO["olhos"] = (E.sobe(r[4]), None, r[5], r[6])
            return MEMO[nome]
        elif nome == "olhos":
            forma_("cara")
        elif nome in SIMPLES:
            MEMO[nome] = leva(SIMPLES[nome]())
        elif nome == "gola":
            import capa_fina
            MEMO[nome] = capa_fina.gola()
        else:
            MEMO[nome] = leva(COSTURADAS[nome]()[0])
    return MEMO[nome]


def espelha(m):
    V, N, F, q = m
    return V * [-1, 1, 1], N * [-1, 1, 1], F[:, ::-1], q


if __name__ == "__main__":
    import time
    for n in [*SIMPLES, *COSTURADAS, "luva", "cara"]:
        t = time.time()
        m = forma_(n)
        print(n, len(m[2]), np.round(m[0].min(0), 3), np.round(m[0].max(0), 3), f"{time.time() - t:.0f} s", flush=True)

