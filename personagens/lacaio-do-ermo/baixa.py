"""Malhas baixas do Lacaio: ossos e linho reduzidos com cuidado do campo liso; capa montada à mão."""
import math

import numpy as np

import capa as K
import linho as LN
import ossos as O
from campo import espelhar, gradiente, guardar, liso, maiores, malhar

# triângulos por ilha (uma ilha; as espelhadas contam duas vezes). Soma = orçamento do design
ALVO = {
    "cheia": dict(cranio=1360, pescoco=100, bacia=760, coluna_Spine=116, coluna_Spine1=108, coluna_Spine2=136, costelas=720,
                  femur=236, patela=44, canela=230, pe=290, dedos_pe=110, umero=108, antebraco=214, mao=244, linha=80, dedo=20,
                  volta=240, ponta=90, gola=96),
    "leve": dict(cranio=480, pescoco=24, bacia=268, coluna_Spine=28, coluna_Spine1=26, coluna_Spine2=30, costelas=240,
                 femur=90, patela=10, canela=80, pe=84, dedos_pe=40, umero=32, antebraco=70, mao=64, dedo=9, volta=76, ponta=32, gola=60),
}


# onde a redução deve gastar triângulos: 1 = normal, menor = preserva
PESOS = {
    "femur": lambda P: 1 - .90 * liso(775, 815, P[:, 2]),
    "umero": lambda P: 1 - .95 * liso(-60, -34, P[:, 0] - O.J["cotovelo"][0]),
    "antebraco": lambda P: 1 - .88 * liso(52, 34, P[:, 0] - O.J["cotovelo"][0]),
}
# na leve, só o trocanter (a cabeça do fêmur some dentro do encaixe) e as pontas do cotovelo
PESOS_LEVE = {**PESOS,
    "femur": lambda P: 1 - .975 * liso(780, 815, P[:, 2]) * liso(130, 146, P[:, 0]),
    "antebraco": lambda P: 1 - .96 * liso(46, 30, P[:, 0] - O.J["cotovelo"][0]),
}


def _bpy_dec(V, F, alvo, simetria, peso=None):
    """Decimate; ilha solta (dedo, costela flutuante) é reduzida à parte, com 8 faces no mínimo."""
    cs = _componentes(V, F)
    if len(cs) == 1:
        return _dec1(V, F, alvo, simetria, peso)
    area = [np.linalg.norm(np.cross(V[c[:, 1]] - V[c[:, 0]], V[c[:, 2]] - V[c[:, 0]]), axis=1).sum() for c in cs]
    vs, fs, n = [], [], 0
    livre = max(alvo - 8 * len(cs), 0)
    for c, a in zip(cs, area):
        ids, inv = np.unique(c, return_inverse=True)
        v, f = _dec1(V[ids], inv.reshape(-1, 3).astype(F.dtype), 8 + 2 * int(round(livre * a / sum(area) / 2)), simetria)
        vs.append(v)
        fs.append(f + n)
        n += len(v)
    return np.vstack(vs), np.vstack(fs)


def _dec1(V, F, alvo, simetria, peso=None):
    v, f = _dec(V, F, alvo, simetria, peso)
    if len(f) > alvo * 1.15:                              # face plana demais trava o Decimate: treme 0,02 mm
        v, f = _dec(V + np.random.default_rng(0).normal(0, .02, V.shape).astype(np.float32), F, alvo, simetria, peso)
    return v, f


def _dec(V, F, alvo, simetria, peso=None):
    import bpy
    from volume import _mesh
    me = _mesh("tmp_dec", V, F)
    ob = bpy.data.objects.new("tmp_dec", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = alvo / len(F)
    m.use_collapse_triangulate = True
    if peso is not None:
        g = ob.vertex_groups.new(name="p")
        w = np.clip(peso(V), .02, 1)
        for q in np.unique(np.round(w, 2)):
            g.add([int(i) for i in np.nonzero(np.round(w, 2) == q)[0]], float(q), "REPLACE")
        m.vertex_group, m.vertex_group_factor = "p", 1.0
    if simetria:
        m.use_symmetry = True
        m.symmetry_axis = "X"
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg).to_mesh()
    ev.calc_loop_triangles()
    v = np.array([x.co for x in ev.vertices], np.float32)
    f = np.array([t.vertices for t in ev.loop_triangles], np.int32)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(me)
    return v, f


def fechar(V, F):
    """Solda duplicados, tira triângulos sem área e repetidos."""
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    us, inv = np.unique(F, return_inverse=True)
    return V[us], inv.reshape(-1, 3).astype(np.int32)


def reduzir(f, cx, vox, alvo, simetria=False, inchar=.55, voltas=3, peso=None):
    """Campo liso -> malha com ~alvo triângulos, vértices de volta à superfície e um pouco para
    fora, para o contorno não perder corpo com as cordas dos triângulos."""
    V, F = maiores(*malhar(f, *cx, vox))
    v, t = _bpy_dec(V, F, alvo, simetria, peso)
    v, t = fechar(v, t)
    for k in range(voltas):                               # Newton no campo
        n = gradiente(f, v)
        d = f(v.astype(np.float32))
        v = v - n * np.clip(d, -2.5, 2.5)[:, None] * .8
    if inchar:
        c = v[t].mean(1).astype(np.float32)
        a = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1)
        fundo = np.clip(-f(c), -1.0, 3.0)                 # quanto o meio da face afundou
        s, w = np.zeros(len(v)), np.zeros(len(v)) + 1e-9
        for q in range(3):
            np.add.at(s, t[:, q], fundo * a)
            np.add.at(w, t[:, q], a)
        v = v + gradiente(f, v) * (inchar * s / w)[:, None]
    if simetria:
        v = _simetrico(v)
    return v.astype(np.float32), t


def _simetrico(v):
    from scipy.spatial import cKDTree
    m = v * [-1, 1, 1]
    d, i = cKDTree(m).query(v)
    ok = d < 1.2
    r = v.copy()
    r[ok] = (v[ok] + m[i[ok]]) / 2
    r[np.abs(r[:, 0]) < .5, 0] = 0
    return r


def normais_campo(f, v, t, limite=62):
    """Normal por canto: a do campo; onde ela briga com a face (aresta viva), a da face."""
    n = gradiente(f, v, .9)
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    c = n[t]
    briga = (c * fn[:, None]).sum(2) < math.cos(math.radians(limite))
    return np.where(briga[..., None], fn[:, None], c).astype(np.float32)


VOX = dict(cranio=1.7, bacia=1.7, costelas=1.5, femur=1.8, canela=1.5, pe=1.2, dedos_pe=.7, mao=.9, linha=.8, volta=1.6, ponta=1.4, gola=1.6)


def _blocos(versao):
    """Na leve: dedos em dois blocos (indicador+médio, anelar+mínimo), presos no médio e no anelar."""
    out = {}
    for a, b, alvo in (("Index", "Middle", "Middle"), ("Ring", "Pinky", "Ring")):
        for i in range(3):
            fa, fb = O.dedo(a, i), O.dedo(b, i)
            pts = [O.J[a][i], O.J[a][i + 1], O.J[b][i], O.J[b][i + 1]]

            def f(P, fa=fa, fb=fb, a=a, b=b, i=i):
                from campo import smin
                return smin(fa(P), fb(P), 14) - .4
            out[f"dedo_{alvo}{i + 1}"] = (f, O._cx(*pts, m=16), f"mixamorig:LeftHand{alvo}{i + 1}")
    return out


def pecas_ossos(versao):
    """nome -> dict(V, F, N (por canto), osso, peca, campo da alta)."""
    I = O.ilhas()
    A = ALVO[versao]
    bl = _blocos(versao) if versao == "leve" else {}
    out = {}
    for n, (f, fa, cx, osso, peca, esp) in I.items():
        if versao == "leve":
            if n.startswith(("dedo_Index", "dedo_Pinky")):
                continue
            if n in bl:
                f, cx, osso = bl[n]
        if n == "linha":
            if versao == "cheia":
                a = manga_de_linha()
                out[n] = dict(V=a[0], F=a[1], N=normais_campo(_oval_linha, *a), osso=osso, peca=peca, cor="tinta_preta")
            continue
        chave = "dedo" if n.startswith("dedo_") else n
        alvo = A[chave]
        if versao == "leve" and n in bl:
            alvo = 14
        if versao == "leve" and n == "umero":            # começa no meio da haste
            from campo import smax
            f0 = f
            f = lambda P, f0=f0: smax(f0(P), O.J["ombro"][0] + 105 - P[:, 0], 1)  # noqa: E731
        if versao == "leve" and n == "canela":          # patela junto da tíbia
            f1 = f
            f = lambda P, f1=f1: np.minimum(f1(P), O.patela(P))  # noqa: E731
            alvo += 12
        if versao == "leve" and n == "patela":
            continue
        if versao == "cheia" and n.startswith("coluna_"):
            f = _coluna_media(n[7:])
        if versao == "leve" and n in LEVES:
            f = LEVES[n]
        if versao == "leve" and n == "cranio":          # arco da bochecha fechado, órbita rasa
            f = cranio_leve
        vox = VOX.get(chave, .7 if chave == "dedo" else 1.6)
        sim = not esp and n in ("cranio", "bacia", "costelas", "pescoco")
        arr = guardar(f"baixa_{versao}_{n}", lambda f=f, cx=cx, vox=vox, alvo=alvo, sim=sim, n=n: _faz(f, cx, vox, alvo, sim, versao == "leve" and n == "costelas", (PESOS_LEVE if versao == "leve" else PESOS).get(n)), alvo, vox, sim, _fonte(n), *([_texto(str(getattr(PESOS_LEVE[n], "__code__").co_consts))] if versao == "leve" and PESOS_LEVE.get(n) is not PESOS.get(n) else []))
        if versao == "leve" and n == "antebraco":        # olécrano de ponta chata: com poucos triângulos ele virava espinho
            arr[0][:, 0] = np.maximum(arr[0][:, 0], O.J["cotovelo"][0] - 12)
        out[n] = dict(V=arr[0], F=arr[1], N=arr[2], osso=osso, peca=peca, cor="osso")
        if esp:
            v, t = espelhar(arr[0], arr[1])
            nn = arr[2][:, ::-1] * [-1, 1, 1]
            out[n + "_D"] = dict(V=v, F=t, N=nn.astype(np.float32), osso=osso.replace("Left", "Right"), peca=peca, cor="osso")
            out[n]["par"] = n + "_D"
    def ap():
        d = _apertar(out, versao)
        return [np.array(sorted(d)), *(d[n] for n in sorted(d))]
    k = guardar(f"aperto_{versao}", ap, _texto(_apertar, pares_de_juntas), *(float(np.abs(p["V"]).sum()) for p in out.values()))
    k = dict(zip([str(n) for n in k[0]], k[1:]))
    for n in list(out):                                    # aplica o aperto e refaz os espelhados
        if n in k:
            out[n]["V"] = k[n]
            if "par" in out[n]:
                out[out[n]["par"]]["V"] = k[n] * [-1, 1, 1]
    for n in ("Spine", "Spine1"):
        v, t, nn = processos_laterais(n, 4 if versao == "cheia" else 3)
        out["proc_" + n] = dict(V=v, F=t, N=nn, osso="mixamorig:" + n, peca="coluna", cor="osso")
    return out


def processos_laterais(nome, lados=4):
    """Os processos dos lados de cada vértebra, em blocos rombudos e fechados: caixa (12 faces) na cheia,
    prisma de três lados (8) na leve."""
    V, F = [], []
    for v in O.COL[nome]:
        c, _ = O._no_eixo((v[1] + v[2]) / 2)
        k = np.interp((v[1] + v[2]) / 2, [1010, 1090, 1150, 1220, 1275], [1.0, .96, .90, .80, .74])
        j = [.6, -1.0, .4, 1.1, -.7, .3, -.9, 1.0, -.4][O.VERT.index(v)]
        x1, y1 = (36.5, 29.5) if v[3] == "l" else (30.5, 34.5)
        a, b = np.array([10 * k, c[1] + 22 * k, c[2] + 2.5]), np.array([x1 * k, c[1] + y1 * k, c[2] + 4 + j * .6])
        u = (b - a) / np.linalg.norm(b - a)
        w = np.cross([0, 0, 1.0], u)
        for s in (1, -1):
            i0 = len(V)
            for p, h, e in ((a, 6.2, 4.6), (b, 6.8, 4.2)):
                for sz, sw in ((-1, -1), (-1, 1), (1, 1), (1, -1)) if lados == 4 else ((-1, -.2), (1, 1.2), (1, -1.2)):
                    q = p + np.array([0, 0, 1.0]) * h * sz + w * e * sw
                    V.append([q[0] * s, q[1], q[2]])
            fs = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)] if lados == 4 else [(0, 1, 2), (3, 5, 4)]
            for m in range(lados):
                n = (m + 1) % lados
                fs += [(m, m + lados, n + lados), (m, n + lados, n)]
            F += [tuple(i0 + t for t in (f if s < 0 else f[::-1])) for f in fs]
    V, F = np.array(V, np.float32), np.array(F, np.int32)
    if conferir(V, F)[2] < 0:
        F = F[:, ::-1]
    return V, F, _normais_face(V, F)


def _normais_face(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return np.repeat(n[:, None], 3, 1).astype(np.float32)


def pares_de_juntas(versao):
    J, X, Y = O.J, (1, 0, 0), (0, 1, 0)
    p = [("cranio", "pescoco", J["Head"], X, (0, -25, -15, 15, 25)), ("coluna_Spine2", "coluna_Spine1", J["Spine2"], X, (0, -6, 6, 12)),
         ("coluna_Spine1", "coluna_Spine", J["Spine1"], X, (0, -6, 6, 12)), ("coluna_Spine", "bacia", J["Spine"], X, (0, -6, 6, 12)),
         ("femur", "bacia", J["quadril"], X, (0, -60, -30, 25)), ("canela", "femur", J["joelho"], X, (0, 15, 30, 60, 90)),
         ("pe", "canela", J["tornozelo"], X, (0, -25, -12, 15, 30)), ("dedos_pe", "pe", J["dedos_pe"], X, (0, -30, -15, 10)),
         ("antebraco", "umero", J["cotovelo"], (0, 0, -1), (0, 30, 60, 90, 120)),
         ("mao", "antebraco", J["punho"], Y, (0, -45, -25, 25, 45)), ("mao", "antebraco", J["punho"], X, (-35, 35))]
    if versao == "leve":                                   # a coluna simplificada é mais fina: a caixa encosta nela
        p.insert(1, ("costelas", "coluna_Spine2", J["Spine2"], X, (0,)))
    for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") if versao == "cheia" else ("Thumb", "Middle", "Ring"):
        for i in (1, 2, 3):
            p.append((f"dedo_{d}{i}", "mao" if i == 1 else f"dedo_{d}{i - 1}", J[d][i - 1], Y, (0, 30, 60, 90) if versao == "cheia" or i < 3 else (0, 30, 60)))
    return p


def _componentes(V, F):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.vstack([F[:, :2], F[:, 1:]])
    k, r = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V),) * 2), directed=False)
    return [F[r[F[:, 0]] == i] for i in range(k)]


def _apertar(pecas, versao, meta=.9, teto=10.0):
    """A redução encolhe as pontas e abre vãos. Em cada junta, gira o osso de baixo pelos ângulos das
    animações e puxa a ponta (e a do vizinho, metade) até o vão ficar abaixo de `meta` mm."""
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    arv = lambda V, F: BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])  # noqa: E731
    novo = {}
    for a, b, j, eixo, angs in pares_de_juntas(versao):
        Va, Fa = novo.get(a, pecas[a]["V"]).astype(float), pecas[a]["F"]
        Vb, Fb = novo.get(b, pecas[b]["V"]).astype(float), pecas[b]["F"]
        Va0, Vb0 = Va.copy(), Vb.copy()
        rs = [np.array(Matrix.Rotation(math.radians(g), 3, Vector(eixo))) for g in angs]
        for c in _componentes(Va, Fa):
            ids = np.unique(c)
            for _ in range(40):
                pior = (0, None, None)
                for M in rs:
                    q = Vb @ M - j @ M + j                    # o vizinho visto do osso que gira
                    ta, tb = arv(Va, c), arv(q, Fb)
                    if ta.overlap(tb):
                        continue
                    x1 = min(((lambda h: (h[3], p, np.array(h[0])))(tb.find_nearest(Vector(p))) for p in Va[ids]), key=lambda t: t[0])
                    x2 = min(((lambda h: (h[3], np.array(h[0]), p))(ta.find_nearest(Vector(p))) for p in q[np.unique(Fb)]), key=lambda t: t[0])
                    x = min(x1, x2, key=lambda t: t[0])
                    if x[0] > pior[0]:
                        pior = (*x, M)
                if pior[0] <= meta:
                    break
                g, p, q_, M = pior
                R = max(9.0, g * 1.8)
                w = np.clip(1 - (np.linalg.norm(Va[ids] - p, axis=1) / R) ** 2, 0, 1)
                Va[ids] += (q_ - p) * .55 * w[:, None]
                qb = (q_ - j) @ M.T + j
                w = np.clip(1 - (np.linalg.norm(Vb - qb, axis=1) / R) ** 2, 0, 1)
                Vb += ((p - q_) @ M.T) * .30 * w[:, None]
                for V, V0 in ((Va, Va0), (Vb, Vb0)):
                    d = V - V0
                    n = np.linalg.norm(d, axis=1, keepdims=True)
                    V[:] = V0 + d * np.minimum(1, teto / np.maximum(n, 1e-9))
        for n, V, V0 in ((a, Va, Va0), (b, Vb, Vb0)):
            if np.abs(V - V0).max() > 1e-6:
                novo[n] = V.astype(np.float32)
    return novo


def _oval_linha(P):
    """Contorno liso das 14 voltas (as voltas vêm do bake)."""
    A, B = O.meio_antebraco(P[:, 0])
    d = P[:, 1:] - (A + B) / 2
    e = B - A
    L = np.linalg.norm(e, axis=1)
    e = e / L[:, None]
    u = (d * e).sum(1) / (L / 2 + 11.0)
    v = (d[:, 1] * e[:, 0] - d[:, 0] * e[:, 1]) / 11.8
    return ((np.abs(u) ** 2.6 + np.abs(v) ** 2.6 + 1e-9) ** (1 / 2.6) - 1) * 11.8


def manga_de_linha(lados=8, aneis=5):
    x0, x1 = O.J["cotovelo"][0] + 70, O.J["cotovelo"][0] + 164
    V, F = [], []
    for x in np.linspace(x0, x1, aneis):
        a, b = (q[0] for q in O.meio_antebraco(np.array([x])))
        c, e = (a + b) / 2, b - a
        L = np.linalg.norm(e)
        e /= L
        for k in range(lados):
            t = 2 * math.pi * (k + .5) / lados
            u, v = ((abs(f(t)) ** (2 / 2.6)) * np.sign(f(t)) for f in (math.cos, math.sin))
            V.append([x, *(c + e * u * (L / 2 + 11.4) + np.array([-e[1], e[0]]) * v * 12.2)])
    for i in range(aneis - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            F += [(a, b, b + lados), (a, b + lados, a + lados)]
    for i, s in ((0, 1), (aneis - 1, -1)):                 # bocas fechadas, afundadas até o osso
        V.append(np.mean(V[i * lados:(i + 1) * lados], axis=0) + [s * 6, 0, 0])
        for k in range(lados):
            t = (i * lados + k, len(V) - 1, i * lados + (k + 1) % lados)
            F.append(t if s > 0 else t[::-1])
    V, F = np.array(V, np.float32), np.array(F, np.int32)
    if conferir(V, F)[2] < 0:
        F = F[:, ::-1]
    return V, F


def _faz(f, cx, vox, alvo, sim, maior=False, peso=None):
    v, t = reduzir(f, cx, vox, alvo, sim, peso=peso)
    if maior:                                              # leve: sem as duas costelas flutuantes soltas
        ids, inv = np.unique(max(_componentes(v, t), key=len), return_inverse=True)
        v, t = v[ids], inv.reshape(-1, 3).astype(t.dtype)
    return v, t, normais_campo(f, v, t)


def cranio_leve(P):
    import cranio as C
    from campo import cap, el, smin
    q = O.esp(P - O.v3(C.CENTRO))
    d = C.base(P - O.v3(C.CENTRO), False)
    d = np.minimum(d, el(q, (52, -30, -44), (11, 36, 13)))                       # fecha atrás do arco
    return smin(d, el(q, (24, -46, -37), (20, 14, 17)), 1.5)                      # fundo mais raso


def _coluna_media(nome):
    """A coluna da cheia em blocos limpos (corpo com cintura, lâmina, processos rombudos): facetas e
    furos finos viravam espinhos na redução e vêm do bake."""
    from campo import haste, liso, nuvem, smin
    vs = O.COL[nome]
    topo = O.coluna(nome) if nome == "Spine2" else None

    def f(P):
        q = O.esp(P)
        d = np.full(len(P), 60.0, np.float32)
        for v in vs:
            c, t = O._no_eixo((v[1] + v[2]) / 2)
            k = np.interp((v[1] + v[2]) / 2, [1010, 1090, 1150, 1220, 1275], [1.0, .96, .90, .80, .74])
            H = (v[2] - v[1]) / 2
            e = [c + t * h for h in (-H - 1.5, -H * .55, 0, H * .55, H + 1.5)]
            r = [1.0, .95, .84, .95, 1.0]
            corpo = haste(P, [(*p, 17.5 * k * w, 25 * k * w) for p, w in zip(e, r)], ref=(0, 1, 0), quina=2.2)
            corpo = np.maximum(corpo, np.abs((P - O.v3(c)) @ O.v3(t)) - H - 1.6)
            j = [.6, -1.0, .4, 1.1, -.7, .3, -.9, 1.0, -.4][O.VERT.index(v)]
            a, b_, cz = c
            lam = haste(q, [(13 * k, b_ + 12 * k, cz + 3, 9 * k, 5), (11 * k, b_ + 27 * k, cz + 1, 10.5 * k, 5), (0, b_ + 37 * k, cz - 2, 11 * k, 5)], ref=(0, 0, 1), quina=2.6)
            if v[3] == "l":
                lat = [(14 * k, b_ + 23 * k, cz + 3, 6.5, 4.6), (34 * k, b_ + 28 * k, cz + 4 + j * .6, 7.4, 5.0)]
                esp_ = [(0, b_ + 34 * k, cz - 2, 10.5 * k, 4.2), (0, b_ + 60 * k, cz - 6, 11 * k, 4.4)]
            elif v[3] == "m":
                lat = [(12 * k, b_ + 23 * k, cz + 3, 6.5, 5.0), (26 * k, b_ + 31 * k, cz + 4, 6.6, 5.2)]
                esp_ = [(0, b_ + 34 * k, cz - 2, 9.5 * k, 4.2), (0, b_ + 59 * k, cz - 9, 9 * k, 4.2)]
            else:
                lat = [(12 * k, b_ + 24 * k, cz + 4, 6.0, 5.0), (31 * k, b_ + 39 * k, cz + 7.5 + j * .6, 6.8, 5.6)]
                esp_ = [(0, b_ + 34 * k, cz - 2, 8 * k, 4.2), (0, b_ + 59 * k, cz - 22, 6.5 * k, 4.2)]
            u = smin(corpo, lam, 4)
            if nome == "Spine2":                             # nas outras os processos são blocos à parte (processos_laterais)
                u = smin(u, haste(q, lat, ref=(0, 0, 1), quina=3), 3)
            u = smin(u, haste(P, esp_, ref=(0, 0, 1), quina=3), 3)
            d = np.minimum(d, u)
        if topo is not None:                               # o toco de T6 a T8, igual ao da alta
            m = P[:, 2] > 1284
            if m.any():
                w = liso(1284, 1292, P[m, 2])
                d[m] = smin(d[m], topo(P[m]) + 20 * (1 - w), 1.5)
        return d
    return f


def _coluna_leve(nome):
    """Peça contínua: prisma com cintura, espinhos e processos em aletas."""
    from campo import haste, liso, smin
    vs = O.COL[nome]
    ini, fim = vs[0][1], vs[-1][2] + (66 if nome == "Spine2" else 0)
    e = O._EIXO_COL[(O._EIXO_COL[:, 2] >= ini - 1) & (O._EIXO_COL[:, 2] <= fim + 1)]
    e = e[np.linspace(0, len(e) - 1, 9).astype(int)]
    k = np.interp(e[:, 2], [1010, 1090, 1150, 1220, 1275], [1.0, .96, .90, .80, .74])

    def f(P):
        d = haste(P, np.c_[e, 17 * k, 23.5 * k], ref=(0, 1, 0), quina=2.4)
        q = O.esp(P)
        for v in vs:
            c, _ = O._no_eixo((v[1] + v[2]) / 2)
            kk = np.interp(c[2], [1010, 1150, 1275], [1.0, .9, .74])
            d = smin(d, haste(P, [(0, c[1] + 12, c[2], 11 * kk, 5), (0, c[1] + 58 * kk, c[2] - 7, 9 * kk, 4)], ref=(0, 0, 1)), 3)
            if nome == "Spine2":
                d = smin(d, haste(q, [(10, c[1] + 18 * kk, c[2] + 3, 6, 5), (33 * kk, c[1] + 27 * kk, c[2] + 5, 7.5, 5.5)], ref=(0, 0, 1), quina=3), 3)
        return np.maximum(d, np.maximum(ini - 2.5 - P[:, 2], P[:, 2] - fim))
    return f


def _pescoco_leve(P):
    from campo import tubo
    return tubo(P, [(0, 4, 1370, 15), (0, -8, 1410, 14), (0, -22, 1450, 14), (0, -30, 1478, 15)])


LEVES = {"pescoco": _pescoco_leve, **{"coluna_" + n: _coluna_leve(n) for n in ("Spine", "Spine1", "Spine2")}}


def _texto(*fs):
    import inspect
    return "".join(f if isinstance(f, str) else inspect.getsource(f) for f in fs)


def _fonte(n):
    """Texto de que a peça depende: cada osso só olha o próprio bloco de ossos.py."""
    import hashlib
    import pathlib
    p = pathlib.Path(__file__).parent
    ler = lambda a: (p / a).read_text(encoding="utf-8")  # noqa: E731
    t = [ler("campo.py"), _texto(reduzir, _bpy_dec, _dec1, _dec, fechar, _simetrico, normais_campo, _faz)]
    if n.startswith(("linho", "capa")):
        t += [ler("linho.py").split("# --- assentar")[0] if n.startswith("linho") else _texto(K.gola_campo, K.gola_linha, K.gola_alta, K.ponto)]
    else:
        blocos = ler("ossos.py").split("\n# " + "=" * 74 + "\n")
        t.append(blocos[0])                                 # juntas e utilidades
        titulo = {"cranio": "-", "pescoco": "Pescoço", "bacia": "Bacia", "coluna": "Coluna", "costelas": "Costelas", "femur": "Perna", "patela": "Perna", "canela": "Perna",
                  "pe": "Perna", "dedos": "Perna"}.get(n.split("_")[0], "Braço")
        for tt, corpo in zip(blocos[1::2], blocos[2::2]):
            if titulo in tt:
                t.append(corpo)
        if n == "cranio":
            t += [ler("cranio.py"), _texto(cranio_leve)]
        if n.startswith("coluna"):
            t.append(_texto(_coluna_leve, _coluna_media))
    return hashlib.sha1("".join(t).encode()).hexdigest()


def pecas_linho(versao):
    A = ALVO[versao]
    out = {}
    for n, f, cx, alvo, vox in (("linho_volta", LN.volta, LN.CAIXA_VOLTA, A["volta"], 1.6),
                                ("linho_ponta_E", LN.ponta(0), LN.CAIXA_PONTA, A["ponta"], 1.4), ("linho_ponta_D", LN.ponta(1), LN.CAIXA_PONTA, A["ponta"], 1.4),
                                ("capa_gola", K.gola_campo, ((-95, -95, 1320), (95, 95, 1410)), A["gola"], 1.6)):
        a = guardar(f"baixa_{versao}_{n}", lambda f=f, cx=cx, alvo=alvo, vox=vox: _faz(f, cx, vox, alvo, False), alvo, vox, _fonte(n))
        if n.startswith("linho"):                          # assenta por deformação: a UV e os triângulos não mudam
            v = LN.assentar(n, a[0])
            a = (v, a[1], LN.normais_assentadas(n, a[0], a[2], a[1]))
        out[n] = dict(V=a[0], F=a[1], N=a[2], cor="junco" if n == "capa_gola" else "cinza_mortalha", peca="capa_junco" if n == "capa_gola" else "linho",
                      osso="sec_linho" if "ponta" in n else "sec_capa")
    v, t = LN.forro_baixo(8 if versao == "cheia" else 5, versao == "leve")
    out["linho_forro"] = dict(V=v, F=t, N=_normais_face(v, t), osso="sec_capa", peca="linho", cor="cinza_mortalha")
    return out


# ==========================================================================
# Capa: grade montada à mão a partir das mesmas funções da alta
# ==========================================================================
LINHAS = {"cheia": dict(cima=(9, 62, 110, 163, 215, 246), baixo=(207, 295, 354), dentro_cima=(9, 120, 215), dentro_baixo=(207, 354)),
          "leve": dict(cima=(9, 110, 163, 215), baixo=(207, 354), dentro_cima=(9, 140), dentro_baixo=(207,))}


class _Malha:
    def __init__(self):
        self.V, self.F, self.uv, self.zona, self.inf, self.cor, self.nv = [], [], [], [], [], [], {}
        self.feixe = []

    def v(self, p, cam, u, s, painel, cor):
        self.V.append(p)
        self.inf.append((cam, u, s, painel))
        self.cor.append(cor)
        return len(self.V) - 1

    def f(self, ids, uv, zona, feixe=None):
        self.F.append(tuple(ids))
        self.uv.append(uv)
        self.zona.append(zona)
        self.feixe.append(feixe)


def _zip(m, a, b, uva, uvb, zona, vira, feixe=None):
    """Costura duas fileiras (listas de índices) de comprimentos diferentes."""
    i = j = 0
    na, nb = len(a) - 1, len(b) - 1
    while i < na or j < nb:
        if j >= nb or (i < na and (i + 1) / na <= (j + 1) / nb):
            ids, uv = [a[i], a[i + 1], b[j]], [uva[i], uva[i + 1], uvb[j]]
            i += 1
        else:
            ids, uv = [a[i], b[j + 1], b[j]], [uva[i], uvb[j + 1], uvb[j]]
            j += 1
        if vira:
            ids, uv = ids[::-1], uv[::-1]
        m.f(ids, uv, zona, feixe)


def capa_baixa(versao):
    """Lista de peças da capa: folha de cima, três folhas de baixo, amarrações, talos. UV local em
    (zona, u, v): zona "tira_<camada>_<k>", "corte", "avesso", "corda"."""
    todos = K.feixes(versao)
    pecas = folhas(versao, todos)
    for i, faixa in enumerate(K.FAIXAS if versao == "cheia" else ()):    # na leve a corda é pintada
        pecas.append((f"capa_corda_{i + 1}", corda(todos, *faixa)))
    m = talos(versao, todos)
    if m.V:
        pecas.append(("capa_talos", m))
    return pecas


def folhas(versao, todos):
    cfg = LINHAS[versao]
    pecas = []
    for nome, cam, painel in (("capa_cima", "cima", "cima"), ("capa_baixo_E", "baixo", "E"), ("capa_baixo_T", "baixo", "T"), ("capa_baixo_D", "baixo", "D")):
        fs = [f for f in todos[cam] if f.painel == painel]
        pecas.append((nome, _folha(fs, cam, cfg[cam], cfg["dentro_" + cam], versao == "leve")))
    return pecas


def corda(todos, cam, painel, s):
    """A amarração em relevo, por cima das cristas; aberta por baixo, onde entra na folha."""
    m = _Malha()
    P, N = K.linha_amarra(cam, painel, s, todos, 1, 0)
    fs = [f for f in todos[cam] if painel in (None, f.painel)]
    us = [fs[0].a] + [(f.a + f.b) / 2 for f in fs] + [fs[-1].b]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    B = np.cross(N, T)
    ida = []
    a = K.fase_corda(len(P))                              # 2 passos de torção por feixe
    for p, n, b, u in zip(P, N, B, us):
        k0 = len(m.V)
        ida.append([m.v(p + b * w + n * h, cam, u, s, painel or "cima", c) for w, h, c in ((-7.0, -3.0, .35), (0, 4.4, 1.0), (7.0, -3.0, .35))])
        for q, w in enumerate((-.75, 0, .75)):
            m.nv[k0 + q] = (n + b * w) / math.hypot(1, w)
    for k in range(len(P) - 1):
        x, y = ida[k], ida[k + 1]
        u0, u1 = a[k], a[k + 1]
        for q, (v0, v1) in enumerate(((0, .5), (.5, 1), (1, 1.0))):
            w = (q + 1) % 3
            if q == 2:
                continue                               # a face de baixo fica dentro da folha
            m.f([x[q], y[q], y[w]], [(u0, v0), (u1, v0), (u1, v1)], "corda")
            m.f([x[q], y[w], x[w]], [(u0, v0), (u1, v1), (u0, v1)], "corda")
    m.f(ida[0], [(1.0, 0), (1.1, .5), (1.0, 1)], "corda")
    m.f(ida[-1][::-1], [(a[-1], 1), (a[-1] - .1, .5), (a[-1], 0)], "corda")
    # sentido
    V = np.array(m.V)
    F = np.array(m.F)
    nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (nf[:-2] * N[np.minimum(F[:-2, 0] // 3, len(N) - 1)]).sum() < 0:
        m.F = [t[::-1] for t in m.F]
        m.uv = [t[::-1] for t in m.uv]
    return m


def talos(versao, todos):
    m = _Malha()
    for V, F, _, (f, v, s0, s1) in K.talos(versao, todos):
        b = len(m.V)
        for i, p in enumerate(V):
            m.v(p, f.cam, f.a + (f.b - f.a) * v, [s0, (s0 + s1) / 2, s1][i // 3], f.painel, 1.15)
        for t in F:
            m.f([int(x) + b for x in t], [((int(x) % 3) / 2 * .16 + .42, (int(x) // 3) / 2) for x in t], "tira_cima_0")
    return m


def _folha(fs, cam, linhas, dentro, fina=False):
    m = _Malha()
    s0t, s1t = (0, 345) if cam == "cima" else (200, 465)
    esc = lambda s: (s - s0t) / (s1t - s0t)  # noqa: E731

    def tuv(f, v, s):
        return ((1 - v) if f.vira else v, float(esc(s)))
    nl = len(fs[0].linguas[1])
    cor_f = lambda v, s: .34 if v in (0, 1) else (1.0 if abs(v - .5) < .3 else .8)  # noqa: E731
    ant = None
    for i, f in enumerate(fs):
        z = f"tira_{cam}_{f.tira}"
        z_ = z
        vs, aps = K.bordas_feixe(f)
        ult = i == len(fs) - 1

        def front(v, s, aba=0.0, cor=None):
            i_ = m.v(K.pos(f, v, s, .3, aba), cam, f.a + (f.b - f.a) * v, s, f.painel, cor_f(v, s) if cor is None else cor)
            m.nv[i_] = K.normal_feixe(f, v, s)
            return i_

        def tras(v, s, aba=0.0):
            return m.v(K.pos(f, v, s, -float(K.espessura(s, cam)) - (relevo(s) * float(K.coroa(v)) * .35), aba), cam, f.a + (f.b - f.a) * v, s, f.painel, -1)
        relevo = lambda s: float(K.relevo_feixe(cam, s))  # noqa: E731
        if ant is None:
            c0 = [front(0, s) for s in linhas]
            a0 = front(0, aps[0])
            d0 = [tras(0, s) for s in dentro]
            b0 = tras(0, aps[0])
            ant = (c0, a0, d0, b0)
            _zip(m, c0 + [a0], d0 + [b0], [(0, esc(s)) for s in list(linhas) + [aps[0]]], [(.08, esc(s)) for s in list(dentro) + [aps[0]]], "corte", True)
        c0, a0, d0, b0 = ant
        c1 = [front(.5, s) for s in linhas]
        c2 = [front(1, s) for s in linhas]
        ap = [a0] + [front(v, s) for v, s in zip(vs[1:], aps[1:])]
        d2 = [tras(1, s) for s in dentro]
        bp = [b0] + [tras(v, s) for v, s in zip(vs[1:], aps[1:])]
        for r in range(len(linhas) - 1):
            for a, b, va, vb in ((c0, c1, 0, .5), (c1, c2, .5, 1)):
                q = [a[r], b[r], b[r + 1], a[r + 1]]
                t = [tuv(f, va, linhas[r]), tuv(f, vb, linhas[r]), tuv(f, vb, linhas[r + 1]), tuv(f, va, linhas[r + 1])]
                m.f([q[0], q[2], q[1]], [t[0], t[2], t[1]], z, f)
                m.f([q[0], q[3], q[2]], [t[0], t[3], t[2]], z, f)
        _zip(m, [c0[-1], c1[-1], c2[-1]], ap, [tuv(f, v, linhas[-1]) for v in (0, .5, 1)], [tuv(f, v, s) for v, s in zip(vs, aps)], z, True, f)
        # avesso
        W = lambda v, s: (float(v), float(esc(s)))  # noqa: E731
        for r in range(len(dentro) - 1):
            q = [d0[r], d2[r], d2[r + 1], d0[r + 1]]
            t = [W(0, dentro[r]), W(1, dentro[r]), W(1, dentro[r + 1]), W(0, dentro[r + 1])]
            m.f([q[0], q[1], q[2]], t[:3], "avesso")
            m.f([q[0], q[2], q[3]], [t[0], t[2], t[3]], "avesso")
        _zip(m, [d0[-1], d2[-1]], bp, [W(0, dentro[-1]), W(1, dentro[-1])], [W(v, s) for v, s in zip(vs, aps)], "avesso", False)
        # boca de cima
        _zip(m, [c0[0], c1[0], c2[0]], [d0[0], d2[0]], [(0, .1), (.5, .1), (1, .1)], [(0, .2), (1, .2)], "corte", False)
        # línguas
        for k, (sa, sb, ia, ib, aba) in enumerate(f.linguas[1]):
            va, vb = vs[k], vs[k + 1]
            la, lb = va + (vb - va) * ia, vb - (vb - va) * ib
            sA, sB = sa + (sb - sa) * ia, sb - (sb - sa) * ib
            fa, fb = front(la, sA, aba, .92), front(lb, sB, aba, .92)
            ta, tb = (fa, fb) if fina else (tras(la, sA, aba), tras(lb, sB, aba))      # na leve a ponta fecha em cunha
            A, B, bA, bB = ap[k], ap[k + 1], bp[k], bp[k + 1]
            uA, uB, uf, ug = tuv(f, va, aps[k]), tuv(f, vb, aps[k + 1]), tuv(f, la, sA), tuv(f, lb, sB)
            m.f([A, fb, B], [uA, ug, uB], z_, f)
            m.f([A, fa, fb], [uA, uf, ug], z_, f)
            wA, wB, wf, wg = W(va, aps[k]), W(vb, aps[k + 1]), W(la, sA), W(lb, sB)
            m.f([bA, bB, tb], [wA, wB, wg], "avesso")
            m.f([bA, tb, ta], [wA, wg, wf], "avesso")
            c = [(0, .3), (0, .9), (.12, .9), (.12, .3)]
            if fina:
                m.f([A, bA, fa], [c[0], c[3], c[2]], "corte")
                m.f([B, fb, bB], [c[0], c[1], c[3]], "corte")
                continue
            m.f([A, ta, fa], [c[0], c[2], c[1]], "corte")
            m.f([A, bA, ta], [c[0], c[3], c[2]], "corte")
            m.f([B, fb, tb], [c[0], c[1], c[2]], "corte")
            m.f([B, tb, bB], [c[0], c[2], c[3]], "corte")
            p = [(.2, .92), (.9, .92), (.9, 1.0), (.2, 1.0)]
            m.f([fa, ta, tb], [p[0], p[3], p[2]], "corte")
            m.f([fa, tb, fb], [p[0], p[2], p[1]], "corte")
        if ult:
            _zip(m, c2 + [ap[-1]], d2 + [bp[-1]], [(0, esc(s)) for s in list(linhas) + [aps[-1]]], [(.08, esc(s)) for s in list(dentro) + [aps[-1]]], "corte", False)
        ant = (c2, ap[-1], d2, bp[-1])
    return m


def normais_capa(m):
    """Normal por canto: frente = a do feixe estufado (vale com quina), avesso liso, paredes da face."""
    V, F = np.array(m.V, float), np.array(m.F)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    N = np.repeat(fn[:, None], 3, 1)
    liso_ = np.zeros_like(V)
    av = np.array([z == "avesso" for z in m.zona])
    for q in range(3):
        np.add.at(liso_, F[av, q], fn[av])
    liso_ /= np.linalg.norm(liso_, axis=1, keepdims=True) + 1e-12
    for i, (f, z, fx) in enumerate(zip(F, m.zona, m.feixe)):
        if z == "avesso":
            N[i] = liso_[f]
        elif z == "corda":
            N[i] = [m.nv.get(int(k), fn[i]) for k in f] if i < len(F) - 2 else fn[i]
        elif fx is not None:
            for q, k in enumerate(f):
                cam, u, s_, _ = m.inf[k]
                N[i, q] = K.normal_feixe(fx, (u - fx.a) / (fx.b - fx.a), s_)
    return N.astype(np.float32)


def conferir(V, F):
    """(arestas abertas, arestas com sentido trocado, volume com sinal em mm3)."""
    F = np.asarray(F)
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).astype(np.int64)
    n = int(e.max()) + 1
    k = e[:, 0] * n + e[:, 1]
    kr = e[:, 1] * n + e[:, 0]
    _, c = np.unique(k, return_counts=True)
    a, b, d = V[F[:, 0]].astype(float), V[F[:, 1]].astype(float), V[F[:, 2]].astype(float)
    return int((~np.isin(kr, k)).sum()), int((c > 1).sum()), float(np.einsum("ij,ij->i", a - V.mean(0), np.cross(b - V.mean(0), d - V.mean(0))).sum() / 6)
