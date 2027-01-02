"""A capa B em T-pose: nasce pregueada na gola, cai por simulação sobre o corpo vestido e só depois recebe as larguras da ficha, as pregas de cima e a marca.

    capa() -> dict(E, W: metades m x n x 3 em metros do modelo, s: metros de pano por linha, fenda: linha onde o meio abre)
    gola() -> (V, N, F, quina) da gola do capuz, que pousa por cima de tudo
"""
import numpy as np
from scipy import ndimage as ndi

import esqueleto as E
import fina as Fi
import campo as C
import capas as K
import lua_nova as Ca
import vestes as Ve
from base import Placa, forma, liso, unit

LARGA = [(.33, .165), (.55, .150), (.80, .136), (1.02, .124), (1.14, .120), (1.24, .130), (1.45, .165), (1.60, .160), (1.70, .160)]      # altura, meia largura
RACHA, ABRE, VAO, BARRA = 1.10, .97, .010, .33
VIRA = {-1: (.064, .070), 1: (.050, .058)}                             # por aba: pano que se vira para fora, e meia abertura na barra
PONTA, TAM = 1.29, .62                                                # marca: altura da ponta, escala do desenho
PREGAS = {-1: [(.079, .0150, .020, .93, .3), (.112, .0085, .012, 1.16, 2.1), (.142, .0125, .017, 1.02, 4.0)],      # por aba: a partir do meio, fundo, meia largura, onde morre em baixo, fase
          1: [(.085, .0095, .014, 1.12, 1.2), (.109, .0150, .020, .95, 5.1), (.143, .0080, .011, 1.20, 3.3)]}


def meia(z):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(*np.array(LARGA).T)(np.clip(z, .33, 1.70))


def rolo(z, k):
    """Largura de pano virado na beira da racha da aba k: cresce até ao joelho e volta a fechar na ponta, que enrola."""
    return VIRA[k][0] * liso(ABRE, .50, z) ** .8 * (1 - .70 * liso(.52, .335, z))


def dobra(z, k):
    """Meia abertura: onde a beira virada faz a dobra."""
    return VAO * liso(ABRE, .80, z) + (VIRA[k][1] - VAO) * liso(ABRE + .02, .38, z) ** .85


def barra(u, k):
    """Altura da barra ao longo da aba (u = 0 na racha, 1 na beira de fora)."""
    f = .6 if k < 0 else 3.4
    return BARRA + .0075 * (1 + np.sin(2 * np.pi * 1.15 * np.asarray(u, float) + f)) + .012 * liso(.72, 1, u)


def marca(x, z):
    """Distância (m, negativa dentro) ao entalhe, no plano das costas."""
    k = TAM / 1000.
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    return forma((x / k + 18).ravel(), ((z - PONTA) / k + 1120).ravel(), Ca.MARCA, 1.6).reshape(x.shape) * k


def _normal(G):
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    N = unit(N)
    return N * np.sign(N[:len(N) // 3, :, 1].mean())


def _veste():
    """A figura em descanso, com botas e ombreira: o que a capa tem por baixo."""
    f = Fi.figura_base()
    for l in ("Left", "Right"):
        Ve.par(f, Fi.bota(), "couro_bota", l)
        Ve.par(f, Ve.canhao()[0], "avesso", l)
    return f


def _campo_modelo(f):
    """Distância (m) ao corpo vestido, no espaço do modelo."""
    V = np.vstack([g[0] for l in f.grupos.values() for g in l])
    return E.sobe(V)


def _faz():
    f = _veste()
    Q = K.Queda(f, K._topo(158, -14, 1560), 1420, [(0, 158), (150, 166), (330, 150), (500, 132), (700, 142), (1000, 155), (1420, 176)], abre=2, entra=100)
    L = [(-.95, 22, 17, 0, -4), (-.68, 34, 20, 0, -6), (-.36, 30, 20, 230, 0), (-.10, 22, 16, 420, 2), (.12, 22, 16, 420, -2), (.38, 32, 20, 220, 2), (.70, 34, 20, 0, 6), (.96, 22, 17, 0, 4)]
    D = K._pregueia(Q, L, nasce=-130., cheia=380.)
    Ew, We = K._cai(Q, D, 1.0, fenda=500.)
    X = [E.sobe(G / 1000.) for G in (Ew, We)]
    fe = int(np.searchsorted(Q.s, 500.))
    s = Q.s / 1000.
    # o que está por baixo: quão para trás vai o corpo vestido, por lado e altura
    B = _campo_modelo(f)
    lo, v = np.array([-.33, 0.]), .008
    M = np.full((83, 240), -9.)
    k = np.abs(B[:, 0]) < .32
    np.maximum.at(M, (((B[k, 0] - lo[0]) / v).astype(int), np.clip(B[k, 2] / v, 0, 239).astype(int)), B[k, 1])
    M = ndi.maximum_filter(M, (3, 3))
    M = np.where(M < -5, -.30, M)
    M = np.maximum(ndi.gaussian_filter(M, 1.0), ndi.gaussian_filter(M, 2.5))
    atras = lambda x, z: ndi.map_coordinates(M, [(x - lo[0]) / v - .5, z / v - .5], order=1, mode="nearest")  # noqa: E731
    X = [np.stack([ndi.gaussian_filter(G[..., c], (1.4, .9), mode="nearest") for c in range(3)], -1) for G in X]
    # larguras da ficha, linha a linha
    al = ndi.gaussian_filter1d(np.median(np.concatenate([X[0][:, 20:], X[1][:, :-20]], 1)[..., 2], axis=1), 2)
    for lado, G in ((-1, X[0]), (1, X[1])):
        for i in range(len(G)):
            z = al[i]
            t = liso(.05, .16, s[i])                                   # em cima dos ombros fica como nasceu
            dentro = max(dobra(z, lado) - rolo(z, lado), .002 * liso(ABRE, .90, z)) if i >= fe else 0.
            x = G[i, :, 0] * lado
            x0, x1 = (x[-1], x[0]) if lado < 0 else (x[0], x[-1])
            hi = np.quantile(x, .97)
            x1 = max(x1, hi)
            y = dentro + (x - x0) / (x1 - x0) * (meia(z) - dentro)
            G[i, :, 0] = lado * ((1 - t) * x + t * y)
    # dobras fundas em baixo, mansas à volta da marca; pregas de cima, da gola à cintura
    G = np.concatenate([X[0], X[1][:, 1:]], 1)
    m, n = G.shape[:2]
    c = n // 2
    S = np.repeat(s[:, None], n, 1)
    d = marca(G[..., 0], G[..., 2])
    w = liso(.055, .012, d) * (S < .62) * (S > .03)
    P = np.stack([ndi.gaussian_filter(G[..., q], (7, 16), mode="nearest") for q in range(3)], -1)
    G[..., 1] += w * (P[..., 1] - G[..., 1])
    N = _normal(np.stack([ndi.gaussian_filter(G[..., q], (4, 8), mode="nearest") for q in range(3)], -1))
    h = 0 * S
    for k_ in (-1, 1):
        for x0, fundo, la, morre, fase in PREGAS[k_]:
            z = G[..., 2]
            x0 = x0 + .006 * np.sin(z * 13 + fase)                     # nem direitas, nem iguais, nem do mesmo comprido
            fundo = fundo * (.78 + .22 * np.sin(z * 17 + 2 * fase))
            ap = meia(np.clip(z, 1.0, 1.6)) / .165                     # apertam para a cintura
            x = np.abs(G[..., 0]) - x0 * ap
            lg = la * (.55 + .45 * ap)
            h = np.maximum(h, (np.sign(G[..., 0]) == k_) * fundo * np.exp(-np.abs(x / lg) ** 1.8) * liso(morre, morre + .20, z))
    h = h * liso(.012, .030, d) * liso(-.02, .05, S)
    G = G + h[..., None] * N
    # folga: 0,013 ao gibão e aos cintos, 0,030 às pernas; para baixo só volta a encostar devagar
    fo = np.interp(G[..., 2], [.86, .96], [.036, .021])
    y = G[..., 1].copy()
    q = atras(G[..., 0], G[..., 2]) + fo
    alvo = np.where(S > .16, np.maximum(y, q), y)
    for i in range(1, m):
        alvo[i] = np.maximum(alvo[i], np.where(s[i] > .16, alvo[i - 1] - .22 * np.maximum(G[i - 1, :, 2] - G[i, :, 2], 0), -9))
    falta = alvo - y
    falta = np.maximum(ndi.gaussian_filter(falta, (2.5, 2.0), mode="nearest"), falta * (falta > .012))
    G[..., 1] += ndi.gaussian_filter(falta, (1.2, 1.0), mode="nearest")
    # o chão da marca é um painel: quase plano, e sempre por fora do corpo
    w = liso(.022, .004, d) * (S < .62)
    pl = np.stack([G[..., 0], G[..., 2], np.ones_like(S)], -1)
    k = (d < .010) & (S < .62) & (S > .05)
    co = np.linalg.lstsq(np.c_[pl[k], pl[k][:, 0] ** 2, pl[k][:, 1] ** 2], G[..., 1][k], rcond=None)[0]
    yp = np.concatenate([pl, pl[..., :1] ** 2, pl[..., 1:2] ** 2], -1) @ co
    yp += np.maximum((q - yp)[k].max() - .001, 0)
    G[..., 1] = G[..., 1] * (1 - w) + yp * w
    Ee, Ww = G[:, :c + 1].copy(), G[:, c:].copy()
    # a beira da racha é de cada aba: volta a abrir o que a junção fechou
    return Ee, Ww, X[0][:, -1], X[1][:, 0], s, np.array([fe])


def capa():
    if "capa" not in Fi.MEMO:
        r = C.guardar("mod_capa", _faz, LARGA, PREGAS, RACHA, ABRE, VAO, BARRA, VIRA, PONTA, TAM, Ca.MARCA, VERSAO)
        Ee, Ww, be, bw, s, fe = r
        fe = int(fe[0])
        Ee, Ww = Ee.copy(), Ww.copy()
        vinco = {}
        for G, b, j in ((Ee, be, -1), (Ww, bw, 0)):
            G[fe:, j] = np.c_[b[fe:, 0], G[fe:, j, 1], b[fe:, 2]]
            # a beira da racha vira-se para fora e mostra o forro
            a0 = rolo(G[:, j, 2], 1 if j == 0 else -1)
            N = _normal(np.stack([ndi.gaussian_filter(G[..., q], (3, 3), mode="nearest") for q in range(3)], -1))
            vinco[1 if j == 0 else -1] = a0, a0 / np.linalg.norm(np.diff(G, axis=1), axis=-1).sum(1)
            G[:] = K.vira(G * 1000, N, 1 if j else 0, a0 * 1000, alto=13.) / 1000
            k = 1 if j == 0 else -1                                    # a barra ondula, sempre para fora das pernas
            u = np.abs(np.linspace(0, 1, G.shape[1]) - (j != 0))
            t = liso(.56, .345, G[..., 2])
            G[..., 1] += t * .010 * (1 + np.sin(2 * np.pi * 1.35 * u + (1.0 if k < 0 else 4.2))) + .010 * t ** 2 * liso(.35, 0, u)
        Fi.MEMO["capa"] = dict(E=Ee, W=Ww, s=s, fenda=fe, vinco=vinco)
    return Fi.MEMO["capa"]


VERSAO = 5


def placa_capa():
    """A capa como malha no espaço do conceito (mm), para a gola pousar em cima."""
    c = capa()
    out = []
    for G in (c["E"], c["W"]):
        V = G.copy()
        V[..., 2] = E.desce(V[..., 2])
        N = _normal(G)
        m, n = G.shape[:2]
        i = np.arange(m * n).reshape(m, n)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        z = np.zeros(m * n, np.float32)
        out.append(Placa((V.reshape(-1, 3) * 1000).astype(np.float32), N.reshape(-1, 3).astype(np.float32), F, z, z))
    return out


def _folga_da_frente(V, N, F, q):
    """O alto da gola passa por fora da máscara e da beira do capuz, sem as cortar."""
    ang = lambda P: np.arctan2(P[:, 0], -(P[:, 1] + .06))  # noqa: E731
    B = np.vstack([Fi.forma_("mascara")[0], Fi.forma_("capuz")[0]])
    B = B[(B[:, 2] > 1.62) & (B[:, 2] < 1.76)]
    na, nz = 90, 36
    i = lambda P: (((ang(P) / (2 * np.pi) + .5) * na).astype(int) % na, np.clip((P[:, 2] - 1.62) / .004, 0, nz - 1).astype(int))  # noqa: E731
    R = np.zeros((na, nz))
    np.maximum.at(R, i(B), np.hypot(B[:, 0], B[:, 1] + .06))
    R = np.maximum.accumulate(R, 1)                                    # nunca fecha para cima
    R = ndi.gaussian_filter(ndi.maximum_filter(R, (5, 3), mode=("wrap", "nearest")), (1.6, 1.2), mode=("wrap", "nearest"))
    a, z = (ang(V) / (2 * np.pi) + .5) * na - .5, (V[:, 2] - 1.62) / .004 - .5
    al = ndi.map_coordinates(R, [a, np.clip(z, 0, nz - 1)], order=1, mode="grid-wrap") + .0060
    r = np.hypot(V[:, 0], V[:, 1] + .06)
    fr = liso(1.9, 1.4, np.abs(ang(V)))                               # só à frente; atrás já passa por fora
    k = 1 + np.maximum(al - r, 0) * liso(1.630, 1.655, V[:, 2]) * fr / r
    V = V * np.c_[k, k, np.ones(len(V))] + np.c_[0 * k, (k - 1) * .06, 0 * k]
    # duas dobras moles à volta do pescoço: quando a cabeça sobe ainda há pano
    t = ang(V)
    fo = ((.0070, .026, .006, .4), (.0060, .054, .009, 2.6))
    cai = alto_da_gola(t, V[:, 2].max()) - V[:, 2]
    a = sum(f * np.exp(-((cai - d - o * np.sin(t + fa)) / .0085) ** 2) for f, d, o, fa in fo) - .0028 * np.exp(-((cai - .040) / .007) ** 2)
    a = a * (.55 + .45 * np.cos(t)) + .25 * np.maximum(a, 0)
    k = 1 + a / np.hypot(V[:, 0], V[:, 1] + .06)
    V = V * np.c_[k, k, np.ones(len(V))] + np.c_[0 * k, (k - 1) * .06, 0 * k]
    return V, unit(C.normais(V.astype(np.float32), F)), F, q


def alto_da_gola(t, zmax):
    """Linha de cima da gola: à frente fica pelo queixo, e nunca a direito."""
    return zmax - .004 - .019 * (.5 + .5 * np.cos(t)) ** .8 - .0045 * (1 + np.sin(2 * t + .9)) - .0025 * (1 + np.sin(5 * t + 2.0))


def gola():
    def conta():
        f = Fi.figura_base()
        for p in placa_capa():
            f.solta(p, "couro_capa")
        Ve.ombro_direito(f)
        Ca.broche(f)
        antes = len(f.grupos.get("couro_fino", []))
        Ca.gola_capuz(f, Ca.capuz())
        V, N, F, at = f.grupos["couro_fino"][antes]
        k = ~(np.asarray(at["dentro"])[F] > .5).all(1)
        us, inv = np.unique(F[k], return_inverse=True)
        return E.sobe(V[us]), np.asarray(N, float)[us], inv.reshape(-1, 3), np.asarray(at["quina"], float)[us]
    c = capa()
    return _folga_da_frente(*C.guardar("mod_gola", conta, np.round(c["E"][:30:5, ::9], 4).tobytes(), VERSAO))


if __name__ == "__main__":
    import time
    t = time.time()
    c = capa()
    for z in (1.60, 1.45, 1.30, 1.14, 1.0, .8, .55, .36):
        X = np.concatenate([c["E"].reshape(-1, 3), c["W"].reshape(-1, 3)])
        q = X[np.abs(X[:, 2] - z) < .008]
        print(z, "x", np.round([q[:, 0].min(), q[:, 0].max()], 3), "y", np.round([q[:, 1].min(), q[:, 1].max()], 3))
    print(f"{time.time() - t:.0f} s")
    V, N, F, q = gola()
    print("gola", len(F), V.min(0), V.max(0), f"{time.time() - t:.0f} s")
