"""Oficina da versão de horda: malha de anéis medida sobre o `_leve.glb`, 2 ossos por vértice, textura projetada.

Quem usa é `horda.py`. Tudo em coordenadas do .glb (Y para cima, o personagem olha para +Z, +X = esquerda dele).
As fichas falam em centímetros; aqui dentro é metro. O esqueleto e as ações são copiados do leve byte a byte.
"""
import io
import json
import struct

import bpy  # noqa: F401  (traz o mathutils)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

TIPO = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# ---------------------------------------------------------------- ler
def abrir(f):
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def acessor(j, b, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    k, t = NUM[a["type"]], np.dtype(TIPO[a["componentType"]])
    o, p = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0)
    if p and p != k * t.itemsize:
        x = np.stack([np.frombuffer(b, t, k, o + p * q) for q in range(a["count"])])
    else:
        x = np.frombuffer(b, t, a["count"] * k, o).reshape(-1, k)
    return x / np.iinfo(t).max if a.get("normalized") else x


def quat_mat(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


class Leve:
    def __init__(self, arq):
        self.j, self.b = j, b = abrir(arq)
        pr = j["meshes"][0]["primitives"][0]
        A = pr["attributes"]
        g = lambda k: acessor(j, b, A[k]).astype(float)
        self.P, self.N, self.UV, self.W = g("POSITION"), un(g("NORMAL")), g("TEXCOORD_0"), g("WEIGHTS_0")
        self.J = acessor(j, b, A["JOINTS_0"]).astype(int)
        self.F = acessor(j, b, pr["indices"]).reshape(-1, 3).astype(int)
        pele = j["skins"][0]
        self.ossos = [j["nodes"][i]["name"].replace("mixamorig:", "") for i in pele["joints"]]
        self.inv = acessor(j, b, pele["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        self.osso = {n: np.linalg.inv(m)[:3, 3] for n, m in zip(self.ossos, self.inv)}
        P = self.P
        q = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].ravel()[self.F]
        n = q.max() + 1
        r = np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]]
        self.L = connected_components(coo_matrix((np.ones(len(r[0])), r), (n, n)), False)[1][q[:, 0]]
        mat = j["materials"][0]
        pbr = mat["pbrMetallicRoughness"]
        onde = {"cor": pbr["baseColorTexture"], "orm": pbr["metallicRoughnessTexture"], "normal": mat["normalTexture"]}
        self.im = {}
        for k, t in onde.items():
            v = j["bufferViews"][j["images"][j["textures"][t["index"]]["source"]]["bufferView"]]
            o = v.get("byteOffset", 0)
            self.im[k] = np.asarray(Image.open(io.BytesIO(b[o:o + v["byteLength"]])).convert("RGB")).astype(np.float32) / 255
        self._bvh = {}

    def bvh(self, grupo):
        k = tuple(sorted(grupo))
        if k not in self._bvh:
            f = np.flatnonzero(np.isin(self.L, k))
            assert len(f), f"grupo vazio {k}"
            self._bvh[k] = BVHTree.FromPolygons(self.P.tolist(), self.F[f].tolist(), all_triangles=True), f
        return self._bvh[k]

    def bari(self, f, p):
        """Pesos baricêntricos do ponto p na face f do leve."""
        a, b, c = self.P[self.F[f]]
        M = np.stack([b - a, c - a], 1)
        s = np.linalg.lstsq(M, np.asarray(p) - a, rcond=None)[0]
        w = np.clip([1 - s.sum(), *s], 0, 1)
        return w / w.sum()

    def perto(self, grupo, p):
        t, f = self.bvh(grupo)
        q, _, i, _ = t.find_nearest(Vector(p))
        return f[i], self.bari(f[i], q)

    def fatia(self, grupo, eixo, v):
        """Pontos (cm) em que as arestas do grupo cruzam o plano perpendicular ao eixo 0/1/2 na altura v."""
        T = self.P[self.F[np.isin(self.L, grupo)]] * 100
        S = []
        for q in range(3):
            a, b = T[:, q], T[:, (q + 1) % 3]
            da, db = a[:, eixo] - v, b[:, eixo] - v
            c = da * db < 0
            S.append((a + (b - a) * (da / np.where(c, da - db, 1))[:, None])[c])
        return np.concatenate(S)

    def meio(self, grupo, eixo, v):
        """Centro e meias medidas (cm) da fatia."""
        p = self.fatia(grupo, eixo, v)
        a, b = p.min(0), p.max(0)
        return (a + b) / 2, (b - a) / 2

    # -------- ações
    def globais(self, n_por_acao=None):
        """[(ação, tempo)], matrizes de pele (T, ossos, 3, 4). n_por_acao=None: todos os quadros a 30/s."""
        j, b, nos = self.j, self.b, self.j["nodes"]
        pai = {f: i for i, n in enumerate(nos) for f in n.get("children", [])}
        ordem = []
        def desce(i):
            ordem.append(i)
            for f in nos[i].get("children", []):
                desce(f)
        for i in j["scenes"][0]["nodes"]:
            desce(i)
        rotulo, saida = [], []
        for a in j["animations"]:
            canais = []
            for c in a["channels"]:
                s = a["samplers"][c["sampler"]]
                canais.append((c["target"]["node"], c["target"]["path"], acessor(j, b, s["input"]).ravel().astype(float),
                               acessor(j, b, s["output"]).astype(float), s.get("interpolation", "LINEAR")))
            fim = max(c[2][-1] for c in canais)
            ts = np.linspace(0, fim, n_por_acao) if n_por_acao else np.arange(int(round(fim * 30)) + 1) / 30
            loc = {}
            for i, n in enumerate(nos):
                loc[i] = [np.tile(np.array(n.get(k, d), float), (len(ts), 1))
                          for k, d in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1)))]
            for no, cam, tk, v, it in canais:
                h = np.clip(np.searchsorted(tk, ts, "right") - 1, 0, max(len(tk) - 2, 0))
                h2 = np.minimum(h + 1, len(tk) - 1)
                u = np.clip((ts - tk[h]) / np.maximum(tk[h2] - tk[h], 1e-9), 0, 1)[:, None]
                if it == "STEP":
                    u = np.where(u >= 1, 1.0, 0.0)
                v0, v1 = v[h], v[h2]
                if cam == "rotation":
                    v1 = np.where((v0 * v1).sum(1, keepdims=True) < 0, -v1, v1)
                    loc[no][1] = un(v0 + (v1 - v0) * u)
                else:
                    loc[no][{"translation": 0, "scale": 2}[cam]] = v0 + (v1 - v0) * u
            G = {}
            for i in ordem:
                M = np.zeros((len(ts), 4, 4))
                M[:, :3, :3] = quat_mat(loc[i][1]) * loc[i][2][:, None, :]
                M[:, :3, 3], M[:, 3, 3] = loc[i][0], 1
                G[i] = G[pai[i]] @ M if i in pai else M
            saida.append(np.stack([G[i] for i in j["skins"][0]["joints"]], 1) @ self.inv)
            rotulo += [(a["name"], t) for t in ts]
        return rotulo, np.concatenate(saida)[:, :, :3, :]


# ---------------------------------------------------------------- peças
class Peca:
    """Vértices, triângulos e UV por canto (metros, no retalho próprio). `grupo` = de onde vêm pesos e textura."""

    def __init__(self, nome, grupo, V, T, UV, densidade=1.0, ganho=1.0, vinco=55, solto=.02, fundo=.04, osso=None, pose=None):
        self.gira = False
        self.nome, self.grupo, self.V, self.T, self.UV = nome, grupo, np.array(V, float), np.array(T, int), np.array(UV, float)
        self.densidade, self.ganho, self.vinco, self.solto, self.fundo, self.osso, self.pose = densidade, ganho, vinco, solto, fundo, osso, pose


class Oficina:
    def __init__(self, leve):
        self.l, self.pecas = leve, []

    # um anel = (pontos, t) com t em 0..1; fechado repete o primeiro ponto no fim (t = 1)
    def anel(self, grupo, c, eixo, frente, angs, rmax, folga=1.0, falta=None, raio=None):
        """Raios de fora para dentro no plano de `eixo`; fica o contorno de fora. cm. ângulos a partir de `frente`."""
        c, e = np.array(c, float) / 100, un(np.array(eixo, float))
        f = np.array(frente, float)
        f = un(f - e * (f @ e))
        d2 = np.cross(e, f)
        R = np.broadcast_to(np.array(rmax, float) / 100, (len(angs),))
        F = np.broadcast_to(np.array(falta if falta is not None else rmax, float) / 100, (len(angs),))
        t, _ = self.l.bvh(grupo)
        P = []
        for a, rm, ff in zip(np.radians(angs), R, F):
            d = np.cos(a) * f + np.sin(a) * d2
            h = t.ray_cast(Vector(c + d * rm), Vector(-d), rm)[0]
            r = ff if h is None else (np.array(h) - c) @ d
            P.append(c + d * r * folga)
        return np.array(P)

    def poligono(self, c, eixo, frente, n, r, r2=None, giro=0):
        """Anel feito à mão: n lados, raio r em `frente` e r2 no outro sentido (cm)."""
        c, e = np.array(c, float) / 100, un(np.array(eixo, float))
        f = np.array(frente, float)
        f = un(f - e * (f @ e))
        d2, a = np.cross(e, f), np.arange(n) * 2 * np.pi / n + np.radians(giro)
        return c + (np.cos(a)[:, None] * f * r + np.sin(a)[:, None] * d2 * (r if r2 is None else r2)) / 100

    def tubo(self, nome, grupo, aneis, fechado=True, costura=0, base=False, topo=False, fator_u=1.0, eixo_ref=None, **k):
        """Liga anéis (listas de pontos; 1 ponto só = polo) numa tira de quads, com um retalho de UV retangular."""
        V, T, UV, linhas = [], [], [], []
        compr, ant = 0.0, None
        ms = [len(a) for a in aneis]
        larg = 0
        for a in aneis:
            a = np.atleast_2d(np.array(a, float))
            if len(a) > 1:
                a = np.roll(a, -costura, 0) if fechado else a
                s = np.r_[a, a[:1]] if fechado else a
                p = np.linalg.norm(np.diff(s, axis=0), axis=1)
                larg = max(larg, p.sum())
                t = np.linspace(0, 1, len(s)) if len(s) == max(ms) + fechado else np.r_[0, np.cumsum(p)] / p.sum()
            else:
                t = None
            i0 = len(V)
            V += list(a)
            ids = np.arange(i0, i0 + len(a))
            if len(a) > 1 and fechado:
                ids = np.r_[ids, i0]
            cen = a.mean(0)
            if ant is not None:
                compr += max(np.linalg.norm(cen - ant[0]), np.abs(np.linalg.norm(a - cen, axis=1).mean() - ant[1]), 1e-4)
            ant = cen, np.linalg.norm(a - cen, axis=1).mean()
            linhas.append((ids, t, compr))
        larg *= fator_u
        V = np.array(V)
        for (ia, ta, ya), (ib, tb, yb) in zip(linhas, linhas[1:]):
            if ta is None or tb is None:
                polo_a = ta is None
                pid, il, tl, yp, yl = (ia[0], ib, tb, ya, yb) if polo_a else (ib[0], ia, ta, yb, ya)
                for q in range(len(il) - 1):
                    tri, uv = [il[q], il[q + 1], pid], [(tl[q] * larg, yl), (tl[q + 1] * larg, yl), ((tl[q] + tl[q + 1]) / 2 * larg, yp)]
                    if polo_a:
                        tri, uv = tri[::-1], uv[::-1]
                    T.append(tri), UV.append(uv)
                continue
            x = y = 0
            while x < len(ia) - 1 or y < len(ib) - 1:
                pa, pb = x < len(ia) - 1, y < len(ib) - 1
                if pa and pb:
                    d1 = np.linalg.norm(V[ia[x + 1]] - V[ib[y]])
                    d2 = np.linalg.norm(V[ia[x]] - V[ib[y + 1]])
                    if len(ia) == len(ib):
                        anda_a = d1 <= d2 if x == y else x < y
                    else:
                        anda_a = ta[x + 1] < tb[y + 1] if abs(ta[x + 1] - tb[y + 1]) > 1e-6 else d1 <= d2
                else:
                    anda_a = pa
                if anda_a:
                    T.append([ia[x], ia[x + 1], ib[y]])
                    UV.append([(ta[x] * larg, ya), (ta[x + 1] * larg, ya), (tb[y] * larg, yb)])
                    x += 1
                else:
                    T.append([ib[y + 1], ib[y], ia[x]])
                    UV.append([(tb[y + 1] * larg, yb), (tb[y] * larg, yb), (ta[x] * larg, ya)])
                    y += 1
        # para fora: a normal foge da linha dos centros
        T, UV = np.array(T), np.array(UV)
        cs = np.array([np.atleast_2d(V[i]).mean(0) for i, _, _ in linhas])
        g = V[T].mean(1)
        perto = cs[np.linalg.norm(g[:, None] - cs[None], axis=2).argmin(1)] if eixo_ref is None else np.stack([np.full(len(g), eixo_ref[0] / 100), g[:, 1], np.full(len(g), eixo_ref[1] / 100)], 1)
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        if ((g - perto) * n).sum() < 0:
            T, UV = T[:, ::-1], UV[:, ::-1]
        self.pecas.append(Peca(nome, grupo, V, T, UV, **k))
        tubo = self.pecas[-1]
        for liga, (ids, _, _), viz in ((topo, linhas[0], linhas[1]), (base, linhas[-1], linhas[-2])):
            if liga:
                self.tampa(nome + "_tampa", grupo, V[ids[:-1]], V[viz[0]].mean(0), **k)
        return tubo

    def tampa(self, nome, grupo, P, dentro, **k):
        """Polígono plano fechado em ziguezague, sem vértice ao centro."""
        P, n = np.array(P), len(P)
        T, a, b = [], 0, n - 1
        vez = 0
        while b - a > 1:
            if vez == 0:
                T.append([a, a + 1, b]); a += 1
            else:
                T.append([a, b - 1, b]); b -= 1
            vez ^= 1
        T, c = np.array(T), P.mean(0)
        N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]).sum(0)
        if N @ (c - dentro) < 0:
            T, N = T[:, ::-1], -N
        e1 = un(P[0] - c); e2 = un(np.cross(N, e1))
        uv = np.stack([(P - c) @ e1, (P - c) @ e2], 1)
        self.pecas.append(Peca(nome, grupo, P, T, uv[T], **k))
        return self.pecas[-1]

    def folha(self, nome, grupo, V, T, **k):
        """Folha qualquer: o UV sai da projeção no plano médio."""
        V, T = np.array(V, float), np.array(T, int)
        c = V.mean(0)
        e = np.linalg.svd(V - c)[2]
        uv = (V - c) @ e[:2].T
        self.pecas.append(Peca(nome, grupo, V, T, uv[T], **k))
        return self.pecas[-1]

    def mao(self, lado, grupo, x0, r0, palma=1.55, dedo=1.15, ponta=.95, polegar=(1.45, 1.3, .8), np_=4, n=6, **k):
        """Luva: punho -> palma -> nós -> 2 juntas -> ponta, com o polegar à parte. Medida pelos ossos dos dedos."""
        o = lambda q: self.l.osso[f"{lado}Hand{q}"] * 100
        s = 1 if lado == "Left" else -1
        X, Y, Z = np.array([s, 0, 0.]), np.array([0, 1., 0]), np.array([0, 0, 1.])
        pu = o("")
        def volta(I, K, r):
            m = (I + K) / 2
            return np.array([m + Y * r, I + Y * r * .8, I + Z * r, I - Y * r * .7, m - Y * r, K - Y * r * .7, K - Z * r, K + Y * r * .8])[
                {6: [1, 2, 3, 5, 6, 7], 8: range(8)}[n]] / 100
        i1, k1 = o("Index1"), o("Pinky1")
        aneis = [self.poligono([s * x0, pu[1], pu[2]], (1, 0, 0), (0, 1, 0), n, r0[0], r0[1], giro=30 if n == 6 else 0)]
        aneis.append(volta(pu + X * 3.8 + Z * 3, pu + X * 3.8 - Z * 2.2, palma * 1.1))
        aneis.append(volta(i1 - X * .3, k1 - X * .3, palma))
        aneis.append(volta(o("Index2"), o("Pinky2"), dedo))
        aneis.append(volta(o("Index3"), o("Pinky3"), dedo))
        d = lambda q: o(q + "3") + (o(q + "3") - o(q + "2")) * ponta
        aneis.append(volta(d("Index") - Z * .3, d("Pinky") + Z * .3, dedo * .75))
        self.tubo(f"mao_{lado}", grupo, aneis, base=True, costura=3, **k)
        t1, t2, t3 = o("Thumb1"), o("Thumb2"), o("Thumb3")
        ax = t3 - t2
        self.tubo(f"polegar_{lado}", grupo, [self.poligono(t1 - X * .6, t2 - t1, Y, np_, polegar[0] * 1.15), self.poligono(t2, ax, Y, np_, polegar[0]),
                  self.poligono(t3, ax, Y, np_, polegar[1]), self.poligono(t3 + ax * .75, ax, Y, np_, polegar[2])], base=True, **k)

    def tiras_cruzadas(self, nome, grupo, a, b, larg_a, larg_b, lado, n=2, **k):
        """Vareta fina (flecha, pena): n tiras chatas cruzadas de `a` a `b` (cm)."""
        a, b, e = np.array(a, float), np.array(b, float), un(np.array(b, float) - np.array(a, float))
        u = np.array(lado, float); u = un(u - e * (u @ e)); w = np.cross(e, u)
        for i in range(n):
            d = np.cos(np.pi * i / n) * u + np.sin(np.pi * i / n) * w
            self.folha(f"{nome}_{i}", grupo, np.array([a - d * larg_a / 2, a + d * larg_a / 2, b + d * larg_b / 2, b - d * larg_b / 2]) / 100,
                       [[0, 1, 2], [0, 2, 3]], **k)

    def reduzida(self, nome, grupo, alvo, peso_borda=1.0, **k):
        """Peças do leve que aguentam: solda e colapsa até `alvo` triângulos, com o UV de origem como retalho."""
        l = self.l
        f = l.F[np.isin(l.L, grupo)]
        u, inv = np.unique(np.round(l.P[f.ravel()], 5), axis=0, return_inverse=True)
        me = bpy.data.meshes.new("r")
        me.from_pydata(u.tolist(), [], inv.reshape(-1, 3).tolist())
        ca = me.uv_layers.new(name="uv")
        ca.data.foreach_set("uv", l.UV[f.ravel()].astype(np.float32).ravel())
        ob = bpy.data.objects.new("r", me)
        bpy.context.scene.collection.objects.link(ob)
        mo = ob.modifiers.new("d", "DECIMATE")
        mo.ratio, mo.use_collapse_triangulate = alvo / len(f), True
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me2.calc_loop_triangles()
        V = np.array([tuple(v.co) for v in me2.vertices])
        T = np.array([tuple(t.vertices) for t in me2.loop_triangles])
        uv = np.array([tuple(d.uv) for d in me2.uv_layers[0].data])[np.array([tuple(t.loops) for t in me2.loop_triangles])]
        A3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum()
        d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
        A2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
        self.pecas.append(Peca(nome, grupo, V, T, uv * np.sqrt(A3 / A2), **k))
        self.pecas[-1].gira = True
        return self.pecas[-1]


# ---------------------------------------------------------------- normais, pesos, retalhos, textura
def normais(V, T, vinco):
    """Normal por canto: média por ângulo das faces vizinhas dentro do vinco (graus)."""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    fn = un(n)
    chave = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel()[T]
    ang = np.zeros(T.shape)
    for q in range(3):
        a, b = un(V[T[:, (q + 1) % 3]] - V[T[:, q]]), un(V[T[:, (q + 2) % 3]] - V[T[:, q]])
        ang[:, q] = np.arccos(np.clip((a * b).sum(1), -1, 1))
    lst = {}
    for f in range(len(T)):
        for q in range(3):
            lst.setdefault(chave[f, q], []).append((f, ang[f, q]))
    S, lim = np.zeros((*T.shape, 3)), np.cos(np.radians(vinco))
    for f in range(len(T)):
        for q in range(3):
            S[f, q] = sum(fn[g] * w for g, w in lst[chave[f, q]] if fn[g] @ fn[f] >= lim or g == f)
    return un(S)


def dois_ossos(l, peca, G):
    """Para cada vértice, o par de ossos e o peso que melhor repetem, em todas as ações, o caminho do ponto do leve."""
    V, n = peca.V, len(peca.V)
    J, W = np.zeros((n, 2), int), np.zeros((n, 2))
    erro = np.zeros(n)
    pose = peca.pose if peca.pose is not None else V
    for i, p in enumerate(V):
        if peca.osso:
            o = peca.osso if isinstance(peca.osso, str) else peca.osso(p * 100, i)
            o = {o: 1.0} if isinstance(o, str) else o
            w = {l.ossos.index(k): v for k, v in o.items()}
        else:
            f, b = l.perto(peca.grupo, pose[i])
            w = {}
            for v, bb in zip(l.F[f], b):
                for jj, ww in zip(l.J[v], l.W[v]):
                    w[jj] = w.get(jj, 0) + bb * ww
        w = dict(sorted(((a, c) for a, c in w.items() if c > 1e-4), key=lambda x: -x[1])[:7])
        k = list(w)
        s = sum(w.values())
        Y = np.einsum("tkab,b->tka", G[:, k], np.r_[p, 1])
        y = np.einsum("tka,k->ta", Y, np.array([w[a] / s for a in k]))
        melhor = (np.inf,)
        for a in range(len(k)):
            for b in range(a, len(k)):
                D = Y[:, a] - Y[:, b]
                q = (D * D).sum()
                t = 1.0 if a == b or q < 1e-12 else float(np.clip(((y - Y[:, b]) * D).sum() / q, 0, 1))
                e = ((Y[:, a] * t + Y[:, b] * (1 - t) - y) ** 2).sum(1)
                if e.sum() < melhor[0] - 1e-12:
                    melhor = (e.sum(), k[a], k[b], t, np.sqrt(e.max()))
        _, a, b, t, erro[i] = melhor
        if t < .5:
            a, b, t = b, a, 1 - t
        if t > .985 or a == b:
            b, t = a, 1.0
        J[i], W[i] = (a, b if t < 1 else 0), (t, 1 - t)
    return J, W, erro


def arrumar(pecas, lado=512, folga=3):
    """Prateleiras: maior densidade comum em que todos os retalhos cabem. Devolve o UV (0..1) por canto."""
    itens, cantos = [], []
    for ip, p in enumerate(pecas):
      # ilha = triângulos que partilham um canto de UV; cada uma é um retalho
      q = np.unique(np.round(p.UV.reshape(-1, 2), 6), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3)
      r = np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]]
      rot = connected_components(coo_matrix((np.ones(len(r[0])), r), (q.max() + 1,) * 2), False)[1][q[:, 0]]
      for ilha in np.unique(rot):
        cantos.append((ip, rot == ilha))
        uv = p.UV[rot == ilha].reshape(-1, 2).copy()
        if p.gira:                                  # deita a ilha no seu eixo mais comprido
            e = np.linalg.svd(uv - uv.mean(0), full_matrices=False)[2]
            uv = uv @ e.T
        uv -= uv.min(0)
        t = uv.max(0)
        vira = t[1] > t[0]
        if vira:
            uv = np.stack([t[1] - uv[:, 1], uv[:, 0]], 1)
        itens.append(uv * p.densidade)
    def cabe(s):
        """Linha do horizonte: cada retalho vai para o sítio mais baixo, em pé ou deitado."""
        wh = [np.ceil(i.max(0) * s).astype(int) + 2 * folga for i in itens]
        ceu, pos = np.zeros(lado, int), {}
        for i in sorted(range(len(itens)), key=lambda i: -max(wh[i])):
            melhor = None
            for vira in (0, 1):
                w, h = wh[i][::-1] if vira else wh[i]
                if w > lado:
                    continue
                jan = np.lib.stride_tricks.sliding_window_view(ceu, w)
                topo = jan.max(1)
                perda = topo * w - jan.sum(1)
                nota = (topo + h) * 4 + perda / w * 4
                x = int(nota.argmin())
                if topo[x] + h <= lado and (melhor is None or nota[x] < melhor[0]):
                    melhor = nota[x], x, int(topo[x]), vira, w, h
            if melhor is None:
                return None
            _, x, y, vira, w, h = melhor
            ceu[x:x + w] = y + h
            pos[i] = x, y, vira
        return pos
    a, b = 10.0, 3000.0
    for _ in range(18):
        m = (a + b) / 2
        a, b = (m, b) if cabe(m) else (a, m)
    pos = cabe(a)
    fora = [np.zeros_like(p.UV) for p in pecas]
    for i, uv in enumerate(itens):
        x, y, vira = pos[i]
        if vira:
            uv = np.stack([uv[:, 1].max() - uv[:, 1], uv[:, 0]], 1)
        ip, tri = cantos[i]
        fora[ip][tri] = ((uv * a + folga + (x, y)) / lado).reshape(-1, 3, 2)
    return fora, a


def amostra(im, uv):
    h, w = im.shape[:2]
    x, y = uv[:, 0] % 1 * w - .5, uv[:, 1] % 1 * h - .5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    g = lambda a, b: im[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)]
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


def base_tangente(P, UV, N):
    """T e B (B = para cima na imagem) por triângulo, para a normal por canto/ponto N."""
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    d1, d2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    s = np.where(det < 0, -1.0, 1.0)[:, None]
    T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * s
    B = -(e2 * d1[:, :1] - e1 * d2[:, :1]) * s
    return un(T), un(B)


def assar(l, pecas, uvs, NC, lado=512, sobre=2):
    """Projeta cor, ORM e relevo do leve. Cada texel procura a superfície do próprio grupo, de fora para dentro."""
    S = lado * sobre
    cor, orm, nor = (np.zeros((S, S, 3), np.float32) for _ in range(3))
    cheio = np.zeros((S, S), bool)
    lT, lB = base_tangente(l.P[l.F], l.UV[l.F], None)
    for p, uv, nc in zip(pecas, uvs, NC):
        bv, fs = l.bvh(p.grupo)
        P3 = p.V[p.T]
        tT, tB = base_tangente(P3, uv, None)
        for t in range(len(p.T)):
            q = uv[t] * S
            x0, y0 = np.floor(q.min(0) - 1).astype(int).clip(0)
            x1, y1 = np.ceil(q.max(0) + 1).astype(int).clip(0, S)
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            pt = np.stack([X.ravel(), Y.ravel()], 1)
            M = np.array([q[1] - q[0], q[2] - q[0]]).T
            if abs(np.linalg.det(M)) < 1e-9:
                continue
            ab = np.linalg.solve(M, (pt - q[0]).T).T
            w = np.c_[1 - ab.sum(1), ab]
            tol = .75 / max(np.sqrt(abs(np.linalg.det(M))), 1)
            ok = (w > -tol).all(1)
            ix, iy = (pt[ok] - .5).astype(int).T
            livre = ~cheio[iy, ix] | (w[ok] >= 0).all(1)
            w, ix, iy = w[ok][livre], ix[livre], iy[livre]
            if not len(w):
                continue
            pos, nn = w @ P3[t], un(w @ nc[t])
            fi, bi = np.zeros(len(w), int), np.zeros((len(w), 3))
            for k, (o, d) in enumerate(zip(pos, nn)):
                achou = None
                # de fora para dentro: vale a primeira pele virada para cá (remendo, cinto e bainha ficam por cima)
                ini, resta = o + d * p.solto, p.solto + p.fundo
                for _ in range(8):
                    h, hn, i, dist = bv.ray_cast(Vector(ini), Vector(-d), resta)
                    if i is None or resta <= 0:
                        break
                    if l.N[l.F[fs[i]]].sum(0) @ d > 0:
                        achou = (h, i, 0)
                        break
                    ini, resta = np.array(h) - d * 1e-5, resta - dist - 1e-5
                if achou is None:
                    h, _, i, _ = bv.find_nearest(Vector(o))
                    achou = (h, i, 0)
                fi[k], bi[k] = fs[achou[1]], achou[0]
            a, b, c = np.moveaxis(l.P[l.F[fi]], 1, 0)
            v0, v1, v2 = b - a, c - a, bi - a
            d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
            d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
            den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
            vv, ww = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            bc = np.clip(np.stack([1 - vv - ww, vv, ww], 1), 0, 1)
            bc /= bc.sum(1, keepdims=True)
            su = (l.UV[l.F[fi]] * bc[..., None]).sum(1)
            sn = un((l.N[l.F[fi]] * bc[..., None]).sum(1))
            cor[iy, ix] = amostra(l.im["cor"], su) * p.ganho
            orm[iy, ix] = amostra(l.im["orm"], su) * (1, 1, 1)
            orm[iy, ix, 1] = np.maximum(orm[iy, ix, 1], .6)            # face larga e lisa vira espelho e pisca de longe
            m = amostra(l.im["normal"], su) * 2 - 1
            sT = un(lT[fi] - sn * (lT[fi] * sn).sum(1, keepdims=True))
            sB = np.cross(sn, sT)
            sB *= np.sign((sB * lB[fi]).sum(1, keepdims=True) + 1e-9)
            mundo = un(m[:, :1] * sT + m[:, 1:2] * sB + m[:, 2:] * sn)
            T0 = un(tT[t] - nn * (nn @ tT[t])[:, None])
            B0 = np.cross(nn, T0)
            B0 *= np.sign((B0 @ tB[t])[:, None] + 1e-9)
            loc = np.stack([(mundo * T0).sum(1), (mundo * B0).sum(1), (mundo * nn).sum(1)], 1)
            loc[:, 2] = np.maximum(loc[:, 2], .25)                  # relevo nunca vira para dentro
            nor[iy, ix] = un(loc) * .5 + .5
            cheio[iy, ix] = True
    _, (iy, ix) = distance_transform_edt(~cheio, return_indices=True)
    out = {}
    for k, im in (("cor", cor), ("orm", orm), ("normal", nor)):
        im = np.clip(im[iy, ix], 0, 1)
        out[k] = im.reshape(lado, sobre, lado, sobre, 3).mean((1, 3))
    return out, cheio.mean()


# ---------------------------------------------------------------- gravar
def gravar(l, saida, nome, P, N, UV, J, W, F, imagens, qualidade=90, repouso=False):
    """O .glb do leve com outra malha e outras imagens; nós, pele e ações passam com os mesmos bytes."""
    j, b = json.loads(json.dumps(l.j)), l.b
    pr = j["meshes"][0]["primitives"][0]
    velhos = set(pr["attributes"].values()) | {pr["indices"]}
    vis_img = {im["bufferView"] for im in j["images"]}
    usados = {a["bufferView"] for i, a in enumerate(j["accessors"]) if i not in velhos}
    bin_, vistas, mapa = bytearray(), [], {}

    def poe(dados, **k):
        while len(bin_) % 4:
            bin_.append(0)
        vistas.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(dados), **k})
        bin_.extend(dados)
        return len(vistas) - 1

    novos_ac, mapa_ac = [], {}

    def ac(x, tipo, ct, alvo, **k):
        novos_ac.append({"bufferView": poe(x.tobytes(), target=alvo), "componentType": ct, "count": len(x), "type": tipo, **k})
        return len(novos_ac) - 1

    J4, W4 = np.zeros((len(P), 4), np.uint8), np.zeros((len(P), 4), np.float32)
    J4[:, :2], W4[:, :2] = J, W
    W4[:, 1] = 1 - W4[:, 0]
    P = P.astype(np.float32)
    A = {"POSITION": ac(P, "VEC3", 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()),
         "NORMAL": ac(N.astype(np.float32), "VEC3", 5126, 34962), "TEXCOORD_0": ac(UV.astype(np.float32), "VEC2", 5126, 34962),
         "JOINTS_0": ac(J4, "VEC4", 5121, 34962), "WEIGHTS_0": ac(W4, "VEC4", 5126, 34962)}
    ind = ac(F.ravel().astype(np.uint16), "SCALAR", 5123, 34963)
    for i, a in enumerate(j["accessors"]):
        if i in velhos:
            continue
        v = a["bufferView"]
        if v not in mapa:
            q = j["bufferViews"][v]
            o = q.get("byteOffset", 0)
            mapa[v] = poe(b[o:o + q["byteLength"]], **{k: x for k, x in q.items() if k in ("byteStride", "target")})
        novos_ac.append({**a, "bufferView": mapa[v]})
        mapa_ac[i] = len(novos_ac) - 1
    j["meshes"] = [{"name": nome, "primitives": [{"attributes": A, "indices": ind, "material": 0}]}]
    for s in j["skins"]:
        s["inverseBindMatrices"] = mapa_ac[s["inverseBindMatrices"]]
    for a in j["animations"]:
        for s in a["samplers"]:
            s["input"], s["output"] = mapa_ac[s["input"]], mapa_ac[s["output"]]
    mat = j["materials"][0]
    qual = {"normal": mat["normalTexture"], "orm": mat["occlusionTexture"], "cor": mat["pbrMetallicRoughness"]["baseColorTexture"]}
    for k, t in qual.items():
        im = j["images"][j["textures"][t["index"]]["source"]]
        f = io.BytesIO()
        Image.fromarray((imagens[k] * 255 + .5).astype(np.uint8)).save(f, "JPEG", quality=qualidade, subsampling=0 if k == "normal" else 2, optimize=True)
        im.update(bufferView=poe(f.getvalue()), mimeType="image/jpeg", name=f"{nome}_horda_{k}")
    if repouso:                                         # só para olhar a T-pose: uma ação que não mexe nada
        h = j["skins"][0]["joints"][0]
        tr = np.array([j["nodes"][h]["translation"]] * 2, np.float32)
        t = ac(np.array([0, 1], np.float32), "SCALAR", 5126, None, min=[0], max=[1])
        v = ac(tr, "VEC3", 5126, None)
        for q in vistas[-2:]:
            q.pop("target")
        j["animations"].append({"name": "repouso", "channels": [{"sampler": 0, "target": {"node": h, "path": "translation"}}],
                                "samplers": [{"input": t, "output": v, "interpolation": "LINEAR"}]})
    while len(bin_) % 4:
        bin_.append(0)
    j["accessors"], j["bufferViews"], j["buffers"] = novos_ac, vistas, [{"byteLength": len(bin_)}]
    tx = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
    tx += b" " * (-len(tx) % 4)
    with open(saida, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(tx) + len(bin_)) + struct.pack("<II", len(tx), 0x4E4F534A) + tx
                + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_))


def fechar(l, of, saida, nome, lado=512, sobre=2, quadros=14, repouso=None):
    """Pesos, normais, retalhos, textura e arquivo. Devolve as medidas da malha."""
    pecas = of.pecas
    _, G = l.globais(quadros)
    uvs, dens = arrumar(pecas, lado)
    NC = []
    linhas = []
    for p in pecas:
        # sai o triângulo sem área
        a = np.linalg.norm(np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]]), axis=1)
        assert (a > 1e-9).all(), (p.nome, np.flatnonzero(a <= 1e-9))
        NC.append(normais(p.V, p.T, p.vinco))
        p.J, p.W, p.erro = dois_ossos(l, p, G)
        curta = [p.nome for q in NC[-1].reshape(-1, 3) if np.linalg.norm(q) < .5]
        assert not curta, f"normal nula em {p.nome}"
        linhas.append(f"  {p.nome:22s} {len(p.T):4d} tri  {len(p.V):4d} pontos  desvio {1000 * p.erro.mean():5.1f} / {1000 * p.erro.max():5.1f} mm")
    im, uso = assar(l, pecas, uvs, NC, lado, sobre)
    cols, F = [], []
    n0 = 0
    for p, uv, nc in zip(pecas, uvs, NC):
        c = np.c_[p.V[p.T].reshape(-1, 3), nc.reshape(-1, 3), uv.reshape(-1, 2), p.J[p.T].reshape(-1, 2), p.W[p.T].reshape(-1, 2)]
        u, i, inv = np.unique(np.round(c, 4), axis=0, return_index=True, return_inverse=True)
        cols.append(c[i]); F.append(inv.reshape(-1, 3) + n0); n0 += len(i)
    c, F = np.concatenate(cols), np.concatenate(F)
    dados = (c[:, :3], c[:, 3:6], c[:, 6:8], c[:, 8:10].astype(int), c[:, 10:12], F, im)
    gravar(l, saida, nome, *dados)
    if repouso:
        gravar(l, repouso, nome, *dados, repouso=True)
    print("\n".join(linhas))
    print(f"{nome}: {len(F)} triângulos, {len(c)} vértices, {dens / 1000:.2f} px/mm, atlas {uso:.0%}")
    return im
