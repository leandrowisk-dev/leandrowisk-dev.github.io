"""UV por peça: cada parte abre-se em ilhas, com a densidade que `FATIA` manda, e as ilhas arrumam-se no quadro do seu encaixe.

Partes com planta própria (`Parte.T`: as folhas da capa) entram direitas. As outras são abertas pelo Blender: uma ilha só se
der, com um corte por trás se for tubo, e em mais pedaços se saírem dobradas. Braços, pernas e pés: o lado direito usa o UV do esquerdo.
"""
import math
from types import SimpleNamespace

import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

QUADRO = {"corpo": (1024, 1024), "peito": (1024, 1024), "capa": (1024, 1024), "bracos": (1024, 512), "pernas": (512, 512), "pes": (512, 512)}
LUGAR = {"corpo": (0, 0), "peito": (1024, 0), "capa": (0, 1024), "bracos": (1024, 1024), "pernas": (1024, 1536), "pes": (1536, 1536)}   # no quadro de 2048, a contar de cima
# fatia da área do quadro por grupo de partes (o começo do nome); o que falta reparte-se pela área
FATIA = {"corpo": {"cara": .22, "olho": .010, "sobrancelha": .005, "mascara": .11, "capuz": .42},
         "peito": {"peitoral": .17, "broche": .035, "ombreira": .12, "cinto": .085, "fivela": .03, "lingua": .03, "correia": .035, "gola_la": .008},
         "capa": {"marca": .10}}
PESO = {"fivela": 1.2, "capa_dentro": .72}
COSTURA = {"manga": (0, .3, -1), "bracos": (0, .2, -1), "pernas": (-.8, 1, 0), "pes": (-1, .6, 0)}


def quadro(encaixe, versao):
    w, h = QUADRO[encaixe]
    return (w, h) if versao == "cheia" else (w // 2, h // 2)


def _de_grupo(nome, tabela):
    return next((k for k in sorted(tabela, key=len, reverse=True) if nome.startswith(k)), None)


def area3(V, F):
    return np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2


def area2(U):
    a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


def _arestas(F):
    """(arestas únicas, faces de cada lado; -1 = beira)."""
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    fa = np.tile(np.arange(len(F)), 3)
    o = np.lexsort(e.T)
    e, fa = e[o], fa[o]
    novo = np.r_[True, (e[1:] != e[:-1]).any(1)]
    u = np.flatnonzero(novo)
    n = np.diff(np.r_[u, len(e)])
    return e[u], np.stack([fa[u], np.where(n > 1, fa[np.minimum(u + 1, len(e) - 1)], -1)], 1)


def _bocados(F, corta=None):
    e, f = _arestas(F)
    q = f[:, 1] >= 0
    if corta is not None:
        q &= ~corta(e, f)
    return connected_components(coo_matrix((np.ones(q.sum()), (f[q, 0], f[q, 1])), (len(F),) * 2), directed=False)[1]


def _rotulos(p, D, lim):
    """Reparte as faces pelas direções D, sem ilhas miúdas."""
    V, F = p.V, p.F
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ar = np.linalg.norm(n, axis=1) + 1e-15
    n = n / ar[:, None]
    e, fa = _arestas(F)
    q = fa[:, 1] >= 0
    e, fa = e[q], fa[q]
    L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)
    custo = (1 - n @ D.T) * ar[:, None]
    esc = math.sqrt(ar.mean()) * 1.1
    r = custo.argmin(1)
    viz = [[] for _ in F]
    for (i, j), l in zip(fa, L):
        viz[i].append((j, l))
        viz[j].append((i, l))
    for _ in range(12):
        ant = r.copy()
        for i in range(len(F)):
            k = custo[i].copy()
            for j, l in viz[i]:
                k += esc * l * (np.arange(len(D)) != r[j])
            r[i] = k.argmin()
        if (ant == r).all():
            break
    while True:                                                       # pedaços pequenos passam para o vizinho com mais beira
        s = r[fa[:, 0]] == r[fa[:, 1]]
        k = connected_components(coo_matrix((np.ones(s.sum()), (fa[s, 0], fa[s, 1])), (len(F),) * 2), directed=False)[1]
        a = np.bincount(k, ar)
        for i in [i for i in np.argsort(a) if a[i] < lim * ar.sum()]:
            q = (k[fa[:, 0]] == i) != (k[fa[:, 1]] == i)
            if q.any():
                z = np.where(k[fa[q, 0]] == i, k[fa[q, 1]], k[fa[q, 0]])
                r[k == i] = r[np.flatnonzero(k == np.bincount(z, L[q]).argmax())[0]]
                break
        else:
            return k


def _direcoes(p):
    if p.nome.startswith("luva"):
        return np.array([(0, 0, 1.0), (0, 0, -1.0)]), .02
    if p.nome == "gibao":
        return np.array([(0, 1.0, 0), (0, -1.0, 0)]), .05
    c = p.V[p.F].mean(1)
    a = area3(p.V, p.F)
    c = c - (c * a[:, None]).sum(0) / a.sum()
    E = np.linalg.eigh((c * a[:, None]).T @ c)[1]
    return np.vstack([E[:, 0], -E[:, 0], E[:, 1], -E[:, 1]]), .06


def _corte_de_tubo(p):
    """Arestas de um corte de uma boca à outra, pelo lado que menos se vê."""
    e, f = _arestas(p.F)
    b = e[f[:, 1] < 0]
    n = len(p.V)
    k = connected_components(coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), (n, n)), directed=False)[1]
    voltas = [np.unique(b[k[b[:, 0]] == q]) for q in np.unique(k[b[:, 0]])]
    voltas = sorted(voltas, key=lambda v: -np.ptp(p.V[v], axis=0).sum())[:2]
    if len(voltas) < 2:
        return set()
    c = p.V[np.unique(p.F)].mean(0)
    d = COSTURA.get(p.encaixe, (0, 1, 0))
    lado = (p.V - c) @ (np.array(d, float) / np.linalg.norm(d))
    us = np.unique(p.F)
    lado = np.clip((lado[us].max() - lado) / (np.ptp(lado[us]) + 1e-9), 0, 1)
    L = np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1) * (.15 + lado[e].mean(1) ** 2) + 1e-6
    G = coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    D, P = dijkstra(G, indices=voltas[0], return_predecessors=True)
    i, j = np.unravel_index(np.argmin(D[:, voltas[1]]), (len(voltas[0]), len(voltas[1])))
    v, s = int(voltas[1][j]), set()
    while P[i, v] >= 0:
        s.add((min(v, int(P[i, v])), max(v, int(P[i, v]))))
        v = int(P[i, v])
    return s


def _desdobra(Q):
    """Abre no Blender as peças Q conforme `p.rot` (ilhas) e `p.corte` (arestas)."""
    V, F, k, r = [], [], 0, 0
    marca = set()
    for p in Q:
        e, f = _arestas(p.F)
        q = f[:, 1] >= 0
        q[q] = p.rot[f[q, 0]] != p.rot[f[q, 1]]
        marca |= {(int(a) + k, int(b) + k) for a, b in e[q]} | {(a + k, b + k) for a, b in p.corte}
        V.append(p.V + [r * 3.0, 0, 0])
        F.append(p.F + k)
        k += len(p.V)
        r += 1
    me = bpy.data.meshes.new("_uv")
    me.from_pydata(np.vstack(V).tolist(), [], np.vstack(F).tolist())
    ob = bpy.data.objects.new("_uv", me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new(name="UVMap")
    for e in me.edges:
        e.use_seam = tuple(sorted(e.vertices)) in marca
    U = []
    for m, tapa, mais in (("MINIMUM_STRETCH", True, dict(iterations=80)), ("MINIMUM_STRETCH", False, dict(iterations=80)), ("ANGLE_BASED", True, {}), ("ANGLE_BASED", False, {}), ("CONFORMAL", False, {})):
        U.append(np.nan_to_num(_edita(ob, lambda: bpy.ops.uv.unwrap(method=m, margin=0, fill_holes=tapa, **mais), fica=True)))  # noqa: B023
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)
    a = 0
    for p in Q:
        p.ilha = _bocados(p.F, lambda e, f: (p.rot[f[:, 0]] != p.rot[f[:, 1]]) | np.array([tuple(x) in p.corte for x in e.tolist()], bool))
        ns = []
        for u in U:
            p.U = u[a:a + len(p.F)]
            ns.append(_estica(p) + 100 * (_rasgos(p) > 0))
        m = np.argmin(ns, 0)                                          # cada ilha fica com o método que menos a deforma
        p.U = np.stack([u[a:a + len(p.F)] for u in U])[m[p.ilha], np.arange(len(p.F))]
        a += len(p.F)


def _estica(p):
    """Deformação de cada ilha: 1 = nenhuma; conta o que estica, o que encolhe e as faces viradas."""
    A = p.V[p.F]
    x, y = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]
    l = np.linalg.norm(x, axis=1) + 1e-12
    a = (x * y).sum(1) / l
    h = np.linalg.norm(np.cross(x, y), axis=1) / l + 1e-12
    u, w = p.U[:, 1] - p.U[:, 0], p.U[:, 2] - p.U[:, 0]
    J = np.stack([u / l[:, None], (w - u * (a / l)[:, None]) / h[:, None]], -1)
    ar, det = l * h / 2, np.linalg.det(J)
    out = np.full(p.ilha.max() + 1, 1e6)
    for i in range(len(out)):
        q = p.ilha == i
        k = np.sqrt(np.abs(det[q] * ar[q]).sum() / ar[q].sum())
        if k < 1e-9:
            continue
        s = np.maximum(np.linalg.svd(J[q] / k, compute_uv=False), 1e-3)
        sinal = np.sign((det[q] * ar[q]).sum())
        out[i] = (((s ** 2).sum(1) + (1 / s ** 2).sum(1)).clip(0, 400) * ar[q]).sum() / ar[q].sum() / 4 + 40 * ar[q][det[q] * sinal < 0].sum() / ar[q].sum()
    return out


def _edita(ob, faz, fica=False):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    faz()
    bpy.ops.object.mode_set(mode="OBJECT")
    me = ob.data
    f = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", f)
    if not fica:
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
    return f.reshape(-1, 3, 2).astype(float)


def _tapada(u, lado=220):
    """Parte da ilha que fica por cima de outra parte da mesma ilha."""
    x = u - u.reshape(-1, 2).min(0)
    x = x / (x.max() + 1e-15) * (lado - 1)
    vezes = np.zeros((lado, lado), np.int32)
    for a, b, c in x:
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        if abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
        w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
        q = (w1 > 1e-4) & (w2 > 1e-4) & (w1 + w2 < 1 - 1e-4) & (X < lado) & (Y < lado)
        vezes[Y[q].astype(int), X[q].astype(int)] += 1
    return (vezes > 1).sum() / max((vezes > 0).sum(), 1)


def _rasgos(p):
    """Por ilha, a parte das arestas de dentro em que os dois lados não coincidem: o Blender devolve triângulos soltos quando não consegue abrir."""
    e, f = _arestas(p.F)
    q = (f[:, 1] >= 0) & (p.ilha[f[:, 0]] == p.ilha[f[:, 1]])
    q &= np.array([tuple(x) not in p.corte for x in e.tolist()], bool)
    e, f = e[q], f[q]
    canto = lambda g, v: p.U[g, (p.F[g] == v[:, None]).argmax(1)]  # noqa: E731
    esc = np.sqrt(np.abs(area2(p.U)).mean()) + 1e-12
    mal = np.maximum(*(np.linalg.norm(canto(f[:, 0], e[:, k]) - canto(f[:, 1], e[:, k]), axis=1) for k in (0, 1))) > .02 * esc
    n = p.ilha.max() + 1
    return np.bincount(p.ilha[f[:, 0]], mal, n) / np.maximum(np.bincount(p.ilha[f[:, 0]], minlength=n), 1)


def _alfaiate(p):
    """Cortes de alfaiate. Gibão: duas frentes, costas e cada manga, com uma costura por baixo. Luva: palma e dorso. Devolve (ilhas, arestas cortadas)."""
    c = p.V[p.F].mean(1)
    if p.nome == "gibao":
        r = np.where(np.abs(c[:, 0]) > .245, np.where(c[:, 0] > 0, 2, 3), np.where(c[:, 1] > -.025, 1, np.where(c[:, 0] > -.014, 0, 4)))      # a frente abre ao meio, debaixo da carcela
        for _ in range(3):                                            # alisa a linha do corte
            e, f = _arestas(p.F)
            f = f[f[:, 1] >= 0]
            v = np.zeros((len(r), 5))
            for a, b in (f.T, f.T[::-1]):
                np.add.at(v, (a, r[b]), 1)
            k = (v.max(1) >= 2) & (v[np.arange(len(r)), r] == 0) | (v.max(1) == 3)
            r = np.where(k, v.argmax(1), r)
        rot, corte = _bocados(p.F, lambda e, f: r[f[:, 0]] != r[f[:, 1]]), set()
        for m in (2, 3):                                              # cada manga é um tubo: abre-se por baixo, do sovaco ao punho
            maior = np.bincount(rot[r == m]).argmax()
            corte |= _corte_de_tubo(SimpleNamespace(V=p.V, F=p.F[rot == maior], encaixe="manga"))
        return rot, corte
    return _rotulos(p, *_direcoes(p)), set()


def _maus(p):
    """Ilhas rasgadas, dobradas, esmagadas ou esticadas."""
    ras = _rasgos(p)
    a3, a2 = area3(p.V, p.F) + 1e-15, area2(p.U)
    mau = []
    for i in range(p.ilha.max() + 1):
        q = p.ilha == i
        w = np.abs(a2[q])
        e = math.sqrt(w.sum() / a3[q].sum()) + 1e-15
        r = np.sqrt(w / a3[q]) / e
        if q.sum() > 1 and ras[i] > 0:
            mau.append(i)
        elif q.sum() > 2 and (min(w[a2[q] > 0].sum(), w[a2[q] < 0].sum()) / max(w.sum(), 1e-15) > .012 or a3[q][(r < .55) | (r > 1.7)].sum() / a3[q].sum() > (.20 if p.nome == "gibao" else .10) or w.sum() < 1e-14 or _tapada(p.U[q]) > .006):
            mau.append(i)
    return mau


def _solta_viradas(p):
    """Poucas faces viradas por cima das vizinhas (a dobra de uma beira) passam a ilha própria. Diz se mudou alguma."""
    a2, r, n = area2(p.U), p.ilha.copy(), p.ilha.max() + 1
    for i in range(n):
        q = p.ilha == i
        v = q & (a2 * np.sign(a2[q].sum()) < 0)
        if v.any() and np.abs(a2[v]).sum() < .15 * np.abs(a2[q]).sum():
            r[v] += n
    if r.max() < n:
        return False
    p.rot = _bocados(p.F, lambda e, f: (r[f[:, 0]] != r[f[:, 1]]) | np.array([tuple(x) in p.corte for x in e.tolist()], bool))
    return True


def _parte(p, i, *mais):
    r = p.rot.copy()
    for i in (i, *mais):
        _parte_uma(p, i, r)
    p.rot = _bocados(p.F, lambda e, f: r[f[:, 0]] != r[f[:, 1]])


def _parte_uma(p, i, r):
    q = np.flatnonzero(p.rot == i)
    F = p.F[q]
    n = np.cross(p.V[F[:, 1]] - p.V[F[:, 0]], p.V[F[:, 2]] - p.V[F[:, 0]])
    n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15)
    c = p.V[F].mean(1)
    X = np.c_[n, (c - c.mean(0)) / (np.ptp(c, axis=0).max() + 1e-9) * 1.6]
    d = np.linalg.eigh(np.cov(X.T))[1][:, -1]
    r[q[(X - X.mean(0)) @ d > 0]] = r.max() + 1


def abre(partes):
    """`p.U` (canto, m) e `p.ilha` por face."""
    falta = []
    for p in partes:
        p.corte = set()
        if p.T is not None:
            p.U = p.T.copy()
            c = _bocados(p.F)
            p.ilha = c
            continue
        if p.nome == "gibao" or p.nome.startswith("luva"):
            p.rot, p.corte = _alfaiate(p)
            p.repartida = True
            falta.append(p)
            continue
        p.rot = _bocados(p.F)
        n = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]])
        if np.linalg.norm(n.sum(0)) < .30 * np.linalg.norm(n, axis=1).sum():
            p.corte = _corte_de_tubo(p)                               # tubo: abre-se logo por trás
        falta.append(p)
    for volta in range(12):
        if not falta:
            break
        _desdobra(falta)
        maus = []
        for p in falta:
            if getattr(p, "solta", 0) < 3 and _solta_viradas(p):
                p.solta = getattr(p, "solta", 0) + 1
                maus.append(p)
                continue
            m = _maus(p)
            if not m or volta == (11 if p.nome[:3] in ("luv", "car", "gol", "gib") else 8):
                continue
            maus.append(p)
            if volta == 0 and not p.corte and not p.nome.startswith(("luva", "gibao")):
                p.corte = _corte_de_tubo(p)
                if p.corte:
                    continue
            if volta < 2 and not getattr(p, "repartida", False):
                p.corte, p.repartida = set(), True
                D, lim = _direcoes(p)
                p.rot = _rotulos(p, D, lim)
            else:
                p.corte = p.corte if p.nome == "gibao" else set()     # as mangas precisam da sua costura
                p.rot = p.ilha.copy()
                _parte(p, *m)
        falta = maus
    for p in partes:                                                  # cada ilha à escala da peça, em metros
        a3 = area3(p.V, p.F)
        for i in range(p.ilha.max() + 1):
            q = p.ilha == i
            u = p.U[q]
            s = np.abs(area2(u)).sum()
            if s < 1e-14:
                g = p.F[q]
                nn = np.cross(p.V[g[:, 1]] - p.V[g[:, 0]], p.V[g[:, 2]] - p.V[g[:, 0]]).sum(0) + [1e-9, 0, 0]
                nn /= np.linalg.norm(nn)
                x = np.cross(nn, [.3, .9, .2])
                x /= np.linalg.norm(x)
                u = np.stack([p.V[g] @ x, p.V[g] @ np.cross(nn, x)], -1)
                s = max(np.abs(area2(u)).sum(), 1e-12)
            if area2(u).sum() < 0:
                u = u * [-1, 1]
            p.U[q] = (u - u.reshape(-1, 2).min(0)) * math.sqrt(a3[q].sum() / s)


def _deita(u):
    """Roda a ilha para a caixa mais pequena, comprida em x."""
    x = u.reshape(-1, 2)
    m = None
    for a in np.radians(np.arange(0, 90, 3)):
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        w, h = np.ptp(x @ R.T, axis=0)
        if m is None or w * h < m[0]:
            m = (w * h, R if w >= h else np.array([[0, -1], [1, 0]]) @ R)
    y = u @ m[1].T
    return y - y.reshape(-1, 2).min(0)


def arruma(partes, encaixe, versao, margem=3.0):
    """`p.UV` (canto, 0 a 1, v para cima) de todas as partes do encaixe. Devolve o que mediu."""
    par = {}
    if encaixe in ("bracos", "pernas", "pes"):
        par = {p.nome: p.nome[:-1] + "E" for p in partes if p.nome.endswith("_D")}
    unicas = [p for p in partes if p.nome not in par]
    abre(unicas)
    w, h = quadro(encaixe, versao)
    fat = FATIA.get(encaixe, {})
    A = {}
    for p in unicas:
        g = _de_grupo(p.nome, fat)
        A[g] = A.get(g, 0) + area3(p.V, p.F).sum()
    sobra = 1 - sum(v for k, v in fat.items() if k in A)
    U, F, V, dono, n = [], [], [], [], 0
    for p in unicas:
        g = _de_grupo(p.nome, fat)
        d = math.sqrt((fat[g] if g else max(sobra, .05)) / A[g]) * PESO.get(_de_grupo(p.nome, PESO), 1.0)
        for i in range(p.ilha.max() + 1):
            q = np.flatnonzero(p.ilha == i)
            u = _deita(p.U[q] * d)
            U.append(u + [0, len(U) * 50.0])
            F.append(np.arange(len(q) * 3).reshape(-1, 3) + n)
            V.append(np.c_[u.reshape(-1, 2), np.zeros(len(q) * 3)] + [0, len(U) * 5.0, 0])
            dono.append((p, q))
            n += len(q) * 3
    # soldar os cantos iguais de cada ilha, para o Blender ver uma ilha e não triângulos soltos
    VV, FF, k = [], [], 0
    for v, f in zip(V, F):
        x, inv = np.unique(np.round(v, 7), axis=0, return_inverse=True)
        VV.append(x)
        FF.append(inv.ravel().reshape(-1, 3) + k)
        k += len(x)
    me = bpy.data.meshes.new("_uv")
    me.from_pydata(np.vstack(VV).tolist(), [], np.vstack(FF).tolist())
    ob = bpy.data.objects.new("_uv", me)
    bpy.context.scene.collection.objects.link(ob)
    x = np.vstack(U) * [h / w, 1.0]                                   # quadro deitado: aperta em x e não roda
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", x.astype(np.float32).ravel())
    R = _edita(ob, lambda: bpy.ops.uv.pack_islands(rotate=w == h, rotate_method="ANY", scale=True, margin_method="FRACTION", margin=margem / w, shape_method="CONCAVE"))
    a = 0
    for p in unicas:
        p.UV = np.zeros((len(p.F), 3, 2))
    ppm = {}
    for p, q in dono:
        p.UV[q] = R[a:a + len(q)]
        a += len(q)
        ppm.setdefault(_de_grupo(p.nome, fat) or p.nome, []).append((np.abs(area2(p.UV[q])).sum() * w * h, area3(p.V, p.F[q]).sum()))
    da = {p.nome: p for p in unicas}
    for p in partes:
        p.par = par.get(p.nome)
        if p.par:
            p.UV = da[p.par].UV[:, ::-1]
    cheio = sum(np.abs(area2(p.UV)).sum() for p in unicas)
    return dict(cheio=round(float(cheio), 3), ilhas=len(dono), px_por_metro={k: round(math.sqrt(sum(x for x, _ in v) / sum(y for _, y in v))) for k, v in ppm.items()})
