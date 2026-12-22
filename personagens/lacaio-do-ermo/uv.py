"""UV0 do Lacaio: um atlas de 1024 (a leve usa o mesmo desenho a 512). Medidas em px de 1024."""
import math

import numpy as np

# regiões: (x, y, largura, altura), origem embaixo à esquerda
ROCADOURA = (768, 0, 256, 492)
TIRA_X, TIRA_L = (4, 158, 312), 148
TIRAS = {**{f"tira_cima_{k}": (TIRA_X[k], 4, TIRA_L, 344) for k in range(3)}, **{f"tira_baixo_{k}": (TIRA_X[k], 354, TIRA_L, 264) for k in range(3)}}
CORDA, PASSOS_CORDA = (4, 624, 456, 24), 14                # a corda repete a cada 7 feixes
AVESSO, CORTE = (4, 654, 200, 134), (210, 654, 60, 134)
GRUPOS = {
    "gola": [(276, 654, 184, 134)],
    "cranio": [(468, 4, 296, 490)],
    "linho": [(468, 500, 250, 288)],
    "ossos": [(724, 500, 296, 288), (4, 796, 1016, 224)],
}
MARGEM = 4


def px(zona, u, v):
    if zona == "corda":
        x, y, w, h = CORDA
        return (x + w * u, y + h * v)
    x, y, w, h = {"avesso": AVESSO, "corte": CORTE}.get(zona) or TIRAS[zona]
    return (x + 1 + (w - 2) * u, y + 1 + (h - 2) * v)


def uv_capa(m):
    out = []
    for z, t in zip(m.zona, m.uv):
        if z == "corda":
            b = 14 * math.floor(min(a for a, _ in t) / 14 + 1e-6)
            t = [((a - b) / 14, v) for a, v in t]
        out.append([px(z, a, v) for a, v in t])
    return np.array(out, np.float32) / 1024


def cartas(V, F, angulo):
    """Funde faces vizinhas em regiões: disco (uma borda só), normais a menos de `angulo` da média,
    preferindo fundir onde a divisa é longa e a dobra é suave. Devolve o rótulo por face."""
    import heapq
    n = len(F)
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).astype(float)
    ar = np.linalg.norm(c, axis=1) / 2 + 1e-6
    nf = c / (2 * ar[:, None])
    ar_v = {i: ar[i] for i in range(n)}
    membros = {i: [i] for i in range(n)}
    soma = {i: nf[i] * ar[i] for i in range(n)}
    arestas = {}
    for i, f in enumerate(F):
        for q in range(3):
            arestas.setdefault(tuple(sorted((int(f[q]), int(f[(q + 1) % 3])))), []).append(i)
    viz = {i: {} for i in range(n)}                          # carta -> {vizinha: [arestas da divisa]}
    per = {i: 0.0 for i in range(n)}
    for e, fs in arestas.items():
        L = float(np.linalg.norm(V[e[0]] - V[e[1]]))
        for f in fs:
            per[f] += L
        if len(fs) == 2:
            viz[fs[0]].setdefault(fs[1], []).append(e)
            viz[fs[1]].setdefault(fs[0], []).append(e)
    comp = lambda es: sum(float(np.linalg.norm(V[a] - V[b])) for a, b in es)  # noqa: E731
    lim = math.cos(math.radians(angulo))

    def custo(a, b):
        m = soma[a] + soma[b]
        m = m / (np.linalg.norm(m) + 1e-9)
        d = (nf[membros[a] + membros[b]] @ m).min()
        if d < lim:
            return None
        es = viz[a][b]
        # a divisa tem de ser um caminho só, senão a fusão vira anel
        g = {}
        for x, y in es:
            g.setdefault(x, []).append(y)
            g.setdefault(y, []).append(x)
        pontas = sum(1 for v in g.values() if len(v) == 1)
        if pontas != 2 or any(len(v) > 2 for v in g.values()):
            return None
        L = comp(es)
        p = per[a] + per[b] - 2 * L
        return (1 - d) * .8 + p * p / (ar_v[a] + ar_v[b]) / 60 - L / min(per[a], per[b]) * .8
    ver = {i: 0 for i in range(n)}
    h = []
    for a in viz:
        for b in viz[a]:
            if a < b:
                k = custo(a, b)
                if k is not None:
                    heapq.heappush(h, (k, a, b, 0, 0))
    while h:
        k, a, b, va, vb = heapq.heappop(h)
        if a not in membros or b not in membros or ver[a] != va or ver[b] != vb:
            continue
        # vértices em comum fora da divisa também fechariam um anel
        va_, vb_ = set(F[membros[a]].ravel().tolist()), set(F[membros[b]].ravel().tolist())
        if len(va_ & vb_) != len({x for e in viz[a][b] for x in e}):
            continue
        L = comp(viz[a][b])
        per[a] += per[b] - 2 * L
        membros[a] += membros.pop(b)
        soma[a] = soma[a] + soma.pop(b)
        ar_v[a] += ar_v.pop(b)
        for c_, es in viz.pop(b).items():
            viz[c_].pop(b)
            if c_ != a:
                viz[a].setdefault(c_, []).extend(es)
                viz[c_].setdefault(a, []).extend(es)
        ver[a] += 1
        for c_ in viz[a]:
            k = custo(a, c_)
            if k is not None:
                x, y = min(a, c_), max(a, c_)
                heapq.heappush(h, (k, x, y, ver[x], ver[y]))
    rot = np.zeros(n, int)
    for i, m in enumerate(membros.values()):
        rot[m] = i
    return rot


def ilhas_uv(V, F, angulo=78):
    """Recorta em cartas, abre cada uma (Unwrap do Blender; projeção plana se dobrar) e devolve
    [(faces, uv em mm (n, 3, 2))]."""
    import bpy
    V = np.asarray(V, float)
    rot = cartas(V, F, angulo)
    me = bpy.data.meshes.new("tmp_uv")
    me.from_pydata([tuple(x / 1000) for x in V], [], [tuple(int(i) for i in f) for f in F])
    dono = {}
    for f, r in zip(F, rot):
        for q in range(3):
            dono.setdefault(tuple(sorted((int(f[q]), int(f[(q + 1) % 3])))), set()).add(int(r))
    for e in me.edges:
        e.use_seam = len(dono[tuple(sorted(e.vertices))]) > 1
    ob = bpy.data.objects.new("tmp_uv", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=False, margin=.001)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(F) * 6, np.float32)
    ob.data.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2).astype(float)
    bpy.data.objects.remove(ob, do_unlink=True)
    nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    a3 = np.linalg.norm(nf, axis=1) / 2
    area = lambda t: ((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2  # noqa: E731
    out = []
    for r in range(rot.max() + 1):
        fs = np.nonzero(rot == r)[0]
        t = uv[fs]
        a2 = area(t)
        t = t * math.sqrt(a3[fs].sum() / max(np.abs(a2).sum(), 1e-12))
        k = area(t) / np.maximum(a3[fs], 1e-3)
        ruim = (k < .2).any() or (k[a3[fs] > 2] > 3.5).any() or not np.isfinite(t).all()
        if ruim or _cruza(t):                                 # projeção no plano da normal média
            m = nf[fs].sum(0)
            m /= np.linalg.norm(m)
            e = np.cross(m, [0, 0, 1.0] if abs(m[2]) < .9 else [1.0, 0, 0])
            e /= np.linalg.norm(e)
            t = V[F[fs]] @ np.stack([e, np.cross(m, e)], 1)
        p = t.reshape(-1, 2)
        melhor = min(range(0, 90, 3), key=lambda a: np.prod(np.ptp(p @ _rot(a), axis=0) + 1e-3))
        t = t @ _rot(melhor)
        if np.ptp(t[..., 0]) < np.ptp(t[..., 1]):
            t = t @ _rot(90)
        t = t - t.reshape(-1, 2).min(0)
        out.append((fs, t.astype(np.float32)))
    return out


def _cruza(t, n=96):
    """A carta aberta passa por cima dela mesma? (desenho grosso)"""
    if len(t) < 3:
        return False
    p = t.reshape(-1, 2)
    e = n / max(np.ptp(p, axis=0).max(), 1e-6)
    c, d = cobertura([(i, (x[None] - p.min(0)) * e / n) for i, x in enumerate(t)], n)
    return d > max(3, .01 * n * n * c)


def _rot(a):
    a = math.radians(a)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def _mascara(t, cel, borda):
    """Células de `cel` px tocadas pela ilha (uv em px, encostada na origem), engordadas pela margem."""
    from skimage.draw import polygon
    from scipy.ndimage import binary_dilation
    k = 4                                                     # superamostra
    w, h = (np.ceil((np.ptp(t.reshape(-1, 2), axis=0) + 2 * borda) / cel) + 1).astype(int)
    g = np.zeros((h * k, w * k), bool)
    q = (t + borda) / cel * k
    for tri in q:
        y, x = polygon(np.r_[tri[:, 1]], np.r_[tri[:, 0]], g.shape)
        g[y, x] = True
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            m = int(np.abs(b - a).max()) + 2
            l = (a + (b - a) * np.linspace(0, 1, m)[:, None]).astype(int)
            g[np.clip(l[:, 1], 0, g.shape[0] - 1), np.clip(l[:, 0], 0, g.shape[1] - 1)] = True
    r = max(1, int(round(borda / cel * k)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    g = binary_dilation(g, yy ** 2 + xx ** 2 <= r * r)
    return g.reshape(h, k, w, k).any((1, 3))


def empacotar(ilhas, regioes, margem=MARGEM, cel=2, presas=(), teto=None):
    """Encaixa as ilhas pela forma real (não pela caixa), nas 4 posições, na maior escala que cabe.
    ilhas: [(chave, uv em mm, peso)]; regioes: retângulos em px; presas: ilhas (uv px) que já têm lugar;
    teto: escala máxima. Devolve {chave: uv px} e px/mm."""
    from scipy.signal import fftconvolve
    x0, y0 = min(r[0] for r in regioes), min(r[1] for r in regioes)
    x1, y1 = max(r[0] + r[2] for r in regioes), max(r[1] + r[3] for r in regioes)
    W, H_ = (x1 - x0) // cel, (y1 - y0) // cel
    livre0 = np.zeros((H_, W), bool)
    for x, y, w, h in regioes:
        livre0[(y - y0) // cel:(y - y0 + h) // cel, (x - x0) // cel:(x - x0 + w) // cel] = True
    for t in presas:
        o = np.floor((t.reshape(-1, 2).min(0) - margem / 2 - np.array([x0, y0])) / cel) * cel + np.array([x0, y0])
        m = _mascara(t - o - margem / 2, cel, margem / 2)
        ix, iy = ((o - np.array([x0, y0])) / cel).astype(int)
        yy, xx = np.nonzero(m)
        ok = (yy + iy >= 0) & (yy + iy < H_) & (xx + ix >= 0) & (xx + ix < W)
        livre0[yy[ok] + iy, xx[ok] + ix] = False
    areas = [np.abs(np.cross(np.c_[t[:, 1] - t[:, 0], np.zeros(len(t))], np.c_[t[:, 2] - t[:, 0], np.zeros(len(t))])[:, 2]).sum() / 2 * p * p for _, t, p in ilhas]
    ordem = sorted(range(len(ilhas)), key=lambda i: -areas[i])

    def tenta(e):
        ocup, pos = ~livre0, {}
        for i in ordem:
            melhor = None
            for g in (0, 90, 180, 270):
                t = ilhas[i][1] * ilhas[i][2] * e @ _rot(g)
                t = t - t.reshape(-1, 2).min(0)
                m = _mascara(t, cel, margem / 2)
                h, w = m.shape
                if h > H_ or w > W:
                    continue
                c = fftconvolve(ocup.astype(np.float32), m[::-1, ::-1].astype(np.float32), mode="valid") < .5
                ys, xs = np.nonzero(c)
                if not len(ys):
                    continue
                nota = (ys + h) * 1.0 + (xs + w) * .35
                k = int(np.argmin(nota))
                if melhor is None or nota[k] < melhor[0]:
                    melhor = (nota[k], ys[k], xs[k], t, m)
            if melhor is None:
                return None
            _, y, x, t, m = melhor
            ocup[y:y + m.shape[0], x:x + m.shape[1]] |= m
            pos[ilhas[i][0]] = (t + np.array([x0 + x * cel, y0 + y * cel]) + margem / 2).astype(np.float32)
        return pos
    cheio = math.sqrt(livre0.sum() * cel * cel / sum(areas))
    if teto:
        bom = tenta(teto)
        if bom is not None:
            return bom, teto
        cheio = min(cheio, teto)
    lo, hi, bom = 0.0, cheio, None
    f = .97 if teto else .80
    while bom is None:
        bom = tenta(cheio * f)
        if bom is None:
            hi = cheio * f
            f *= .92
        else:
            lo = cheio * f
    for _ in range(4):
        m = (lo + hi) / 2
        r = tenta(m)
        if r is None:
            hi = m
        else:
            lo, bom = m, r
    return bom, lo


def cobertura(uvs, n=1024):
    """Desenha os triângulos num quadro n x n: (fração coberta, px cobertos por 2 ou mais ilhas distintas)."""
    dono = np.full((n, n), -1, np.int32)
    dup = 0
    for k, t in uvs:                                       # k = id da ilha; t (m, 3, 2) em 0..1
        for a, b, c in np.asarray(t, float) * n:
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, n)) + .5, np.arange(max(y0, 0), min(y1, n)) + .5)
            if not X.size:
                continue
            e = lambda p, q: (q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0])  # noqa: E731
            w = np.stack([e(a, b), e(b, c), e(c, a)])
            m = (w > 1e-6).all(0) | (w < -1e-6).all(0)
            iy, ix = Y[m].astype(int), X[m].astype(int)
            o = dono[iy, ix]
            dup += int(((o >= 0) & (o != k)).sum())
            dono[iy, ix] = k
    return float((dono >= 0).mean()), dup
