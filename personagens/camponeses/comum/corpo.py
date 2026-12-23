"""Corpo dos camponeses: humano do MakeHuman em T-pose lido para numpy, medidas do corpo pronto, raios
para vestir por fora dele, e a pele que fica à vista (cabeça, antebraço, mão) reduzida."""
from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Vector

import humano as H
from .malha import Malha, desdobrar, juntar, lin, liso, maioria, mais_longe, reduzir, tampar, unit

P = "mixamorig:"
LADOS = {"Left": 1, "Right": -1}


class Corpo:
    """`alta`: malha inteira (com UV do MakeHuman), W por osso em `ossos` (52 + extras). Tudo em metros."""

    def __init__(self, design, mats, extras=()):
        h = design["humano"]
        self.ob, self.arm = H.criar_humano(h, mats["pele"], olhos=mats["olhos"], altura_m=design["altura_m"])
        H.tpose(self.arm)
        self.ossos52 = [b.name for b in self.arm.data.bones]
        self.paleta = design["cores_pintadas"]
        me = self.ob.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        F = np.array([list(p.vertices) + [-1] * (4 - len(p.vertices)) for p in me.polygons])
        uv = me.uv_layers[0].data
        UV = np.array([[uv[i].uv[:] for i in p.loop_indices] + [(0, 0)] * (4 - p.loop_total) for p in me.polygons])
        olho = np.array([p.material_index for p in me.polygons]) == 1
        W = np.zeros((len(me.vertices), len(self.ossos52) + len(extras)))
        col = {g.index: self.ossos52.index(g.name) for g in self.ob.vertex_groups if g.name in self.ossos52}
        for v in me.vertices:
            for g in v.groups:
                if g.group in col:
                    W[v.index, col[g.group]] = g.weight
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        self.ossos = self.ossos52 + list(extras)
        m = Malha(V.reshape(-1, 3), F, UV, "pele", lin(self.paleta["pele"]["base"]), W, nome="corpo")
        m.sup[olho] = _olhos()
        self.alta = m
        b = {x.name.replace(P, ""): (np.array(x.head_local), np.array(x.tail_local)) for x in self.arm.data.bones}
        self.junta = {n: x[0] for n, x in b.items()}
        self.ponta = {n: x[1] for n, x in b.items()}
        self._bvh = {}

    def i(self, osso):
        return self.ossos.index(osso if osso.startswith("sec_") else P + osso)

    def peso(self, *ossos):
        """Soma dos pesos da pele nos ossos."""
        return self.alta.W[:, [self.i(o) for o in ossos]].sum(1)

    def w(self, n, **ossos):
        """Matriz de pesos n x ossos a partir de {osso: número ou vetor}."""
        W = np.zeros((n, len(self.ossos)))
        for o, x in ossos.items():
            W[:, self.i(o)] += x
        return W

    # ---- partes para raio --------------------------------------------------
    def parte(self, nome):
        """BVH de: tronco (sem braço, sem cabeça), tronco_pernas, perna_E/_D, braco_E/_D, cabeca, tudo."""
        if nome in self._bvh:
            return self._bvh[nome]
        a = self.alta
        dom = np.array([o.replace(P, "") for o in self.ossos])[a.W.argmax(1)]
        fd = dom[a.F[:, 0]]
        braco = np.char.find(fd, "Arm") >= 0
        mao = np.char.find(fd, "Hand") >= 0
        perna = np.isin(fd, [s + x for s in LADOS for x in ("UpLeg", "Leg", "Foot", "ToeBase")])
        cab = np.isin(fd, ["Head", "Neck"])
        e = a.centros()[:, 0] > 0
        sel = {"tudo": np.ones(len(fd), bool), "tronco": ~braco & ~mao & ~perna & ~cab, "tronco_pernas": ~braco & ~mao & ~cab, "tronco_pescoco": ~braco & ~mao & ~perna & (fd != "Head"),
               "perna_E": (perna | (fd == "Hips")) & e, "perna_D": (perna | (fd == "Hips")) & ~e, "braco_E": (braco | mao) & e, "braco_D": (braco | mao) & ~e, "cabeca": cab}[nome]
        self._bvh[nome] = self.alta.filtra(sel).bvh()
        return self._bvh[nome]

    def raio_h(self, parte, z, theta, centro=(0, 0), alcance=.6):
        """Raio horizontal (mais de fora) da parte, no ângulo theta (0 = frente -Y, + = esquerda dele +X)."""
        b = self.parte(parte)
        z, theta = np.broadcast_arrays(z, theta)
        r = np.full(z.shape, np.nan)
        for k in np.ndindex(z.shape):
            r[k] = mais_longe(b, (centro[0], centro[1], z[k]), (math.sin(theta[k]), -math.cos(theta[k]), 0), alcance)
        return r


def _olhos():
    from .malha import sup_id
    return sup_id("olhos")


def raio_convexo(theta, r, centro=(0., 0.)):
    """Casco convexo de um anel polar: o pano faz ponte por cima dos vales. nan entra como buraco."""
    from scipy.spatial import ConvexHull
    ok = np.isfinite(r)
    X = np.c_[np.sin(theta[ok]) * r[ok], -np.cos(theta[ok]) * r[ok]]
    h = X[ConvexHull(X).vertices]
    a, b = h, np.roll(h, -1, 0)
    d = np.c_[np.sin(theta), -np.cos(theta)]
    out = np.full(len(theta), np.nan)
    e = b - a
    for i, u in enumerate(d):                               # raio x arestas do casco
        den = u[0] * e[:, 1] - u[1] * e[:, 0]
        t = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / np.where(abs(den) < 1e-12, np.nan, den)
        s = (a[:, 0] * u[1] - a[:, 1] * u[0]) / np.where(abs(den) < 1e-12, np.nan, den)
        v = t[(s >= -1e-6) & (s <= 1 + 1e-6) & (t > 0)]
        out[i] = v.max() if len(v) else np.nan
    return out


# ==========================================================================
# Ossos extras
# ==========================================================================
def ossos_extras(corpo, defs):
    """defs: [(nome, pai, cabeça, cauda, para onde olha o Z local ou None), ...] em metros."""
    arm = corpo.arm
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for nome, pai, a, b, z in defs:
        e = arm.data.edit_bones.new(nome)
        e.head, e.tail = Vector(a), Vector(b)
        e.align_roll(Vector(z) if z is not None else Vector((1, 0, 0)).cross(e.tail - e.head))
        e.parent = arm.data.edit_bones[pai if pai.startswith("sec_") else P + pai]
        e.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")


# ==========================================================================
# Pose em numpy
# ==========================================================================
def matrizes(corpo):
    """(ossos, 4, 4): descanso -> pose atual."""
    pb, db = corpo.arm.pose.bones, corpo.arm.data.bones
    I = np.eye(4)
    return np.array([np.array(pb[n].matrix @ db[n].matrix_local.inverted()) if n in pb else I for n in corpo.ossos])


def deformar(V, W, M):
    A = np.einsum("nb,bij->nij", W, M)
    return np.einsum("nij,nj->ni", A[:, :3, :3], V) + A[:, :3, 3]


def desfazer(V, W, M):
    """Inversa do skinning: leva um ponto desenhado NA POSE de volta à T-pose."""
    A = np.einsum("nb,bij->nij", W, M)
    return np.einsum("nij,nj->ni", np.linalg.inv(A[:, :3, :3]), V - A[:, :3, 3])


def pesos_da_pele(corpo, P_, k=8, so=None):
    """Pesos do ponto da pele mais perto, média dos k vértices por 1/d². `so`: filtro de vértices (bool)."""
    from scipy.spatial import cKDTree
    ids = np.arange(len(corpo.alta.V)) if so is None else np.where(so)[0]
    d, i = cKDTree(corpo.alta.V[ids]).query(P_, k)
    w = 1 / np.maximum(d, 1e-5) ** 2
    return np.einsum("nk,nkb->nb", w / w.sum(1, keepdims=True), corpo.alta.W[ids[i]])


# ==========================================================================
# Pele à vista
# ==========================================================================
def _uv_metros(m):
    """Escala a UV do MakeHuman para metros (área da malha / área da UV)."""
    T, f, c = m.tris()
    a3 = np.linalg.norm(np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]), axis=1).sum()
    u = m.UV[f[:, None], c]
    e, g = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
    a2 = abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]).sum()
    m.UV *= math.sqrt(a3 / a2)
    return m


def ilhas_uv(m):
    """Numera as ilhas de UV (faces ligadas por aresta com a mesma UV)."""
    pai = np.arange(len(m.F))

    def acha(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    vis = {}
    for f, (F, U) in enumerate(zip(m.F, m.UV)):
        k = 4 if F[3] >= 0 else 3
        for j in range(k):
            a, b = (F[j], *np.round(U[j], 5)), (F[(j + 1) % k], *np.round(U[(j + 1) % k], 5))
            e = (a, b) if a < b else (b, a)
            if e in vis:
                pai[acha(f)] = acha(vis[e])
            else:
                vis[e] = f
    _, m.ilha = np.unique([acha(i) for i in range(len(m.F))], return_inverse=True)
    return m


def cabeca(corpo, tris, z_corte, ajuste=None, esconder=None, orelha=0.):
    """Cabeça e pescoço até z_corte, com os olhos encaixados. `ajuste(V) -> V` mexe na forma antes de reduzir.
    `esconder(V) -> (n,) 0..1`: onde pode ficar rala (sob cabelo, lenço, barba). `orelha`: 0..1, malha
    a mais na orelha de quem a tem à mostra."""
    a = corpo.alta
    V = a.V.copy()
    if ajuste:
        V = ajuste(V)
    m = a.copia()
    m.V = V
    c = m.centros()
    pele = m.sup != _olhos()
    ok = pele & (c[:, 2] > z_corte) & (abs(c[:, 0]) < .13)
    m1 = _componente_maior(m.filtra(ok))
    # a boca e as narinas por dentro não aparecem
    m1 = _sem_dentro(m1)
    olho_z = c[m.sup == _olhos()][:, 2].mean()
    tampar(m1, .16, .008, lin("#5A3226"), lambda P: abs(P[:, 2].mean() - olho_z) < .012)      # narina e boca por dentro
    m1 = ilhas_uv(_uv_metros(m1))
    zc = V[:, 2].max()
    F = liso(-.02, -.09, m1.V[:, 1]) * liso(z_corte + .05, z_corte + .09, m1.V[:, 2]) * liso(zc - .03, zc - .07, m1.V[:, 2]) * liso(.085, .06, abs(m1.V[:, 0]))
    peso = .34 + .34 * F
    olho = corpo.alta.V[np.unique(corpo.alta.F[corpo.alta.sup == _olhos()][:, :3])]
    for s in (1, -1):
        o = olho[olho[:, 0] * s > 0].mean(0)
        peso += .06 * np.exp(-(np.linalg.norm((m1.V - o) * [1, .6, 1.3], axis=1) / .024) ** 2)
    nz = m1.V[m1.V[:, 1].argmin()]
    peso += .12 * np.exp(-(np.linalg.norm(m1.V - nz - [0, .01, .005], axis=1) / .022) ** 2)
    if orelha:                                               # a orelha é onde a cabeça passa da largura do crânio
        pe = np.percentile(abs(m1.V[(m1.V[:, 2] > olho_z - .055) & (m1.V[:, 2] < olho_z + .02), 0]), 90)
        peso += orelha * liso(pe - .008, pe + .002, abs(m1.V[:, 0])) * liso(olho_z - .09, olho_z - .075, m1.V[:, 2]) * liso(olho_z + .05, olho_z + .035, m1.V[:, 2])
    peso = np.clip(peso, 0, 1)
    if esconder is not None:
        peso *= 1 - .85 * esconder(m1.V)
    b = reduzir(m1, tris, peso)
    # orelhas em ilhas próprias (vêm do MakeHuman); o resto, frente e costas
    C = b.centros()
    or_ = np.array([(m1.V[np.unique(m1.F[m1.ilha == k][:, :3])][:, 0].min() > .055) or (m1.V[np.unique(m1.F[m1.ilha == k][:, :3])][:, 0].max() < -.055) for k in range(m1.ilha.max() + 1)])
    chave = np.where(or_[b.ilha], 2 + (C[:, 0] > 0), maioria(b, C[:, 1] > np.median(C[or_[b.ilha], 1]) if or_[b.ilha].any() else C[:, 1] > -.03, 2))
    return desdobrar(b, chave), m1


def _componente_maior(m):
    pai = np.arange(len(m.V))

    def acha(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    for a, b in m.arestas():
        pai[acha(a)] = acha(b)
    r = np.array([acha(i) for i in range(len(m.V))])
    r = r[m.F[:, 0]]
    k, c = np.unique(r, return_counts=True)
    return m.filtra(r == k[c.argmax()])


def _sem_dentro(m):
    """Tira faces que nenhum raio para fora alcança (boca, narina)."""
    b = m.bvh()
    C, N = m.centros(), None
    n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    N = unit(n)
    ok = np.ones(len(m.F), bool)
    r = np.random.default_rng(3)
    D = unit(r.normal(size=(24, 3)))
    for i, (c, k) in enumerate(zip(C, N)):
        ok[i] = any(b.ray_cast(Vector(c + k * 1e-4), Vector(d if d @ k > 0 else -d), .5)[0] is None for d in D)
    # uma volta de tolerância, para a borda do lábio e da pálpebra ficar
    v = np.zeros(len(m.V) + 1, bool)
    v[m.F[ok]] = True
    v[-1] = False
    viz = v[m.F].any(1)
    return m.filtra(ok | viz)


def olhos(corpo, tris_por_olho=36, ajuste=None, cores=None):
    """Calota do olho com íris e pupila na cor do vértice. 100% Head."""
    a = corpo.alta
    ids = np.unique(a.F[a.sup == _olhos()][:, :3])
    V = a.V[ids]
    out = []
    pal = cores or {"branco": "#B9AFA0", "iris": "#5A4632", "pupila": "#120D0A"}
    seg = {36: 9}.get(tris_por_olho, max(6, tris_por_olho // 4))
    for s in (1, -1):
        o = V[V[:, 0] * s > 0]
        mn, mx = o.min(0), o.max(0)
        c = (mn + mx) / 2
        R = (mx - mn)[0] / 2
        if ajuste:
            c = ajuste(c[None])[0]
        # mira: levemente para fora e para baixo, como o MakeHuman; 3 anéis: pupila, íris, branco
        an = np.radians([0, 25, 52, 84]) if tris_por_olho >= 36 else np.radians([0, 38, 82])
        def tinta(P, _c, c=c.copy(), R=R):                    # pupila, íris com aro escuro, branco com canto avermelhado
            q = P - c
            a = np.degrees(np.arctan2(np.hypot(q[:, 0], q[:, 2]), -q[:, 1]))
            k = np.tile(lin(pal["branco"]), (len(P), 1)) * (1 - .30 * liso(26, 58, a))[:, None]
            i = lin(pal["iris"]) * (1.35 - .75 * liso(14, 24, a))[:, None]
            k = np.where((a < 23)[:, None], i, k)
            return np.where((a < 9.5)[:, None], lin(pal["pupila"]), k)
        cor = [lin(pal["pupila"]), lin(pal["pupila"]), lin(pal["iris"]) * .8, lin(pal["branco"])] if len(an) == 4 else [lin(pal["pupila"]), lin(pal["iris"]) * .7, lin(pal["branco"])]
        P_, C_ = [], []
        for r, k in zip(an, cor):
            t = np.linspace(0, 2 * np.pi, seg, endpoint=False)
            P_.append(np.c_[c[0] + R * np.sin(r) * np.sin(t), np.full(seg, c[1]) - R * np.cos(r), c[2] + R * np.sin(r) * np.cos(t)])
            C_.append(np.tile(k, (seg, 1)))
        from .malha import grade, limpar
        g = limpar(grade(np.array(P_), "olhos", np.array(C_), fechada=True))
        n = g.normais()
        if (n[:, 1]).mean() > 0:
            g.inverter()
        g.UV[:, :, 0] = g.V[g.F][:, :, 0]
        g.UV[:, :, 1] = g.V[g.F][:, :, 2]
        g.W = corpo.w(len(g.V), Head=1)
        g.tinta = tinta
        out.append(g)
    return out


def mao_antebraco(corpo, lado, tris, x_corte, ajuste=None, denso=None):
    """Do corte no antebraço (|x| = x_corte, junto do cotovelo) até a ponta dos dedos. Braço nu: suba o corte até o ombro e
    peça malha no cotovelo com `denso(|x|)` -> 0..1, somado ao peso."""
    a = corpo.alta
    s = LADOS[lado]
    c = a.centros()
    nomes = [o for o in corpo.ossos if lado in o and any(k in o for k in ("Arm", "Hand"))]
    W = a.W[:, [corpo.ossos.index(n) for n in nomes]].sum(1)
    ok = (c[:, 0] * s > x_corte) & (W[a.F[:, 0]] > .5)
    m = _componente_maior(a.filtra(ok))
    m = ilhas_uv(_uv_metros(m))
    x = m.V[:, 0] * s
    xm = corpo.junta[lado + "Hand"][0] * s
    # mais densa nos dedos e nos nós; rala no antebraço
    peso = .25 + .5 * liso(xm - .01, xm + .06, x) + .15 * liso(xm + .09, xm + .11, x)
    if denso:
        peso = np.clip(peso + denso(x), 0, 1)
    if ajuste:
        m.V = ajuste(m.V)
    b = reduzir(m, tris, peso)
    n = b.normais(1)[np.maximum(b.F, 0)][:, :3].mean(1)
    return desdobrar(b, maioria(b, n[:, 2] > 0, 3)), m






# ==========================================================================
# Tabelas de raio para vestir por fora
# ==========================================================================
class Raios:
    """Raio horizontal da parte do corpo por (theta, z), com o casco convexo do anel (o pano faz ponte)."""

    def __init__(self, corpo, partes, z0, z1, centro=(0, 0), nz=24, nt=72, convexo=True):
        from scipy.interpolate import RegularGridInterpolator
        self.c = centro
        th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
        zs = np.linspace(min(z0, z1), max(z0, z1), nz)
        Z, T = np.meshgrid(zs, th, indexing="ij")
        R = np.fmax.reduce([corpo.raio_h(p, Z, T, centro) for p in partes])
        for i in range(nz):
            if np.isfinite(R[i]).sum() < 4:
                continue
            R[i] = raio_convexo(th, R[i]) if convexo else np.interp(th, th[np.isfinite(R[i])], R[i][np.isfinite(R[i])], period=2 * np.pi)
        ok = np.isfinite(R).all(1)
        zs, R = zs[ok], R[ok]
        self.zs = zs
        self.f = RegularGridInterpolator((zs, np.r_[th, 2 * np.pi]), np.c_[R, R[:, :1]], bounds_error=False, fill_value=None)

    def __call__(self, th, z):
        th, z = np.broadcast_arrays(np.asarray(th, float) % (2 * np.pi), np.clip(z, self.zs[0], self.zs[-1]))
        return self.f(np.stack([z, th], -1))


def so_tronco(corpo, W, ombro=.25, V=None, braco=0.):
    """Pesos para peça rígida do tronco: o braço devolve ao Spine2; do ombro fica no máximo `ombro`. `braco`:
    quanto a ponta do ombro (|x| além da junta) desce com o braço, para a cava não ficar aberta."""
    W = W.copy()
    j = corpo.i("Spine2")
    for s in LADOS:
        for n in ("Arm", "ForeArm", "Hand"):
            k = corpo.i(s + n)
            W[:, j] += W[:, k] * .5
            W[:, corpo.i(s + "Shoulder")] += W[:, k] * .5
            W[:, k] = 0
        k = corpo.i(s + "Shoulder")
        ex = np.maximum(W[:, k] - ombro, 0)
        W[:, k] -= ex
        W[:, j] += ex
    for n in ("Neck", "Head"):
        W[:, j] += W[:, corpo.i(n)]
        W[:, corpo.i(n)] = 0
    W /= W.sum(1, keepdims=True)
    if braco:
        jo = corpo.junta["LeftArm"]
        k = braco * liso(jo[0] - .09, jo[0] + .05, abs(V[:, 0])) * liso(jo[2] - .16, jo[2] - .01, V[:, 2])      # transição larga: a estreita dobrava a cava
        W *= (1 - k)[:, None]
        W[np.arange(len(V)), np.where(V[:, 0] > 0, corpo.i("LeftArm"), corpo.i("RightArm"))] += k
    return W
