"""Conserto final da malha do Afonso, depois do atlas pronto: a capa passa por cima do ombro esquerdo e abre para o braço, as bordas da calça
e das faixas ficam limpas. Trabalha sobre a malha única já com UV: onde refaz o pano, o ponto novo herda a UV do lugar que ocupa no pano antigo,
e tudo o que não é citado aqui fica igual. Assim as texturas prontas continuam valendo."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

import humano as H
from comum import assento as AS, atlas as A, malha as M, montar as MO

liso, unit = M.liso, M.unit
ESP = {"cheia": .004, "leve": .0055}
# grade da capa: (linhas, colunas, linha do ombro, linha em que a fenda fecha, coluna do lábio da frente, do de trás)
GRADE = {"cheia": (20, 36, 4, 10, 8, 12), "leve": (12, 18, 3, 6, 3, 6)}
FINO = {"cheia": (10, 2, 3), "leve": (6, 1, 1)}               # colunas no ombro, fileiras por fileira antiga, fileiras de avesso
# borda da capa em volta do braço, na T-pose, do lábio da frente ao de trás (s, x, y, z)
ARCO = [(.14, .190, -.119, 1.191), (.28, .232, -.106, 1.222), (.40, .264, -.076, 1.268), (.50, .279, -.030, 1.300), (.60, .276, .010, 1.299), (.73, .255, .050, 1.268), (.87, .220, .074, 1.222)]


# ==========================================================================
# Malha com as duas UV: metros (UV) e atlas (UV01)
# ==========================================================================
def _com(m, uv01):
    m.UV01 = uv01
    return m


def separar(J, fx):
    p = {}
    for k, (a, b) in fx.items():
        s = np.zeros(len(J.F), bool)
        s[a:b] = True
        p[k] = _com(J.filtra(s), J.UV01[a:b].copy())
        p[k].nome = k
    return p


def filtra(m, fica):
    r = _com(m.filtra(fica), m.UV01[fica])
    return r


def soma(m, V, F, UV, UV01, W, cor=None, sup=None, ilha=None):
    """Acrescenta faces a `m`. Índices de F: >= 0 são de `m`; -2 - i é o vértice novo i; -1 fecha o triângulo."""
    F = np.asarray(F)
    n = len(m.V)
    F = np.where(F <= -2, n - 2 - F, F)
    r = M.Malha(np.vstack([m.V, V]) if len(V) else m.V, np.vstack([m.F, F]), np.concatenate([m.UV, UV]), np.r_[m.sup, np.full(len(F), m.sup[0] if sup is None else sup)],
                np.vstack([m.cor, cor]) if len(V) else m.cor, np.vstack([m.W, W]) if len(V) else m.W, np.r_[m.ilha, np.full(len(F), m.ilha[0] if ilha is None else ilha)], m.nome)
    r.angulo, r.densidade, r.tinta = m.angulo, m.densidade, m.tinta
    r.Nc = None if m.Nc is None else np.vstack([m.Nc, np.zeros((len(V), 3))])
    return _com(r, np.concatenate([m.UV01, UV01]))


class _Pose:
    def __init__(self, D):
        self.D = D

    def malha(self, m):
        return np.einsum("vij,vj->vi", np.einsum("vb,bij->vij", m.W, self.D), np.c_[m.V, np.ones(len(m.V))])[:, :3]


def bvh(*ms):
    V, T, n = [], [], 0
    for m in ms:
        V.append(m.V)
        T.append(m.tris()[0] + n)
        n += len(m.V)
    return BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], [tuple(int(i) for i in t) for t in np.vstack(T)])


def pesos_em(ms, P, k=1):
    """Pesos do ponto mais perto na superfície das malhas `ms`."""
    j = M.juntar([M.Malha(m.V, m.F, sup="?", W=m.W) for m in ms])
    T = j.tris()[0]
    b = j.bvh()
    out = np.zeros((len(P), j.W.shape[1]))
    for i, p in enumerate(P):
        q, _, t, _ = b.find_nearest(Vector(p))
        a, b_, c = j.V[T[t]]
        u = np.linalg.lstsq(np.array([b_ - a, c - a]).T, np.array(q) - a, rcond=None)[0]
        u = np.clip(np.array([1 - u.sum(), *u]), 0, 1)
        out[i] = u / u.sum() @ j.W[T[t]]
    return out


# ==========================================================================
# Ombro
# ==========================================================================
def _nos(m, versao):
    """Índice de vértice e as duas UV em cada nó da grade da capa."""
    R, C, n1, fe, jf, jb = GRADE[versao]
    ok = np.ones((R, C), bool)
    ok[n1:fe, jf:jb] = False
    if len(m.F) != ok.sum():
        raise ValueError(f"conserto: a capa tem {len(m.F)} faces e eram {ok.sum()}; a grade mudou")
    vid, U, U1 = -np.ones((R + 1, C + 1), int), np.full((R + 1, C + 1, 2), np.nan), np.full((R + 1, C + 1, 2), np.nan)
    face = -np.ones((R, C), int)
    for f, (i, j) in enumerate(np.argwhere(ok)):
        face[i, j] = f
        for k, (a, b) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            vid[i + a, j + b], U[i + a, j + b], U1[i + a, j + b] = m.F[f, k], m.UV[f, k], m.UV01[f, k]
    return vid, U, U1, face


def _bil(Q, r, c):
    """Valor da tabela Q[linha, coluna] em (r, c) fracionários."""
    i, j = min(int(r), Q.shape[0] - 2), min(int(c), Q.shape[1] - 2)
    a, b = r - i, c - j
    return (1 - a) * ((1 - b) * Q[i, j] + b * Q[i, j + 1]) + a * ((1 - b) * Q[i + 1, j] + b * Q[i + 1, j + 1])


def _pano(A, nt, ns, dentro, folga, voltas=60):
    """Pano esticado entre as quatro beiradas de A (nt+1, ns+1, 3), sempre por fora do que cobre."""
    P = A.copy()
    s, t = np.linspace(0, 1, ns + 1)[None, :, None], np.linspace(0, 1, nt + 1)[:, None, None]
    P = (1 - t) * A[:1] + t * A[-1:] + (1 - s) * A[:, :1] + s * A[:, -1:] - ((1 - t) * (1 - s) * A[0, 0] + (1 - t) * s * A[0, -1] + t * (1 - s) * A[-1, 0] + t * s * A[-1, -1])

    def sair(P):
        for i in range(1, nt):
            for j in range(1, ns):
                for _ in range(3):
                    q, n, _, d = dentro.find_nearest(Vector(P[i, j]))
                    f = folga[i, j] - float((P[i, j] - np.array(q)) @ np.array(n))
                    if f <= 0:
                        break
                    P[i, j] += np.array(n) * f
        return P
    for _ in range(voltas):
        L = .42 * (P[:-2, 1:-1] + P[2:, 1:-1]) + .08 * (P[1:-1, :-2] + P[1:-1, 2:])        # o peso do pano estica do pescoço à borda
        P[1:-1, 1:-1] += .6 * (L - P[1:-1, 1:-1])
        P = sair(P)
    return P


def _pele(W, D):
    return np.einsum("...b,bij->...ij", W, D)


def _assentar(P, W, sob, poses, folga, voltas=45, maximo=.016):
    """Acerta o pano no descanso olhando todas as poses: em cada uma ele tem de ficar liso e por fora do que cobre. As beiradas presas não andam."""
    if not len(poses):
        return P
    P0 = P.copy()
    teto = maximo * np.interp(np.linspace(0, 1, len(P)), [0, .34, .62], [0, .2, 1])[:, None]                # sob o capuz quase não anda
    R = []
    for D in poses:
        m = [M.Malha(np.einsum("vij,vj->vi", _pele(x.W, D), np.c_[x.V, np.ones(len(x.V))])[:, :3], x.F, sup="?") for x in sob]
        A = _pele(W, D)
        R.append((A, np.linalg.inv(A[..., :3, :3]), bvh(*m)))
    for volta in range(voltas):
        alisa, sai, forte = np.zeros_like(P), np.zeros_like(P), np.zeros(P.shape[:2])
        for A, I, b in R:
            X = np.einsum("...ij,...j->...i", A, np.concatenate([P, np.ones((*P.shape[:2], 1))], -1))[..., :3]
            L = np.zeros_like(X)
            L[1:-1, 1:-1] = .30 * (X[:-2, 1:-1] + X[2:, 1:-1]) + .20 * (X[1:-1, :-2] + X[1:-1, 2:]) - X[1:-1, 1:-1]
            L[-1, 1:-1] = .5 * (X[-1, :-2] + X[-1, 2:]) - X[-1, 1:-1]
            alisa += np.einsum("...ij,...j->...i", I, L) / len(R)
            for i in range(1, len(X)):
                for j in range(1, X.shape[1] - 1):
                    q, n, _, d = b.find_nearest(Vector(X[i, j]), .06)
                    if q is None:
                        continue
                    g = folga - float((X[i, j] - np.array(q)) @ np.array(n))
                    if g > forte[i, j]:
                        forte[i, j], sai[i, j] = g, I[i, j] @ np.array(n) * g
        P = P + (.35 if volta < voltas - 12 else .12) * alisa + .5 * sai
        P = P0 + unit(P - P0) * np.minimum(np.linalg.norm(P - P0, axis=-1), teto)[..., None]
    return P


def ombro(p, versao, poses=()):
    """Refaz o pano entre os lábios da fenda: uma volta por cima do ombro, com a borda em arco em torno do braço, e o avesso e a parede dela."""
    R, C, n1, fe, jf, jb = GRADE[versao]
    ns, kr, ka = FINO[versao]
    nt = n1 * kr
    capa, av, be = p["capa"], p["capa_avesso"], p["capa_beira"]
    vid, U, U1, face = _nos(capa, versao)
    V = capa.V
    # beiradas do remendo
    lado = [np.array([_bil(V[vid[: n1 + 1, [j, j]]], i / kr, 0) for i in range(nt + 1)]) for j in (jf, jb)]
    wl = [np.array([_bil(capa.W[vid[: n1 + 1, [j, j]]], i / kr, 0) for i in range(nt + 1)]) for j in (jf, jb)]
    topo = V[vid[0, jf: jb + 1]]
    s = np.linspace(0, 1, ns + 1)
    cs = np.linspace(0, jb - jf, ns + 1)
    A = np.zeros((nt + 1, ns + 1, 3))
    A[:, 0], A[:, -1] = lado
    A[0] = np.array([[np.interp(x, np.arange(len(topo)), topo[:, k]) for k in range(3)] for x in cs])
    arco = np.array([(0, *lado[0][-1]), *ARCO, (1, *lado[1][-1])])
    A[-1] = CubicSpline(arco[:, 0], arco[:, 1:])(s)
    dentro = bvh(p["camisa_corpo"], p["manga_E"])
    t = np.linspace(0, 1, nt + 1)
    folga = np.interp(t, [0, .5, 1], [.010, .012, .012])[:, None] * np.ones(ns + 1) + (.002 if versao == "leve" else 0)
    P = _pano(A, nt, ns, dentro, folga)
    # pesos: os da camisa logo abaixo, alisados; nos lábios, os que a capa já tem
    W = pesos_em([p["camisa_corpo"], p["manga_E"]], P.reshape(-1, 3)).reshape(nt + 1, ns + 1, -1)
    for _ in range(6):
        G = np.pad(W, ((1, 1), (1, 1), (0, 0)), mode="edge")
        W = .5 * W + .125 * (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:])
        W[:, 0], W[:, -1] = wl
    k = np.minimum(liso(0, .44, s), liso(1, .68, s))[None, :, None]
    W = W * k + (1 - k) * ((1 - s)[None, :, None] * wl[0][:, None] + s[None, :, None] * wl[1][:, None])
    g = M.grade(P, "burel")
    camisa(p, [g], [M.reamostrar(P[-1], passo=.006, fechada=False)])
    P = _assentar(P, W, [p["camisa_corpo"], p["manga_E"]], poses, .0065 if versao == "cheia" else .0110, maximo=.016)
    # ---- faces ----
    fora = np.zeros(len(capa.F), bool)
    fora[face[:n1, jf:jb]] = True
    num = np.full((nt + 1, ns + 1), -1)
    novos = []
    for i in range(nt + 1):
        for j in range(ns + 1):
            if j in (0, ns) and i % kr == 0:
                num[i, j] = vid[i // kr, jf if j == 0 else jb]
            elif i == 0 and abs(cs[j] - round(cs[j])) < 1e-9:
                num[i, j] = vid[0, jf + int(round(cs[j]))]
            else:
                num[i, j] = -2 - len(novos)
                novos.append((i, j))
    uv = lambda Q, i, j: _bil(Q[: n1 + 1, jf: jb + 1], i / kr, cs[j])  # noqa: E731
    F, a, b = [], [], []
    for i in range(nt):
        for j in range(ns):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            F.append([num[x] for x in q])
            a.append([uv(U, *x) for x in q])
            b.append([uv(U1, *x) for x in q])
    if kr == 2:                                              # a face vizinha ganha o vértice do meio
        for i in range(n1):
            for j, c0 in ((0, jf - 1), (ns, jb)):
                fora[face[i, c0]] = True
                m_ = num[2 * i + 1, j]
                z = np.zeros(2)
                cant = {k_: (vid[i + di, c0 + dj], U[i + di, c0 + dj], U1[i + di, c0 + dj]) for k_, (di, dj) in dict(a=(0, 0), b=(1, 0), c=(1, 1), d=(0, 1)).items()}
                me = (m_, (U[i, jf if j == 0 else jb] + U[i + 1, jf if j == 0 else jb]) / 2, (U1[i, jf if j == 0 else jb] + U1[i + 1, jf if j == 0 else jb]) / 2)
                cant["m"] = me
                for tr in (("abm", "bcm", "amd") if j == 0 else ("amd", "mbc", "mcd")):
                    F.append([cant[x][0] for x in tr] + [-1])
                    a.append([cant[x][1] for x in tr] + [z])
                    b.append([cant[x][2] for x in tr] + [z])
    iv = tuple(np.array(novos).T)
    cor = np.tile(capa.cor[vid[: n1 + 1, jf: jb + 1]].reshape(-1, 3).mean(0), (len(novos), 1))
    usados = np.unique(vid[: n1 + 1, [jf, jb]])
    antigos = vid.copy()
    capa2 = soma(capa, P[iv], np.array(F), np.array(a), np.array(b), W[iv], cor)
    # ---- avesso ----
    esp = ESP[versao]
    Vv = V.copy()
    N0 = capa.normais(1)
    dn, qn = cKDTree(V - N0 * esp).query(av.V)               # a que nó da capa responde cada vértice do avesso
    no = {int(vid[i, j]): (i, j) for i in range(R + 1) for j in range(C + 1) if vid[i, j] >= 0}
    ij = np.array([no[int(q)] for q in qn])
    faz = ij[np.maximum(av.F, 0)]
    q4 = av.F[:, 3] >= 0
    mi, ma = np.where(q4[:, None], faz.min(1), faz[:, :3].min(1)), np.where(q4[:, None], faz.max(1), faz[:, :3].max(1))
    sai = (ma[:, 0] <= n1) & (mi[:, 1] >= jf) & (ma[:, 1] <= jb)
    A0, A1 = np.full((n1 + 1, C + 1, 2), np.nan), np.full((n1 + 1, C + 1, 2), np.nan)
    for f in np.where(ma[:, 0] <= n1)[0]:
        for k_ in range(4 if q4[f] else 3):
            i, j = faz[f, k_]
            A0[i, j], A1[i, j] = av.UV[f, k_], av.UV01[f, k_]
    for X in (A0, A1):                                       # a UV é produto de linha por coluna: completa o que faltar
        u = np.nanmean(X[..., 0], 0)
        v = np.nanmean(X[..., 1], 1)
        nl = np.isnan(v)
        v[nl] = np.interp(np.where(nl)[0], np.where(~nl)[0], v[~nl])
        X[..., 0], X[..., 1] = u[None], v[:, None]
    N = _normal_grade(P)
    I = P - N * esp
    noav = {(int(i), int(j)): v for v, (i, j) in enumerate(ij)}
    num = np.full((nt + 1, ns + 1), -1)
    novos, F, a, b = [], [], [], []
    i0 = nt - ka
    for i in range(i0, nt + 1):
        for j in range(ns + 1):
            c = (i // kr, jf if j == 0 else jb)
            if j in (0, ns) and i % kr == 0 and c in noav:
                num[i, j] = noav[c]
            else:
                if j in (0, ns) and kr == 2 and (i // 2, c[1]) in noav and (i // 2 + 1, c[1]) in noav:
                    I[i, j] = (av.V[noav[i // 2, c[1]]] + av.V[noav[i // 2 + 1, c[1]]]) / 2
                num[i, j] = -2 - len(novos)
                novos.append((i, j))
    uv = lambda Q, i, j: _bil(Q[:, jf: jb + 1], i / kr, cs[j])  # noqa: E731
    for i in range(i0, nt):
        for j in range(ns):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            F.append([num[x] for x in q])
            a.append([uv(A0, *x) for x in q])
            b.append([uv(A1, *x) for x in q])
    iv = tuple(np.array(novos).T)
    cor = np.tile(av.cor[np.unique(av.F[sai][av.F[sai] >= 0])].mean(0) if sai.any() else av.cor.mean(0), (len(novos), 1))
    av2 = soma(av, I[iv], np.array(F), np.array(a), np.array(b), W[iv], cor)
    av2 = filtra(av2, ~np.r_[sai, np.zeros(len(F), bool)])
    # ---- parede da borda ----
    kd = cKDTree(V[vid[n1, jf: jb + 1]])
    d, onde = kd.query(be.V)
    dd = np.where(d < 1e-6, onde, -1)
    f4 = be.F
    sai = np.array([(dd[f] >= 0).sum() == 2 and dd[f[dd[f] >= 0]].ptp() == 1 if hasattr(np.ndarray, "ptp") else (dd[f] >= 0).sum() == 2 and np.ptp(dd[f[dd[f] >= 0]]) == 1 for f in f4])
    fs = np.where(sai)[0]
    U0, U2 = {}, {}                                          # (coluna, dentro?) -> UV
    dentro_ = {}
    for f in fs:
        c = f4[f]
        for k_ in range(4):
            if dd[c[k_]] >= 0:
                viz = c[(k_ + 1) % 4] if dd[c[(k_ + 1) % 4]] < 0 else c[(k_ - 1) % 4]
                kv = int(np.where(c == viz)[0][0])
                j = int(dd[c[k_]])
                U0[j, 0], U0[j, 1], U2[j, 0], U2[j, 1] = be.UV[f, k_], be.UV[f, kv], be.UV01[f, k_], be.UV01[f, kv]
                dentro_[j] = (int(c[k_]), int(viz))
    Bq = lambda D, x, y: (lambda j: D[j, y] * (1 - x + j) + D[j + 1, y] * (x - j))(min(int(x), jb - jf - 1))  # noqa: E731
    fora_ = unit(P[-1] - P[-2])
    borda = np.stack([P[-1], P[-1] - N[-1] * (esp + .0004) + fora_ * .0010])
    num, novos = np.zeros((2, ns + 1), int), []
    for j in range(ns + 1):
        for y in (0, 1):
            if j in (0, ns):
                num[y, j] = dentro_[0 if j == 0 else jb - jf][y]
            else:
                num[y, j] = -2 - len(novos)
                novos.append((y, j))
    F, a, b = [], [], []
    f0 = f4[fs[0]]
    k_ = [i for i in range(4) if dd[f0[i]] >= 0]
    sobe = dd[f0[k_[1]]] > dd[f0[k_[0]]] if k_ != [0, 3] else dd[f0[0]] > dd[f0[3]]        # sentido da volta na face antiga
    for j in range(ns):
        q = [(0, j), (0, j + 1), (1, j + 1), (1, j)]
        q = q if sobe else q[::-1]
        F.append([num[x] for x in q])
        a.append([Bq(U0, cs[x[1]], x[0]) for x in q])
        b.append([Bq(U2, cs[x[1]], x[0]) for x in q])
    iv = tuple(np.array(novos).T)
    be2 = soma(be, borda[iv], np.array(F), np.array(a), np.array(b), W[-1][iv[1]], np.tile(be.cor.mean(0), (len(novos), 1)))
    be2 = filtra(be2, ~np.r_[sai, np.zeros(len(F), bool)])
    p["capa"], p["capa_avesso"], p["capa_beira"] = filtra(capa2, ~np.r_[fora, np.zeros(len(capa2.F) - len(fora), bool)]), av2, be2
    del usados, antigos, Vv, dn
    return P, N, W


def _normal_grade(P):
    """Normal de fora (para longe do corpo) em cada nó."""
    di, dj = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = unit(np.cross(di, dj))
    return N if N[..., 2].mean() > 0 else -N


# ==========================================================================
# Capuz por cima da capa; o que ele cobre sai
# ==========================================================================
def capuz(p, versao, folga=.0085):
    """A saia do capuz deita na capa nova, com os pesos dela. A capa sob o capuz sai, menos uma tira junto da beira."""
    ca, cz, av = p["capa"], p["capuz"], p["capuz_avesso"]
    b = bvh(ca)
    S, F, _ = _soldar(cz, True)
    c = max(M.contornos(M.Malha(S, F)), key=lambda x: np.ptp(S[x][:, 0]))                  # a beirada, não a costura da nuca
    beira = M.reamostrar(S[c], passo=.004)
    kd = cKDTree(beira)
    # ---- a saia sobe para o pano novo ----
    esq = lambda V: (.5 + .5 * liso(-.10, -.04, V[:, 0])) * liso(1.345, 1.325, V[:, 2])  # noqa: E731
    k = esq(cz.V)
    N = cz.normais(1)
    sobe = np.zeros(len(cz.V))
    for i in np.where(k > 0)[0]:
        q, n, _, d = b.find_nearest(Vector(cz.V[i]), .05)
        if q is not None:
            sobe[i] = max(folga - float((cz.V[i] - np.array(q)) @ np.array(n)), 0) * k[i]
    W = pesos_em([ca], cz.V)
    k2 = (k * (liso(.035, .022, kd.query(cz.V)[0]) if versao == "cheia" else liso(.060, .045, kd.query(cz.V)[0])))[:, None]
    novoW = cz.W * (1 - k2) + W * k2
    V0 = cz.V.copy()
    cz.V, cz.W = cz.V + N * sobe[:, None], novoW
    d, i = cKDTree(V0 - N * ESP[versao]).query(av.V)
    perto = d < .004
    av.V[perto] += (N * sobe[:, None])[i[perto]]
    av.W[perto] = novoW[i[perto]]
    # ---- a capa coberta desce 9 mm; a que fica toda coberta sai ----
    S, F, _ = _soldar(cz, True)
    kd = cKDTree(M.reamostrar(S[c], passo=.004))
    hb = bvh(cz)

    def dentro(V):
        """Quanto cada ponto está para dentro da beira da saia do capuz (0 = descoberto)."""
        r = np.zeros(len(V))
        for i, v in enumerate(V):
            if v[2] < 1.20:
                continue
            h = hb.ray_cast(Vector(v - [0, 0, .004]), Vector((0, 0, 1)), .07)
            if h[0] is not None:                             # longe, por baixo, a rua enxerga: aí a capa fica
                r[i] = kd.query(np.array(h[0]))[0] if h[3] < .026 else .001
            elif np.hypot(v[0], v[1] + .02) < .105:          # junto do pescoço, dentro do capuz
                r[i] = 1.
        return r
    m = p["capa"]
    d = dentro(m.V)
    V0, N = m.V.copy(), m.normais(1)
    baixa = -N * ((.009 * liso(.001, .014, d) if versao == "cheia" else .010 * liso(.006, .022, d)))[:, None]
    for i in np.where(m.V[:, 2] > 1.20)[0]:                   # crista de prega que passa da saia do capuz
        v = m.V[i] + baixa[i]
        q, n, _, e = hb.find_nearest(Vector(v), .030)
        if q is not None:
            s = float((v - np.array(q)) @ np.array(n))
            fundo = .0045 if versao == "cheia" else .0045 + .0095 * liso(.010, .024, d[i])
            if s > -fundo and e < abs(s) + .0015:
                baixa[i] -= np.array(n) * (s + fundo)
    m.V = m.V + baixa
    a = p["capa_avesso"]                                     # o avesso acompanha a face de fora
    _, i = cKDTree(V0 - N * ESP[versao]).query(a.V)
    a.V, da = a.V + baixa[i], d[i]
    for x in (m, cz, av, a):
        em_triangulos(x, lambda c: (c[:, 0] > .02) & (c[:, 2] > 1.12))
    z = cz.V.copy()                                          # onde a saia do capuz ainda toca a capa entre dois fios, ela sobe
    AS.passar([cz], [m], [None], margem=.0035, alcance=.030, teto=.022 if versao == "cheia" else .016, voltas=12, por_fora=True, mexe=esq)
    _, i = cKDTree(z - cz.normais(1) * ESP[versao]).query(av.V)
    av.V = av.V + (cz.V - z)[i]
    for nome, x, d_, margem in (("capa", m, d, .030 if versao == "cheia" else .050), ("capa_avesso", a, da, .030)):
        so = d_ < margem
        p[nome] = filtra(x, so[x.F].any(1) & ((x.F[:, 3] >= 0) | so[x.F[:, :3]].any(1)))


def em_triangulos(m, onde):
    """Corta os quadrados da zona `onde(centros)` pela diagonal que deixa a face de fora abaulada; o avesso, quase igual, cai na mesma."""
    q = (m.F[:, 3] >= 0) & onde(m.centros())
    if not q.any():
        return m
    F = m.F[q]
    A = m.V[F]
    n = np.cross(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1])
    if m.nome.endswith("avesso"):
        n = -n
    vira = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * (A[:, 3] - A[:, 0])).sum(1)
    vira = vira * np.sign((np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * n).sum(1)) > 0          # o quarto canto acima do plano: outra diagonal
    k = np.where(vira[:, None], np.array([1, 2, 3, 0]), np.arange(4))
    F = np.take_along_axis(F, k, 1)
    z = -np.ones(len(F), int)

    def parte(U):
        U = np.take_along_axis(U[q], k[..., None], 1)
        return np.concatenate([U[:, [0, 1, 2, 2]], U[:, [0, 2, 3, 3]]])
    uv, u1 = parte(m.UV), parte(m.UV01)
    m.F = np.vstack([m.F[~q], np.c_[F[:, [0, 1, 2]], z], np.c_[F[:, [0, 2, 3]], z]])
    m.UV, m.UV01 = np.concatenate([m.UV[~q], uv]), np.concatenate([m.UV01[~q], u1])
    m.sup, m.ilha = np.r_[m.sup[~q], m.sup[q], m.sup[q]], np.r_[m.ilha[~q], m.ilha[q], m.ilha[q]]
    return m


def _soldar(m, mapa=False):
    """Vértices repetidos num só."""
    _, a, b = np.unique(np.round(m.V, 5), axis=0, return_index=True, return_inverse=True)
    b = b.ravel()
    F = np.where(m.F >= 0, b[m.F], -1)
    return (m.V[a], F, b) if mapa else (m.V[a], F)


def camisa(p, panos, beiras, borda=.030):
    """Sai a manga e a camisa que `panos` cobrem por cima, longe das `beiras`."""
    b = bvh(*panos)
    kd = cKDTree(np.vstack(beiras))
    for k in ("manga_E", "camisa_corpo"):
        m = p[k]
        C = m.centros()
        A = m.V[np.maximum(m.F, 0)]
        N = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        sai = np.zeros(len(m.F), bool)
        for i in np.where((C[:, 0] > .10) & (C[:, 2] > 1.16))[0]:
            h = b.ray_cast(Vector(C[i] - N[i] * .004), Vector(N[i]), .06)
            sai[i] = N[i, 2] > .2 and (k == "manga_E" or C[i, 1] > -.055 or C[i, 2] > 1.255) and h[0] is not None and kd.query(np.array(h[0]))[0] > borda
        p[k] = filtra(m, ~sai)


def tapar(m, onde, quantas, maior=.050):
    """Fecha reentrâncias da beira de `m`: um triângulo entre três pontos seguidos dela, com o desenho da face vizinha espelhado."""
    for _ in range(quantas):
        S, F, ori = _soldar(m, True)
        T = M.Malha(S, F)
        A = S[np.maximum(F, 0)]
        nf = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        dono = {}
        for f in range(len(F)):
            n = 3 if F[f, 3] < 0 else 4
            for k in range(n):
                dono[F[f, k], F[f, (k + 1) % n]] = (f, k, n)
        op = []
        for c in M.contornos(T):
            c = c if len(c) > 1 and (c[-1], c[0]) in dono else c + [None]
            for i in range(len(c)):
                a, b, d = c[i], c[(i + 1) % len(c)], c[(i + 2) % len(c)]
                if None in (a, b, d) or (a, b) not in dono or (b, d) not in dono or ((d, a) in dono and len(c) != 3) or not onde(S[[a, b, d]].mean(0)):
                    continue
                g = np.cross(S[b] - S[d], S[a] - S[d])       # sentido contrário ao da beira
                ar = np.linalg.norm(g)
                L = np.linalg.norm(S[a] - S[d])
                f, k, n = dono[a, b]
                f2 = dono[b, d][0]
                if L < maior and ar > 2e-6 and g / ar @ unit(nf[f] + nf[f2]) > .6:
                    op.append((L, a, b, d, f, k, n))
        if not op:
            break
        _, a, b, d, f, k, n = min(op)
        o = (k + 2) % n if n == 3 else (k + 3) % n
        vd = int(np.where(ori == d)[0][0])
        i, j = k, (k + 1) % n
        z = np.zeros(2)
        m = soma(m, np.zeros((0, 3)), [[m.F[f, j], m.F[f, i], vd, -1]], [[m.UV[f, j], m.UV[f, i], m.UV[f, o], z]], [[m.UV01[f, j], m.UV01[f, i], m.UV01[f, o], z]], None)
    return m


def cava(p, versao):
    """A manga começa na costura (x 214): a sobra dela para dentro saía por fora da camisa, na axila. E fecha os furos da camisa e da manga
    atrás do lábio da frente, que a borda antiga da capa escondia."""
    b = bvh(p["camisa_corpo"])
    for k, lado in (("manga_E", 1), ("manga_D", -1)):
        m = p[k]
        c = m.centros()
        n = unit(np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]]))
        com = np.array([any(b.ray_cast(Vector(q + s * g * .002), Vector(s * g), .020)[0] is not None for s in (1, -1)) for q, g in zip(c, n)])
        p[k] = filtra(m, (lado * c[:, 0] > .213) | ~(com | ((c[:, 1] < -.040) & (lado > 0))))
    p["manga_E"] = tapar(p["manga_E"], lambda q: q[0] > .205 and (q[1] < -.03 or q[1] > 0) and q[2] < 1.272, 5)
    p["camisa_corpo"] = tapar(p["camisa_corpo"], lambda q: q[0] > .09 and (q[1] < -.06 or q[1] > .02) and q[2] > 1.10, 10, .055 if versao == "cheia" else .095)
    # a camisa sem costas sob a axila direita: com o braço no alto via-se o oco
    p["camisa_corpo"] = tapar(p["camisa_corpo"], lambda q: -.205 < q[0] < -.09 and q[1] > .02 and 1.04 < q[2] < 1.255, 12, .13)


def costas(p, meio=(-.055, .084, 1.205)):
    """A camisa acaba logo atrás da axila direita, sob a capa. Com o braço no alto a capa abre ali e via-se o avesso da frente: a beira se
    liga em leque a um ponto das costas, debaixo da capa, com o desenho da face vizinha espelhado."""
    m = p["camisa_corpo"]
    S, F, _ = _soldar(m, True)
    dono = {}
    for f in range(len(F)):
        n = 3 if F[f, 3] < 0 else 4
        for k in range(n):
            dono[F[f, k], F[f, (k + 1) % n]] = (f, k, n)
    dentro = lambda q: -.200 < q[0] < -.070 and q[1] > .005 and 1.06 < q[2] < 1.300  # noqa: E731
    be = [v for (a, b), v in dono.items() if (b, a) not in dono and dentro((S[a] + S[b]) / 2)]
    h, W = len(m.V), pesos_em([m], np.array([meio]), 3)
    Fn, U, U1 = [], [], []
    for f, k, n in be:
        i, j, o = k, (k + 1) % n, (k + 2) % n if n == 3 else (k + 3) % n
        z = np.zeros(2)
        Fn.append([m.F[f, j], m.F[f, i], h, -1])
        U.append([m.UV[f, j], m.UV[f, i], m.UV[f, o], z])
        U1.append([m.UV01[f, j], m.UV01[f, i], m.UV01[f, o], z])
    print("conserto das costas da camisa:", len(be), "triângulos")
    p["camisa_corpo"] = soma(m, np.array([meio]), Fn, U, U1, W, m.cor[:1])


# ==========================================================================
# Faixas das canelas e barra da calça
# ==========================================================================
VOLTAS = {"cheia": (7, 13), "leve": (5, 8)}                   # voltas, colunas por volta
Z_TOPO = .406                                                # a beira de cima da faixa, agora em nível


def faixa(p, lado, versao):
    """Cada volta entra por baixo da seguinte, com os mesmos pesos na emenda; a última termina em nível, por fora da
    calça, e a calça some por dentro dela."""
    n, nt = VOLTAS[versao]
    m, ca = p["faixa_" + lado], p["calca_" + lado]
    nc = n * nt
    nl = len(m.F) // nc
    s = nc + 1
    vid = np.arange((nl + 1) * s).reshape(nl + 1, s)         # fileira 0 dobra para dentro, 1 é a beira de baixo, a última a de cima
    if len(m.V) != vid.size or set(m.F[0]) != {0, 1, s, s + 1}:
        raise ValueError("conserto: a grade da faixa mudou")
    P, W = m.V[vid], m.W[vid]
    ce = np.array([P[1, t * nt:(t + 1) * nt].mean(0) for t in range(n)])
    eixo = lambda z: np.array([np.interp(z, ce[:, 2], ce[:, 0]), np.interp(z, ce[:, 2], ce[:, 1]), z])  # noqa: E731

    def polar(q):
        d = q - eixo(q[2])
        r = np.hypot(d[0], d[1])
        return r, np.array([d[0] / r, d[1] / r, 0])

    def poe(q, r, z=None):
        z = q[2] if z is None else z
        return eixo(z) + polar(q)[1] * r
    fim = nc - nt
    # ---- a calça entra por dentro da faixa ----
    alto = float(ca.V[ca.V[:, 2] < .43, 2].min())
    for i, v in enumerate(ca.V):
        if v[2] < .430:
            ca.V[i] = poe(v, polar(v)[0] - .0045 * liso(.430, .412, v[2]))
    del alto
    b1 = bvh(ca)
    # ---- a última volta termina em nível e passa por fora da calça ----
    for j in range(fim, s):
        z1 = P[1, j, 2]
        for i in range(2, nl + 1):
            r = polar(P[i, j])[0]
            P[i, j] = poe(P[i, j], r, z1 + (Z_TOPO - z1) * (i - 1) / (nl - 1))
        for i in range(1, nl + 1):
            r, u = polar(P[i, j])
            h = M.mais_longe(b1, eixo(P[i, j, 2]), u, .2)
            if np.isfinite(h):
                P[i, j] = poe(P[i, j], max(r, h + (.0042 if versao == "cheia" else .0055)))
    # ---- a beira de cima de cada volta por baixo da seguinte ----
    for k in range(0, fim):
        j = k + nt
        z = P[1, j, 2]
        r = polar(P[1, j])[0]
        if P[-1, k, 2] < z + .030:                           # emenda comum
            P[-1, k] = poe(P[-1, k], r - .0024, max(P[-1, k, 2] if P[-1, k, 2] < z + .008 else z + .008, z + .005))
            W[-1, k] = W[1, j]
        else:                                                # primeira volta, coberta pela segunda
            for i in range(2, nl + 1):
                zi = P[i, k, 2]
                if zi > z:
                    rr = np.interp(zi, P[1:, j, 2], [polar(q)[0] for q in P[1:, j]])
                    P[i, k] = poe(P[i, k], min(polar(P[i, k])[0], rr - .0035))
        P[0, j] = poe(P[0, j], r - .0050, z - .0005)
        W[0, j] = W[1, j]
    # ---- a ponta da tira deita sobre a volta de baixo ----
    for i in range(1, nl + 1):
        z = P[i, nc, 2]
        r = np.interp(z, P[1:, fim, 2], [polar(q)[0] for q in P[1:, fim]])
        P[i, nc] = poe(P[i, fim], r + .0010, z)
        P[i, nc][2] = z
    P[0, nc] = poe(P[1, nc], polar(P[1, nc])[0] - .003)
    m.V[vid], m.W[vid] = P, W
    # ---- o pano do pé entra por baixo da primeira volta ----
    pe, b2 = p["faixa_pe_" + lado], bvh(m)
    for i, v in enumerate(pe.V):
        r, u = polar(v)
        if v[2] > .066 and r < .075:
            for g in (-.08, .08):                            # dois raios: um só pode passar na emenda da tira
                w = np.array([u[0] * np.cos(g) - u[1] * np.sin(g), u[0] * np.sin(g) + u[1] * np.cos(g), 0])
                h = b2.ray_cast(Vector(eixo(max(v[2], .092))), Vector(w), .2)
                if h[0] is not None:
                    r = min(r, h[3] - .0045)
            pe.V[i] = poe(v, r)
    # ---- UV da última volta: a mesma de duas voltas abaixo ----
    # (a de cima guardava no mapa a sombra em dentes da calça que passava por fora)
    for i in range(nl):
        d, o = i * nc + np.arange(fim - nt // 2, nc), i * nc + np.arange(fim - nt // 2 - 2 * nt, nc - 2 * nt)
        m.UV[d], m.UV01[d] = m.UV[o], m.UV01[o]
    fica = np.ones(len(ca.F), bool)
    for f, c in enumerate(ca.F):
        fica[f] = ca.V[c[c >= 0], 2].max() > .392
    p["calca_" + lado] = filtra(ca, fica)


# ==========================================================================
# Versão leve: pálpebra de baixo e axila direita
# ==========================================================================
def palpebra(p):
    """A beira de baixo da calota do olho encosta por trás da pálpebra. Pares (de, para) em mm."""
    muda = (("olho_E", ((28.6, -129.2, 1455.4), (34.0, -138.4, 1461.4)), ((45.2, -125.3, 1463.6), (45.4, -128.2, 1468.2)), ((12.9, -129.2, 1463.6), (15.8, -137.6, 1466.2))),
            ("olho_D", ((-28.6, -129.2, 1455.4), (-34.0, -138.0, 1461.4)), ((-45.2, -125.3, 1463.6), (-44.8, -129.6, 1467.0)), ((-12.9, -129.2, 1463.6), (-15.8, -137.6, 1466.2))),
            ("cabeca", ((34.1, -140.1, 1460.6), (34.1, -140.1, 1462.4)), ((-33.5, -140.0, 1460.2), (-33.5, -138.6, 1462.4))))
    for k, *pares in muda:
        for de, para in pares:
            d = np.linalg.norm(p[k].V - np.array(de) / 1000, axis=1)
            if d.min() > .0008:
                raise ValueError(f"conserto: a pálpebra mudou em {k}")
            p[k].V[d < .0008] = np.array(para) / 1000


def repartir(ms, centro, raio, voltas=10):
    """Reparte os pesos sem salto em volta de `centro`, entre peças que se tocam: com o braço no alto o pano não dobra sobre si."""
    V, W = np.vstack([m.V for m in ms]), np.vstack([m.W for m in ms])
    _, ig = np.unique(np.round(V, 4), axis=0, return_inverse=True)
    ig = ig.ravel()
    n = ig.max() + 1
    cont = np.bincount(ig, minlength=n)[:, None]
    X, Q = np.zeros((n, 3)), np.zeros((n, W.shape[1]))
    np.add.at(X, ig, V), np.add.at(Q, ig, W)
    X, Q = X / cont, Q / cont
    E = set()
    n0 = np.r_[0, np.cumsum([len(m.V) for m in ms])]
    for m, k in zip(ms, n0):
        for c in m.F:
            c = ig[c[c >= 0] + k]
            E |= {(a, b) for a, b in zip(c, np.roll(c, -1))} | {(b, a) for a, b in zip(c, np.roll(c, -1))}
    E = np.array(sorted(E))
    w = 1 / np.maximum(np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1), .004)
    s = np.zeros(n)
    np.add.at(s, E[:, 0], w)
    g = liso(raio, raio * .45, np.linalg.norm(X - centro, axis=1))[:, None] * .6
    for _ in range(voltas):
        M_ = np.zeros_like(Q)
        np.add.at(M_, E[:, 0], Q[E[:, 1]] * w[:, None])
        Q = Q * (1 - g) + g * M_ / s[:, None]
    toca = (g[:, 0] > 0)[ig]
    W = np.where(toca[:, None], Q[ig], W)
    for m, i, j in zip(ms, n0[:-1], n0[1:]):
        m.W = W[i:j]


def aba(p, voltas=8, meio=(-.160, .045, 1.255), raio=.14):
    """Pesos da aba jogada sobre o ombro direito, alisados. Coluna sim, coluna não puxava para o braço ou para o tronco; com o braço
    abaixado, a dobra virava do avesso (triângulo preto sob a correia, nas costas). A forma no descanso e a UV não mudam."""
    m = p["capa"]
    _, um, ig = np.unique(np.round(m.V * 1e4).astype(int), axis=0, return_index=True, return_inverse=True)
    ig = ig.ravel()
    E = set()
    for f in m.F:
        q = ig[f[f >= 0]].tolist()
        for x, y in zip(q, q[1:] + q[:1]):
            E |= {(x, y), (y, x)}
    E = np.array(sorted(E))
    X, Q = m.V[um], m.W[um]
    g = np.clip((raio - np.linalg.norm(X - np.array(meio), axis=1)) / (raio * .5), 0, 1)
    n = np.maximum(np.bincount(E[:, 0], minlength=len(X)), 1)[:, None]
    for _ in range(voltas):
        S = np.zeros_like(Q)
        np.add.at(S, E[:, 0], Q[E[:, 1]])
        Q = Q * (1 - g[:, None]) + g[:, None] * S / n
    for k in ("capa", "capa_avesso", "capa_beira"):          # avesso e beira levam os pesos do ponto da capa que cobrem
        o = p[k]
        j = np.array([np.argmin(((X - v) ** 2).sum(1)) for v in o.V])
        o.W = np.where((g[j] > 0)[:, None], Q[j], o.W)


def tudo(p, versao, poses=()):
    """`poses`: matrizes por osso (deltas) das poses de prova."""
    ombro(p, versao, poses)
    capuz(p, versao)
    aba(p)
    for k in ("capa", "capa_avesso", "capa_beira"):          # a ponta da aba jogada para trás aparecia em lascas sob o capuz, na frente
        c = p[k].centros()
        p[k] = filtra(p[k], ~((c[:, 0] < 0) & (c[:, 0] > -.125) & (c[:, 1] < -.050) & (c[:, 2] > 1.225)))
    S, F = _soldar(p["capa"])
    camisa(p, [p["capa"], p["capuz"]], [M.reamostrar(S[c], passo=.006) for c in M.contornos(M.Malha(S, F))])
    cava(p, versao)
    costas(p)
    for lado in "ED":
        faixa(p, lado, versao)
    if versao == "leve":
        palpebra(p)
        repartir([p["camisa_corpo"], p["manga_D"]], (-.200, -.020, 1.180), .085)
    ps = [_Pose(D) for D in poses]                           # o que resta da camisa sob a capa recolhe onde alguma pose a mostraria
    so = lambda V: liso(.03, .06, V[:, 0]) * liso(.205, .185, V[:, 0]) * liso(1.05, 1.09, V[:, 2]) * liso(1.275, 1.255, V[:, 2])  # noqa: E731
    sobra = AS.passar([p["camisa_corpo"]], [p["capa"]], ps, margem=.0015, teto=.010, mexe=so)
    gola = AS.passar([p["capuz"], p["capuz_beira"], p["capuz_avesso"]], [p["capa"]], ps, margem=.0015, alcance=.025, teto=.012, voltas=8, por_fora=True, mexe=lambda V: liso(1.350, 1.325, V[:, 2]) * liso(-.05, .0, V[:, 1]) * liso(-.128, -.108, V[:, 0]))
    print("conserto do capuz: a capa ainda passa", gola, "mm")
    AS.passar([p["correia"]], [p["capuz"], p["capa"]], ps, margem=.0020, alcance=.020, teto=.012, por_fora=True, mexe=lambda V: liso(-.02, -.05, V[:, 0]))
    if versao == "leve":                                     # correia de poucos lados: a quina da capa furava o meio da face
        AS.passar([p["capa"]], [p["correia"]], ps, margem=.0015, alcance=.012, teto=.004, mexe=lambda V: liso(-.10, -.13, V[:, 0]) * liso(1.19, 1.22, V[:, 2]))
    perna = AS.passar([p["calca_E"], p["calca_D"]], [p["camisa_fralda"]], ps, margem=.0030, alcance=.025, teto=.020, voltas=8, mexe=lambda V: liso(.60, .63, V[:, 2]))
    panos = AS.passar([p["calca_E"], p["calca_D"]], [p["faixa_E"], p["faixa_D"]], ps, margem=.0015, alcance=.018, teto=.012, mexe=lambda V: liso(.445, .415, V[:, 2]))
    cos = AS.passar([p["camisa_corpo"], p["camisa_fralda"]], [p["cinto"]], ps, margem=.0015, alcance=.020, teto=.014, voltas=8, mexe=lambda V: liso(1.010, .985, V[:, 2]) * liso(.890, .915, V[:, 2]))
    rem = [p[k] for k in ("remendo", "remendo_ponto") if k in p]
    rem = AS.passar(rem, [p["capa"]], ps, margem=.0008, alcance=.020, teto=.010, voltas=8, por_fora=True)
    if "remendo_ponto" in p:
        AS.passar([p["remendo_ponto"]], [p["remendo"]], ps[:1], margem=.0010, alcance=.006, teto=.0025, por_fora=True)
    print("conserto do cinto: a camisa ainda passa", cos, "mm; o remendo entra na capa", rem, "mm")
    print("conserto das pernas: coxa na fralda", perna, "mm; calça na faixa", panos, "mm")
    print("conserto do ombro: a camisa sob a capa ainda passa", sobra, "mm")
    f = p.get("forro")                                       # versos do pano antigo
    if f is not None:
        c = f.centros()
        p["forro"] = filtra(f, ~((c[:, 0] > .03) & (c[:, 2] > 1.12)))
    return p


# ==========================================================================
# Malha única: desmonta, conserta e monta de novo
# ==========================================================================
def aplicar(c, ob, J, inf, pecas, versao, poses):
    """(objeto, J, inf) do montar já consertados, com o mesmo material; `pecas` passa a ter as peças finais. `poses`: as de prova."""
    v0, uv0 = J.n_tris(), {k: J.UV01[a:b] for k, (a, b) in inf["fx"].items()}
    p = tudo(separar(J, inf["fx"]), versao, [np.tile(np.eye(4), (len(c.ossos), 1, 1))] + [q.deltas() for q in poses])
    fx, n = {}, 0
    for k, m in p.items():
        velha = pecas[k]
        m.angulo, m.tinta, m.prop = velha.angulo, velha.tinta, getattr(velha, "prop", None)
        if m.prop and len(m.F) != len(uv0[k]):
            raise ValueError(f"conserto: {k} é prop e não pode mudar de faces")
        _, m.ilha = np.unique(m.ilha, return_inverse=True)
        m.W = MO.limitar(m.W)
        fx[k] = (n, n + len(m.F))
        n += len(m.F)
        pecas[k] = m
    ms = list(p.values())
    Z = M.juntar(ms, J.nome)
    Z.UV01 = np.concatenate([m.UV01 for m in ms])
    Z.props = [(*fx[k], m.prop) for k, m in p.items() if m.prop]
    Z.tintas = [(*fx[k], m.tinta) for k, m in p.items() if m.tinta is not None]
    Z.W = MO.limitar(Z.W)
    nome, mat = ob.name, ob.data.materials[0]
    ob.name += "_x"
    novo = Z.para_bpy(nome)
    me = novo.data
    msk = Z.F >= 0
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", Z.UV01[msk].astype(np.float32).ravel())
    me.materials.append(mat)
    N = A.normais_canto(Z)
    ini = np.r_[0, np.cumsum(msk.sum(1))]
    for a, b, q in Z.props:
        for f in range(a, b):
            N[ini[f]: ini[f + 1]] = q["Nc"][f - a][msk[f]]
    me.normals_split_custom_set([tuple(x) for x in N])
    me.attributes.new("superficie", "INT", "FACE").data.foreach_set("value", Z.sup.astype(np.int32))
    for i, o in enumerate(c.ossos):
        w = Z.W[:, i]
        if (w > 0).any():
            g = novo.vertex_groups.new(name=o)
            for v in np.where(w > 0)[0]:
                g.add([int(v)], float(w[v]), "REPLACE")
    H._skin(novo, c.arm)
    bpy.data.objects.remove(ob, do_unlink=True)
    novo.name = nome
    inf.update(triangulos=Z.n_tris(), vertices=len(Z.V), max_influencias=int((Z.W > 0).sum(1).max()), soma_pesos=[round(float(Z.W.sum(1).min()), 4), round(float(Z.W.sum(1).max()), 4)],
               por_peca={k: m.n_tris() for k, m in p.items()}, fx=fx)
    print("conserto:", v0, "->", inf["triangulos"], "triângulos", flush=True)
    return novo, Z, inf
