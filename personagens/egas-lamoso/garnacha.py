"""A garnacha do Egas: tronco, saia até o chão e mangas em folha, sem cinto nem costura na cintura. Medidas em metros.

O tronco sai da pele (casca) até debaixo do braço; daí à barra é uma grade só, alinhada às doze pregas. As mangas são desenhadas na
pose parada, onde ele passa quase todo o tempo, e voltam à T-pose pelo inverso da mistura dos ossos."""
import numpy as np

import pecas as PE
from comum import avental as AE, corpo as C, malha as M, roupa as R, saia_perna as SP
from comum.malha import liso, unit

CY = PE.CY
Z_EM = 1.395                                 # onde a grade emenda na casca dos ombros
X_OM = .262                                  # cava
Z_F, Z_T = .040, .030                        # barra na frente; dos lados e atrás
N_PREGAS, FUNDO = 12, .050
BARRA = (.410, .350, CY + .005)
Z_MANGA = 1.010


def zb(a):
    a = np.asarray(a, float)
    return Z_T + (Z_F - Z_T) * liso(.2, .9, np.cos(a)) + .002 * np.sin(3 * a + 1)


def pesos_tronco(c, V):
    P = V.copy()
    P[:, 2] = np.maximum(P[:, 2], 1.12)
    return C.so_tronco(c, C.pesos_da_pele(c, P, 60, c.peso("Spine", "Spine1", "Spine2", "Hips") > .6), .0)


def pesos(c, V):
    """Tronco até a anca; daí para baixo as coxas, e no meio da frente e das costas dois ossos em cadeia, que só obedecem ao peso."""
    h = liso(1.18, 1.03, V[:, 2])[:, None]
    return pesos_tronco(c, V) * (1 - h) + h * SP.pesos(c, V, CY, PE.Z1, PE.Z2, lados=.40, centro=dict(pre=PE.G_, largura=.130, troca=.090, atras=(.200, .110), lado=.200, coxa_lado=.40, coxa_atras=.30))


def saia(c, topo):
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.42, CY, nz=60, nt=72)
    rq.pendurar(1.20)
    return R.Saia(Z_EM, zb, topo, BARRA, N_PREGAS, FUNDO, semente=4, centro=(0, CY), nasce=.10, irregular=.22, perna=lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .30), folga_perna=.014, expoente=.88)


def despor(ps, V, W):
    A = np.einsum("nb,bij->nij", W, ps.deltas())
    return np.einsum("nij,nj->ni", np.linalg.inv(A[:, :3, :3]), V - A[:, :3, 3])


# ==========================================================================
# Tronco e saia
# ==========================================================================
def tronco(c, gola, leve, vi):
    """(malha reduzida dos ombros, malha alta, raio da emenda por ângulo)."""
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (Z_EM - .05), X_OM + .03 - abs(V[:, 0])), 1.70 - V[:, 2])  # noqa: E731

    def campo(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .150
        d = np.minimum(np.minimum(V[:, 2] - Z_EM, X_OM - abs(V[:, 0])), 1.70 - V[:, 2])
        return np.minimum(d, np.where(perto, gola.decote(V, -.001), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, lambda V: .014 + .026 * liso(1.56, 1.40, V[:, 2]) * liso(.24, .19, abs(V[:, 0])), "vinho", vi["base"], voltas=30, campo=campo, nome="garnacha_ombros")
    t.W = C.pesos_da_pele(c, t.V, 50)
    k = liso(Z_EM + .085, Z_EM + .004, t.V[:, 2])[:, None]
    t.W = t.W * (1 - k) + pesos_tronco(c, t.V) * k
    q = .9 * liso(.250, .175, abs(t.V[:, 0]))                # pano largo: com o braço erguido o peito fica, só a cava sobe
    for b in ("LeftArm", "RightArm"):
        t.W[:, c.i("Spine2")] += t.W[:, c.i(b)] * q
        t.W[:, c.i(b)] *= 1 - q
    an = AE.Anel([t], Z_EM + .0005, Z_EM + .030, CY, nz=5, nt=96)
    return t, lambda a: an(a, np.full(np.shape(a), Z_EM + .002))


# ==========================================================================
# Mangas em folha
# ==========================================================================
def _ombro_largo(P, s):
    """O pano dobrado da cabeça da manga: a quina passa 75 do ombro, 10 graus de queda, beira redonda de 25. P na pose parada."""
    x, y, z = P[..., 0] * s, P[..., 1], P[..., 2]
    cx, cz = .215, 1.500
    X_, Z_, r = .306, lambda q: 1.632 - .176 * (q - .110), .026
    b = np.arctan2(z - cz, x - cx)
    k = liso(-.55, -.10, b) * liso(2.3, 1.7, b) * liso(.15, .06, abs(y - .005))
    co, se = np.cos(b), np.sin(b)
    lado = (X_ - cx) / np.maximum(co, 1e-3)
    alto = (Z_(cx) - cz) / np.maximum(se + .176 * co, 1e-3)
    d = np.minimum(lado, alto)
    d = d - r * .9 * np.exp(-((lado - alto) / .05) ** 2)     # a quina é redonda
    rr = np.hypot(x - cx, z - cz)
    n = np.maximum(rr, d) * k + rr * (1 - k)
    Q = P.copy()
    Q[..., 0], Q[..., 2] = s * (cx + co * n), cz + se * n
    return Q


FOLHA = (40., 158.)                          # de que lado do braço a folha pende: 0 = por fora, 90 = atrás, 180 = junto do corpo
FITA = .036                                  # largura da fita de cordeiro nas mangas
FITA_B, ROLO = .040, .011                    # na barra
ESP = .0105
TROCA = .26                                  # em quanto comprido a folha deixa o braço e passa a pender


class Pano:
    """Junta grades desenhadas na pose parada e devolve a malha na T-pose, com as normais de quando estava pendurada."""

    def __init__(self, ps):
        self.ps, self.gs = ps, []

    def __call__(self, P, W, N, sup, cor, ilha=0, uv=None, h=None, fechada=False):
        """P, W, N: (n, m, .); a face olha para N."""
        n, m = P.shape[:2]
        g = M.grade(P, sup, cor, fechada=fechada, uv=uv, ilha=ilha)
        g.W, g.Nc = W.reshape(n * m, -1).copy(), unit(N).reshape(-1, 3).copy()
        nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
        if (nn * g.Nc[g.F[:, 0]]).sum() < 0:
            Nc = g.Nc
            g.inverter()
            g.Nc = Nc
        g.h = np.zeros(n * m) if h is None else np.asarray(h, float).reshape(-1)
        self.gs.append(g)
        return g

    def juntar(self, nome, angulo=180.):
        ps = self.ps
        g = M.juntar(self.gs, nome)
        g.h = np.concatenate([x.h for x in self.gs])
        g.Nc = np.vstack([x.Nc for x in self.gs])
        A = np.einsum("nb,bij->nij", g.W, ps.deltas())
        inv = np.linalg.inv(A[:, :3, :3])
        g.V = np.einsum("nij,nj->ni", inv, g.V - A[:, :3, 3])
        g.Nc = unit(np.einsum("nij,nj->ni", inv, g.Nc))
        g.angulo = angulo
        return g


def _normais(P, para, fechada=False):
    """Normais de uma grade, para o lado de `para` (n, m, 3)."""
    X = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if fechada else P
    di, dj = np.gradient(X, axis=0), np.gradient(X, axis=1)
    N = unit(np.cross(dj, di))
    N = N[:, 1:-1] if fechada else N
    return N * np.sign((N * para).sum(-1).sum() + 1e-12)


def leitor(g, F_):
    """Leitor de campos sobre a malha `g` (F_: valores por vértice): acha o triângulo do ponto e interpola nele."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    T, _, _ = g.tris()
    b = BVHTree.FromPolygons([tuple(v) for v in g.V], [tuple(int(i) for i in t) for t in T])

    def ler(Q):
        k = np.array([b.find_nearest(Vector(q))[2] for q in Q])
        A, B, C_ = (g.V[T[k, i]] for i in range(3))
        u, v, w = B - A, C_ - A, Q - A
        uu, uv, vv, wu, wv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1), (w * u).sum(1), (w * v).sum(1)
        d = np.maximum(uu * vv - uv * uv, 1e-18)
        s_, t_ = np.clip((vv * wu - uv * wv) / d, 0, 1), np.clip((uu * wv - uv * wu) / d, 0, 1)
        return F_[T[k, 0]] * (1 - s_ - t_)[:, None] + F_[T[k, 1]] * s_[:, None] + F_[T[k, 2]] * t_[:, None]
    return ler


def manga(c, ps, lado, leve, vi, fo, rp):
    """Cabeça da manga fechada em volta do braço até meio dele; dali para baixo só a folha, atrás. `rp(a, z)`: raio da garnacha.
    Devolve {pano, forro, fita} na T-pose; o primeiro anel do pano (colunas) fica por dentro da cava."""
    s = 1 if lado == "Left" else -1
    k_ = "ED"[s < 0]
    j = c.junta[lado + "Arm"]
    nm = 16 if leve else 24
    th = np.linspace(0, 2 * np.pi, nm, endpoint=False)
    # o braço roda sobre si: de que lado de fora ficou, na pose parada, o que na T-pose está em cima
    D = ps.delta(lado + "Arm")[:3, :3]
    ex = D @ np.array([s, 0, 0.])
    pl = lambda v: unit((v - ex * (v @ ex))[None])[0]  # noqa: E731
    cima, fora_, tras = pl(D @ np.array([0, 0, 1.])), pl(np.array([s, 0, 0.])), pl(np.array([0, 1., 0]))
    roda = np.arctan2(cima @ tras, cima @ fora_)
    print("manga", k_, "o braço rodou", round(float(np.degrees(roda))), "graus", flush=True)
    tw = th + roda
    fim = .376 + .034 * np.cos(tw) + .036 * np.sin(tw)       # comprida por fora e atrás, curta na frente: a boca corre em diagonal
    comp = fim - X_OM
    ts = np.array([-.10, .02, .20, .42, .64, 1.]) if not leve else np.array([-.10, .02, .45, 1.])
    ts = np.repeat(ts[:, None], nm, 1)
    ts[-2] = 1 - FITA / comp
    Xs = X_OM + comp[None] * ts
    xs = np.linspace(X_OM - .03, .43, 14)
    _, Rr = R.raios_braco(c, lado, xs, nm)
    Rb = np.array([[np.interp(Xs[i, k], xs, Rr[:, k]) for k in range(nm)] for i in range(len(ts))])
    Rb = Rb + .014 + .028 * liso(.05, 1, ts)
    Rb[0] -= .010                                            # o anel de dentro nunca passa pelo ombro
    P = np.stack([s * Xs, j[1] + Rb * np.sin(th), j[2] + Rb * np.cos(th)], -1)
    W = C.pesos_da_pele(c, P.reshape(-1, 3), 12)
    Q = C.deformar(P.reshape(-1, 3), W, ps.deltas()).reshape(P.shape)
    Q = _ombro_largo(Q, s)
    W = W.reshape(*P.shape[:2], -1)
    A3 = C.deformar(np.c_[s * Xs.mean(1), np.full(len(ts), j[1]), np.full(len(ts), j[2])], W.mean(1), ps.deltas())
    Nt = _normais(Q, Q - A3[:, None], True)
    g = np.degrees(tw) % 360
    cols = np.where((g >= FOLHA[0] - 1) & (g <= FOLHA[1] + 1))[0]
    cols = cols[np.argsort(g[cols])]
    # ---- a folha ----
    A = Q[-1, cols]
    a0, r0 = np.degrees(np.arctan2(s * A[:, 0], -(A[:, 1] - CY))), np.hypot(A[:, 0], A[:, 1] - CY)
    u = np.linspace(0, 1, len(cols))
    ub = np.r_[0, np.linspace(FITA / .32, 1 - FITA / .32, len(cols) - 2), 1]
    a1 = 97 + 60 * ub
    r1 = np.array([rp(np.array([np.radians(s * a)]), np.array([Z_MANGA]))[0] for a in a1]) + .030 + .050 * liso(.5, 0, ub)
    H = float(A[:, 2].mean() - Z_MANGA)
    t = np.r_[np.linspace(0, 1 - FITA / H, 7 if leve else 11)[1:], 1]
    # o cotovelo fica sempre à frente da folha: a cada altura, até que ângulo chega o braço por trás
    a_ = c.alta.V[c.alta.W[:, [c.i(lado + x) for x in ("Arm", "ForeArm")]].sum(1) > .7]
    B_ = C.deformar(a_, c.alta.W[c.alta.W[:, [c.i(lado + x) for x in ("Arm", "ForeArm")]].sum(1) > .7], ps.deltas())
    ab, zs = np.degrees(np.arctan2(s * B_[:, 0], -(B_[:, 1] - CY))), np.linspace(Z_MANGA - .03, 1.45, 30)
    atras = np.array([ab[abs(B_[:, 2] - z) < .045].max(initial=0) for z in zs])
    from scipy.ndimage import gaussian_filter1d
    atras = gaussian_filter1d(np.maximum.accumulate(atras[::-1])[::-1], 3.5, mode="nearest")      # daí para baixo cai a direito
    L, hh = [A], [np.zeros(len(cols))]
    for q in t:
        z = A[:, 2] + (Z_MANGA + .010 * u - A[:, 2]) * q
        k = q ** .8
        uu = u + (ub - u) * liso(0, .10, q)
        al, r = a0 + (a1 - a0) * k, r0 + (r1 - r0) * k
        al = np.maximum(al, np.interp(z, zs, atras) * liso(0, .28, q) + 3 + 14 * ub)
        o = R.onda(uu * 2.5 + .30) - .55
        r = r + .020 * liso(0, .8, q) * o
        ra = np.radians(s * al)
        r = np.maximum(r, rp(ra, z) + (.030 if s > 0 else .058) * float(liso(0, .15, q)) + .004)
        L.append(np.c_[np.sin(ra) * r, CY - np.cos(ra) * r, z]), hh.append(np.clip(o * 2.2, -1, 1) * liso(0, .5, q))
    L, hh = np.array(L), np.array(hh)
    for _ in range(1 if leve else 3):
        L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    n = len(L)
    Nl = _normais(L, (L - [0, CY, 0]) * [1, 1, 0])
    Nl[0] = unit(Nl[0] + Nt[-1, cols])
    Nt[-1, cols] = Nl[0]
    q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=2).mean(1))]
    kk = liso(0, TROCA, q)[:, None, None]
    so = np.zeros(len(c.ossos))
    so[c.i("sec_manga_" + k_)] = 1
    Wl = W[-1, cols][None] * (1 - kk) + so * kk
    # ---- UV em metros: tubo e folha numa ilha cada ----
    dl = np.r_[np.zeros((1, nm)), np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2), 0)]
    larg = np.linalg.norm(np.diff(np.vstack([Q[-2], Q[-2, :1]]), axis=0), axis=1)
    uvt = (np.tile(np.r_[0, np.cumsum(larg)][None], (len(Q), 1)), -np.c_[dl, dl[:, :1]])
    dc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[-1], axis=0), axis=1))]
    uvf = (np.tile(dc[None], (n, 1)), -np.tile(q[:, None], (1, len(cols))))
    # ---- fora: cor de vinho, menos a volta da boca, onde a fita toma o lugar dele ----
    pa = Pano(ps)
    enr = .5 * np.sin(3 * th + 1 + s) * liso(0, .6, ts)
    pa(Q, W, Nt, "vinho", vi["base"], 0, uvt, enr, True)
    pa(L, Wl, Nl, "vinho", vi["base"], 1, uvf, hh)
    nt = len(Q)
    fora = pa.juntar("manga_" + k_)
    so_fita = np.zeros(len(fora.F), bool)
    ft = nm * (nt - 1)
    esq = set(cols[:-1].tolist())                            # faces do tubo que continuam na folha
    for i in range(nt - 1):
        for x in range(nm):
            so_fita[i * nm + x] = i == nt - 2 and x not in esq
    mc = len(cols) - 1
    for i in range(n - 1):
        for x in range(mc):
            so_fita[ft + i * mc + x] = i == n - 2 or x in (0, mc - 1)
    # ---- a volta da boca: tubo pela frente, beira de dentro, barra e beira de fora ----
    B, D, NB, WB = [], [], [], []

    def ponto(P1, P0, N1, w):
        B.append(P1), D.append(P0), NB.append(N1), WB.append(w)
    x = (cols[-1] + 1) % nm
    while x != cols[0]:                                      # pela frente do braço, do lado do corpo para o de fora
        ponto(Q[-1, x], Q[-2, x], Nt[-1, x], W[-1, x])
        x = (x + 1) % nm
    ponto(Q[-1, cols[0]], Q[-2, cols[1]], Nl[0, 0], W[-1, cols[0]])
    for i in range(1, n - 1):
        ponto(L[i, 0], L[i, 1], Nl[i, 0], Wl[i, 0])
    ponto(L[-1, 0], L[-2, 1], Nl[-1, 0], Wl[-1, 0])
    for y in range(1, mc):
        ponto(L[-1, y], L[-2, y], Nl[-1, y], Wl[-1, y])
    ponto(L[-1, -1], L[-2, -2], Nl[-1, -1], Wl[-1, -1])
    for i in range(n - 2, 0, -1):
        ponto(L[i, -1], L[i, -2], Nl[i, -1], Wl[i, -1])
    ponto(Q[-1, cols[-1]], Q[-2, cols[-2]], Nl[0, -1], W[-1, cols[-1]])
    B, D, NB, WB = (np.array(v) for v in (B, D, NB, WB))
    f = D - B
    out = {}
    fora = _tira(fora, ~so_fita)
    if leve:
        fi, Nf, cc = [D, B, B - NB * ESP], [NB, NB - unit(f) * .6, -NB - unit(f)], [1.04, .98, .72]
    else:
        fi = [D, D - f * .16 + NB * ROLO * .85, D - f * .84 + NB * ROLO, B - f * .06 + NB * .001, B - NB * ESP]
        Nf = [NB + unit(f) * .7, NB + unit(f) * .35, NB - unit(f) * .5, -unit(f), -NB - unit(f) * .6]
        cc = [.62, 1.04, 1.08, .92, .70]
    pf = Pano(ps)
    vf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([B, B[:1]]), axis=0), axis=1))]
    hf = np.r_[0, np.cumsum([np.linalg.norm(b - a, axis=1).mean() for a, b in zip(fi[:-1], fi[1:])])]
    pf(np.array(fi), np.tile(WB, (len(fi), 1, 1)), np.array(Nf), "forro", np.array(cc)[:, None, None] * np.ones((len(fi), len(B), 1)) * fo["base"], 0, (np.tile(vf[None], (len(fi), 1)), -np.tile(hf[:, None], (1, len(vf)))), None, True)
    fita = pf.juntar("manga_fita_" + k_, 60.)
    fita.ilha = (np.arange(len(fita.F)) % len(B)) // 11
    # ---- dentro: cordeiro, mais escuro no fundo ----
    pd = Pano(ps)
    lt = [nt - 1, nt - 2, nt - 3] if not leve else [nt - 1, nt - 2]
    esc = np.array([1., .8, .42] if not leve else [1., .5])[:, None, None]
    pd(Q[lt] - Nt[lt] * ESP * np.array([1., 1.3, 1.6][:len(lt)])[:, None, None], W[lt], -Nt[lt], "forro", esc * np.ones((len(lt), nm, 1)) * fo["base"] * .9, 0, (uvt[0][lt], uvt[1][lt]), None, True)
    li = np.arange(n)
    pd(L[li] - Nl[li] * ESP, Wl[li], -Nl[li], "forro", fo["base"] * .95, 1, (uvf[0][li], uvf[1][li]), -hh[li])
    dentro = pd.juntar("manga_forro_" + k_)

    def tinta(P, _c):
        h = ler(P)[:, 0]
        cor = R._cor_prega(np.clip(h * 1.1, -1, 1), vi)
        x_ = abs(P[:, 0])
        co = np.exp(-((x_ - X_OM - .004) / .0016) ** 2) * (P[:, 2] > 1.40)
        cor = M.mistura(cor, np.tile(vi["crista"], (len(P), 1)), .30 * liso(1.55, 1.60, P[:, 2]))
        return cor * (1 - .30 * co)[:, None], .0030 * np.clip(h, -1, 1) - .0012 * co
    ler = leitor(fora, fora.h[:, None])
    fora.tinta = tinta

    def tinta_f(P, cor):
        h = lerd(P)[:, 0]
        return cor * (1 + .16 * np.clip(h, -1, 1))[:, None], 0 * h
    lerd = leitor(dentro, dentro.h[:, None])
    dentro.tinta = tinta_f
    out["manga_" + k_], out["manga_fita_" + k_], out["manga_forro_" + k_] = fora, fita, dentro
    return out, nm


def _tira(m, fica):
    """`filtra` que também leva a altura das pregas."""
    F = m.F[fica]
    n = m.filtra(fica)
    n.h = m.h[np.unique(F[F >= 0])]
    return n


# ==========================================================================
# Tudo junto
# ==========================================================================
def rugas(P):
    """O que a lã grossa faz no peito: fios tensos do ombro à axila e a queda das espáduas."""
    x, y, z = P.T
    h = np.zeros(len(x))
    for s, x0, z0, dx, dz, w, f in ((1, .200, 1.555, -.55, -.83, .013, .9), (-1, .204, 1.552, -.62, -.78, .013, .8), (1, .165, 1.570, -.34, -.94, .015, .6), (-1, .160, 1.570, -.30, -.95, .014, .7)):
        u, v = (s * x - x0) * dx + (z - z0) * dz, -(s * x - x0) * dz + (z - z0) * dx
        v = v + .6 * u * u
        h += f * np.where(y < CY, 1., .75) * (np.exp(-(v / w) ** 2) - .85 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.03, .03, u) * liso(.26, .10, u)
    return h


def miudas(a, z):
    """Dobras finas entre as doze grandes: correm quase a prumo e não chegam todas à barra."""
    f = np.sin(41 * a + 1.6 * np.sin(3.1 * z + 2 * a) + 1) * np.clip(np.sin(5 * a + 2.3 * z + .6), 0, 1)
    f += .8 * np.sin(29 * a - 1.2 * np.sin(4.3 * z + 1) + 3) * np.clip(np.sin(3 * a - 3.1 * z + 2.), 0, 1)
    return .34 * f


def _decote(c, t, gola):
    """A borda do decote vai toda para a tira da gola: nem fresta nem ombro à vista entre as duas."""
    from scipy.spatial import cKDTree
    ct = max((k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.53 and np.ptp(t.V[k][:, 0]) < .34 and abs(t.V[k][:, 0].mean()) < .05), key=len)
    th = np.arctan2(t.V[ct, 0], -(t.V[ct, 1] - gola.cy))
    r = np.interp(th, gola.th, gola._r0, period=2 * np.pi) + gola.esp * .4
    Q = np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .0035]
    print("decote:", len(ct), "andou até", round(float(np.linalg.norm(Q - t.V[ct], axis=1).max()) * 1000, 1), "mm")
    t.V[ct] = Q
    k = liso(.060, .004, cKDTree(M.reamostrar(Q, n=120, fechada=True)).query(t.V)[0])[:, None]
    G = PE._peso_gola(c, gola)
    a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
    t.W = t.W * (1 - k) + np.stack([np.interp(a, gola.th, w, period=2 * np.pi) for w in G.T], 1) * k
    livre = np.ones(len(t.V), bool)
    livre[ct] = False
    for _ in range(6):                                       # quem ficou por dentro da borda nova vai para fora dela e o pano relaxa
        a = np.arctan2(t.V[:, 0], -(t.V[:, 1] - gola.cy))
        rr = np.hypot(t.V[:, 0], t.V[:, 1] - gola.cy)
        re = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .007
        quem = livre & (rr < re) & (t.V[:, 2] > gola.base(a) - .030)
        t.V[quem, 0] = np.sin(a[quem]) * re[quem]
        t.V[quem, 1] = gola.cy - np.cos(a[quem]) * re[quem]
        V0 = t.V.copy()
        t.alisar(1, .5, liso(.045, .010, cKDTree(Q).query(t.V)[0]), borda=False)
        t.V[~livre] = V0[~livre]


def _cava(t, mg, nm, s, linha=1):
    """Cose a boca do tronco ao anel `linha` da manga, ponto a ponto, seguindo os dois contornos: a cava larga não é redonda em volta
    do braço, e pelo ângulo ficavam rasgos no ombro. O que sobra entre as cordas fecha-se com triângulos."""
    A = np.arange(linha * nm, (linha + 1) * nm)
    laco = np.array(max((k for k in M.contornos(t) if s * t.V[k][:, 0].mean() > .20), key=len))
    giro = lambda P: np.sum(P[:, 1] * np.roll(P[:, 2], -1) - np.roll(P[:, 1], -1) * P[:, 2])  # noqa: E731
    vira = giro(t.V[laco]) * giro(mg.V[A]) > 0               # `contornos` corre com a borda; o remate corre ao contrário
    if not vira:
        laco = laco[::-1]
    d = np.linalg.norm(t.V[laco][:, None] - mg.V[A][None], axis=2)
    a, b = np.unravel_index(d.argmin(), d.shape)
    laco, A = np.roll(laco, -a), np.roll(A, -b)
    n, m = len(laco), nm
    P, Q = t.V[laco].copy(), mg.V[A].copy()
    i = j = 0
    T, par = [], [[0]] + [[] for _ in range(n - 1)]
    while i < n or j < m:                                    # fecho: avança pelo lado da diagonal mais curta
        di = np.linalg.norm(P[(i + 1) % n] - Q[j % m]) if i < n else 9
        dj = np.linalg.norm(P[i % n] - Q[(j + 1) % m]) if j < m else 9
        if di < dj:
            T.append((("L", i % n), ("L", (i + 1) % n), ("A", j % m)))
            i += 1
        else:
            T.append((("L", i % n), ("A", (j + 1) % m), ("A", j % m)))
            j += 1
        if i < n:
            par[i].append(j)
    W, N = t.W, mg.Nc
    if t.Nc is None:
        t.Nc = np.zeros_like(t.V)
    for k, js in enumerate(par):                             # cada ponto da boca cai na corda da manga que lhe coube
        x0, x1 = min(js), max(js)
        melhor = None
        for x in (range(x0, x1) if x1 > x0 else [x0]):
            p, q = mg.V[A[x % m]], mg.V[A[(x + 1) % m]] if x1 > x0 else mg.V[A[x % m]]
            u = float(np.clip((P[k] - p) @ (q - p) / max((q - p) @ (q - p), 1e-12), 0, 1))
            e = np.linalg.norm(p + (q - p) * u - P[k])
            if melhor is None or e < melhor[0]:
                melhor = (e, x, u)
        _, x, u = melhor
        y = (x + 1) % m if x1 > x0 else x % m
        v = laco[k]
        t.V[v], W[v], t.Nc[v] = (Z[A[x % m]] * (1 - u) + Z[A[y]] * u for Z in (mg.V, mg.W, N))
    n0 = len(t.V)
    V = np.vstack([t.V, mg.V[A]])
    F = np.array([[laco[q] if o == "L" else n0 + q for o, q in x] + [-1] for x in T])
    ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    F = F[ar > 2e-7]
    if vira:
        F = F[:, [0, 2, 1, 3]]
    r = M.Malha(V, np.vstack([t.F, F]), np.concatenate([t.UV, np.zeros((len(F), 4, 2))]), np.r_[t.sup, np.full(len(F), t.sup[0])], np.vstack([t.cor, np.tile(t.cor[laco[0]], (m, 1))]), np.vstack([W, mg.W[A]]), np.r_[t.ilha, np.zeros(len(F), int)], t.nome)
    r.Nc, r.angulo, r.tinta = np.vstack([t.Nc, N[A]]), t.angulo, t.tinta
    print("cava", "ED"[s < 0], "boca", n, "anel", m, "remate", len(F), flush=True)
    return r


def vestir(c, gola, leve, ps):
    """(peças, malhas altas). `ps`: a pose parada, onde as mangas são desenhadas."""
    vi, fo = PE.cores(c, "vinho"), PE.cores(c, "forro")
    vi["base"] = vi["base"] * .66 + vi["vale"] * .34          # sob a luz do jogo o tom do design puxa a rosa: aqui lê-se vinho
    cp = c.paleta["vinho"]
    po, poc = M.lin(cp["po"]), M.lin(cp["po_crista"])
    o = {}
    t, topo = tronco(c, gola, leve, vi)
    sa = saia(c, topo)
    c.saia = sa
    L = Z_EM - .035
    na_t = lambda a, z: np.clip((Z_EM - z) / (Z_EM - zb(a)), 0, 1)  # noqa: E731
    rp = lambda a, z: np.hypot(*np.moveaxis(sa(a, na_t(a, z))[0][..., :2] - [0, CY], -1, 0))  # noqa: E731
    # ---- ombros: as pregas nascem no peito e nas omoplatas; a cabeça da manga alarga o ombro ----
    a_ = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY))
    fase, _ = sa._fase(a_, 0 * a_)
    t.V += t.normais(2) * (np.clip(rugas(t.V), -.9, 1.1) * .0085 + .0055 * (R.onda(fase) - .62) * liso(1.60, 1.40, t.V[:, 2]) * liso(.24, .19, abs(t.V[:, 0])))[:, None] * liso(Z_EM, Z_EM + .03, t.V[:, 2])[:, None]
    Q = C.deformar(t.V, t.W, ps.deltas())
    for s in (1, -1):
        k = Q[:, 0] * s > .12
        Q[k] = Q[k] + (_ombro_largo(Q[k], s) - Q[k]) * liso(.12, .20, Q[k, 0] * s)[:, None]
    t.V = despor(ps, Q, t.W)

    def fundo(P, h):
        """Vinho pela altura da prega, mais claro nos ombros, com o pó do caminho logo acima da fita, em dente irregular."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        cor = R._cor_prega(np.clip(h, -1, 1), vi)
        n_ = (len(P), 1)
        cor = M.mistura(cor, np.tile(vi["crista"], n_), .22 * liso(1.50, 1.60, z))
        d = z - zb(a) - FITA_B
        dente = .034 + .014 * np.sin(7 * a + 1) * np.sin(17 * a) + .007 * np.sin(43 * a + 2)
        k = liso(dente + .016, dente * .25, d) * (.62 + .25 * np.clip(h, -1, 1))
        cor = M.mistura(cor, np.tile(po, n_), np.clip(k, 0, .9))
        return M.mistura(cor, np.tile(poc, n_), .35 * k * liso(.2, .8, h))

    def tinta(P, _c):
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        k = liso(1.56, Z_EM, z)
        h = 1.5 * rugas(P) * (1 - .6 * k) + 1.15 * ha(a, np.full(len(a), Z_EM)) * k + miudas(a, z)
        so = np.exp(-((gola.decote(P, -.001) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .155)
        co = np.exp(-((abs(x) - X_OM + .001) / .0016) ** 2)
        return fundo(P, h) * (1 - .26 * so - .30 * co)[:, None], .0040 * np.clip(h, -1, 1) - .0010 * so - .0012 * co
    # ---- saia: uma grade do peito à barra ----
    a, b = sa.colunas(3 if leve else 4)
    nc = len(a)
    zs = np.array([Z_EM, 1.350, 1.290, 1.215, 1.130, 1.040, .950, .860, .770, .680, .590, .500, .410, .320, .230, .150, .092, .035 + FITA_B - .002] if not leve else [Z_EM, 1.29, 1.16, 1.02, .85, .67, .49, .31, .035 + FITA_B])
    T = (Z_EM - zs) / L
    grade = lambda T_, a, b: a[None] * (1 - T_[:, None]) + b[None] * T_[:, None]  # noqa: E731
    P, H = sa(grade(T, a, b), np.repeat(T[:, None], nc, 1))
    g = M.grade(P, "vinho", fundo(P.reshape(-1, 3), H.reshape(-1)), fechada=True, nome="garnacha_saia")
    ra = unit((g.centros() - [0, CY, 0]) * [1, 1, 0])
    if (np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]]) * ra).sum() < 0:
        g.inverter()
    # doze pregas de 110: em quatro panos, para a peça não mandar na escala do atlas
    g.ilha = (np.arange(len(g.F)) % nc) * 4 // nc
    g.W = pesos(c, g.V)
    from comum import acabamento as AC, bocas as BO
    ha = AC.tabela_da_prega(sa, .03, Z_EM)

    def tinta_s(P, _c):
        h = ha(np.arctan2(P[:, 0], -(P[:, 1] - CY)), P[:, 2])
        mi = miudas(np.arctan2(P[:, 0], -(P[:, 1] - CY)), P[:, 2])
        return fundo(P, h * 1.15 + mi), .0012 * mi
    g.tinta = tinta_s
    o["garnacha_saia"] = g
    # reduz-se na pose parada: na T-pose a cava está esticada e, ao baixar o braço, os triângulos grandes dobravam-se
    tp = t.copia()
    tp.V = C.deformar(t.V, t.W, ps.deltas())
    tp.alisar(6, .5, liso(.14, .19, abs(tp.V[:, 0])) * liso(.31, .27, abs(tp.V[:, 0])), borda=False)
    tl = M.reduzir(tp, 330 if leve else 700, .30 + .30 * liso(.14, .24, abs(tp.V[:, 0])) + .30 * liso(Z_EM + .03, Z_EM, tp.V[:, 2]), uv=False)
    tl.V = despor(ps, tl.V, tl.W)
    BO.emendar(tl, g, nc, 0, (0, CY), Z_EM)
    _decote(c, tl, gola)
    for lado in ("Left", "Right"):
        ms, nm = manga(c, ps, lado, leve, vi, fo, rp)
        tl = _cava(tl, ms["manga_" + "ED"[lado == "Right"]], nm, 1 if lado == "Left" else -1)
        o.update(ms)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > CY + .01).astype(int))
    t.tinta = tl.tinta = tinta
    o["garnacha_ombros"] = tl
    # ---- fita da barra: rolo de cordeiro por fora da aresta, e o avesso escuro ----
    P1, _ = sa(grade(np.ones(1), a, b), np.ones((1, nc)))
    P1 = P1[0]
    n1 = unit((P1 - [0, CY, 0]) * [1, 1, 0])
    alto = lambda dz, f: P[-1] * dz + P1 * (1 - dz) + n1 * f  # noqa: E731
    fi = [alto(1., 0.), alto(.86, ROLO), alto(.16, ROLO + .001), P1 + n1 * .002, P1 - n1 * .009 + [0, 0, .006]] if not leve else [alto(1., 0.), P1 + n1 * .004, P1 - n1 * .008 + [0, 0, .004]]
    cc = np.array([.62, 1.04, 1.05, .85, .55] if not leve else [1.0, 1.0, .6])[:, None, None]
    f = M.grade(np.array(fi), "forro", cc * np.ones((len(fi), nc, 1)) * (fo["base"] * .55 + M.lin(c.paleta["forro"]["sujo"]) * .45), fechada=True, nome="garnacha_fita")
    if (np.cross(f.V[f.F[:, 1]] - f.V[f.F[:, 0]], f.V[f.F[:, 2]] - f.V[f.F[:, 0]])[nc // 2: nc] * n1[nc // 2:]).sum() < 0:
        f.inverter()
    f.ilha = (np.arange(len(f.F)) % nc) // max(1, nc // 8)
    f.W, f.angulo = pesos(c, f.V), 75.
    o["garnacha_fita"] = f
    ka = np.arange(0, nc, 2)
    za = np.array([.046, .14, .30, .50]) if not leve else np.array([.045, .26])
    A = []
    for z in za:                                             # por dentro dos vales vizinhos também
        th = a[ka] * (1 - (Z_EM - z) / L) + b[ka] * (Z_EM - z) / L
        r = np.min([rp(th + d, np.full(len(th), z)) for d in np.linspace(-.20, .20, 9)], 0) - .007
        A.append(np.c_[np.sin(th) * r, CY - np.cos(th) * r, np.full(len(th), z)])
    d = M.grade(np.array(A), "vinho__avesso", np.array([1., .92, .72, .5] if not leve else [1., .7])[:, None, None] * np.ones((len(za), len(ka), 1)) * vi["avesso"], fechada=True, nome="saia_avesso")
    if (np.cross(d.V[d.F[:, 1]] - d.V[d.F[:, 0]], d.V[d.F[:, 2]] - d.V[d.F[:, 0]]) * unit((d.centros() - [0, CY, 0]) * [1, 1, 0])).sum() > 0:
        d.inverter()
    d.W = pesos(c, d.V)
    o["saia_avesso"] = d
    o["gola"] = gola.malha("cota", PE.cores(c, "cota")["base"], leve=leve, desce=.030)
    o["gola"].W[:] = np.tile(PE._peso_gola(c, gola), (len(o["gola"].V) // len(gola.th), 1))
    return o, {"garnacha": t, "saia": g}
