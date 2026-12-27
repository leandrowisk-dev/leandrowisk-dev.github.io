"""Chapa de ferro de topologia limpa, tirada das formas do conceito.

As peças do conceito (`conceitos/ferragem.py`, `sem_cavalo_b.py`...) descrevem cada chapa como altura sobre uma superfície
(`Carta`) mais um recorte. Em vez de esculpir em voxel e reduzir, aqui a malha nasce dessa descrição: contorno simplificado,
anéis de beirada (chanfro, rolo, avesso) que seguem o contorno, e miolo com vértices só onde a forma dobra.

    limpa(Fe.coxa_lamina, 0, n=14, miolo=8)   -> Malha (mm, no descanso do conceito)
    anel(Fe.canela, colunas=12, linhas=5)     -> peças que dão a volta inteira

A peça leva o nome da forma fina do conceito (`campo`): é dela que `relevo.py` tira o relevo.
"""
import bpy  # noqa: F401  (tem de vir antes de mathutils)
import numpy as np
from scipy import ndimage as ndi

from cavalo import poligono, unit
from campo import liso, gauss, v3
from forja import Pontos


class Malha:
    """V (n x 3), F (triângulos) e, se houver, N (triângulo x canto x 3): a normal de cada canto.

    Para o relevo e o UV, segue atrás da malha: S = os vértices no sítio onde a forma fina foi desenhada (mm), `vira` = -1 se a peça foi
    espelhada desde então, `campo` = o nome da forma fina (ver `relevo.py`), T = planta própria (triângulo x canto x 2, m)."""

    def __init__(s, V, F, N=None, de=None, S=None, campo=None, T=None):
        s.V, s.F, s.N = np.asarray(V, float).reshape(-1, 3), np.asarray(F, int).reshape(-1, 3), N
        s.S, s.campo, s.T, s.vira = S, campo, T, 1
        if de is not None:
            s.S, s.campo, s.T, s.vira = de.S, de.campo, de.T, de.vira

    def espelho(s):
        M = Malha(s.V * [-1, 1, 1], s.F[:, ::-1], None if s.N is None else s.N[:, ::-1] * [-1, 1, 1], de=s)
        M.vira = -s.vira
        M.T = None if s.T is None else s.T[:, ::-1]
        return M

    def leva(s, R=np.eye(3), t=(0, 0, 0)):
        R = np.asarray(R, float)
        return Malha(s.V @ R.T + np.asarray(t, float), s.F, None if s.N is None else unit(s.N @ np.linalg.inv(R)), de=s)

    def marca(s, *campo):
        """Diz de que forma fina vem a peça e guarda onde estão agora os vértices."""
        s.S, s.campo, s.vira = s.V.copy(), campo, 1
        return s

    def __add__(s, o):
        N = None if s.N is None and o.N is None else np.vstack([m.N if m.N is not None else cantos(m.V, m.F, 33) for m in (s, o)])
        T = None if s.T is None or o.T is None else np.vstack([s.T, o.T + [np.ceil(s.T[..., 0].max() - o.T[..., 0].min()) + 1, 0]])
        S = None if s.S is None or o.S is None else np.vstack([s.S, o.S])
        return Malha(np.vstack([s.V, o.V]), np.vstack([s.F, o.F + len(s.V)]), N, S=S, campo=s.campo if S is not None else None, T=T)


def cantos(V, F, quina, N=None):
    """Normal de cada canto: média, pesada pela área, das faces à volta do vértice que não dobram mais do que `quina`.
    Com N, junta normais já dadas em vez das das faces."""
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ar = np.linalg.norm(cr, axis=1, keepdims=True)
    B = np.repeat((cr / (ar + 1e-15))[:, None], 3, 1) if N is None else N
    lim = np.cos(np.radians(min(quina, 179.9)))
    f, o = F.ravel(), np.argsort(F.ravel(), kind="stable")
    B_, A_ = B.reshape(-1, 3), np.repeat(ar[:, 0], 3)
    R = B_.copy()
    for q in np.split(o, np.flatnonzero(np.diff(f[o])) + 1):
        b = B_[q]
        R[q] = ((b @ b.T >= lim) * (A_[q] + 1e-12)[None]) @ b
    R = unit(R)
    ruim = ~np.isfinite(R).all(1) | (np.linalg.norm(R, axis=1) < .5)
    R[ruim] = B_[ruim]
    return R.reshape(-1, 3, 3)


def soma(ms):
    r = ms[0]
    for m in ms[1:]:
        r = r + m
    return r


# --------------------------------------------------------------------------
# Apanhar a descrição da chapa
# --------------------------------------------------------------------------
class Rec:
    def __init__(s, c, corte, k):
        s.c, s.corte = c, corte
        s.sobe, s.esp, s.rolo = k.get("sobe", 0.0), k.get("esp", 6.0), k.get("rolo", 6.0)
        s.chanfro, s.cai, s.mossas, s.extra = k.get("chanfro", 26.0), k.get("cai", 7.0), k.get("mossas", ()), k.get("extra")
        s.martelo, s.sem = k.get("martelo", .45), k.get("sem", 0)


def apanha(peca, *a, **k):
    """Corre o texto da peça do conceito com um `chapa` que só anota."""
    fn = _de_dentro(peca)
    g = fn.__globals__
    antes = g.get("chapa")
    g["chapa"] = lambda c, corte, **o: (Rec(c, corte, o), None)
    try:
        r = fn(*a, **k)
        return r if isinstance(r, Rec) else r[0]
    finally:
        if antes is None:
            del g["chapa"]
        else:
            g["chapa"] = antes


def _nome(peca, a, k):
    """Como voltar a chamar a peça: módulo, função e argumentos."""
    return "chapa", _de_dentro(peca).__module__, peca.__name__, a, tuple(sorted(k.items()))


def _de_dentro(peca):
    """A função do conceito por baixo do `@peca`."""
    return next((c.cell_contents for n, c in zip(peca.__code__.co_freevars, peca.__closure__ or ()) if n == "fn"), None) if hasattr(peca, "peca") else peca


class Folha:
    """A chapa amostrada numa grade: posição da face de fora, normal, recorte D (negativo dentro) e medida de cada passo."""

    def __init__(s, rec):
        s.rec = rec
        c = rec.c
        g, N, A, B = c.g, c.gN, c.gA, c.gB
        if np.ptp(g[0], axis=0).max() < 4:                                # calota: o polo passa a meio de uma grade direita
            g, N, A, B, fora = _calota(g, N, A)
        else:
            fora = None
        s.forma = g.shape[:2]
        n = unit(N)
        h = np.zeros(s.forma)
        for _ in range(3):
            P = (g + n * h[..., None]).reshape(-1, 3).astype(np.float32)
            q = Pontos(P, np.zeros(len(P), np.float32), A.ravel().astype(np.float32), B.ravel().astype(np.float32))
            D = np.asarray(rec.corte(q), float).reshape(s.forma)
            h = np.full(s.forma, float(rec.sobe))
            if rec.extra is not None:
                h += np.asarray(rec.extra(q), float).reshape(s.forma)
            if rec.chanfro:
                t = np.clip(1 + D / rec.chanfro, 0, 1)
                h -= rec.cai * (np.sqrt(t * t + .004) - .063)
            for p, r, fundo in rec.mossas:
                d = np.linalg.norm((P - v3(p)) / np.asarray(r, np.float32), axis=1).reshape(s.forma)
                h -= fundo * liso(1.0, .25, d) - fundo * .10 * gauss(d - 1.02, .16)
        if fora is not None:
            D[fora] = 50
        s.P, s.D = g + n * h[..., None], D
        s.meio = s.forma[1] // 2                                          # coluna da quina; se a peça fica toda para um lado, a do meio dela
        if D[:, s.meio].min() > -5:
            s.meio = int(np.flatnonzero((D < 0).any(0)).mean())
        s.N = _normais_grade(s.P, n)
        s.pa = np.linalg.norm(np.gradient(g, axis=0), axis=-1) + 1e-6
        s.pb = np.linalg.norm(np.gradient(g, axis=1), axis=-1) + 1e-6
        s.Da, s.Db = np.gradient(D, axis=0) / s.pa, np.gradient(D, axis=1) / s.pb

    def em(s, G, ij):
        ij = np.asarray(ij, float).T
        if G.ndim == 2:
            return ndi.map_coordinates(G, ij, order=1, mode="nearest")
        return np.stack([ndi.map_coordinates(G[..., k], ij, order=1, mode="nearest") for k in range(G.shape[-1])], -1)

    def nivel(s, ij, alvo):
        """Leva os pontos (linha, coluna) para o nível D = alvo, a descer pelo recorte."""
        ij = np.array(ij, float)
        lim = np.array(s.forma) - 1.0
        for _ in range(14):
            d = np.clip(s.em(s.D, ij) - alvo, -5, 5)
            a, b = s.em(s.Da, ij), s.em(s.Db, ij)
            g = np.maximum(a * a + b * b, .25)
            ij -= .8 * np.stack([d * a / g / s.em(s.pa, ij), d * b / g / s.em(s.pb, ij)], 1)
            ij = np.clip(ij, 0, lim)
        return ij

    def plano(s, ij):
        """Coordenadas em mm para triangular (centradas em cada linha)."""
        if not hasattr(s, "uv"):
            v = np.cumsum(s.pa, 0) - s.pa[:1]
            m = s.forma[1] // 2
            u = np.cumsum(s.pb, 1)
            s.uv = np.stack([u - u[:, m:m + 1], np.repeat(v[:, m:m + 1], s.forma[1], 1)], -1)
        return s.em(s.uv, ij)


def _normais_grade(P, ref):
    n = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    n = np.where(((n * ref).sum(-1) < 0)[..., None], -n, n)
    n = np.where(((n * ref).sum(-1) < .3)[..., None], ref, n)
    return unit(np.stack([ndi.gaussian_filter(n[..., k], 1.2, mode="nearest") for k in range(3)], -1))


def _calota(g, N, A):
    m, n = g.shape[:2]
    amax = A[-1, 0]
    k = int(2 * amax / 2.4) | 1
    x = np.linspace(-amax, amax, k)
    X, Y = np.meshgrid(x, x, indexing="ij")
    r, q = np.hypot(X, Y), np.arctan2(Y, X)
    ij = np.stack([np.clip(np.interp(r, A[:, 0], np.arange(m)), 0, m - 1), (q + np.pi) / (2 * np.pi) * (n - 1)]).reshape(2, -1)
    f = lambda G: np.stack([ndi.map_coordinates(G[..., c], ij, order=1, mode="nearest") for c in range(3)], -1).reshape(k, k, 3)  # noqa: E731
    fora = r > amax
    return f(g), f(N), r, q * 0, fora


# --------------------------------------------------------------------------
# Contorno
# --------------------------------------------------------------------------
def _contornos(D):
    from skimage.measure import find_contours
    E = np.pad(D, 1, constant_values=60.0)
    out = []
    for c in find_contours(E, 0.0):
        if len(c) > 12 and np.allclose(c[0], c[-1]):
            c = c[:-1] - 1
            out.append(np.clip(c, 0, np.array(D.shape) - 1.0))
    return out


def _simples(U, fora):
    """O anel de dentro não se cruza nem encolhe demais uma aresta (sinal de que passou o eixo da peça)."""
    A, B = U, np.roll(U, -1, 0)
    d, e = B - A, np.roll(fora, -1, 0) - fora
    if ((d * e).sum(1) < .12 * (e * e).sum(1)).any():
        return False
    n = len(U)
    x = lambda p, q: p[0] * q[1] - p[1] * q[0]  # noqa: E731
    for i in range(n):
        for j in range(i + 2, n - (i == 0)):
            r = x(d[i], d[j])
            if abs(r) < 1e-9:
                continue
            t, u = x(A[j] - A[i], d[j]) / r, x(A[j] - A[i], d[i]) / r
            if 0 <= t <= 1 and 0 <= u <= 1:
                return False
    return True


def _area(p):
    x, y = p.T
    return .5 * (x * np.roll(y, -1) - y * np.roll(x, -1)).sum()


def reduz(P, n):
    """Índices de uma linha fechada P reduzida a n pontos: tira sempre o que menos falta faz (Visvalingam, em 3D)."""
    m = len(P)
    ant, seg = np.arange(m) - 1, (np.arange(m) + 1) % m
    ant[0] = m - 1
    vivo = np.ones(m, bool)

    def custo(i):
        a, b, c = P[ant[i]], P[i], P[seg[i]]
        return np.linalg.norm(np.cross(b - a, c - a)) * (1 + .012 * np.linalg.norm(c - a))
    C = np.array([custo(i) for i in range(m)])
    for _ in range(m - n):
        i = int(np.argmin(C))
        vivo[i], C[i] = False, np.inf
        a, b = ant[i], seg[i]
        seg[a], ant[b] = b, a
        C[a], C[b] = max(C[a] * .0, custo(a)), custo(b)
    return np.flatnonzero(vivo)


# --------------------------------------------------------------------------
# Chapa solta
# --------------------------------------------------------------------------
def _aneis(rec, fundo, aros):
    """[(nível do recorte, altura na normal)] da beirada, de dentro para fora e para trás."""
    r, e = rec.rolo, rec.esp
    ch = min(rec.chanfro or 8, .55 * fundo)
    if aros == 0:
        return [(-.35 * r, .3 * r)]
    if r <= 0:
        return [(-min(3.0, .3 * fundo), 0.0), (0.0, -e)]
    gr = min(1.9 * r, .42 * fundo)
    gr = min(1.6 * r, .42 * fundo)
    L = {1: [(-.45 * r, .45 * r), (-.1 * r, -e - .5 * r)],
         2: [(-min(gr, ch), -.12 * r), (-.25 * r, .75 * r), (-.1 * r, -e - .9 * r)],
         3: [(-max(ch, gr + 3), 0.0), (-gr, -.12 * r), (-.3 * r, .8 * r), (-.1 * r, -e - .9 * r)],
         4: [(-max(ch, gr + 4), 0.0), (-gr, -.12 * r), (-.62 * r, .8 * r), (.5 * r, .1 * r), (-.2 * r, -e - .9 * r)]}[aros]
    return L


def limpa(peca, *a, n=16, miolo=10, aros=2, tol=.8, buraco=10, quilha=0, **k):
    """n = vértices do contorno; miolo = máximo de vértices por dentro; aros = pormenor da beirada (1 a 4; 0 = folha só);
    quilha = vértices postos na coluna do meio, ligados por arestas: a quina fica a direito e viva."""
    from mathutils.geometry import delaunay_2d_cdt
    rec = apanha(peca, *a, **k)
    F_ = Folha(rec)
    cs = _contornos(F_.D)
    ar = np.array([abs(_area(F_.plano(c))) for c in cs])
    cs = [c for c, x in zip(cs, ar) if x > .05 * ar.max()]
    ar = ar[ar > .05 * ar.max()]
    fundo = -F_.D.min()
    niveis = _aneis(rec, fundo, aros)
    V, F, lig, dentro, voltas, eh_fora = [], [], [], [], [], []
    for c, x in zip(cs, ar):
        fora = x == ar.max()
        i = reduz(F_.em(F_.P, c), n if fora else buraco)
        base = c[i]
        ring = []
        aperto = next((k_ for k_ in (1, .8, .6, .45, .3, .15) if _simples(F_.plano(F_.nivel(base, niveis[0][0] * k_)), F_.plano(base))), .1)
        for nv, alt in niveis:
            ij = F_.nivel(base, min(nv, 0) * (aperto if nv < 0 else 1))
            P, N = F_.em(F_.P, ij), unit(F_.em(F_.N, ij))
            if nv > 0:                                                      # para lá da beira
                p1 = F_.em(F_.P, F_.nivel(base, -4))
                P = P + unit(P - p1) * nv
            ring.append((len(V), ij))
            V += list(P + N * alt)
        m = len(base)
        for (r0, _), (r1, _) in zip(ring[:-1], ring[1:]):
            for q in range(m):
                p = (q + 1) % m
                F += [(r0 + q, r1 + q, r1 + p), (r0 + q, r1 + p, r0 + p)]
        i0 = len(dentro)
        dentro += [(ring[0][0] + q, ring[0][1][q]) for q in range(m)]
        lig += [(i0 + q, i0 + (q + 1) % m) for q in range(m)]
        voltas.append((i0, i0 + m))
        eh_fora.append(fora)
    # miolo
    ii, jj = np.meshgrid(np.arange(0, F_.forma[0], 2), np.arange(0, F_.forma[1], 2), indexing="ij")
    am = np.stack([ii.ravel(), jj.ravel()], 1).astype(float)
    am = am[F_.em(F_.D, am) < niveis[0][0] - 4]
    if len(am) > 6000:
        am = am[np.random.default_rng(0).choice(len(am), 6000, False)]
    Pa, Ua = F_.em(F_.P, am), F_.plano(am)
    pts = [F_.plano(np.array([x[1] for x in dentro]))]
    pos = [np.array([V[x[0]] for x in dentro])]
    novos = []
    if quilha:
        j = F_.meio
        q = np.flatnonzero(F_.D[:, j] < niveis[0][0] - 5)
        q = np.linspace(q[0], q[-1], quilha)
        novos = [np.array([x, j]) for x in q]
        pts.append(F_.plano(np.array(novos)))
        pos.append(F_.em(F_.P, novos))
        lig += [(len(dentro) + x, len(dentro) + x + 1) for x in range(quilha - 1)]
        miolo += quilha

    def tri():
        U = np.vstack(pts)
        r = delaunay_2d_cdt([tuple(p) for p in U], lig, [], 1, 1e-4)
        vo = r[3]
        T = np.array([[vo[v][0] if vo[v] else -1 for v in t] for t in r[2]], int).reshape(-1, 3)
        T = T[(T >= 0).all(1)]
        ce = U[T].mean(1)
        for k_, (i0, i1) in enumerate(voltas):                            # tira o que tapa buracos
            if not eh_fora[k_] and len(T):
                T = T[poligono(ce[:, 0], ce[:, 1], U[i0:i1]) > 0]
                ce = U[T].mean(1)
        return U, T
    while True:
        U, T = tri()
        if len(novos) >= miolo or not len(am):
            break
        Q = np.vstack(pos)
        erro, dono = np.zeros(len(am)), np.full(len(am), -1)
        for k_, t in enumerate(T):
            a_, b_, c_ = U[t]
            M = np.array([b_ - a_, c_ - a_]).T
            dt = np.linalg.det(M)
            if abs(dt) < 1e-6:
                continue
            w = (Ua - a_) @ np.linalg.inv(M).T
            s = (w[:, 0] >= -1e-6) & (w[:, 1] >= -1e-6) & (w.sum(1) <= 1 + 1e-6)
            e = Q[t[0]] + w[s, :1] * (Q[t[1]] - Q[t[0]]) + w[s, 1:] * (Q[t[2]] - Q[t[0]])
            erro[s] = np.linalg.norm(Pa[s] - e, axis=1)
            dono[s] = k_
        cand = []
        for k_ in np.unique(dono[dono >= 0]):
            s = np.flatnonzero(dono == k_)
            q = s[np.argmax(erro[s])]
            cand.append((erro[q], q))
        cand = sorted([x for x in cand if x[0] > tol], reverse=True)[:max(1, (miolo - len(novos)) // 3)]
        if not cand:
            break
        for e, q in cand:
            pts.append(Ua[q:q + 1])
            pos.append(Pa[q:q + 1])
            novos.append(am[q])
    ids = [x[0] for x in dentro] + list(range(len(V), len(V) + len(novos)))
    V += list(np.vstack(pos)[len(dentro):])
    F += [tuple(ids[q] for q in t) for t in T]
    return _vira(Malha(V, F), F_, bool(quilha), aros < 2).marca(*_nome(peca, a, k))


def _vira(M, F_, viva=False, poucos=False):
    """Faces para fora: cada triângulo do miolo segue a normal da carta; os da beirada, o vizinho."""
    import bmesh
    import bpy
    me = bpy.data.meshes.new("_v")
    me.from_pydata(M.V.tolist(), [], [t for t in M.F.tolist() if len(set(t)) == 3])
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.05)
    bmesh.ops.triangulate(b, faces=b.faces)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.verts.ensure_lookup_table()
    V = np.array([v.co for v in b.verts])
    F = np.array([[v.index for v in f.verts] for f in b.faces])
    b.free()
    bpy.data.meshes.remove(me)
    from scipy.spatial import cKDTree
    P, N = F_.P.reshape(-1, 3), F_.N.reshape(-1, 3)
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    i = cKDTree(P).query(V[F].mean(1))[1]
    if (cr * N[i]).sum() < 0:
        F = F[:, ::-1]
    if poucos:
        V = _reparte_erro(V, F, F_)
    return _sombra(Malha(V, F), F_, viva, lim=13 if poucos else 2.4)


def _reparte_erro(V, F, F_, voltas=6):
    """Com poucos triângulos as cordas afundam-se na curva e a chapa de baixo aparece. Sobe os vértices até o erro ficar repartido."""
    from scipy.spatial import cKDTree
    P, N = F_.P.reshape(-1, 3), F_.N.reshape(-1, 3)
    k = (F_.D < 2).ravel()
    P, N, D = P[k], N[k], F_.D.ravel()[k]
    t = cKDTree(P)
    V0, d0 = V.copy(), t.query(V)[0]
    Nv, sobe = N[t.query(V)[1]], np.zeros(len(V))
    teto = np.where(D[t.query(V)[1]] > -7, 3, 6)                     # a beira sobe menos, para a peça não alargar
    fora = (d0 < 5)[F].all(1)
    f = F[fora]
    if not len(f):
        return V
    for _ in range(voltas):
        s, c = np.zeros(len(V)), np.zeros(len(V))
        for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (1, 1, 0), (0, 1, 1), (1, 0, 1)):
            w = np.array(w) / sum(w)
            X = np.einsum("k,nkc->nc", w, V[f])
            i = t.query(X)[1]
            e = ((X - P[i]) * N[i]).sum(1)
            for q in range(3):
                np.add.at(s, f[:, q], -e * w[q])
                np.add.at(c, f[:, q], w[q])
        sobe = np.clip(sobe + .8 * s / np.maximum(c, 1e-9) * (c > 0), -2, teto)
        V = V0 + Nv * sobe[:, None]
    return V


def _sombra(M, F_, viva=False, quina=33, lim=2.4):
    """Normais da forma fina nas faces do lado de fora: a chapa lê-se lisa e forjada, com a quina no sítio, e não por facetas.
    A beirada fica com as normais das faces, pesadas pela área."""
    from scipy.spatial import cKDTree
    V, F = M.V, M.F
    N = cantos(V, F, quina)
    t = cKDTree(F_.P.reshape(-1, 3))
    s = [max(.8, 5 / np.median(p)) for p in (F_.pa, F_.pb)]
    L = unit(np.stack([ndi.gaussian_filter(F_.N[..., k], s, mode="nearest") for k in range(3)], -1)).reshape(-1, 3)
    fora = (t.query(V)[0] < lim)[F].all(1)
    cr = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]))
    ce = V[F].mean(1)
    fora &= (cr * L[t.query(ce)[1]]).sum(1) > (.55 if lim < 3 else .35)
    q = V[F[fora]] * .70 + ce[fora][:, None] * .30
    if viva:                                                          # na quilha, cada lado fica com a sua normal
        K = F_.P[:, F_.meio]
        W_ = V[F[fora]]
        d, i = cKDTree(K).query(W_.reshape(-1, 3))
        tg = unit(np.gradient(K, axis=0))[i].reshape(W_.shape)
        v = ce[fora][:, None] - W_
        v = unit(v - tg * (v * tg).sum(-1, keepdims=True)) * 15
        q = np.where((d.reshape(W_.shape[:2]) < 2.5)[..., None], W_ + v, q)
    fina = L[t.query(q.reshape(-1, 3))[1]].reshape(-1, 3, 3)
    N[fora] = cantos(V, F[fora], 45 if lim < 3 else 75, fina)
    M.N = N
    return M


# --------------------------------------------------------------------------
# Peça que dá a volta inteira
# --------------------------------------------------------------------------
def anel(peca, *a, colunas=16, linhas=2, aros=2, baixo=True, cima=True, meio=0.0, pos=None, **k):
    """Grade de colunas à volta e linhas ao comprido, com a coluna 0 na quina da frente. meio > 0 junta colunas perto da quina.
    pos: posições das linhas de dentro (0 a 1)."""
    rec = apanha(peca, *a, **k)
    F_ = Folha(rec)
    m, n = F_.forma
    t = np.linspace(-1, 1, colunas, endpoint=False) + 1.0 / colunas * (colunas % 2)
    t = np.sign(t) * (np.abs(t) * (1 - meio) + meio * np.abs(t) ** 2)
    js = (t + 1) / 2 * (n - 1)
    linhas_ = np.linspace(0, 1, linhas + 2)[1:-1] if pos is None else np.asarray(pos)
    fino = np.linspace(0, m - 1, 4 * m)
    todos = []
    for j in js:
        d = F_.em(F_.D, np.stack([fino, np.full(len(fino), j)], 1))
        q = np.flatnonzero(d < 0)
        i0, i1 = fino[q[0]], fino[q[-1]]
        pa = F_.pa[:, int(round(j))].mean()
        comp = (i1 - i0) * pa
        niv = _aneis(rec, comp / 2, aros)
        col = []
        for lado, ib, s in ((baixo, i0, 1), (cima, i1, -1)):
            f = [(ib - s * nv / pa, alt) for nv, alt in niv] if lado else [(ib, 0.0)]
            col.append(f)
        d0, d1 = col[0][0][0], col[1][0][0]
        lin = col[0][::-1] + [(d0 + (d1 - d0) * u, 0.0) for u in linhas_] + col[1]
        ij = np.stack([np.array([x[0] for x in lin]), np.full(len(lin), j)], 1)
        P, N = F_.em(F_.P, ij), unit(F_.em(F_.N, ij))
        ta = unit(F_.em(np.gradient(F_.P, axis=0), ij))
        sai = np.maximum(-ij[:, 0], 0) - np.maximum(ij[:, 0] - (m - 1), 0)     # para lá da carta
        todos.append(P + N * np.array([x[1] for x in lin])[:, None] - ta * (sai * pa)[:, None])
    G = np.array(todos)                                                    # coluna x linha x 3
    c, l = G.shape[:2]
    F = []
    for i in range(c):
        for j in range(l - 1):
            p, q, r, s = i * l + j, ((i + 1) % c) * l + j, ((i + 1) % c) * l + j + 1, i * l + j + 1
            F += [(p, q, r), (p, r, s)] if (i + j) % 2 else [(p, q, s), (q, r, s)]
    return _vira(Malha(G.reshape(-1, 3), F), F_, poucos=aros < 2).marca(*_nome(peca, a, k))


def faixa(peca, *a, colunas=7, linhas=0, cima=False, baixo=True, quilha=False, **k):
    """Chapa que abraça um membro, com poucos triângulos: colunas de uma ponta à outra do recorte, uma dobra na beira de baixo (e na de
    cima, se se vê). É a que a versão leve usa, porque o contorno reduzido de `limpa` cortava a volta da perna a direito."""
    rec = apanha(peca, *a, **k)
    F_ = Folha(rec)
    m, n = F_.forma
    cs = np.flatnonzero((F_.D < -1).any(0))
    js = np.linspace(cs[0] + .5, cs[-1] - .5, colunas)
    if quilha:                                                        # uma coluna em cima da quina
        js += (n // 2 - js[np.argmin(np.abs(js - n // 2))]) * np.sin(np.pi * np.linspace(0, 1, colunas))
    fino = np.linspace(0, m - 1, 4 * m)
    G = []
    inv = F_.P[-1, n // 2] @ (0, 0, 1) if abs(F_.P[-1, n // 2, 2] - F_.P[0, n // 2, 2]) > 20 else 0
    inv = inv and F_.P[0, n // 2, 2] > F_.P[-1, n // 2, 2]            # linhas de cima para baixo
    for j in js:
        d = F_.em(F_.D, np.stack([fino, np.full(len(fino), j)], 1))
        q = np.flatnonzero(d < 0)
        i0, i1 = fino[q[0]], fino[q[-1]]
        pa = F_.pa[:, int(round(j))].mean()
        r = rec.rolo or 4
        lin = []
        for ib, s, dobra in ((i0, 1, cima if inv else baixo), (i1, -1, baixo if inv else cima)):
            col = [(ib + s * min(.45 * r / pa, .2 * (i1 - i0)), .4 * r)]
            if dobra:
                col.insert(0, (ib, -rec.esp - .4 * r))
            lin.append(col)
        a0, a1 = lin[0][-1][0], lin[1][-1][0]
        li = lin[0] + [(a0 + (a1 - a0) * u, 0.0) for u in np.linspace(0, 1, linhas + 2)[1:-1]] + lin[1][::-1]
        ij = np.stack([np.array([x[0] for x in li]), np.full(len(li), j)], 1)
        G.append(F_.em(F_.P, ij) + unit(F_.em(F_.N, ij)) * np.array([x[1] for x in li])[:, None])
    G = np.array(G)
    c, l = G.shape[:2]
    F = []
    for i in range(c - 1):
        for j in range(l - 1):
            p, q, r, s = i * l + j, (i + 1) * l + j, (i + 1) * l + j + 1, i * l + j + 1
            F += [(p, q, r), (p, r, s)] if (i < c // 2) else [(p, q, s), (q, r, s)]
    return _vira(Malha(G.reshape(-1, 3), F), F_, quilha, True).marca(*_nome(peca, a, k))


# --------------------------------------------------------------------------
# Varas, tiras e mechas
# --------------------------------------------------------------------------
def vara(C, N, sec, tampa=(True, True), aberta=False):
    """Loft: centros C (m x 3), normais N, secções sec (m x k x 2) em (binormal, normal). Pontas fechadas num vértice.
    aberta: sem a face entre a última e a primeira coluna."""
    C = np.asarray(C, float)
    T = unit(np.gradient(C, axis=0))
    N = unit(N - T * (T * N).sum(1, keepdims=True))
    B = np.cross(T, N)
    sec = np.asarray(sec, float)
    G = C[:, None] + B[:, None] * sec[..., :1] + N[:, None] * sec[..., 1:]
    m, k = G.shape[:2]
    V, F = list(G.reshape(-1, 3)), []
    for i in range(m - 1):
        for j in range(k - aberta):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            F += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    for q, i in ((0, 0), (1, m - 1)):
        if tampa[q]:
            V.append(G[i].mean(0))
            F += [((i * k + (j + 1) % k, i * k + j, len(V) - 1) if q == 0 else (i * k + j, i * k + (j + 1) % k, len(V) - 1)) for j in range(k - aberta)]
    # planta: tira direita, ao comprido em y; a costura fica na primeira coluna
    lado = np.linalg.norm(np.roll(G, -1, 1) - G, axis=2)
    ac = np.c_[np.zeros(m), np.cumsum(lado, 1)] - lado.sum(1, keepdims=True) / 2
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    T_ = []
    for f in F:
        q_ = [v for v in f if v < m * k]
        cs = [v % k for v in q_]
        volta = k - 1 in cs and 0 in cs and k > 2
        r_ = []
        for v in f:
            if v >= m * k:                                                # bico: ao meio do lado
                i = q_[0] // k
                j = [k if volta and c == 0 else c for c in cs]
                ponta = tampa[1] and v == len(V) - 1
                r_.append((ac[i][j].mean(), s_[-1] + lado[i].mean() if ponta else -lado[i].mean()))
            else:
                i, c = divmod(v, k)
                r_.append((ac[i][k if volta and c == 0 else c], s_[i]))
        T_.append(r_)
    M = Malha(V, F, T=np.array(T_, float))
    cr = np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])
    if (cr * (M.V[M.F].mean(1) - M.V.mean(0))).sum() < 0 and tampa[0]:
        M.F, M.T = M.F[:, ::-1], M.T[:, ::-1]
    return M


def reparte(C, n):
    """n pontos à mesma distância numa linha, com o que vier nas outras colunas."""
    C = np.asarray(C, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :3], axis=0), axis=1))]
    t = np.linspace(0, s[-1], n) if np.isscalar(n) else np.asarray(n) * s[-1]
    return np.stack([np.interp(t, s, C[:, k]) for k in range(C.shape[1])], 1)
